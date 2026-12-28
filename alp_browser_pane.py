"""
ALP Terminal v2.0 — Cross-Platform Resizable Chromium Browser Pane
==================================================================
- Windows: Native resizable WinForms SplitContainer + Multi-Tab Microsoft Edge
  WebView2 (genuine Chromium) inside ALP's single window, with persistent profile,
  native password autosave, DPAPI vault autofill, bookmarks bar, and live CDP.
- macOS / Linux: Launches real system Chrome / Chromium / Edge / Brave with
  the same persistent profile (~/.alp_terminal/browser_profile) and live CDP
  remote debugging port so Playwright + Crawl4AI work identically on every OS.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import socket
import subprocess
import sys
import threading
import urllib.parse
from pathlib import Path
from typing import Any, Callable

DEFAULT_HOME_URL = "https://www.google.com/"

DEFAULT_BOOKMARKS = [
    {"title": "Google", "url": "https://www.google.com/", "folder": "Bar"},
    {"title": "Gmail", "url": "https://mail.google.com/", "folder": "Bar"},
    {"title": "GitHub", "url": "https://github.com/", "folder": "Bar"},
]

SENSITIVE_AI_SHIELD_DOMAINS = (
    "accounts.google.com",
    "mail.google.com",
    "myaccount.google.com",
    "drive.google.com",
    "colab.research.google.com",
    "paypal.com",
    "stripe.com",
    "binance.com",
    "coinbase.com",
    "wise.com",
    "revolut.com",
    "1password.com",
    "bitwarden.com",
    "lastpass.com",
    "login.microsoftonline.com",
    "login.live.com",
    "appleid.apple.com",
)


def is_sensitive_url(url: str) -> bool:
    u = (url or "").lower()
    if not u:
        return False
    try:
        host = (urllib.parse.urlparse(u).hostname or "").lower()
    except Exception:
        host = u
    if any(host == d or host.endswith("." + d) for d in SENSITIVE_AI_SHIELD_DOMAINS):
        return True
    if any(kw in host for kw in ("bank", "ebanking", "onlinebanking")):
        return True
    return False


def _pick_free_cdp_port(preferred: int = 9222) -> int:
    for port in [preferred, 9223, 9224, 9225, 9226, 9229]:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            if s.connect_ex(("127.0.0.1", port)) != 0:
                return port
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return int(s.getsockname()[1])


def _normalize_input_url(raw: str) -> str:
    text = (raw or "").strip()
    if not text:
        return DEFAULT_HOME_URL
    if re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*://", text):
        return text
    if " " not in text and "." in text and not text.startswith("."):
        return "https://" + text
    return "https://www.google.com/search?q=" + urllib.parse.quote_plus(text)


_JS_AUTOFILL_CREDENTIAL = r"""
(function(userVal, passVal) {
  function setNativeValue(el, val) {
    const proto = el.tagName === 'TEXTAREA' ? HTMLTextAreaElement.prototype : HTMLInputElement.prototype;
    const setter = Object.getOwnPropertyDescriptor(proto, 'value')?.set;
    if (setter) setter.call(el, val); else el.value = val;
    el.dispatchEvent(new Event('input', { bubbles: true }));
    el.dispatchEvent(new Event('change', { bubbles: true }));
  }
  const inputs = Array.from(document.querySelectorAll('input')).filter(i => {
    const r = i.getBoundingClientRect();
    return r.width > 10 && r.height > 10 && !i.disabled && !i.readOnly;
  });
  const passEl = inputs.find(i => (i.type || '').toLowerCase() === 'password');
  const userEl = inputs.find(i => {
    const t = (i.type || '').toLowerCase();
    const nm = ((i.name || '') + ' ' + (i.id || '') + ' ' + (i.autocomplete || '') + ' ' + (i.placeholder || '')).toLowerCase();
    return ['email', 'text', 'tel'].includes(t) && (
      t === 'email' || /user|mail|login|ident|account/.test(nm)
    );
  }) || inputs.find(i => ['email', 'text'].includes((i.type || '').toLowerCase()));

  let filled = 0;
  if (userEl && userVal) { setNativeValue(userEl, userVal); filled++; }
  if (passEl && passVal) { setNativeValue(passEl, passVal); filled++; }
  return filled;
})(%s, %s);
"""


# ---------------------------------------------------------------------------
# Cross-Platform Docked Chromium Sidecar (macOS & Linux GUI / WSL fallback)
# ---------------------------------------------------------------------------

def _find_system_chromium_binary() -> str | None:
    if sys.platform == "darwin":
        candidates = [
            "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
            "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
            "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser",
            "/Applications/Chromium.app/Contents/MacOS/Chromium",
        ]
        for c in candidates:
            if os.path.exists(c):
                return c
    for name in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "microsoft-edge", "brave-browser"):
        p = shutil.which(name)
        if p:
            return p
    return None


class _SidecarChromiumBrowserPane:
    """macOS / Linux Chromium sidecar launcher sharing persistent profile + CDP port."""

    def __init__(
        self,
        profile_dir: Path,
        data_store: Any,
        on_open_import_settings: Callable[[], None] | None = None,
        on_visibility_changed: Callable[[bool], None] | None = None,
    ):
        self.profile_dir = Path(profile_dir)
        self.profile_dir.mkdir(parents=True, exist_ok=True)
        self.data_store = data_store
        self._on_open_import_settings = on_open_import_settings
        self._on_visibility_changed = on_visibility_changed
        self.cdp_port = _pick_free_cdp_port(9222)
        self._proc: subprocess.Popen | None = None
        self._active_url = DEFAULT_HOME_URL

    def get_cdp_url(self) -> str | None:
        if self._proc is not None and self._proc.poll() is None:
            return f"http://127.0.0.1:{self.cdp_port}"
        return None

    def is_visible(self) -> bool:
        return self._proc is not None and self._proc.poll() is None

    def get_active_url(self) -> str:
        return self._active_url

    def is_active_tab_shielded(self) -> tuple[bool, str]:
        return is_sensitive_url(self._active_url), self._active_url

    def get_tabs_info(self) -> list[dict[str, Any]]:
        return [{"index": 0, "id": 1, "title": "Chromium", "url": self._active_url, "active": True}] if self.is_visible() else []

    def attach_to_window(self, pywebview_window, start_open: bool = False):
        # On macOS/Linux, keep sidecar lazy until user clicks Browser or an agent calls a browser tool
        pass

    def _launch(self, url: str = DEFAULT_HOME_URL) -> bool:
        binary = _find_system_chromium_binary()
        if not binary:
            return False
        cmd = [
            binary,
            f"--user-data-dir={self.profile_dir}",
            f"--remote-debugging-port={self.cdp_port}",
            "--disable-blink-features=AutomationControlled",
            "--no-first-run",
            url,
        ]
        try:
            self._proc = subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            self._active_url = url
            if self._on_visibility_changed:
                threading.Thread(target=self._on_visibility_changed, args=(True,), daemon=True).start()
            return True
        except Exception:
            return False

    def toggle_pane(self, visible: bool | None = None) -> bool:
        currently_open = self.is_visible()
        want_open = (not currently_open) if visible is None else bool(visible)
        if want_open and not currently_open:
            return self._launch(self._active_url)
        if not want_open and currently_open and self._proc is not None:
            try:
                self._proc.terminate()
            except Exception:
                pass
            self._proc = None
            if self._on_visibility_changed:
                threading.Thread(target=self._on_visibility_changed, args=(False,), daemon=True).start()
            return False
        return self.is_visible()

    def open_url(self, url: str, new_tab: bool = False):
        norm = _normalize_input_url(url)
        self._active_url = norm
        if not self.is_visible():
            self._launch(norm)

    def refresh_bookmarks_bar(self):
        pass


# ---------------------------------------------------------------------------
# Windows Native Resizable SplitContainer + Multi-Tab Edge WebView2 Chromium
# ---------------------------------------------------------------------------

if sys.platform == "win32":
    try:
        import clr
        from webview.util import interop_dll_path

        clr.AddReference("System.Windows.Forms")
        clr.AddReference("System.Drawing")
        clr.AddReference(interop_dll_path("Microsoft.Web.WebView2.Core.dll"))
        clr.AddReference(interop_dll_path("Microsoft.Web.WebView2.WinForms.dll"))

        import System.Windows.Forms as WinForms  # noqa: E402
        from System import Action, Uri  # noqa: E402
        from System.Drawing import Color, ContentAlignment, Font, FontStyle, Point, Size  # noqa: E402
        from System.Windows.Forms import Padding  # noqa: E402
        from System.Threading.Tasks import TaskScheduler  # noqa: E402
        from Microsoft.Web.WebView2.Core import (  # noqa: E402
            CoreWebView2Environment,
            CoreWebView2EnvironmentOptions,
        )
        from Microsoft.Web.WebView2.WinForms import WebView2  # noqa: E402
        _WIN_WEBVIEW2_OK = True
    except Exception:
        _WIN_WEBVIEW2_OK = False
else:
    _WIN_WEBVIEW2_OK = False


class _BrowserTab:
    def __init__(self, tab_id: int, initial_url: str):
        self.tab_id = tab_id
        self.url = initial_url
        self.title = "New Tab"
        self.webview = None
        self.ready = False
        self.pending_url: str | None = initial_url
        self.ai_shielded: bool = is_sensitive_url(initial_url)
        self.user_override_host: str = ""


if _WIN_WEBVIEW2_OK:

    class NativeChromiumBrowserPane:
        """Native Windows resizable SplitContainer + Multi-Tab Edge WebView2 Chromium browser."""

        def __init__(
            self,
            profile_dir: Path,
            data_store: Any,
            on_open_import_settings: Callable[[], None] | None = None,
            on_visibility_changed: Callable[[bool], None] | None = None,
        ):
            self.profile_dir = Path(profile_dir)
            self.profile_dir.mkdir(parents=True, exist_ok=True)
            self.data_store = data_store
            self._on_open_import_settings = on_open_import_settings
            self._on_visibility_changed = on_visibility_changed

            self.cdp_port = _pick_free_cdp_port(9222)
            self._form = None
            self._split = None
            self._env = None
            self._sched = None
            self._attached = False
            self._visible = False

            self._tabs: list[_BrowserTab] = []
            self._active_tab_idx: int = -1
            self._next_tab_id: int = 1

            self._tab_strip = None
            self._url_box = None
            self._bookmarks_bar = None
            self._content_host = None
            self._cdp_badge = None
            self._vault_btn = None
            self._shield_btn = None

        def get_cdp_url(self) -> str | None:
            if not self._attached:
                return None
            return f"http://127.0.0.1:{self.cdp_port}"

        def is_visible(self) -> bool:
            return bool(self._attached and self._visible)

        def get_active_url(self) -> str:
            if 0 <= self._active_tab_idx < len(self._tabs):
                return self._tabs[self._active_tab_idx].url or ""
            return ""

        def is_active_tab_shielded(self) -> tuple[bool, str]:
            if 0 <= self._active_tab_idx < len(self._tabs):
                t = self._tabs[self._active_tab_idx]
                return bool(t.ai_shielded), (t.url or "")
            return False, ""

        def get_tabs_info(self) -> list[dict[str, Any]]:
            return [
                {
                    "index": i,
                    "id": t.tab_id,
                    "title": t.title,
                    "url": t.url,
                    "active": (i == self._active_tab_idx),
                }
                for i, t in enumerate(self._tabs)
            ]

        def attach_to_window(self, pywebview_window, start_open: bool = True):
            form = getattr(pywebview_window, "native", None)
            if form is None or self._attached:
                return
            self._form = form

            def _do_attach():
                if self._attached:
                    return
                try:
                    alp_wv = getattr(form, "webview", None)
                    if alp_wv is None:
                        return

                    self._sched = TaskScheduler.FromCurrentSynchronizationContext()
                    form.SuspendLayout()

                    split = WinForms.SplitContainer()
                    split.Orientation = WinForms.Orientation.Vertical
                    split.Size = form.ClientSize
                    split.Dock = WinForms.DockStyle.Fill
                    split.SplitterWidth = 4
                    split.BackColor = Color.FromArgb(224, 226, 230)
                    split.Panel1.BackColor = Color.FromArgb(249, 249, 249)
                    split.Panel2.BackColor = Color.FromArgb(255, 255, 255)

                    form.Controls.Remove(alp_wv)
                    alp_wv.Dock = WinForms.DockStyle.Fill
                    split.Panel1.Controls.Add(alp_wv)

                    self._build_browser_panel(split.Panel2)

                    form.Controls.Add(split)
                    split.BringToFront()
                    form.ResumeLayout(True)

                    w = max(split.ClientSize.Width, form.ClientSize.Width)
                    p1_min = min(380, max(200, w // 4))
                    p2_min = min(320, max(200, w // 4))
                    try:
                        split.Panel1MinSize = p1_min
                        split.Panel2MinSize = p2_min
                    except Exception:
                        pass

                    self._split = split
                    self._attached = True

                    self._visible = bool(start_open)
                    split.Panel2Collapsed = not self._visible
                    if self._visible and w > (split.Panel1MinSize + split.Panel2MinSize):
                        target = max(split.Panel1MinSize, min(int(w * 0.48), w - split.Panel2MinSize))
                        try:
                            split.SplitterDistance = target
                        except Exception:
                            pass

                    self._init_shared_environment()

                    if self._on_visibility_changed:
                        threading.Thread(target=self._on_visibility_changed, args=(self._visible,), daemon=True).start()
                except Exception as exc:
                    print(f"[ALP BrowserPane] attach error: {exc}", flush=True)

            if form.InvokeRequired:
                form.Invoke(Action(_do_attach))
            else:
                _do_attach()

        def toggle_pane(self, visible: bool | None = None) -> bool:
            if not self._attached or self._form is None or self._split is None:
                return False

            def _do():
                new_vis = (not self._visible) if visible is None else bool(visible)
                self._visible = new_vis
                self._split.Panel2Collapsed = not new_vis
                if new_vis:
                    w = max(self._split.ClientSize.Width, 1000)
                    if w > self._split.Panel1MinSize + self._split.Panel2MinSize:
                        try:
                            self._split.SplitterDistance = max(
                                self._split.Panel1MinSize,
                                min(int(w * 0.48), w - self._split.Panel2MinSize),
                            )
                        except Exception:
                            pass
                    if not self._tabs and self._env is not None:
                        self._create_tab_ui(DEFAULT_HOME_URL)
                if self._on_visibility_changed:
                    threading.Thread(target=self._on_visibility_changed, args=(self._visible,), daemon=True).start()

            self._invoke_ui(_do)
            return self._visible

        def open_url(self, url: str, new_tab: bool = False):
            norm = _normalize_input_url(url)

            def _do():
                if not self._visible:
                    self._visible = True
                    if self._split is not None:
                        self._split.Panel2Collapsed = False
                    if self._on_visibility_changed:
                        threading.Thread(target=self._on_visibility_changed, args=(True,), daemon=True).start()
                if new_tab or not self._tabs:
                    self._create_tab_ui(norm)
                else:
                    tab = self._tabs[self._active_tab_idx]
                    tab.url = norm
                    if tab.ready and tab.webview and tab.webview.CoreWebView2:
                        tab.webview.CoreWebView2.Navigate(norm)
                    else:
                        tab.pending_url = norm
                    if self._url_box is not None:
                        self._url_box.Text = norm

            self._invoke_ui(_do)

        def refresh_bookmarks_bar(self):
            self._invoke_ui(self._rebuild_bookmarks_bar_ui)

        def _invoke_ui(self, fn: Callable[[], None]):
            if self._form is None or self._form.IsDisposed:
                return
            try:
                if self._form.InvokeRequired:
                    self._form.BeginInvoke(Action(fn))
                else:
                    fn()
            except Exception:
                pass

        def _make_flat_btn(self, text: str, width: int, height: int = 26, font_size: float = 9.5):
            b = WinForms.Button()
            b.Text = text
            b.FlatStyle = WinForms.FlatStyle.Flat
            b.FlatAppearance.BorderSize = 0
            b.FlatAppearance.MouseOverBackColor = Color.FromArgb(232, 234, 237)
            b.BackColor = Color.Transparent
            b.ForeColor = Color.FromArgb(30, 30, 30)
            b.Font = Font("Segoe UI", font_size, FontStyle.Regular)
            b.Size = Size(width, height)
            b.Margin = Padding(1, 3, 1, 3)
            b.Cursor = WinForms.Cursors.Hand
            b.TabStop = False
            return b

        def _build_browser_panel(self, container):
            content_host = WinForms.Panel()
            content_host.Dock = WinForms.DockStyle.Fill
            content_host.BackColor = Color.White
            self._content_host = content_host

            bm_bar = WinForms.FlowLayoutPanel()
            bm_bar.Dock = WinForms.DockStyle.Top
            bm_bar.Height = 28
            bm_bar.WrapContents = False
            bm_bar.AutoScroll = False
            bm_bar.BackColor = Color.FromArgb(250, 250, 250)
            bm_bar.Padding = Padding(6, 2, 6, 2)
            self._bookmarks_bar = bm_bar

            bm_border = WinForms.Panel()
            bm_border.Dock = WinForms.DockStyle.Top
            bm_border.Height = 1
            bm_border.BackColor = Color.FromArgb(229, 231, 235)

            nav_panel = WinForms.Panel()
            nav_panel.Dock = WinForms.DockStyle.Top
            nav_panel.Height = 38
            nav_panel.BackColor = Color.White
            nav_panel.Padding = Padding(6, 5, 6, 5)

            left_nav = WinForms.FlowLayoutPanel()
            left_nav.Dock = WinForms.DockStyle.Left
            left_nav.Width = 94
            left_nav.WrapContents = False
            left_nav.BackColor = Color.White

            btn_back = self._make_flat_btn("←", 28, 28, font_size=11.0)
            btn_fwd = self._make_flat_btn("→", 28, 28, font_size=11.0)
            btn_rel = self._make_flat_btn("↻", 28, 28, font_size=11.0)
            btn_back.Click += lambda s, e: self._nav_action("back")
            btn_fwd.Click += lambda s, e: self._nav_action("forward")
            btn_rel.Click += lambda s, e: self._nav_action("reload")
            left_nav.Controls.Add(btn_back)
            left_nav.Controls.Add(btn_fwd)
            left_nav.Controls.Add(btn_rel)

            right_nav = WinForms.FlowLayoutPanel()
            right_nav.Dock = WinForms.DockStyle.Right
            right_nav.Width = 268
            right_nav.WrapContents = False
            right_nav.BackColor = Color.White

            btn_star = self._make_flat_btn("★", 28, 28, font_size=10.5)
            btn_star.Click += lambda s, e: self._bookmark_current_page()

            btn_shield = self._make_flat_btn("AI Open", 82, 28, font_size=8.0)
            btn_shield.Click += lambda s, e: self._toggle_active_tab_shield()
            self._shield_btn = btn_shield

            btn_vault = self._make_flat_btn("Key", 48, 28, font_size=8.5)
            btn_vault.ForeColor = Color.FromArgb(24, 24, 27)
            btn_vault.Click += lambda s, e: self._show_vault_menu()
            self._vault_btn = btn_vault

            btn_imp = self._make_flat_btn("Import", 68, 28, font_size=8.5)
            btn_imp.Click += lambda s, e: self._trigger_import_modal()

            cdp_lbl = WinForms.Label()
            cdp_lbl.Text = "●"
            cdp_lbl.ForeColor = Color.FromArgb(156, 163, 175)
            cdp_lbl.Font = Font("Segoe UI", 10.0, FontStyle.Bold)
            cdp_lbl.Size = Size(20, 28)
            cdp_lbl.TextAlign = ContentAlignment.MiddleCenter
            self._cdp_badge = cdp_lbl

            right_nav.Controls.Add(btn_star)
            right_nav.Controls.Add(btn_shield)
            right_nav.Controls.Add(btn_vault)
            right_nav.Controls.Add(btn_imp)
            right_nav.Controls.Add(cdp_lbl)

            url_wrap = WinForms.Panel()
            url_wrap.Dock = WinForms.DockStyle.Fill
            url_wrap.Padding = Padding(4, 2, 4, 2)
            url_wrap.BackColor = Color.White

            url_box = WinForms.TextBox()
            url_box.Dock = WinForms.DockStyle.Fill
            url_box.Font = Font("Segoe UI", 9.5, FontStyle.Regular)
            url_box.BorderStyle = WinForms.BorderStyle.FixedSingle
            url_box.BackColor = Color.FromArgb(245, 246, 248)
            url_box.ForeColor = Color.FromArgb(16, 16, 16)
            url_box.Text = DEFAULT_HOME_URL
            url_box.KeyDown += self._on_url_keydown
            self._url_box = url_box
            url_wrap.Controls.Add(url_box)

            nav_panel.Controls.Add(url_wrap)
            nav_panel.Controls.Add(left_nav)
            nav_panel.Controls.Add(right_nav)

            nav_border = WinForms.Panel()
            nav_border.Dock = WinForms.DockStyle.Top
            nav_border.Height = 1
            nav_border.BackColor = Color.FromArgb(229, 231, 235)

            tab_header = WinForms.Panel()
            tab_header.Dock = WinForms.DockStyle.Top
            tab_header.Height = 34
            tab_header.BackColor = Color.FromArgb(243, 244, 246)
            tab_header.Padding = Padding(6, 3, 6, 0)

            btn_hide_pane = self._make_flat_btn("✕", 28, 26, font_size=9.5)
            btn_hide_pane.Dock = WinForms.DockStyle.Right
            btn_hide_pane.Click += lambda s, e: self.toggle_pane(False)

            tab_strip = WinForms.FlowLayoutPanel()
            tab_strip.Dock = WinForms.DockStyle.Fill
            tab_strip.WrapContents = False
            tab_strip.BackColor = Color.FromArgb(243, 244, 246)
            self._tab_strip = tab_strip

            tab_header.Controls.Add(tab_strip)
            tab_header.Controls.Add(btn_hide_pane)

            tab_border = WinForms.Panel()
            tab_border.Dock = WinForms.DockStyle.Top
            tab_border.Height = 1
            tab_border.BackColor = Color.FromArgb(224, 226, 230)

            container.Controls.Add(content_host)
            container.Controls.Add(bm_border)
            container.Controls.Add(bm_bar)
            container.Controls.Add(nav_border)
            container.Controls.Add(nav_panel)
            container.Controls.Add(tab_border)
            container.Controls.Add(tab_header)

            self._rebuild_bookmarks_bar_ui()

        def _init_shared_environment(self):
            opts = CoreWebView2EnvironmentOptions()
            opts.AdditionalBrowserArguments = (
                f"--remote-debugging-port={self.cdp_port} "
                "--disable-blink-features=AutomationControlled"
            )
            try:
                opts.AllowSingleSignOnUsingOSPrimaryAccount = True
            except Exception:
                pass

            task = CoreWebView2Environment.CreateAsync(None, str(self.profile_dir), opts)

            def _on_env_ready(t):
                if t.IsFaulted:
                    print(f"[ALP BrowserPane] WebView2 env error: {t.Exception}", flush=True)
                    return
                self._env = t.Result
                if self._cdp_badge is not None:
                    self._cdp_badge.ForeColor = Color.FromArgb(22, 163, 74)
                if not self._tabs:
                    self._create_tab_ui(DEFAULT_HOME_URL)

            task.ContinueWith(Action[type(task)](_on_env_ready), self._sched)

        def _create_tab_ui(self, url: str):
            if self._content_host is None or self._env is None:
                return
            tab = _BrowserTab(self._next_tab_id, url)
            self._next_tab_id += 1

            wv = WebView2()
            wv.Dock = WinForms.DockStyle.Fill
            wv.Visible = False
            tab.webview = wv

            def _on_ready(sender, args):
                if not args.IsSuccess:
                    return
                tab.ready = True
                core = wv.CoreWebView2
                st = core.Settings
                try:
                    st.IsPasswordAutosaveEnabled = True
                    st.IsGeneralAutofillEnabled = True
                    st.AreDefaultContextMenusEnabled = True
                    st.AreBrowserAcceleratorKeysEnabled = True
                    st.AreDevToolsEnabled = True
                    st.IsZoomControlEnabled = True
                    st.IsStatusBarEnabled = True
                except Exception:
                    pass

                def _on_source_changed(s, a):
                    try:
                        new_u = str(core.Source or "")
                        tab.url = new_u
                        host = (urllib.parse.urlparse(new_u).hostname or "").lower()
                        if is_sensitive_url(new_u):
                            if tab.user_override_host != host:
                                tab.ai_shielded = True
                        else:
                            if tab.user_override_host != host:
                                tab.ai_shielded = False
                        if self._is_active_tab(tab):
                            if self._url_box is not None and not self._url_box.Focused:
                                self._url_box.Text = new_u
                            self._update_shield_btn_ui()
                        self.data_store.record_visit(new_u, tab.title)
                    except Exception:
                        pass

                def _on_title_changed(s, a):
                    try:
                        tab.title = str(core.DocumentTitle or tab.url or "Tab")[:26]
                        self._rebuild_tab_strip_ui()
                        if tab.url:
                            self.data_store.record_visit(tab.url, tab.title)
                    except Exception:
                        pass

                def _on_new_window(s, a):
                    try:
                        target_uri = str(a.Uri or "")
                        if any(k in target_uri.lower() for k in ("accounts.google.com", "login.microsoftonline.com", "oauth", "signin")):
                            return
                        if target_uri.startswith(("http://", "https://")):
                            a.Handled = True
                            self._create_tab_ui(target_uri)
                    except Exception:
                        pass

                core.SourceChanged += _on_source_changed
                core.DocumentTitleChanged += _on_title_changed
                core.NewWindowRequested += _on_new_window

                if tab.pending_url:
                    core.Navigate(tab.pending_url)
                    tab.pending_url = None

            wv.CoreWebView2InitializationCompleted += _on_ready
            self._content_host.Controls.Add(wv)
            self._tabs.append(tab)
            self._switch_tab_ui(len(self._tabs) - 1)
            wv.EnsureCoreWebView2Async(self._env)

        def _is_active_tab(self, tab: _BrowserTab) -> bool:
            return 0 <= self._active_tab_idx < len(self._tabs) and self._tabs[self._active_tab_idx] is tab

        def _switch_tab_ui(self, idx: int):
            if not (0 <= idx < len(self._tabs)):
                return
            self._active_tab_idx = idx
            for i, t in enumerate(self._tabs):
                if t.webview is not None:
                    t.webview.Visible = (i == idx)
                    if i == idx:
                        t.webview.BringToFront()
            active = self._tabs[idx]
            if self._url_box is not None:
                self._url_box.Text = active.url or ""
            self._update_shield_btn_ui()
            self._rebuild_tab_strip_ui()

        def _update_shield_btn_ui(self):
            if self._shield_btn is None:
                return
            shielded, _ = self.is_active_tab_shielded()
            if shielded:
                self._shield_btn.Text = "Shield ON"
                self._shield_btn.BackColor = Color.FromArgb(220, 252, 231)
                self._shield_btn.ForeColor = Color.FromArgb(21, 128, 61)
            else:
                self._shield_btn.Text = "AI Open"
                self._shield_btn.BackColor = Color.Transparent
                self._shield_btn.ForeColor = Color.FromArgb(75, 85, 99)

        def _toggle_active_tab_shield(self):
            if not (0 <= self._active_tab_idx < len(self._tabs)):
                return
            tab = self._tabs[self._active_tab_idx]
            tab.ai_shielded = not tab.ai_shielded
            try:
                tab.user_override_host = (urllib.parse.urlparse(tab.url or "").hostname or "").lower()
            except Exception:
                tab.user_override_host = ""
            self._update_shield_btn_ui()

        def _close_tab_ui(self, idx: int):
            if not (0 <= idx < len(self._tabs)):
                return
            tab = self._tabs.pop(idx)
            try:
                if tab.webview is not None:
                    self._content_host.Controls.Remove(tab.webview)
                    tab.webview.Dispose()
            except Exception:
                pass
            if not self._tabs:
                self._active_tab_idx = -1
                self._create_tab_ui(DEFAULT_HOME_URL)
            else:
                new_idx = min(idx, len(self._tabs) - 1)
                self._switch_tab_ui(new_idx)

        def _rebuild_tab_strip_ui(self):
            if self._tab_strip is None:
                return
            self._tab_strip.SuspendLayout()
            self._tab_strip.Controls.Clear()

            for i, tab in enumerate(self._tabs):
                is_act = (i == self._active_tab_idx)
                pill = WinForms.Panel()
                pill.Height = 28
                pill.Width = 148
                pill.Margin = Padding(0, 2, 4, 0)
                pill.BackColor = Color.White if is_act else Color.FromArgb(232, 234, 238)

                lbl = WinForms.Label()
                lbl.Text = (tab.title or "New Tab")[:18]
                lbl.Font = Font("Segoe UI", 8.5, FontStyle.Bold if is_act else FontStyle.Regular)
                lbl.ForeColor = Color.FromArgb(16, 16, 16) if is_act else Color.FromArgb(85, 85, 92)
                lbl.Dock = WinForms.DockStyle.Fill
                lbl.Padding = Padding(8, 0, 0, 0)
                lbl.TextAlign = ContentAlignment.MiddleLeft
                lbl.Cursor = WinForms.Cursors.Hand
                lbl.Click += (lambda idx=i: (lambda s, e: self._switch_tab_ui(idx)))()

                xbtn = WinForms.Button()
                xbtn.Text = "×"
                xbtn.FlatStyle = WinForms.FlatStyle.Flat
                xbtn.FlatAppearance.BorderSize = 0
                xbtn.BackColor = pill.BackColor
                xbtn.ForeColor = Color.FromArgb(110, 110, 118)
                xbtn.Font = Font("Segoe UI", 8.5, FontStyle.Regular)
                xbtn.Width = 22
                xbtn.Dock = WinForms.DockStyle.Right
                xbtn.Cursor = WinForms.Cursors.Hand
                xbtn.TabStop = False
                xbtn.Click += (lambda idx=i: (lambda s, e: self._close_tab_ui(idx)))()

                pill.Controls.Add(lbl)
                pill.Controls.Add(xbtn)
                self._tab_strip.Controls.Add(pill)

            add_btn = self._make_flat_btn("+", 28, 26, font_size=11.0)
            add_btn.Click += lambda s, e: self._create_tab_ui(DEFAULT_HOME_URL)
            self._tab_strip.Controls.Add(add_btn)

            self._tab_strip.ResumeLayout(True)

        def _rebuild_bookmarks_bar_ui(self):
            if self._bookmarks_bar is None:
                return
            self._bookmarks_bar.SuspendLayout()
            self._bookmarks_bar.Controls.Clear()

            bms = self.data_store.get_bookmarks()
            if not bms:
                bms = DEFAULT_BOOKMARKS

            for bm in bms[:14]:
                title = (bm.get("title") or bm.get("url") or "Link").strip()[:18]
                url = bm.get("url") or ""
                btn = WinForms.Button()
                btn.Text = title
                btn.AutoSize = True
                btn.Height = 22
                btn.FlatStyle = WinForms.FlatStyle.Flat
                btn.FlatAppearance.BorderSize = 0
                btn.FlatAppearance.MouseOverBackColor = Color.FromArgb(230, 232, 236)
                btn.BackColor = Color.Transparent
                btn.ForeColor = Color.FromArgb(55, 65, 81)
                btn.Font = Font("Segoe UI", 8.0, FontStyle.Regular)
                btn.Padding = Padding(4, 0, 4, 0)
                btn.Margin = Padding(0, 1, 4, 1)
                btn.Cursor = WinForms.Cursors.Hand
                btn.TabStop = False
                btn.Click += (lambda u=url: (lambda s, e: self.open_url(u, new_tab=False)))()
                self._bookmarks_bar.Controls.Add(btn)

            self._bookmarks_bar.ResumeLayout(True)

        def _on_url_keydown(self, sender, args):
            if args.KeyCode == WinForms.Keys.Enter:
                args.SuppressKeyPress = True
                self.open_url(self._url_box.Text, new_tab=False)

        def _nav_action(self, action: str):
            if not (0 <= self._active_tab_idx < len(self._tabs)):
                return
            tab = self._tabs[self._active_tab_idx]
            if not (tab.ready and tab.webview and tab.webview.CoreWebView2):
                return
            core = tab.webview.CoreWebView2
            if action == "back" and core.CanGoBack:
                core.GoBack()
            elif action == "forward" and core.CanGoForward:
                core.GoForward()
            elif action == "reload":
                core.Reload()

        def _bookmark_current_page(self):
            if not (0 <= self._active_tab_idx < len(self._tabs)):
                return
            tab = self._tabs[self._active_tab_idx]
            if tab.url and tab.url.startswith(("http://", "https://")):
                self.data_store.add_bookmark(tab.title or tab.url, tab.url)
                self._rebuild_bookmarks_bar_ui()

        def _trigger_import_modal(self):
            if self._on_open_import_settings:
                threading.Thread(target=self._on_open_import_settings, daemon=True).start()

        def _show_vault_menu(self):
            if self._vault_btn is None:
                return
            cur_url = self.get_active_url()
            matches = self.data_store.get_credentials_for_url(cur_url)

            menu = WinForms.ContextMenuStrip()
            if matches:
                for cred in matches[:12]:
                    label = f"Autofill: {cred.get('username','(user)')} ({cred.get('domain','')})"
                    item = WinForms.ToolStripMenuItem(label)
                    item.Click += (
                        lambda u=cred.get("username", ""), p=cred.get("password", ""): (
                            lambda s, e: self._autofill_active_tab(u, p)
                        )
                    )()
                    menu.Items.Add(item)
                menu.Items.Add(WinForms.ToolStripSeparator())
            else:
                empty_item = WinForms.ToolStripMenuItem("No saved vault login for this site")
                empty_item.Enabled = False
                menu.Items.Add(empty_item)
                menu.Items.Add(WinForms.ToolStripSeparator())

            imp_item = WinForms.ToolStripMenuItem("Manage Vault / Import Passwords CSV...")
            imp_item.Click += lambda s, e: self._trigger_import_modal()
            menu.Items.Add(imp_item)

            menu.Show(self._vault_btn, Point(0, self._vault_btn.Height))

        def _autofill_active_tab(self, username: str, password: str):
            if not (0 <= self._active_tab_idx < len(self._tabs)):
                return
            tab = self._tabs[self._active_tab_idx]
            if not (tab.ready and tab.webview and tab.webview.CoreWebView2):
                return
            js = _JS_AUTOFILL_CREDENTIAL % (json.dumps(username), json.dumps(password))
            try:
                tab.webview.CoreWebView2.ExecuteScriptAsync(js)
            except Exception as exc:
                print(f"[ALP BrowserPane] autofill error: {exc}", flush=True)

else:
    NativeChromiumBrowserPane = _SidecarChromiumBrowserPane
