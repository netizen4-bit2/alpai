"""
ALP Terminal — Pure-Python Google Colab GPU Bridge & Hugging Face GGUF Discovery
================================================================================
Zero-LLM automation that:
  1. Auto-discovers public GGUF models from Hugging Face (default author: netizen4-bit)
     plus exact file sizes & Colab T4 (15 GB VRAM) fit indicators.
  2. Opens ALP's official Colab notebook directly inside ALP's right-pane browser.
  3. Waits cleanly for Google Sign-In (1st time only) or CAPTCHA if Google shows one
     (strictly human-in-the-loop — never bypasses Google CAPTCHAs).
  4. Triggers Run All (Ctrl+F9), clicks Colab's 'Run anyway' prompt, watches live
     output for `ALP_COLAB_READY::<url>::<secret>::<model>`, auto-connects ALP, and
     supports 1-click hot-swapping between Hugging Face models without restarting Colab.
"""

from __future__ import annotations

import json
import re
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from typing import Any, Callable


DEFAULT_HF_AUTHOR = "netizen4-bit"
DEFAULT_HF_REPO = "netizen4-bit/Chat-bit-1.7B-Quant"
DEFAULT_GGUF_QUANT = "Q8_0"
COLAB_NOTEBOOK_URL = (
    "https://colab.research.google.com/github/netizen4-bit2/alpai/blob/main/colab/ALP_Colab_Brain.ipynb"
)


def fetch_hf_author_models(author: str = DEFAULT_HF_AUTHOR, timeout: float = 10.0) -> list[dict[str, Any]]:
    """Fetches public Hugging Face models for an author (pure stdlib, no API key needed)."""
    author = (author or DEFAULT_HF_AUTHOR).strip().lstrip("@")
    url = f"https://huggingface.co/api/models?author={urllib.parse.quote(author)}&sort=lastModified&direction=-1&limit=30"
    req = urllib.request.Request(url, headers={"User-Agent": "ALP-Terminal/2.0"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            items = json.loads(resp.read().decode("utf-8", errors="replace"))
        models = []
        for m in items:
            mid = m.get("id") or ""
            if not mid:
                continue
            models.append({
                "id": mid,
                "downloads": int(m.get("downloads") or 0),
                "likes": int(m.get("likes") or 0),
            })
        # Ensure default model appears first if present
        models.sort(key=lambda x: (0 if x["id"] == DEFAULT_HF_REPO else 1, -x["downloads"]))
        return models
    except Exception:
        return [{"id": DEFAULT_HF_REPO, "downloads": 0, "likes": 0}]


def fetch_hf_repo_ggufs(repo_id: str, timeout: float = 10.0) -> list[dict[str, Any]]:
    """Lists all .gguf files inside a Hugging Face repo with sizes & Colab T4 15 GB fit badge."""
    repo_id = (repo_id or "").strip().removeprefix("https://huggingface.co/").removeprefix("hf.co/").strip("/")
    if not repo_id or "/" not in repo_id:
        return []
    url = f"https://huggingface.co/api/models/{repo_id}?blobs=true"
    req = urllib.request.Request(url, headers={"User-Agent": "ALP-Terminal/2.0"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = json.loads(resp.read().decode("utf-8", errors="replace"))
        ggufs = []
        for s in data.get("siblings", []):
            fn = s.get("rfilename") or ""
            if not fn.lower().endswith(".gguf"):
                continue
            size_bytes = int(s.get("size") or (s.get("lfs") or {}).get("size") or 0)
            size_gb = round(size_bytes / (1024 ** 3), 2) if size_bytes > 0 else 0.0
            m = re.search(r"(IQ\d_[A-Z0-9_]+|Q\d_[A-Z0-9_]+|F16|BF16)", fn, re.I)
            quant = m.group(1).upper() if m else "latest"
            if size_gb == 0:
                fit = "Unknown size"
            elif size_gb <= 11.5:
                fit = "Fits Free T4 (15GB)"
            elif size_gb <= 13.8:
                fit = "Tight on T4 (15GB)"
            else:
                fit = "Too large for Free T4"
            ggufs.append({
                "filename": fn,
                "quant": quant,
                "size_gb": size_gb,
                "fit": fit,
                "label": f"{quant} — {fn} ({size_gb:.2f} GB • {fit})" if size_gb else f"{quant} — {fn}",
            })
        # Prefer Q8_0 / Q4_K_M near top
        ggufs.sort(key=lambda x: (0 if x["quant"] == "Q8_0" else (1 if x["quant"] == "Q4_K_M" else 2), x["size_gb"]))
        return ggufs
    except Exception:
        return []


def scan_open_colab_tab(cdp_url: str) -> dict[str, str] | None:
    """Reads the latest ALP_COLAB_READY line from any open Colab tab in ALP's browser pane."""
    if not cdp_url:
        return None
    ready_re = re.compile(
        r"ALP_COLAB_READY::(https://[a-zA-Z0-9.-]+/v1)::([A-Za-z0-9_\-]+)::([^\s\r\n]+)"
    )
    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            browser = p.chromium.connect_over_cdp(cdp_url)
            try:
                for ctx in browser.contexts:
                    for pg in ctx.pages:
                        if "colab.research.google.com" not in (pg.url or "").lower():
                            continue
                        matches = []
                        for fr in pg.frames:
                            try:
                                txt = fr.evaluate("() => (document.body && document.body.innerText) || ''")
                                for m in ready_re.finditer(txt or ""):
                                    matches.append(m)
                            except Exception:
                                continue
                        if matches:
                            last = matches[-1]
                            return {
                                "base_url": last.group(1).strip(),
                                "api_key": last.group(2).strip(),
                                "model": last.group(3).strip(),
                            }
            finally:
                try:
                    browser.close()
                except Exception:
                    pass
    except Exception:
        return None
    return None


def check_colab_health(base_url: str, timeout: float = 5.0) -> dict[str, Any]:
    """Lightweight health check against Colab proxy's /health endpoint."""
    if not base_url:
        return {"ok": False, "status": "disconnected"}
    root = base_url.rstrip("/")
    if root.endswith("/v1"):
        root = root[:-3]
    try:
        req = urllib.request.Request(f"{root}/health", headers={"User-Agent": "ALP-Terminal/2.0"})
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            if resp.status == 200:
                data = json.loads(resp.read().decode("utf-8", errors="replace"))
                return {
                    "ok": True,
                    "status": "connected",
                    "model": data.get("model", ""),
                    "gpu": data.get("gpu", "Colab GPU"),
                }
    except Exception as exc:
        return {"ok": False, "status": "disconnected", "error": str(exc)[:120]}
    return {"ok": False, "status": "disconnected"}


def hot_swap_colab_model(base_url: str, api_key: str, hf_repo: str, gguf_quant: str, timeout: float = 240.0) -> dict[str, Any]:
    """Hot-swaps the loaded Hugging Face GGUF model on an already-running Colab GPU server."""
    root = (base_url or "").rstrip("/")
    if root.endswith("/v1"):
        root = root[:-3]
    if not root or not api_key:
        return {"ok": False, "error": "Colab GPU is not connected yet."}
    payload = json.dumps({"hf_repo": hf_repo, "gguf_quant": gguf_quant}).encode("utf-8")
    req = urllib.request.Request(
        f"{root}/alp/switch_model",
        data=payload,
        method="POST",
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}",
            "User-Agent": "ALP-Terminal/2.0",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8", errors="replace"))
    except urllib.error.HTTPError as he:
        try:
            body = he.read().decode("utf-8", errors="replace")
        except Exception:
            body = str(he)
        return {"ok": False, "error": f"HTTP {he.code}: {body[:200]}"}
    except Exception as exc:
        return {"ok": False, "error": str(exc)}


class AlpColabAutomation:
    """Pure-Python Colab launcher & CDP page watcher (zero LLM required)."""

    READY_RE = re.compile(
        r"ALP_COLAB_READY::(https://[a-zA-Z0-9.-]+/v1)::([A-Za-z0-9_\-]+)::([^\s\r\n]+)"
    )

    def __init__(
        self,
        get_cdp_url: Callable[[], str | None],
        open_url_cb: Callable[[str, bool], None],
        on_status: Callable[[str, str], None],
        on_connected: Callable[[dict[str, str]], None],
    ):
        self._get_cdp_url = get_cdp_url
        self._open_url_cb = open_url_cb
        self._on_status = on_status
        self._on_connected = on_connected
        self._cancel_event = threading.Event()
        self._worker: threading.Thread | None = None
        self._running = False

    def is_launching(self) -> bool:
        return self._running

    def stop(self):
        self._cancel_event.set()
        self._running = False

    def launch(self, hf_repo: str = DEFAULT_HF_REPO, gguf_quant: str = DEFAULT_GGUF_QUANT, notebook_url: str = COLAB_NOTEBOOK_URL):
        if self._running:
            self._cancel_event.set()
            if self._worker and self._worker.is_alive():
                self._worker.join(timeout=3.0)
            self._running = False
        self._cancel_event.clear()
        self._running = True
        self._worker = threading.Thread(
            target=self._run_worker,
            args=(hf_repo.strip() or DEFAULT_HF_REPO, gguf_quant.strip() or DEFAULT_GGUF_QUANT, notebook_url),
            daemon=True,
        )
        self._worker.start()

    def _run_worker(self, hf_repo: str, gguf_quant: str, notebook_url: str):
        try:
            self._on_status("opening", "Opening Google Colab notebook in ALP's right browser pane...")
            self._open_url_cb(notebook_url, True)
            time.sleep(2.5)

            # Wait for CDP port to become reachable
            cdp_url = None
            for _ in range(25):
                if self._cancel_event.is_set():
                    return
                c = self._get_cdp_url()
                if c:
                    try:
                        with urllib.request.urlopen(f"{c}/json/version", timeout=1.0) as r:
                            if r.status == 200:
                                cdp_url = c
                                break
                    except Exception:
                        pass
                time.sleep(0.4)

            if not cdp_url:
                self._on_status("error", "Right browser pane CDP is not active. Open the Browser pane and retry.")
                return

            from playwright.sync_api import sync_playwright

            run_triggered = False
            run_anyway_clicked = False
            last_emitted_status = ""
            deadline = time.time() + 420  # up to 7 minutes for sign-in + first-time install + model pull

            def _emit(phase: str, msg: str):
                nonlocal last_emitted_status
                key = f"{phase}:{msg}"
                if key != last_emitted_status:
                    last_emitted_status = key
                    self._on_status(phase, msg)

            with sync_playwright() as p:
                browser = p.chromium.connect_over_cdp(cdp_url)
                try:
                    while time.time() < deadline and not self._cancel_event.is_set():
                        colab_pg = None
                        signin_pg = None
                        for ctx in browser.contexts:
                            for pg in ctx.pages:
                                u = (pg.url or "").lower()
                                if "colab.research.google.com" in u:
                                    colab_pg = pg
                                elif "accounts.google.com" in u:
                                    signin_pg = pg

                        if signin_pg is not None and colab_pg is None:
                            _emit(
                                "signin",
                                "Sign into your Google account in the right browser pane. Automation will continue automatically once Colab opens.",
                            )
                            time.sleep(2.0)
                            continue

                        if colab_pg is None:
                            _emit("opening", "Waiting for Google Colab page to load...")
                            time.sleep(1.5)
                            continue

                        # Check page text & output frames
                        try:
                            page_text = colab_pg.evaluate("() => (document.body && document.body.innerText) ? document.body.innerText : ''")
                        except Exception:
                            page_text = ""

                        # Detect ONLY an actually visible interactive CAPTCHA challenge (ignore Colab's hidden recaptcha badge)
                        try:
                            has_captcha = colab_pg.evaluate(
                                """() => {
                                    const frames = Array.from(document.querySelectorAll('iframe[src*="recaptcha/api2/bframe"], iframe[src*="recaptcha/enterprise/bframe"]'));
                                    return frames.some(f => {
                                        const r = f.getBoundingClientRect();
                                        const st = window.getComputedStyle(f);
                                        return r.width > 160 && r.height > 160 && st.visibility !== 'hidden' && st.display !== 'none' && parseFloat(st.opacity || '1') > 0;
                                    });
                                }"""
                            )
                        except Exception:
                            has_captcha = False

                        if has_captcha:
                            _emit(
                                "captcha",
                                "Google CAPTCHA challenge visible — please complete it in the right browser pane to continue.",
                            )
                            time.sleep(2.5)
                            continue

                        # Check for ALP_COLAB_READY token in page text or output iframes!
                        ready_match = self.READY_RE.search(page_text or "")
                        if not ready_match:
                            for fr in colab_pg.frames:
                                try:
                                    ftxt = fr.evaluate("() => document.body ? document.body.innerText : ''")
                                    m = self.READY_RE.search(ftxt or "")
                                    if m:
                                        ready_match = m
                                        break
                                except Exception:
                                    continue

                        if ready_match:
                            base_url, secret_key, active_model = (
                                ready_match.group(1).strip(),
                                ready_match.group(2).strip(),
                                ready_match.group(3).strip(),
                            )
                            _emit("verifying", "Colab tunnel detected! Waiting for DNS & verifying GPU health...")
                            health = {"ok": False}
                            for _ in range(8):
                                health = check_colab_health(base_url, timeout=5.0)
                                if health.get("ok"):
                                    break
                                time.sleep(2.0)

                            req_norm = hf_repo.strip().lower()
                            if req_norm and req_norm not in active_model.lower():
                                _emit("swapping", f"Connected to Colab GPU! Loading requested model {hf_repo}:{gguf_quant}...")
                                sw = hot_swap_colab_model(base_url, secret_key, hf_repo, gguf_quant)
                                if sw.get("ok") and sw.get("model"):
                                    active_model = sw["model"]

                            self._on_connected({
                                "base_url": base_url,
                                "api_key": secret_key,
                                "model": active_model,
                                "hf_repo": hf_repo,
                                "gguf_quant": gguf_quant,
                                "gpu": health.get("gpu", "Colab T4 GPU"),
                            })
                            _emit("connected", f"Connected to {health.get('gpu', 'Colab GPU')} ({active_model})")
                            return

                        # If signed-out Colab shows "Sign in" button at top right, inform user
                        if ("Sign in" in page_text or "Oturum aç" in page_text) and not run_triggered:
                            try:
                                needs_login = colab_pg.evaluate(
                                    "() => !!Array.from(document.querySelectorAll('a,button')).find(el => /sign in|oturum aç/i.test(el.innerText || '') && el.getBoundingClientRect().top < 80)"
                                )
                            except Exception:
                                needs_login = False
                            if needs_login:
                                _emit(
                                    "signin",
                                    "Click 'Sign in' in the Colab browser pane on the right. Automation will auto-run as soon as you sign in.",
                                )
                                time.sleep(2.5)
                                continue

                        # Trigger Run All (Ctrl+F9) once Colab notebook is ready
                        if not run_triggered and ("ALP Terminal" in page_text or "HF_REPO" in page_text):
                            _emit("starting", "Colab notebook loaded! Starting T4 GPU server (Ctrl+F9)...")
                            try:
                                colab_pg.keyboard.press("Control+F9")
                                run_triggered = True
                            except Exception:
                                pass
                            time.sleep(2.0)
                            continue

                        # Click "Run anyway" warning dialog if Colab displays GitHub-authored notebook warning
                        if run_triggered and not run_anyway_clicked:
                            try:
                                clicked = colab_pg.evaluate(
                                    """() => {
                                        const btns = Array.from(document.querySelectorAll('mwc-button, md-text-button, paper-button, button'));
                                        const target = btns.find(b => /run anyway|yine de çalıştır/i.test((b.innerText || b.textContent || '').trim()));
                                        if (target) { target.click(); return true; }
                                        return false;
                                    }"""
                                )
                                if clicked:
                                    run_anyway_clicked = True
                                    _emit("running", "Notebook started! Installing Ollama GPU + pulling model (~30-60s)...")
                            except Exception:
                                pass

                        if run_triggered:
                            _emit("running", "Colab GPU is booting & pulling your model... Waiting for live tunnel...")

                        time.sleep(2.5)

                    if not self._cancel_event.is_set():
                        _emit("timeout", "Timed out waiting for Colab tunnel. Check the Colab cell output on the right.")
                finally:
                    try:
                        browser.close()
                    except Exception:
                        pass
        except Exception as exc:
            self._on_status("error", f"Colab launcher error: {exc}")
        finally:
            self._running = False
