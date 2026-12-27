#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ALP — Terminal UI (oterm-style TUI for WSL, Linux VMs, Ubuntu & SSH)
====================================================================
Full-featured Textual TUI powered directly by ALP's native backend engine
(alp.py): 5 LLM brains (Local Ollama + Gemini + Groq + OpenRouter + Custom),
Lazy-Start FastMCP servers & 1-click installer, Domain Skills (SKILL.md),
4-Pillar Quant Calculus Engine, Safety Gate (Ask First / Turbo / Full Run),
and shared persistent storage (~/.alp_terminal/).
"""

from __future__ import annotations

import json
import os
import re
import sys
import threading
from pathlib import Path

# Ensure alp.py can be imported from same directory
_SCRIPT_DIR = Path(__file__).resolve().parent
if str(_SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(_SCRIPT_DIR))

import alp  # noqa: E402

from textual.app import App, ComposeResult  # noqa: E402
from textual.binding import Binding  # noqa: E402
from textual.containers import Container, Horizontal, Vertical, VerticalScroll  # noqa: E402
from textual.screen import ModalScreen  # noqa: E402
from textual.widgets import (  # noqa: E402
    Button,
    Checkbox,
    Collapsible,
    Footer,
    Input,
    Label,
    ListItem,
    ListView,
    Markdown,
    Static,
    TabbedContent,
    TabPane,
)


# ---------------------------------------------------------------------------
# 1. HEADLESS BRIDGE TO ALP BACKEND (100% PARITY WITH DESKTOP GUI)
# ---------------------------------------------------------------------------

class TuiAlpBridge(alp.AlpJsApi):
    """Subclass of AlpJsApi that routes all backend callbacks to the Textual App
    instead of pywebview evaluate_js. Shares 100% of ALP's agent loop, MCP
    manager, Skills manager, LLM failover, Quant engine, and Safety Gate.
    """

    def __init__(self, tui_app: "AlpTuiApp"):
        self._tui = tui_app
        super().__init__()

    def _safe_call(self, fn, *args, **kwargs):
        try:
            self._tui.call_from_thread(fn, *args, **kwargs)
        except Exception:
            pass

    def _push_state(self):
        try:
            st = self.get_state()
            self._safe_call(self._tui.on_backend_state, st)
        except Exception:
            pass

    def _eval_js(self, js_code: str):
        """Intercepts AlpJsApi UI notifications and dispatches native Textual UI updates."""
        if not js_code:
            return None

        # 1. Live streaming token
        m_tok = re.search(r"alpApp\.appendStreamToken\((\".*?\")\)", js_code, re.DOTALL)
        if m_tok:
            try:
                tok = json.loads(m_tok.group(1))
                self._safe_call(self._tui.on_stream_token, tok)
            except Exception:
                pass
            return None

        # 2. Thought indicator
        if "alpApp.appendThoughtIndicator()" in js_code:
            self._safe_call(self._tui.on_thought_indicator)
            return None

        # 3. Full conversation re-render
        if "alpApp.renderMessages(" in js_code:
            try:
                msgs = list(self._conv_mgr.get_active()["messages"])
                self._safe_call(self._tui.on_render_messages, msgs)
            except Exception:
                pass
            return None

        # 4. System log
        m_sys = re.search(r"alpApp\.appendSystemLog\((.+?)\);", js_code, re.DOTALL)
        if m_sys:
            raw = m_sys.group(1).strip()
            msg = raw
            try:
                if raw.startswith('"'):
                    msg = json.loads(raw)
                elif raw.startswith("'") and raw.endswith("'"):
                    msg = raw[1:-1]
            except Exception:
                msg = raw.strip("'\"")
            self._safe_call(self._tui.on_system_log, msg)

        # 5. Error log
        m_err = re.search(r"alpApp\.appendErrorLog\((.+?)\);", js_code, re.DOTALL)
        if m_err:
            raw = m_err.group(1).strip()
            msg = raw
            try:
                if raw.startswith('"'):
                    msg = json.loads(raw)
                elif raw.startswith("'") and raw.endswith("'"):
                    msg = raw[1:-1]
            except Exception:
                msg = raw.strip("'\"")
            self._safe_call(self._tui.on_error_log, msg)

        # 6. Turn finished / enable prompt
        if "alpApp.finishTurn()" in js_code or "alpApp.enablePromptInput()" in js_code:
            self._safe_call(self._tui.on_turn_finished)

        # 7. Update banner
        m_upd = re.search(r"alpApp\.showUpdateBanner\('([^']+)',\s*'([^']+)'\)", js_code)
        if m_upd:
            self._safe_call(self._tui.on_update_available, m_upd.group(1), m_upd.group(2))

        return None


def _strip_tool_tags(text: str) -> str:
    """Strips internal <mcp_tool> and <tool_call> XML tags for clean Markdown display."""
    if not text:
        return ""
    clean = re.sub(
        r"```(?:xml|json|tool_call)?\s*<(?:mcp_tool|tool_call)\b[\s\S]*?</?(?:mcp_tool|tool_call)>\s*```",
        "",
        text,
        flags=re.IGNORECASE,
    )
    clean = re.sub(r"<mcp_tool\s+name=[\"'].*?[\"']>[\s\S]*?(?:</?mcp_tool>|$)", "", clean, flags=re.IGNORECASE)
    clean = re.sub(r"<tool_call>[\s\S]*?(?:</?tool_call>|$)", "", clean, flags=re.IGNORECASE)
    clean = re.sub(r"```[a-zA-Z0-9_-]*\s*```", "", clean)
    return clean.strip()


# ---------------------------------------------------------------------------
# 2. MODALS (MODEL PICKER, SAFETY MODE, SETTINGS, TOOLS, SKILLS, ATTACH, RENAME)
# ---------------------------------------------------------------------------

class ModelPickerModal(ModalScreen):
    BINDINGS = [Binding("escape", "dismiss", "Close")]

    def __init__(self, state: dict):
        super().__init__()
        self._state = state
        self._choices: list[tuple[str, str | None]] = []

    def compose(self) -> ComposeResult:
        providers = self._state.get("enabled_providers", [])
        active_p = self._state.get("active_provider", "")
        active_m = self._state.get("active_model", "")
        local_meta = self._state.get("local_models_meta", {})

        with Container(classes="modal-box"):
            yield Static("Select AI Brain / Model (Enter to select, Esc to close)", classes="modal-title")
            lv = ListView(id="modelList")
            with lv:
                if not providers:
                    yield ListItem(Label("No enabled providers. Press Ctrl+S to configure Settings."))
                else:
                    for p in providers:
                        pkey = p.get("key")
                        if pkey == "local":
                            models = p.get("models") or []
                            if not models:
                                mark = "✓ " if active_p == "local" else "  "
                                self._choices.append(("local", None))
                                yield ListItem(Label(f"{mark}[Local] WSL Ollama (no models detected)"))
                            else:
                                for m in models:
                                    meta = local_meta.get(m, {})
                                    sz = f" ({meta['size_gb']} GB)" if meta.get("size_gb") else ""
                                    mark = "✓ " if (active_p == "local" and active_m == m) else "  "
                                    self._choices.append(("local", m))
                                    yield ListItem(Label(f"{mark}[Local] {m}{sz}"))
                        else:
                            mark = "✓ " if active_p == pkey else "  "
                            sub = p.get("name", pkey)
                            if pkey == "custom":
                                cm = (self._state.get("all_providers", {}).get("custom", {}).get("selected_model")
                                      or "Custom")
                                sub = f"Custom API ({cm})"
                            self._choices.append((pkey, "⚡ Auto"))
                            yield ListItem(Label(f"{mark}[Cloud] {sub}"))
            with Horizontal(classes="modal-actions"):
                yield Button("Open Settings", id="btnOpenSettingsFromPicker", classes="btn-neutral")
                yield Button("Close", id="btnCloseModelModal", classes="btn-neutral")

    def on_list_view_selected(self, event: ListView.Selected) -> None:
        idx = event.list_view.index
        if idx is not None and 0 <= idx < len(self._choices):
            self.dismiss(("select", self._choices[idx][0], self._choices[idx][1]))

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "btnOpenSettingsFromPicker":
            self.dismiss(("open_settings", None, None))
        else:
            self.dismiss(None)


class SafetyModeModal(ModalScreen):
    BINDINGS = [Binding("escape", "dismiss", "Close")]

    def __init__(self, current_mode: str):
        super().__init__()
        self._current = current_mode
        self._modes = [
            ("ask_first", "Ask First — Confirm every MCP tool or shell command"),
            ("turbo", "Turbo — Auto-run MCP tools; confirm shell commands"),
            ("full_run", "Full Run — Fully autonomous continuous agentic loop"),
        ]

    def compose(self) -> ComposeResult:
        with Container(classes="modal-box"):
            yield Static("Execution Safety Mode", classes="modal-title")
            with ListView(id="safetyList"):
                for key, desc in self._modes:
                    mark = "✓ " if key == self._current else "  "
                    yield ListItem(Label(f"{mark}{desc}"))
            with Horizontal(classes="modal-actions"):
                yield Button("Close", id="btnCloseSafety", classes="btn-neutral")

    def on_list_view_selected(self, event: ListView.Selected) -> None:
        idx = event.list_view.index
        if idx is not None and 0 <= idx < len(self._modes):
            self.dismiss(self._modes[idx][0])

    def on_button_pressed(self, event: Button.Pressed) -> None:
        self.dismiss(None)


class AttachFileModal(ModalScreen):
    BINDINGS = [Binding("escape", "dismiss", "Cancel")]

    def compose(self) -> ComposeResult:
        with Container(classes="modal-box"):
            yield Static("Attach Local File (PDF, DOCX, CSV, JSON, TXT, MD, Code)", classes="modal-title")
            yield Static("CSV files are automatically analyzed by the 4-Pillar Quant Calculus Engine.", classes="modal-hint")
            yield Input(placeholder="/path/to/file.csv or ~/document.pdf", id="inputAttachPath")
            with Horizontal(classes="modal-actions"):
                yield Button("Attach", id="btnConfirmAttach", classes="btn-primary")
                yield Button("Cancel", id="btnCancelAttach", classes="btn-neutral")

    def on_mount(self) -> None:
        self.query_one("#inputAttachPath", Input).focus()

    def on_input_submitted(self, event: Input.Submitted) -> None:
        self.dismiss(event.value.strip())

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "btnConfirmAttach":
            val = self.query_one("#inputAttachPath", Input).value.strip()
            self.dismiss(val)
        else:
            self.dismiss(None)


class RenameConvModal(ModalScreen):
    BINDINGS = [Binding("escape", "dismiss", "Cancel")]

    def __init__(self, current_title: str):
        super().__init__()
        self._title = current_title

    def compose(self) -> ComposeResult:
        with Container(classes="modal-box"):
            yield Static("Rename Conversation", classes="modal-title")
            yield Input(value=self._title, id="inputRenameTitle")
            with Horizontal(classes="modal-actions"):
                yield Button("Save", id="btnConfirmRename", classes="btn-primary")
                yield Button("Cancel", id="btnCancelRename", classes="btn-neutral")

    def on_mount(self) -> None:
        inp = self.query_one("#inputRenameTitle", Input)
        inp.focus()

    def on_input_submitted(self, event: Input.Submitted) -> None:
        self.dismiss(event.value.strip())

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "btnConfirmRename":
            self.dismiss(self.query_one("#inputRenameTitle", Input).value.strip())
        else:
            self.dismiss(None)


class ToolsModal(ModalScreen):
    BINDINGS = [Binding("escape", "dismiss", "Close")]

    def __init__(self, bridge: TuiAlpBridge):
        super().__init__()
        self._bridge = bridge

    def compose(self) -> ComposeResult:
        st = self._bridge.get_state()
        tools = st.get("tools_catalog", [])
        with Container(classes="modal-box modal-wide"):
            yield Static(f"Registered MCP Tools ({len(tools)})", classes="modal-title")
            with VerticalScroll(classes="modal-scroll"):
                if not tools:
                    yield Static("No MCP tools registered yet. Open Settings (Ctrl+S) -> MCP Servers to install one.")
                for idx, t in enumerate(tools):
                    t_name = t.get("name", "")
                    t_srv = t.get("server", "")
                    t_desc = (t.get("description") or "").splitlines()[0][:110]
                    enabled = t.get("enabled", True)
                    with Horizontal(classes="item-row"):
                        cb = Checkbox(f"{t_name} [{t_srv}]", value=enabled, id=f"tool_cb_{idx}")
                        cb.tooltip = t_desc
                        yield cb
                        btn = Button("Remove", id=f"tool_rm_{idx}", classes="btn-danger")
                        yield btn
                    if t_desc:
                        yield Static(f"    {t_desc}", classes="item-desc")
            with Horizontal(classes="modal-actions"):
                yield Button("Close", id="btnCloseTools", classes="btn-neutral")

    def on_mount(self) -> None:
        self._tools = self._bridge.get_state().get("tools_catalog", [])

    def on_checkbox_changed(self, event: Checkbox.Changed) -> None:
        cid = event.checkbox.id or ""
        if cid.startswith("tool_cb_"):
            idx = int(cid.split("_")[-1])
            if 0 <= idx < len(self._tools):
                self._bridge.toggle_mcp_tool(self._tools[idx]["name"], event.value)

    def on_button_pressed(self, event: Button.Pressed) -> None:
        bid = event.button.id or ""
        if bid.startswith("tool_rm_"):
            idx = int(bid.split("_")[-1])
            if 0 <= idx < len(self._tools):
                self._bridge.remove_mcp_tool(self._tools[idx]["name"])
                self.dismiss(True)
        else:
            self.dismiss(False)


class SkillsModal(ModalScreen):
    BINDINGS = [Binding("escape", "dismiss", "Close")]

    def __init__(self, bridge: TuiAlpBridge):
        super().__init__()
        self._bridge = bridge

    def compose(self) -> ComposeResult:
        st = self._bridge.get_state()
        skills = st.get("skills_list", [])
        with Container(classes="modal-box modal-wide"):
            yield Static(f"Active Domain Skills ({len(skills)})", classes="modal-title")
            with VerticalScroll(classes="modal-scroll"):
                if not skills:
                    yield Static("No skills installed. Open Settings (Ctrl+S) -> Skills Manager to add SKILL.md.")
                for idx, s in enumerate(skills):
                    s_name = s.get("name") or s.get("id", "")
                    s_desc = (s.get("description") or "")[:120]
                    enabled = s.get("enabled", True)
                    with Horizontal(classes="item-row"):
                        yield Checkbox(s_name, value=enabled, id=f"skill_cb_{idx}")
                        yield Button("Remove", id=f"skill_rm_{idx}", classes="btn-danger")
                    if s_desc:
                        yield Static(f"    {s_desc}", classes="item-desc")
            with Horizontal(classes="modal-actions"):
                yield Button("Close", id="btnCloseSkills", classes="btn-neutral")

    def on_mount(self) -> None:
        self._skills = self._bridge.get_state().get("skills_list", [])

    def on_checkbox_changed(self, event: Checkbox.Changed) -> None:
        cid = event.checkbox.id or ""
        if cid.startswith("skill_cb_"):
            idx = int(cid.split("_")[-1])
            if 0 <= idx < len(self._skills):
                self._bridge.toggle_skill(self._skills[idx]["id"], event.value)

    def on_button_pressed(self, event: Button.Pressed) -> None:
        bid = event.button.id or ""
        if bid.startswith("skill_rm_"):
            idx = int(bid.split("_")[-1])
            if 0 <= idx < len(self._skills):
                self._bridge.remove_skill(self._skills[idx]["id"])
                self.dismiss(True)
        else:
            self.dismiss(False)


class SettingsModal(ModalScreen):
    """Full 3-tab ALP Settings Modal: 5 LLM Connections, MCP Servers & 1-Click Installer, Skills Manager."""

    BINDINGS = [Binding("escape", "dismiss", "Close")]

    def __init__(self, bridge: TuiAlpBridge):
        super().__init__()
        self._bridge = bridge

    def compose(self) -> ComposeResult:
        st = self._bridge.get_state()
        p_cfg = st.get("all_providers", {})
        gem = p_cfg.get("gemini", {})
        grq = p_cfg.get("groq", {})
        or_p = p_cfg.get("openrouter", {})
        cust = p_cfg.get("custom", {})
        loc = p_cfg.get("local", {})
        servers = st.get("mcp_servers", [])
        skills = st.get("skills_list", [])

        with Container(classes="modal-box modal-xl"):
            yield Static("ALP Settings & System Configuration", classes="modal-title")
            with TabbedContent():
                # TAB 1: 5 LLM CONNECTIONS
                with TabPane("LLM Connections (5)", id="tab-llm"):
                    with VerticalScroll(classes="modal-scroll"):
                        # 1. Local WSL Ollama
                        yield Static("WSL / Local Brain (Ollama)", classes="section-hdr")
                        yield Checkbox("Enable Local Ollama", value=loc.get("enabled", True), id="chk_local")
                        yield Input(value=loc.get("endpoint", "http://localhost:11434"), placeholder="http://localhost:11434", id="inp_local_ep")
                        with Horizontal(classes="inline-bar"):
                            yield Button("Save & Detect Ollama", id="btn_verify_local", classes="btn-primary")
                            yield Static("Ready", id="stat_local", classes="status-msg")

                        # 2. Google Gemini
                        yield Static("Google Gemini (Google AI Studio)", classes="section-hdr")
                        yield Checkbox("Enable Google Gemini", value=gem.get("enabled", False), id="chk_gemini")
                        yield Input(value=gem.get("api_key", ""), password=True, placeholder="AIzaSy...", id="inp_gemini_key")
                        with Horizontal(classes="inline-bar"):
                            yield Button("Save & Verify Gemini", id="btn_verify_gemini", classes="btn-primary")
                            yield Static("Ready", id="stat_gemini", classes="status-msg")

                        # 3. GroqCloud
                        yield Static("GroqCloud (Free Tier API)", classes="section-hdr")
                        yield Checkbox("Enable GroqCloud", value=grq.get("enabled", False), id="chk_groq")
                        yield Input(value=grq.get("api_key", ""), password=True, placeholder="gsk_...", id="inp_groq_key")
                        with Horizontal(classes="inline-bar"):
                            yield Button("Save & Verify Groq", id="btn_verify_groq", classes="btn-primary")
                            yield Static("Ready", id="stat_groq", classes="status-msg")

                        # 4. OpenRouter
                        yield Static("OpenRouter (Free & Paid Models API)", classes="section-hdr")
                        yield Checkbox("Enable OpenRouter", value=or_p.get("enabled", False), id="chk_openrouter")
                        yield Input(value=or_p.get("api_key", ""), password=True, placeholder="sk-or-...", id="inp_or_key")
                        with Horizontal(classes="inline-bar"):
                            yield Button("Save & Verify OpenRouter", id="btn_verify_openrouter", classes="btn-primary")
                            yield Static("Ready", id="stat_openrouter", classes="status-msg")

                        # 5. Custom Paid API
                        yield Static("Custom OpenAI-Compatible API (DeepSeek / OpenAI / Anthropic / Qwen)", classes="section-hdr")
                        yield Checkbox("Enable Custom API", value=cust.get("enabled", False), id="chk_custom")
                        yield Input(value=cust.get("base_url", "https://api.deepseek.com/v1"), placeholder="https://api.deepseek.com/v1", id="inp_custom_url")
                        yield Input(value=cust.get("api_key", ""), password=True, placeholder="sk-...", id="inp_custom_key")
                        yield Input(value=cust.get("selected_model", cust.get("current_model", "deepseek-chat")), placeholder="deepseek-chat", id="inp_custom_model")
                        with Horizontal(classes="inline-bar"):
                            yield Button("Save & Verify Custom", id="btn_verify_custom", classes="btn-primary")
                            yield Static("Ready", id="stat_custom", classes="status-msg")

                # TAB 2: MCP SERVERS & 1-CLICK INSTALLER
                with TabPane(f"MCP Servers ({len(servers)})", id="tab-mcp"):
                    with VerticalScroll(classes="modal-scroll"):
                        yield Static("1-Click FastMCP Auto-Installer & Binder", classes="section-hdr")
                        yield Input(
                            value="https://github.com/netizen4-bit2/leaddirect-mcp",
                            placeholder="GitHub URL, uvx package, or local folder",
                            id="inp_mcp_source",
                        )
                        with Horizontal(classes="inline-bar"):
                            yield Button("Auto-Install & Bind", id="btn_install_mcp", classes="btn-primary")
                            yield Static("Ready", id="stat_mcp", classes="status-msg")

                        yield Static("Connected FastMCP Servers", classes="section-hdr")
                        if not servers:
                            yield Static("No MCP servers installed yet.", classes="item-desc")
                        for idx, srv in enumerate(servers):
                            sname = srv.get("name", "")
                            tc = srv.get("tool_count", len(srv.get("tools", [])))
                            with Horizontal(classes="item-row"):
                                yield Static(f"{sname} ({tc} tools)", classes="item-title")
                                yield Button("Remove Server", id=f"srv_rm_{idx}", classes="btn-danger")
                            yield Static(f"  {srv.get('command', '')}", classes="item-desc")

                # TAB 3: SKILLS MANAGER
                with TabPane(f"Skills Manager ({len(skills)})", id="tab-skills"):
                    with VerticalScroll(classes="modal-scroll"):
                        yield Static("Add / Import Agentic Skill (SKILL.md)", classes="section-hdr")
                        yield Input(
                            placeholder="/path/to/SKILL.md or https://github.com/owner/repo/raw/main/SKILL.md",
                            id="inp_skill_source",
                        )
                        with Horizontal(classes="inline-bar"):
                            yield Button("+ Add Skill", id="btn_install_skill", classes="btn-primary")
                            yield Static("Ready", id="stat_skill", classes="status-msg")

                        yield Static("Discovered Agentic Skills", classes="section-hdr")
                        if not skills:
                            yield Static("No skills discovered yet.", classes="item-desc")
                        for idx, sk in enumerate(skills):
                            sname = sk.get("name") or sk.get("id", "")
                            with Horizontal(classes="item-row"):
                                yield Checkbox(sname, value=sk.get("enabled", True), id=f"set_sk_cb_{idx}")
                                yield Button("Remove", id=f"set_sk_rm_{idx}", classes="btn-danger")
                            if sk.get("description"):
                                yield Static(f"    {sk['description'][:120]}", classes="item-desc")

            with Horizontal(classes="modal-actions"):
                yield Button("Close", id="btnCloseSettings", classes="btn-neutral")

    def on_mount(self) -> None:
        st = self._bridge.get_state()
        self._servers = st.get("mcp_servers", [])
        self._skills = st.get("skills_list", [])

    def on_checkbox_changed(self, event: Checkbox.Changed) -> None:
        cid = event.checkbox.id or ""
        provider_map = {
            "chk_local": "local",
            "chk_gemini": "gemini",
            "chk_groq": "groq",
            "chk_openrouter": "openrouter",
            "chk_custom": "custom",
        }
        if cid in provider_map:
            self._bridge.toggle_provider(provider_map[cid], event.value)
        elif cid.startswith("set_sk_cb_"):
            idx = int(cid.split("_")[-1])
            if 0 <= idx < len(self._skills):
                self._bridge.toggle_skill(self._skills[idx]["id"], event.value)

    def _run_verify(self, provider: str, cfg: dict, stat_id: str):
        stat = self.query_one(f"#{stat_id}", Static)
        stat.update("Verifying...")

        def _worker():
            self._bridge.save_provider_config(provider, cfg)
            res = self._bridge.verify_provider(provider, cfg)
            msg = res.get("message", "Done") if isinstance(res, dict) else str(res)
            self.app.call_from_thread(stat.update, msg[:90])

        threading.Thread(target=_worker, daemon=True).start()

    def on_button_pressed(self, event: Button.Pressed) -> None:
        bid = event.button.id or ""
        if bid == "btnCloseSettings":
            self.dismiss(True)
        elif bid == "btn_verify_local":
            ep = self.query_one("#inp_local_ep", Input).value.strip() or "http://localhost:11434"
            self._run_verify("local", {"endpoint": ep}, "stat_local")
        elif bid == "btn_verify_gemini":
            key = self.query_one("#inp_gemini_key", Input).value.strip()
            self._run_verify("gemini", {"api_key": key}, "stat_gemini")
        elif bid == "btn_verify_groq":
            key = self.query_one("#inp_groq_key", Input).value.strip()
            self._run_verify("groq", {"api_key": key}, "stat_groq")
        elif bid == "btn_verify_openrouter":
            key = self.query_one("#inp_or_key", Input).value.strip()
            self._run_verify("openrouter", {"api_key": key}, "stat_openrouter")
        elif bid == "btn_verify_custom":
            cfg = {
                "base_url": self.query_one("#inp_custom_url", Input).value.strip(),
                "api_key": self.query_one("#inp_custom_key", Input).value.strip(),
                "selected_model": self.query_one("#inp_custom_model", Input).value.strip(),
                "current_model": self.query_one("#inp_custom_model", Input).value.strip(),
            }
            self._run_verify("custom", cfg, "stat_custom")
        elif bid == "btn_install_mcp":
            src = self.query_one("#inp_mcp_source", Input).value.strip()
            if src:
                stat = self.query_one("#stat_mcp", Static)
                stat.update("Installing & binding server...")

                def _w_mcp():
                    res = self._bridge.install_mcp(src)
                    msg = res.get("message", "Done") if isinstance(res, dict) else str(res)
                    self.app.call_from_thread(stat.update, msg[:90])

                threading.Thread(target=_w_mcp, daemon=True).start()
        elif bid == "btn_install_skill":
            src = self.query_one("#inp_skill_source", Input).value.strip()
            if src:
                stat = self.query_one("#stat_skill", Static)
                stat.update("Adding skill...")

                def _w_sk():
                    res = self._bridge.install_skill(src)
                    msg = res.get("message", "Skill added") if isinstance(res, dict) else str(res)
                    self.app.call_from_thread(stat.update, msg[:90])

                threading.Thread(target=_w_sk, daemon=True).start()
        elif bid.startswith("srv_rm_"):
            idx = int(bid.split("_")[-1])
            if 0 <= idx < len(self._servers):
                self._bridge.remove_mcp_server(self._servers[idx]["name"])
                self.dismiss(True)
        elif bid.startswith("set_sk_rm_"):
            idx = int(bid.split("_")[-1])
            if 0 <= idx < len(self._skills):
                self._bridge.remove_skill(self._skills[idx]["id"])
                self.dismiss(True)


# ---------------------------------------------------------------------------
# 3. MAIN OTERM-STYLE ALP TUI APPLICATION
# ---------------------------------------------------------------------------

class AlpTuiApp(App):
    """ALP Terminal — Full-featured oterm-style Textual TUI for WSL & Linux."""

    TITLE = f"ALP Terminal {alp.APP_VERSION}"
    BINDINGS = [
        Binding("ctrl+n", "new_chat", "New Chat"),
        Binding("ctrl+b", "toggle_sidebar", "Sidebar"),
        Binding("ctrl+m", "pick_model", "Model"),
        Binding("ctrl+g", "pick_safety", "Safety"),
        Binding("ctrl+t", "open_tools", "Tools"),
        Binding("ctrl+k", "open_skills", "Skills"),
        Binding("ctrl+a", "attach_file", "Attach"),
        Binding("ctrl+s", "open_settings", "Settings"),
        Binding("f2", "rename_chat", "Rename"),
        Binding("ctrl+x", "stop_turn", "Stop"),
        Binding("ctrl+q", "quit", "Quit"),
    ]

    CSS = """
    Screen {
        background: #F9F9F9;
        color: #101010;
    }

    #topBar {
        height: 3;
        background: #FFFFFF;
        border-bottom: solid #E4E4E7;
        padding: 0 1;
        align-vertical: middle;
    }
    #btnSidebarToggle {
        min-width: 5;
        height: 1;
        background: transparent;
        color: #101010;
        border: none;
        padding: 0 1;
    }
    #btnSidebarToggle:hover {
        background: #EFEFEF;
    }
    #brandRunic {
        color: #0D9E9B;
        text-style: bold;
        padding: 0 1 0 0;
        width: auto;
    }
    #activeTitle {
        width: 1fr;
        color: #101010;
        text-style: bold;
        padding: 0 1;
        content-align: left middle;
    }
    .pill-btn {
        height: 1;
        min-width: 8;
        background: #F4F4F5;
        color: #101010;
        border: none;
        margin: 0 0 0 1;
        padding: 0 1;
    }
    .pill-btn:hover {
        background: #E4E4E7;
    }

    #updateBanner {
        height: auto;
        display: none;
        background: #F4F4F5;
        color: #101010;
        text-style: bold;
        padding: 0 2;
        border-bottom: solid #E4E4E7;
    }
    #updateBanner.visible {
        display: block;
    }

    #bodyRow {
        height: 1fr;
    }

    #sidebar {
        width: 30;
        background: #F4F4F5;
        border-right: solid #E4E4E7;
        padding: 1;
    }
    #sidebar.collapsed {
        display: none;
    }
    #btnNewConv {
        width: 100%;
        height: 3;
        background: #FFFFFF;
        color: #101010;
        border: solid #E4E4E7;
        margin-bottom: 1;
    }
    #btnNewConv:hover {
        background: #EFEFEF;
    }
    #convHdrRow {
        height: 1;
        margin-bottom: 1;
    }
    #convHdrLabel {
        width: 1fr;
        color: #71717A;
        text-style: bold;
    }
    #btnClearAll {
        min-width: 9;
        height: 1;
        background: transparent;
        color: #71717A;
        border: none;
        padding: 0;
    }
    #btnClearAll:hover {
        color: #DC2626;
    }
    #convList {
        height: 1fr;
        background: transparent;
        border: none;
    }
    #convList > ListItem {
        padding: 0 1;
        background: transparent;
        color: #52525B;
    }
    #convList > ListItem.--highlight {
        background: #FFFFFF;
        color: #101010;
        text-style: bold;
    }
    #convActionsRow {
        height: 1;
        margin-top: 1;
    }
    .mini-btn {
        height: 1;
        min-width: 8;
        background: transparent;
        color: #52525B;
        border: none;
        margin-right: 1;
        padding: 0 1;
    }
    .mini-btn:hover {
        background: #E4E4E7;
        color: #101010;
    }

    #mainCol {
        width: 1fr;
        height: 1fr;
    }

    #chatScroll {
        height: 1fr;
        padding: 1 2;
        background: #F9F9F9;
    }
    .hero-box {
        padding: 2 3;
        margin: 1 0;
        background: #FFFFFF;
        border: solid #E4E4E7;
        color: #101010;
    }
    .msg-hdr-user {
        color: #2563EB;
        text-style: bold;
        margin-top: 1;
    }
    .msg-hdr-alp {
        color: #101010;
        text-style: bold;
        margin-top: 1;
    }
    .msg-md {
        color: #101010;
        background: transparent;
        margin: 0 0 1 0;
        padding: 0;
    }
    .metrics-txt {
        color: #71717A;
        margin-bottom: 1;
    }
    .sys-log {
        color: #71717A;
        margin: 0 0 1 0;
    }
    .err-log {
        color: #DC2626;
        text-style: bold;
        margin: 0 0 1 0;
    }
    Collapsible {
        background: #FFFFFF;
        border: solid #E4E4E7;
        margin: 0 0 1 0;
        padding: 0 1;
    }

    #safetyGate {
        display: none;
        height: auto;
        background: #FFFFFF;
        border: solid #101010;
        padding: 1 2;
        margin: 0 2 1 2;
    }
    #safetyGate.visible {
        display: block;
    }
    #gateTitle {
        color: #101010;
        text-style: bold;
    }
    #gatePreview {
        background: #F4F4F5;
        color: #101010;
        padding: 0 1;
        margin: 1 0;
    }

    #composerDock {
        height: auto;
        background: #FFFFFF;
        border-top: solid #E4E4E7;
        padding: 1 2;
    }
    #attachBar {
        height: auto;
        display: none;
        color: #52525B;
        margin-bottom: 1;
    }
    #attachBar.visible {
        display: block;
    }
    #promptRow {
        height: 3;
        align-vertical: middle;
    }
    #promptInput {
        width: 1fr;
        background: #F9F9F9;
        color: #101010;
        border: solid #D4D4D8;
    }
    #promptInput:focus {
        border: solid #101010;
    }
    #btnAction {
        min-width: 10;
        height: 3;
        margin-left: 1;
        background: #2F75C3;
        color: #FFFFFF;
        border: none;
        text-style: bold;
    }
    #btnAction:hover {
        background: #2462A8;
    }
    #btnAction.stop-mode {
        background: #DC2626;
        color: #FFFFFF;
    }
    #btnAction.stop-mode:hover {
        background: #B91C1C;
    }
    #composerMetaRow {
        height: 1;
        margin-top: 1;
    }

    /* Modals */
    ModalScreen {
        align: center middle;
        background: rgba(0, 0, 0, 0.45);
    }
    .modal-box {
        width: 68;
        max-height: 85%;
        background: #FFFFFF;
        border: solid #101010;
        padding: 1 2;
    }
    .modal-wide {
        width: 82;
    }
    .modal-xl {
        width: 92;
        height: 85%;
    }
    .modal-title {
        color: #101010;
        text-style: bold;
        margin-bottom: 1;
    }
    .modal-hint {
        color: #71717A;
        margin-bottom: 1;
    }
    .modal-scroll {
        height: 1fr;
        max-height: 28;
        margin-bottom: 1;
    }
    .modal-actions {
        height: 3;
        align-horizontal: right;
        margin-top: 1;
    }
    .section-hdr {
        color: #101010;
        text-style: bold;
        margin-top: 1;
    }
    .inline-bar {
        height: 3;
        align-vertical: middle;
        margin-bottom: 1;
    }
    .status-msg {
        color: #52525B;
        padding: 0 1;
        width: 1fr;
    }
    .item-row {
        height: 3;
        align-vertical: middle;
    }
    .item-title {
        width: 1fr;
        color: #101010;
        text-style: bold;
    }
    .item-desc {
        color: #71717A;
        margin-bottom: 1;
    }
    .btn-primary {
        background: #18181B;
        color: #FFFFFF;
        border: none;
        margin-right: 1;
    }
    .btn-primary:hover {
        background: #27272A;
    }
    .btn-neutral {
        background: #F4F4F5;
        color: #101010;
        border: solid #E4E4E7;
        margin-right: 1;
    }
    .btn-neutral:hover {
        background: #E4E4E7;
    }
    .btn-danger {
        background: #FEF2F2;
        color: #DC2626;
        border: solid #FECACA;
    }
    """

    def __init__(self):
        super().__init__()
        self.bridge = TuiAlpBridge(self)
        self.state: dict = {}
        self._conv_ids: list[str] = []
        self._stream_buffer: str = ""
        self._stream_widget: Static | None = None
        self._sidebar_open: bool = True

    def compose(self) -> ComposeResult:
        with Horizontal(id="topBar"):
            yield Button("◧", id="btnSidebarToggle")
            yield Static("𐰀", id="brandRunic")
            yield Static("New Conversation", id="activeTitle")
            yield Button("Model", id="btnTopModel", classes="pill-btn")
            yield Button("Tools: 0", id="btnTopTools", classes="pill-btn")
            yield Button("Skills: 0", id="btnTopSkills", classes="pill-btn")
            yield Button("Settings", id="btnTopSettings", classes="pill-btn")

        yield Static("", id="updateBanner")

        with Horizontal(id="bodyRow"):
            with Vertical(id="sidebar"):
                yield Button("+ New Conversation", id="btnNewConv")
                with Horizontal(id="convHdrRow"):
                    yield Static("CONVERSATIONS", id="convHdrLabel")
                    yield Button("Clear All", id="btnClearAll")
                yield ListView(id="convList")
                with Horizontal(id="convActionsRow"):
                    yield Button("Rename", id="btnRenameConv", classes="mini-btn")
                    yield Button("Delete", id="btnDeleteConv", classes="mini-btn")

            with Vertical(id="mainCol"):
                yield VerticalScroll(id="chatScroll")

                with Container(id="safetyGate"):
                    yield Static("Safety Gate: Approval Required to Execute Action", id="gateTitle")
                    yield Static("", id="gatePreview")
                    with Horizontal(classes="modal-actions"):
                        yield Button("Deny (Esc)", id="btnGateDeny", classes="btn-neutral")
                        yield Button("Approve & Execute (Enter)", id="btnGateAllow", classes="btn-primary")

                with Vertical(id="composerDock"):
                    yield Static("", id="attachBar")
                    with Horizontal(id="promptRow"):
                        yield Input(
                            placeholder="Ask anything... (/help, /model, /mode, /attach <path>, /settings)",
                            id="promptInput",
                        )
                        yield Button("↑ Send", id="btnAction")
                    with Horizontal(id="composerMetaRow"):
                        yield Button("+ Attach", id="btnComposerAttach", classes="mini-btn")
                        yield Button("Model: Auto", id="btnComposerModel", classes="mini-btn")
                        yield Button("Ask First", id="btnComposerSafety", classes="mini-btn")

        yield Footer()

    def on_mount(self) -> None:
        self.on_backend_state(self.bridge.get_state())
        self.query_one("#promptInput", Input).focus()

    def on_unmount(self) -> None:
        try:
            self.bridge._mcp_mgr.stop_all()
        except Exception:
            pass
        try:
            cur_local = self.bridge._last_loaded_local_model or self.bridge._llm_mgr.local_client.current_model
            if cur_local:
                self.bridge._llm_mgr.local_client.unload_model(cur_local, async_mode=False)
        except Exception:
            pass

    # --- Backend Event Handlers ---

    def on_backend_state(self, st: dict) -> None:
        if not st:
            return
        self.state = st

        # Update sidebar conversations
        convs = st.get("conversations", [])
        active_id = st.get("active_conv_id")
        self._conv_ids = [c.get("id", "") for c in convs]
        lv = self.query_one("#convList", ListView)
        lv.clear()
        sel_idx = None
        for idx, c in enumerate(convs):
            title = (c.get("title") or "Untitled")[:24]
            if c.get("id") == active_id:
                sel_idx = idx
                lv.append(ListItem(Label(f"▸ {title}")))
            else:
                lv.append(ListItem(Label(f"  {title}")))
        if sel_idx is not None:
            lv.index = sel_idx

        # Header & pills
        active_conv = st.get("active_conv") or {}
        self.query_one("#activeTitle", Static).update(active_conv.get("title") or "New Conversation")

        active_p = st.get("active_provider", "local")
        active_m = st.get("active_model", "Auto")
        p_names = {
            "gemini": "Google Gemini",
            "groq": "GroqCloud",
            "openrouter": "OpenRouter",
            "custom": "Custom API",
            "local": "WSL Local",
        }
        p_disp = p_names.get(active_p, active_p)
        model_label = f"Local: {active_m}" if active_p == "local" else p_disp
        self.query_one("#btnTopModel", Button).label = p_disp
        self.query_one("#btnComposerModel", Button).label = model_label[:34]
        self.query_one("#btnTopTools", Button).label = f"Tools: {st.get('tools_count', 0)}"
        self.query_one("#btnTopSkills", Button).label = f"Skills: {len(st.get('skills_list', []))}"

        mode = st.get("execution_mode", "ask_first")
        mode_labels = {"ask_first": "Ask First", "turbo": "Turbo", "full_run": "Full Run"}
        self.query_one("#btnComposerSafety", Button).label = mode_labels.get(mode, "Ask First")

        # Send / Stop button
        btn_act = self.query_one("#btnAction", Button)
        if st.get("is_running"):
            btn_act.add_class("stop-mode")
            btn_act.label = "■ Stop"
        else:
            btn_act.remove_class("stop-mode")
            btn_act.label = "↑ Send"

        # Attachments bar
        atts = st.get("attached_files") or []
        att_bar = self.query_one("#attachBar", Static)
        if atts:
            att_bar.update("Attached: " + "  |  ".join(atts) + "   (type /unattach to clear)")
            att_bar.add_class("visible")
        else:
            att_bar.update("")
            att_bar.remove_class("visible")

        # Safety Gate banner
        pending = st.get("pending_action")
        gate = self.query_one("#safetyGate", Container)
        if pending:
            if pending.get("type") == "mcp_tool":
                summary = f'<mcp_tool name="{pending.get("tool_name")}"> {json.dumps(pending.get("arguments", {}))} </mcp_tool>'
            else:
                summary = f'<cmd> {pending.get("command", "")} </cmd>'
            self.query_one("#gatePreview", Static).update(summary)
            gate.add_class("visible")
            self.query_one("#btnGateAllow", Button).focus()
        else:
            gate.remove_class("visible")

        # Render messages if not currently streaming
        if not st.get("is_running") or self._stream_widget is None:
            self.on_render_messages(active_conv.get("messages", []))

    def on_render_messages(self, messages: list[dict]) -> None:
        self._stream_buffer = ""
        self._stream_widget = None
        scroll = self.query_one("#chatScroll", VerticalScroll)
        scroll.remove_children()

        if not messages:
            scroll.mount(
                Static(
                    f"𐰀 ALP Terminal {alp.APP_VERSION} — WSL / Linux Agentic CLI\n\n"
                    "Full ALP capabilities in your terminal (zero GUI dependencies):\n"
                    "  • 5 LLM Brains: Local WSL Ollama, Gemini, Groq, OpenRouter, Custom API (Ctrl+M)\n"
                    "  • Lazy-Start FastMCP Tools & 1-Click Installer (Ctrl+T / Ctrl+S)\n"
                    "  • Domain Agent Skills (SKILL.md) & 4-Pillar Quant Engine (Ctrl+K)\n"
                    "  • Safety Gate: Ask First / Turbo / Full Run (Ctrl+G)\n"
                    "  • Attach PDF/DOCX/CSV/Code files (Ctrl+A or /attach <path>)\n\n"
                    "Type a prompt below or /help for all slash commands.",
                    classes="hero-box",
                )
            )
            return

        for m in messages:
            role = m.get("role", "")
            text = m.get("text", "") or ""
            if role == "user":
                scroll.mount(Static("You", classes="msg-hdr-user"))
                scroll.mount(Markdown(text, classes="msg-md"))
            elif role == "model":
                scroll.mount(Static("ALP", classes="msg-hdr-alp"))
                if "<think>" in text and "</think>" in text:
                    think_part = text[text.index("<think>") + 7 : text.index("</think>")].strip()
                    rest = text[text.index("</think>") + 8 :].strip()
                    scroll.mount(Collapsible(Static(think_part), title="Thought process...", collapsed=True))
                    body = _strip_tool_tags(rest)
                else:
                    body = _strip_tool_tags(text)
                if body:
                    scroll.mount(Markdown(body, classes="msg-md"))
                met = m.get("metrics")
                if met:
                    scroll.mount(
                        Static(
                            f"[ {met.get('duration')}s • {met.get('total_tokens')} tokens "
                            f"({met.get('gen_tokens')} gen{met.get('speed', '')}) ]",
                            classes="metrics-txt",
                        )
                    )
            elif role == "tool" and m.get("tool_meta"):
                tm = m["tool_meta"]
                hdr = f"Tool Executed: {tm.get('tool_name')} ({tm.get('arg_summary')}) — {tm.get('elapsed')}s"
                raw_out = str(tm.get("raw_output", ""))[:4000]
                scroll.mount(Collapsible(Static(raw_out), title=hdr, collapsed=True))
            elif role == "cmd":
                scroll.mount(Collapsible(Static(text[:4000]), title="Command Executed", collapsed=True))

        scroll.scroll_end(animate=False)

    def on_stream_token(self, token: str) -> None:
        scroll = self.query_one("#chatScroll", VerticalScroll)
        if self._stream_widget is None:
            # Clear hero box if first turn
            for hb in scroll.query(".hero-box"):
                hb.remove()
            scroll.mount(Static("ALP", classes="msg-hdr-alp"))
            self._stream_buffer = ""
            self._stream_widget = Static("", classes="msg-md")
            scroll.mount(self._stream_widget)
        self._stream_buffer += token
        self._stream_widget.update(self._stream_buffer)
        scroll.scroll_end(animate=False)

    def on_thought_indicator(self) -> None:
        scroll = self.query_one("#chatScroll", VerticalScroll)
        scroll.mount(Static("[Thought process...]", classes="sys-log"))
        scroll.scroll_end(animate=False)

    def on_system_log(self, msg: str) -> None:
        scroll = self.query_one("#chatScroll", VerticalScroll)
        scroll.mount(Static(msg, classes="sys-log"))
        scroll.scroll_end(animate=False)

    def on_error_log(self, msg: str) -> None:
        scroll = self.query_one("#chatScroll", VerticalScroll)
        scroll.mount(Static(msg, classes="err-log"))
        scroll.scroll_end(animate=False)

    def on_turn_finished(self) -> None:
        self._stream_widget = None
        self._stream_buffer = ""
        btn_act = self.query_one("#btnAction", Button)
        btn_act.remove_class("stop-mode")
        btn_act.label = "↑ Send"
        self.query_one("#promptInput", Input).focus()

    def on_update_available(self, version: str, url: str) -> None:
        banner = self.query_one("#updateBanner", Static)
        banner.update(f"New ALP Terminal release {version} available: {url}")
        banner.add_class("visible")

    # --- Actions & Slash Commands ---

    def action_toggle_sidebar(self) -> None:
        sb = self.query_one("#sidebar", Vertical)
        sb.toggle_class("collapsed")
        self._sidebar_open = not sb.has_class("collapsed")
        self.query_one("#btnSidebarToggle", Button).label = "◧" if self._sidebar_open else "▯"

    def action_new_chat(self) -> None:
        self.bridge.new_conversation()
        self.on_backend_state(self.bridge.get_state())

    def action_pick_model(self) -> None:
        def _cb(res):
            if not res:
                return
            kind, pkey, model = res
            if kind == "open_settings":
                self.action_open_settings()
            elif kind == "select":
                self.bridge.select_provider(pkey, model)
                self.on_backend_state(self.bridge.get_state())

        self.push_screen(ModelPickerModal(self.bridge.get_state()), _cb)

    def action_pick_safety(self) -> None:
        def _cb(mode):
            if mode:
                self.bridge.set_safety_mode(mode)
                self.on_backend_state(self.bridge.get_state())

        self.push_screen(SafetyModeModal(self.state.get("execution_mode", "ask_first")), _cb)

    def action_open_tools(self) -> None:
        self.push_screen(ToolsModal(self.bridge), lambda _: self.on_backend_state(self.bridge.get_state()))

    def action_open_skills(self) -> None:
        self.push_screen(SkillsModal(self.bridge), lambda _: self.on_backend_state(self.bridge.get_state()))

    def action_open_settings(self) -> None:
        self.push_screen(SettingsModal(self.bridge), lambda _: self.on_backend_state(self.bridge.get_state()))

    def action_attach_file(self) -> None:
        def _cb(path_str):
            if path_str:
                p = Path(path_str).expanduser()
                if p.exists() and p.is_file():
                    self.bridge._add_attachment_path(p)
                    self.on_backend_state(self.bridge.get_state())
                else:
                    self.on_error_log(f"[Attach Error] File not found: {p}")

        self.push_screen(AttachFileModal(), _cb)

    def action_rename_chat(self) -> None:
        cur_id = self.state.get("active_conv_id")
        cur_title = (self.state.get("active_conv") or {}).get("title", "")
        if not cur_id:
            return

        def _cb(new_title):
            if new_title:
                self.bridge.rename_conversation(cur_id, new_title)
                self.on_backend_state(self.bridge.get_state())

        self.push_screen(RenameConvModal(cur_title), _cb)

    def action_stop_turn(self) -> None:
        if self.state.get("is_running"):
            self.bridge.stop_turn()

    def _submit_prompt(self) -> None:
        inp = self.query_one("#promptInput", Input)
        text = inp.value.strip()
        if not text and not self.state.get("attached_files"):
            return
        inp.value = ""

        # Built-in slash commands for fast terminal workflow
        if text.startswith("/"):
            parts = text.split(maxsplit=1)
            cmd = parts[0].lower()
            arg = parts[1].strip() if len(parts) > 1 else ""
            if cmd in ("/quit", "/exit"):
                self.exit()
                return
            if cmd == "/new":
                self.action_new_chat()
                return
            if cmd == "/model":
                self.action_pick_model()
                return
            if cmd == "/mode":
                if arg in ("ask_first", "turbo", "full_run"):
                    self.bridge.set_safety_mode(arg)
                    self.on_backend_state(self.bridge.get_state())
                else:
                    self.action_pick_safety()
                return
            if cmd == "/tools":
                self.action_open_tools()
                return
            if cmd == "/skills":
                self.action_open_skills()
                return
            if cmd == "/settings":
                self.action_open_settings()
                return
            if cmd == "/attach":
                if arg:
                    p = Path(arg).expanduser()
                    if p.exists() and p.is_file():
                        self.bridge._add_attachment_path(p)
                        self.on_backend_state(self.bridge.get_state())
                    else:
                        self.on_error_log(f"[Attach Error] File not found: {p}")
                else:
                    self.action_attach_file()
                return
            if cmd == "/unattach":
                self.bridge._active_turn_attachments.clear()
                self.on_backend_state(self.bridge.get_state())
                return
            if cmd == "/rename":
                if arg and self.state.get("active_conv_id"):
                    self.bridge.rename_conversation(self.state["active_conv_id"], arg)
                    self.on_backend_state(self.bridge.get_state())
                else:
                    self.action_rename_chat()
                return
            if cmd == "/clear":
                self.bridge.clear_all_conversations()
                self.on_backend_state(self.bridge.get_state())
                return
            if cmd == "/help":
                self.on_system_log(
                    "Slash commands: /new, /model, /mode [ask_first|turbo|full_run], "
                    "/attach <path>, /unattach, /tools, /skills, /settings, /rename <title>, /clear, /quit"
                )
                return

        if self.state.get("is_running"):
            return

        btn_act = self.query_one("#btnAction", Button)
        btn_act.add_class("stop-mode")
        btn_act.label = "■ Stop"
        self.bridge.send_prompt(text)

    # --- Widget Events ---

    def on_input_submitted(self, event: Input.Submitted) -> None:
        if event.input.id == "promptInput":
            self._submit_prompt()

    def on_list_view_selected(self, event: ListView.Selected) -> None:
        if event.list_view.id == "convList":
            idx = event.list_view.index
            if idx is not None and 0 <= idx < len(self._conv_ids):
                cid = self._conv_ids[idx]
                if cid and cid != self.state.get("active_conv_id"):
                    self.bridge.select_conversation(cid)
                    self.on_backend_state(self.bridge.get_state())

    def on_button_pressed(self, event: Button.Pressed) -> None:
        bid = event.button.id
        if bid == "btnSidebarToggle":
            self.action_toggle_sidebar()
        elif bid == "btnNewConv":
            self.action_new_chat()
        elif bid == "btnClearAll":
            self.bridge.clear_all_conversations()
            self.on_backend_state(self.bridge.get_state())
        elif bid == "btnRenameConv":
            self.action_rename_chat()
        elif bid == "btnDeleteConv":
            cid = self.state.get("active_conv_id")
            if cid:
                self.bridge.delete_conversation(cid)
                self.on_backend_state(self.bridge.get_state())
        elif bid in ("btnTopModel", "btnComposerModel"):
            self.action_pick_model()
        elif bid == "btnTopTools":
            self.action_open_tools()
        elif bid == "btnTopSkills":
            self.action_open_skills()
        elif bid == "btnTopSettings":
            self.action_open_settings()
        elif bid == "btnComposerAttach":
            self.action_attach_file()
        elif bid == "btnComposerSafety":
            self.action_pick_safety()
        elif bid == "btnGateAllow":
            self.bridge.authorize_action(True)
        elif bid == "btnGateDeny":
            self.bridge.authorize_action(False)
        elif bid == "btnAction":
            if self.state.get("is_running"):
                self.bridge.stop_turn()
            else:
                self._submit_prompt()


def main():
    app = AlpTuiApp()
    app.run()


if __name__ == "__main__":
    main()
