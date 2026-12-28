"""
ALP — Lightweight Agentic Terminal
===================================
A standalone Windows Desktop Agentic Terminal inspired by Antigravity Desktop
and oterm, engineered strictly with the Python Standard Library.

Features:
- Exact "Milky Antigravity" palette (#F9F9F9, #101010, #F0F0F0, #E2E2E2)
- Soft typography toggle (Soft Sans / Soft Serif) with smooth rendering
- Collapsible Antigravity left sidebar with ◧ toggle button
- Interactive clickable badges "Tools: X ▾" and "Skills: Y ▾" with inspector popups
- Dedicated Skills Manager in Settings + SKILL.md system prompt injection
- Inline Double-Click chat renaming (<Double-Button-1>) & Erase All history
- Antigravity-style Execution Mode dropdown (Ask First / Turbo / Full Run)
- Smart auto-routing: intercepts <cmd> containing MCP tool names to native tool execution
- Self-healing Gemini Cloud Brain (60s timeout, automatic failover on 503/timeout)
- Real-time token streaming & 600s socket timeout for WSL Local Brain
- FastMCP / MCP JSON-RPC 2.0 stdio bridge
"""

import sys
import os
import re
import json
import math
import statistics
import csv
import io
import time
import queue
import shlex
import struct
import zlib
import base64
import shutil
import stat
import zipfile
import tempfile
import threading
import subprocess
import webbrowser
import ctypes
import urllib.request
import urllib.error
import urllib.parse
from pathlib import Path

# Enable Windows High-DPI Sharpness BEFORE any Tkinter GUI context is initialized
try:
    ctypes.windll.shcore.SetProcessDpiAwareness(2)
except Exception:
    try:
        ctypes.windll.user32.SetProcessDPIAware()
    except Exception:
        pass

try:
    import webview
except ImportError:
    webview = None


# ---------------------------------------------------------------------------
# 1. CONSTANTS, PERSISTENT PATHS & COLOR PALETTE
# ---------------------------------------------------------------------------

APP_VERSION = "v2.5"
UPDATE_REPOS = [
    "netizen4-bit2/alpai",
    "netizen4-bit/alpai",
]

# Standardize data storage to ~/.alp_terminal
user_home = Path.home()
BASE_DIR = user_home / ".alp_terminal"
BASE_DIR.mkdir(parents=True, exist_ok=True)
BROWSER_PROFILE_DIR = BASE_DIR / "browser_profile"
BROWSER_PROFILE_DIR.mkdir(parents=True, exist_ok=True)

try:
    from alp_profile_migrator import AlpBrowserDataStore, detect_browser_profiles
    from alp_browser_engine import AlpBrowserAgentEngine
    from alp_browser_pane import NativeChromiumBrowserPane
    HAS_BROWSER_PILOT = True
except Exception as _bp_err:
    print(f"[ALP Pilot] Browser pilot modules unavailable: {_bp_err}")
    AlpBrowserDataStore = None
    detect_browser_profiles = None
    AlpBrowserAgentEngine = None
    NativeChromiumBrowserPane = None
    HAS_BROWSER_PILOT = False

try:
    from alp_colab_bridge import (
        AlpColabAutomation,
        fetch_hf_author_models,
        fetch_hf_repo_ggufs,
        check_colab_health,
        hot_swap_colab_model,
        scan_open_colab_tab,
        DEFAULT_HF_AUTHOR,
        DEFAULT_HF_REPO,
        DEFAULT_GGUF_QUANT,
    )
    HAS_COLAB_BRIDGE = True
except Exception as _cb_err:
    print(f"[ALP Pilot] Colab bridge unavailable: {_cb_err}")
    AlpColabAutomation = None
    fetch_hf_author_models = None
    fetch_hf_repo_ggufs = None
    check_colab_health = None
    hot_swap_colab_model = None
    DEFAULT_HF_AUTHOR = "netizen4-bit"
    DEFAULT_HF_REPO = "netizen4-bit/Chat-bit-1.7B-Quant"
    DEFAULT_GGUF_QUANT = "Q8_0"
    HAS_COLAB_BRIDGE = False

CONFIG_PATH = BASE_DIR / "config.json"
CONVERSATIONS_PATH = BASE_DIR / "conversations.json"
MCP_SERVERS_DIR = BASE_DIR / "mcp_servers"
MCP_CACHE_PATH = BASE_DIR / "mcp_schema_cache.json"
SKILLS_DIR = BASE_DIR / "skills"
ASSETS_DIR = BASE_DIR / "assets"

MCP_SERVERS_DIR.mkdir(parents=True, exist_ok=True)
SKILLS_DIR.mkdir(parents=True, exist_ok=True)
ASSETS_DIR.mkdir(parents=True, exist_ok=True)


ALP_ICON_B64 = "iVBORw0KGgoAAAANSUhEUgAAAGAAAABgCAYAAADimHc4AAAIFklEQVR42u2dWWxU1xnHf+duM56xAWNswMRpGkrY7QIJZolApFEXBVGlbSq1D22jJg9VVaVpFTWV2qa7VLVS1UV9IEqIkiZK+hw1YAokLIGAUwIBx2UxLiDk2GYxBnvmzp3z9WGup4AXbBJmfMfnk87L+I4053z+f/9vPVfNenePYKRoYpkjKK44iAGAQcDERoA5hOIqwGiguAowFGAQYDjAiEGAQYARgwCDACPFcEONBgwCMLkgIyYbahAQlR+ssJVCGQQUXhRwVQdktJC0bTzLIhtxBDsSocP3RWicNIXaWJw9ly5yzk9T6ThkIqyESCBAARqIKcWmefXMjMU43neVx1uPsO/yRapdj6xE06GODAeICK7KWf6sCHMSSf7ZcC/fmDGLLt/P84NBwO3TACICCLZSBCIkbJuN8xYzP1HOz08dx1OKWMR4IbJxgK0UEqLhyTs/yWuLllBu21wOgjxSoqGA3D9VdNYN3DCAhs9XVdO0pJGG8gq6fB8HhYrAfiyirIEBO6pUnhc2L1nO12bU0umnAUEhyDjejxMhCsitEUySFiFpOzy/oIH5iXJ+2XaMmGWPa14oCQTkN3MNLzx112xerV9KwrboDTK4inG5H6uEzn8QLzw0bTpNS1ew6BpeMBxwuzVwDS8EIsxLlrNl6Qq+Or2WLj+NlXf9xgkHRCZ8HNv555WgRahwHF5cvIQFyXJ+3XaMMmv85JFKDgEyDC9oEZ6+ew6v1C8jZuV4wVHKeEFj9YJGlzeS69ISClChSdpQM4PZiSSPvn+QQ709VLteUZN5JYWAjNb5nNBQ5mWAFxaWV7D1vpV8eXotH/ppLFU8XigJL2jg495swNffa6a9vy/vCQ0XtE12XF5pWMYzs+dy2c+Q0Rq7CF5SSdWE45bN7ovnWffObnZdOJ8/bBkmj6RF+Mmn5vJSwzI8y+JKEIS8UNBckBCtNfxmtAiVjkNXOs0X393HxtPt2OGB6hvQoEKCDkT40oxatty3insSSc6Hrmqh9lNyXRGBCHHbwlOK7x09xBMthwm0xlIj88Liikk0Na5mQ81M+rPZgtUWLAnz7FFZoyncZLUGEapcl7+1t7H+wF7OpvpH5AVfa6a6Ho/V3UV/Nsgl8Qqwn5LtC5IQDTWex84L3Tywbxe7LnQPyQsawbMsOtIpnmw5TMK2CxakRY8DRp02za2M1lQ6Dp2pFBsOvM2zp09dxwsSfiUQ4bFD/+bE1SvElZVDm+GAj5MXbFxl8d333+P7Rw8RiGAplXM/leLHHxxhc1cH01y3oCmKSNWEx4SAG9wlLYJCMc31+Oupk7T29vJsw1LqyhJsOtPOn9qOU+15+WCugPMBE0cEIRBhuuexo7uT9fv3sL5mJs+daWeS4wxyVU139K1kQyVsIhrBuPoiTHU9Tvf18fsT/2Gy62KjimIMIjMfINfVdm+mp/8/PRIvuEpR5eWaunSRzqE0ETDKZwdcVcyMWJE0gJmQmejnbxAwoRHgKIUeIlM5oRBQDC9oYL6ly09TZtskbYdA9Ci8oBtPWg3rLd3MC2Ii94ZKmKP50Zx51E+aTGcqhaNGWR0dCwKi0RtaWDvuKMUFP81P5y3kNwvreX3lGh6ZVUdnqv+G2ixmSvLjFtdSdKZTPPqJu/nhnLn4WlPpebzWuIoFH0zit61HSdoO7lA9O7eSDTXzAVxXh73o+6yYWsVfPr0MLYJrWfna7DPzF/Hy8lW4YW02Sj3+4x4BCvC1ZkYszov3riRh22F2Mvx7WKn6yqw67imv4JsH9nKk5xLTYjEyWkbXHn0tCRgEDO5O68lk+NXCemaXl5MOa7RD1WbrJ09h+9rP8PCsOjpSaSylUKiSZYWC1IR1OM/1Qnsbp/uuErOsEXt2Kl2Pf6y4n5/NX8QlPx327HDTmrCEz0RpFQQBWoQy22ZXdyfr3tzGzu7OUfXs/GLhYl5uXI1rqRwvWKoEryooUO1Ta02l49KZ6mf9zh1sbDsxqp6dR+64k61rHmBOeQXdqdQg03WzmvB4X1ZRarOWxXea3+GJg81kw9rsSD07DVMqeXPdgzx8Rx392cDcF/TRzJHO1Wa9GH8+1krr5R42LV9JbVmCQGRQa+BAj3+VF+Pvjavxw5rtsNd1RCwXZBWjuzZXm9VMj8XZ8WEHa7dvZU9317C8MNDjD+BZVunkIRCsYppAX2umuB7n+vv4wlvbeO4mvDCmacqIrKLPBwSiSdg2tlI8vn8vPzjYjB6BF0otGzcu5gOyWrAEqrwYf2xtYf1b2+noH76Xs8SyoePjlwhCVjQ18ThbO86xdtsW9o3ACwYBt2llsrku5bN9V/ncjn/xQtvJYXnBIOA284IFfHvfbp462JwL20fNC9HRwLidkgzCKHGqF+MPLUdo6elh04rV1MTjQ8YLQ3pBJg74aEuHaKiOxdl87ixrtr7B/vPd+QhZDAcUiBe0ZqoX479XrvDZbU28dOokzjVJuwjHYdGZDwi0Juk4IMK33t7F0webc/c+3HK8YO6MG7PkEndQ6Xr87shhWi5d4vmV9zMtHs+7qsrUhLntcxpZEapjcV4/e4a1TW9w4Hw3tsrdqOtrHam7EyN7d7QvQlUsxoneHh7a1sSDM2vpTqe5kE7l+CEi+3KiXGvNaE3ScUlns7za3oatLJJOtG7kj/zt6TqMFypdb7BXFI3uaEpiJjiqnpB5f4DxgjDvkDFi3qJkEGDEzIgZBBgxCDAIMGIQYN4pb8REwmZK0ohBgEGAEYOAkpf/AfdIDL2rd+8xAAAAAElFTkSuQmCC"


def generate_alp_bow_icon(out_path: Path) -> Path:
    """Installs the official ALP bow & blue-sky multi-resolution .ico file.
    Prefers bundled assets/alp.ico (or assets/alp_bow.ico), and falls back to
    writing a valid PNG-embedded .ico from the embedded ALP_ICON_B64 asset.
    """
    out_path.parent.mkdir(parents=True, exist_ok=True)
    candidate_dirs = []
    meipass = getattr(sys, "_MEIPASS", None)
    if meipass:
        candidate_dirs.append(Path(meipass) / "assets")
    candidate_dirs.append(Path(__file__).resolve().parent / "assets")

    for cdir in candidate_dirs:
        for fname in ("alp.ico", "alp_bow.ico"):
            src = cdir / fname
            if src.exists() and src.stat().st_size > 0:
                try:
                    if src.resolve() != out_path.resolve():
                        shutil.copy2(src, out_path)
                    return out_path
                except Exception:
                    pass

    # Standalone fallback: build valid ICO container directly from embedded blue-sky bow PNG
    png_bytes = base64.b64decode(ALP_ICON_B64)
    header = struct.pack("<HHH", 0, 1, 1)
    entry = struct.pack("<BBBBHHII", 96, 96, 0, 0, 1, 32, len(png_bytes), 22)
    with open(out_path, "wb") as f:
        f.write(header)
        f.write(entry)
        f.write(png_bytes)
    return out_path

# Exact Minimalist Color Palette
PALETTE = {
    "bg_main": "#F9F9F9",         # Minimalist off-white window surface
    "bg_sidebar": "#F4F4F5",      # Sleek modern sidebar surface
    "bg_card": "#FFFFFF",         # Pure crisp white card surface
    "bg_hover": "#F0F0F0",        # Subtle modern hover fill
    "border": "#E6E6E6",          # Subtle 1px clean border
    "border_dark": "#DCDCDC",     # Active control border
    "text": "#101010",            # Deep slate primary text
    "text_muted": "#666666",      # Cool slate secondary/placeholder text
    "text_light": "#999999",      # Subtle metadata text
    "accent_btn": "#F3F4F6",      # Button background
    "accent_hover": "#E8E8E8",    # Button hover
    "composer_bg": "#FFFFFF",     # Pure white composer fill
    "composer_border": "#E6E6E6", # Subtle 1px border for composer
    "gate_bg": "#F8FAFC",         # Safety gate surface
    "gate_border": "#E2E8F0",     # Safety gate border
    "tag_user": "#101010",        # User header color
    "tag_alp": "#EA580C",         # Vibrant Tangerine Alp header color
    "tag_tool": "#374151",        # MCP tool card color
    "tag_cmd": "#374151",         # Shell command card color
    "tag_err": "#DC2626",         # Clean red error
    "btn_allow_bg": "#DCFCE7",    # Soft mint green pill
    "btn_allow_fg": "#15803D",
    "btn_deny_bg": "#FEE2E2",     # Soft rose red pill
    "btn_deny_fg": "#B91C1C",
    "btn_full_bg": "#DBEAFE",     # Soft sky blue pill for Full Run
    "btn_full_fg": "#1D4ED8",
    "tangerine": "#FF6B00",       # Vibrant Tangerine accent
    "tangerine_light": "#FFF3E0", # Soft Tangerine pill fill
    "tangerine_dark": "#EA580C",  # Deep Tangerine text accent
    "bg_code": "#F4F4F6",         # Monospace code background
}


def get_python_executable() -> str:
    """Returns valid system Python interpreter, avoiding frozen ALP.exe re-spawning."""
    if not getattr(sys, "frozen", False):
        return sys.executable

    for cmd in ["python", "python3", "py"]:
        p = shutil.which(cmd)
        if p:
            return p

    for p in [
        r"C:\Python314\python.exe",
        r"C:\Python313\python.exe",
        r"C:\Python312\python.exe",
        r"C:\Python311\python.exe",
        r"C:\Python310\python.exe",
    ]:
        if os.path.exists(p):
            return p
    return "python"


def _safe_rmtree(path: Path, retries: int = 3) -> bool:
    """Windows-safe recursive directory removal (handles read-only .git objects and brief locks)."""
    p = Path(path)
    if not p.exists():
        return True

    def _on_rm_error(func, fpath, exc_info):
        try:
            os.chmod(fpath, stat.S_IWRITE | stat.S_IREAD)
            func(fpath)
        except Exception:
            pass

    for attempt in range(retries):
        try:
            shutil.rmtree(p, onerror=_on_rm_error)
            if not p.exists():
                return True
        except Exception:
            pass
        time.sleep(0.35 * (attempt + 1))
    return not p.exists()


def get_clean_subproc_env() -> dict:
    """Returns a sanitized copy of os.environ with PyInstaller _MEI paths and venv overrides removed.

    Strips _MEIPASS / _MEI* directories from PATH so child processes (MCP servers, git, pip,
    uvx, and the auto-updater) never inherit PyInstaller's temporary DLLs (preventing DLL load errors).
    """
    clean_env = dict(os.environ)
    meipass = getattr(sys, "_MEIPASS", None)
    for k in ("PYTHONHOME", "PYTHONPATH", "_MEIPASS", "_MEIPASS2", "VIRTUAL_ENV", "TCL_LIBRARY", "TK_LIBRARY"):
        clean_env.pop(k, None)
    clean_env["PYTHONUNBUFFERED"] = "1"
    clean_env["PYTHONIOENCODING"] = "utf-8"
    clean_env["PYTHONUTF8"] = "1"

    # Strip any PyInstaller _MEI* temporary DLL directories from PATH
    raw_path = clean_env.get("PATH", "")
    if raw_path:
        meipass_norm = os.path.normcase(os.path.abspath(meipass)) if meipass else ""
        cleaned_entries = []
        for entry in raw_path.split(os.pathsep):
            e_strip = entry.strip()
            if not e_strip:
                continue
            e_norm = os.path.normcase(os.path.abspath(e_strip)) if os.path.exists(e_strip) else e_strip.lower()
            if meipass_norm and e_norm.startswith(meipass_norm):
                continue
            if re.search(r"[\\/]_mei\d+(?:[\\/]|$)", e_norm, re.IGNORECASE):
                continue
            cleaned_entries.append(e_strip)
        clean_env["PATH"] = os.pathsep.join(cleaned_entries)

    try:
        extra_paths = []
        py_bin = Path(get_python_executable())
        extra_paths.append(str(py_bin.parent / "Scripts"))
        import site
        user_base = getattr(site, "USER_BASE", None) or (Path(clean_env.get("APPDATA", "")) / "Python" if clean_env.get("APPDATA") else None)
        if user_base:
            py_ver = f"Python{sys.version_info.major}{sys.version_info.minor}"
            extra_paths.append(str(Path(user_base) / py_ver / "Scripts"))
            extra_paths.append(str(Path(user_base) / "Scripts"))
        curr_path = clean_env.get("PATH", "")
        paths_to_add = [p for p in extra_paths if p and Path(p).exists() and p.lower() not in curr_path.lower()]
        if paths_to_add:
            clean_env["PATH"] = os.pathsep.join(paths_to_add) + os.pathsep + curr_path
    except Exception:
        pass

    return clean_env


def format_relative_time(ts: float) -> str:
    diff = max(0, time.time() - ts)
    if diff < 60:
        return "now"
    elif diff < 3600:
        return f"{int(diff // 60)}m"
    elif diff < 86400:
        return f"{int(diff // 3600)}h"
    elif diff < 604800:
        return f"{int(diff // 86400)}d"
    else:
        return f"{int(diff // 604800)}w"


# ---------------------------------------------------------------------------
# 2. SOFT TYPOGRAPHY MANAGER
# ---------------------------------------------------------------------------


# ---------------------------------------------------------------------------
# 2. SOFT TYPOGRAPHY & THEME SYSTEM (HTML5 / CSS3 Accelerated)
# ---------------------------------------------------------------------------
# Typography is dynamically handled via HTML5 system font stack and CSS variables.

# ---------------------------------------------------------------------------
# 3. CONFIGURATION MANAGER (config.json)
# ---------------------------------------------------------------------------

PROVIDER_DEFAULTS = {
    "gemini": {
        "enabled": True,
        "name": "Google Gemini",
        "api_key": "",
        "selected_model": "⚡ Auto (Gemini Free-Tier Rotation)",
        "current_model": "gemini-2.5-flash",
        "models": [
            "⚡ Auto (Gemini Free-Tier Rotation)",
            "gemini-2.5-flash",
            "gemini-2.0-flash",
            "gemini-2.5-flash-lite-preview-06-17",
            "gemini-1.5-flash"
        ],
        "discovered_models": [
            "gemini-2.5-flash",
            "gemini-2.0-flash",
            "gemini-2.5-flash-lite-preview-06-17",
            "gemini-1.5-flash"
        ]
    },
    "groq": {
        "enabled": False,
        "name": "GroqCloud",
        "api_key": "",
        "base_url": "https://api.groq.com/openai/v1",
        "selected_model": "⚡ Auto (Groq Free Rotation)",
        "current_model": "openai/gpt-oss-120b",
        "models": [
            "⚡ Auto (Groq Free Rotation)",
            "openai/gpt-oss-120b",
            "openai/gpt-oss-20b",
            "qwen/qwen3.8-27b",
            "allam-2-7b"
        ],
        "discovered_models": []
    },
    "openrouter": {
        "enabled": False,
        "name": "OpenRouter",
        "api_key": "",
        "base_url": "https://openrouter.ai/api/v1",
        "selected_model": "⚡ Auto (OpenRouter :free Rotation)",
        "current_model": "cohere/north-mini-code:free",
        "models": [
            "⚡ Auto (OpenRouter :free Rotation)",
            "cohere/north-mini-code:free",
            "dots-studio/dots-3-note-preview:free",
            "google/gemma-4-31b-it:free",
            "recursive/flint-v1.0:free",
            "xingchen-agi/xing4.0-29b-a4b:free",
            "google/gemma-4-26b-a4b-it:free"
        ],
        "discovered_models": []
    },

    "custom": {
        "enabled": False,
        "name": "Custom API",
        "api_key": "",
        "base_url": "https://api.deepseek.com/v1",
        "selected_model": "deepseek-chat",
        "current_model": "deepseek-chat",
        "models": [
            "deepseek-chat",
            "deepseek-reasoner",
            "claude-3-5-sonnet-latest",
            "qwen-max"
        ],
        "discovered_models": []
    },
    "local": {
        "enabled": True,
        "name": "WSL Local (Ollama)",
        "endpoint": "http://localhost:11434",
        "selected_model": "alp-brain:latest",
        "current_model": "alp-brain:latest",
        "models": [
            "alp-brain:latest",
            "qwen2.5:3b"
        ],
        "discovered_models": []
    },
    "colab": {
        "enabled": True,
        "name": "Colab GPU (Free T4)",
        "api_key": "",
        "base_url": "",
        "hf_author": "netizen4-bit",
        "hf_repo": "netizen4-bit/Chat-bit-1.7B-Quant",
        "gguf_quant": "Q8_0",
        "selected_model": "hf.co/netizen4-bit/Chat-bit-1.7B-Quant:Q8_0",
        "current_model": "hf.co/netizen4-bit/Chat-bit-1.7B-Quant:Q8_0",
        "models": [
            "hf.co/netizen4-bit/Chat-bit-1.7B-Quant:Q8_0",
            "hf.co/netizen4-bit/Chat-bit-1.7B-Quant:Q4_K_M"
        ],
        "discovered_models": []
    }
}


class ConfigManager:
    """Thread-safe persistent configuration in BASE_DIR/config.json with multi-provider support."""

    DEFAULT_CONFIG = {
        "active_brain": "gemini",
        "active_provider": "gemini",
        "font_family": "sans",
        "execution_mode": "ask_first",  # "ask_first", "turbo", "full_run"
        "providers": json.loads(json.dumps(PROVIDER_DEFAULTS)),
        "gemini": {
            "api_key": "",
            "selected_model": "⚡ Auto (Gemini Free-Tier Rotation)",
            "current_model": "gemini-2.5-flash",
            "discovered_models": []
        },
        "local": {
            "endpoint": "http://localhost:11434",
            "current_model": "alp-brain:latest",
            "discovered_models": []
        },
        "mcpServers": {},
        "skills": {}
    }

    def __init__(self, path: Path = CONFIG_PATH):
        self.path = path
        self._lock = threading.RLock()
        self.data = self._load()
        if not self.path.exists():
            self.save()

    def _load(self) -> dict:
        if self.path.exists():
            try:
                with open(self.path, "r", encoding="utf-8") as f:
                    loaded = json.load(f)
                    cfg = json.loads(json.dumps(self.DEFAULT_CONFIG))
                    for k, v in loaded.items():
                        if isinstance(v, dict) and k in cfg and isinstance(cfg[k], dict):
                            cfg[k].update(v)
                        else:
                            cfg[k] = v

                    # Ensure all provider structures are populated
                    if "providers" not in cfg or not isinstance(cfg["providers"], dict):
                        cfg["providers"] = json.loads(json.dumps(PROVIDER_DEFAULTS))
                    else:
                        for pk, p_def in PROVIDER_DEFAULTS.items():
                            if pk not in cfg["providers"]:
                                cfg["providers"][pk] = json.loads(json.dumps(p_def))
                            else:
                                for subk, subv in p_def.items():
                                    if subk not in cfg["providers"][pk]:
                                        cfg["providers"][pk][subk] = subv

                    # Migrate legacy config values
                    if "gemini" in cfg and isinstance(cfg["gemini"], dict):
                        g = cfg["gemini"]
                        if g.get("api_key") and not cfg["providers"]["gemini"].get("api_key"):
                            cfg["providers"]["gemini"]["api_key"] = g["api_key"]
                        if g.get("selected_model") and not g["selected_model"].startswith("⚡"):
                            cfg["providers"]["gemini"]["selected_model"] = g["selected_model"]
                        if g.get("discovered_models"):
                            cfg["providers"]["gemini"]["discovered_models"] = g["discovered_models"]

                    if "local" in cfg and isinstance(cfg["local"], dict):
                        loc = cfg["local"]
                        if loc.get("endpoint"):
                            cfg["providers"]["local"]["endpoint"] = loc["endpoint"]
                        if loc.get("current_model"):
                            cfg["providers"]["local"]["current_model"] = loc["current_model"]
                        if loc.get("discovered_models"):
                            cfg["providers"]["local"]["discovered_models"] = loc["discovered_models"]

                    if not cfg.get("active_provider"):
                        cfg["active_provider"] = cfg.get("active_brain", "gemini")

                    return cfg
            except Exception as e:
                print(f"[ConfigManager] Load error: {e}")
        return json.loads(json.dumps(self.DEFAULT_CONFIG))

    def save(self):
        with self._lock:
            try:
                with open(self.path, "w", encoding="utf-8") as f:
                    json.dump(self.data, f, indent=2, ensure_ascii=False)
            except Exception as e:
                print(f"[ConfigManager] Save error: {e}")

    def get(self, key, default=None):
        with self._lock:
            return self.data.get(key, default)

    def set(self, key, value):
        with self._lock:
            self.data[key] = value
        self.save()

    def get_provider(self, provider_key: str) -> dict:
        with self._lock:
            if "providers" not in self.data:
                self.data["providers"] = json.loads(json.dumps(PROVIDER_DEFAULTS))
            return self.data.get("providers", {}).get(provider_key, json.loads(json.dumps(PROVIDER_DEFAULTS.get(provider_key, {}))))

    def set_provider(self, provider_key: str, provider_dict: dict):
        with self._lock:
            if "providers" not in self.data:
                self.data["providers"] = json.loads(json.dumps(PROVIDER_DEFAULTS))
            self.data["providers"][provider_key] = provider_dict
        self.save()

    def set_mcp_tool_config(self, tool_name: str, enabled: bool = None, removed: bool = None):
        with self._lock:
            if "mcp_tools_config" not in self.data:
                self.data["mcp_tools_config"] = {}
            if tool_name not in self.data["mcp_tools_config"]:
                self.data["mcp_tools_config"][tool_name] = {"enabled": True, "removed": False}
            if enabled is not None:
                self.data["mcp_tools_config"][tool_name]["enabled"] = bool(enabled)
            if removed is not None:
                self.data["mcp_tools_config"][tool_name]["removed"] = bool(removed)
        self.save()

    def update_provider(self, provider_key: str, **kwargs):
        with self._lock:
            if "providers" not in self.data:
                self.data["providers"] = json.loads(json.dumps(PROVIDER_DEFAULTS))
            if provider_key not in self.data["providers"]:
                self.data["providers"][provider_key] = json.loads(json.dumps(PROVIDER_DEFAULTS.get(provider_key, {})))
            for k, v in kwargs.items():
                if v is not None:
                    self.data["providers"][provider_key][k] = v
            # Keep legacy mirror in sync
            if provider_key == "gemini":
                if "api_key" in kwargs and kwargs["api_key"] is not None:
                    self.data.setdefault("gemini", {})["api_key"] = kwargs["api_key"]
                if "current_model" in kwargs and kwargs["current_model"]:
                    self.data.setdefault("gemini", {})["current_model"] = kwargs["current_model"]
                if "discovered_models" in kwargs and kwargs["discovered_models"] is not None:
                    self.data.setdefault("gemini", {})["discovered_models"] = kwargs["discovered_models"]
                if "selected_model" in kwargs and kwargs["selected_model"] is not None:
                    self.data.setdefault("gemini", {})["selected_model"] = kwargs["selected_model"]
            elif provider_key == "local":
                if "endpoint" in kwargs and kwargs["endpoint"] is not None:
                    self.data.setdefault("local", {})["endpoint"] = kwargs["endpoint"]
                if "current_model" in kwargs and kwargs["current_model"]:
                    self.data.setdefault("local", {})["current_model"] = kwargs["current_model"]
                if "discovered_models" in kwargs and kwargs["discovered_models"] is not None:
                    self.data.setdefault("local", {})["discovered_models"] = kwargs["discovered_models"]
        self.save()

    def set_provider_enabled(self, provider_key: str, enabled: bool):
        with self._lock:
            if "providers" not in self.data:
                self.data["providers"] = json.loads(json.dumps(PROVIDER_DEFAULTS))
            if provider_key in self.data["providers"]:
                self.data["providers"][provider_key]["enabled"] = enabled
        self.save()

    def is_provider_enabled(self, provider_key: str) -> bool:
        with self._lock:
            return bool(self.data.get("providers", {}).get(provider_key, {}).get("enabled", False))

    def get_enabled_providers(self) -> list[tuple[str, dict]]:
        with self._lock:
            res = []
            providers = self.data.get("providers", {})
            for pk in ("gemini", "groq", "openrouter", "custom", "local"):
                p_cfg = providers.get(pk, {})
                if p_cfg.get("enabled", False):
                    res.append((pk, p_cfg))
            return res

    def get_active_provider(self) -> str:
        with self._lock:
            act = self.data.get("active_provider") or self.data.get("active_brain") or "gemini"
            providers = self.data.get("providers", {})
            if providers and not providers.get(act, {}).get("enabled", False):
                # Try finding first enabled provider
                for pk in ("gemini", "groq", "openrouter", "custom", "local"):
                    if providers.get(pk, {}).get("enabled", False):
                        self.data["active_provider"] = pk
                        self.data["active_brain"] = pk
                        return pk
            return act

    def set_active_provider(self, provider_key: str, model_name: str = None):
        with self._lock:
            self.data["active_provider"] = provider_key
            self.data["active_brain"] = provider_key
            if model_name:
                if "providers" in self.data and provider_key in self.data["providers"]:
                    self.data["providers"][provider_key]["selected_model"] = model_name
                    if not model_name.startswith("⚡"):
                        self.data["providers"][provider_key]["current_model"] = model_name
        self.save()

    def update_gemini(self, api_key: str = None, current_model: str = "", discovered_models: list = None, selected_model: str = None):
        self.update_provider("gemini", api_key=api_key, current_model=current_model, discovered_models=discovered_models, selected_model=selected_model)

    def update_local(self, endpoint: str = None, current_model: str = "", discovered_models: list = None):
        self.update_provider("local", endpoint=endpoint, current_model=current_model, discovered_models=discovered_models)

    def set_mcp_server(self, name: str, server_info: dict):
        with self._lock:
            if "mcpServers" not in self.data:
                self.data["mcpServers"] = {}
            self.data["mcpServers"][name] = server_info
        self.save()

    def remove_mcp_server(self, name: str):
        with self._lock:
            if "mcpServers" in self.data and name in self.data["mcpServers"]:
                del self.data["mcpServers"][name]
        self.save()

    def toggle_mcp_server(self, name: str, enabled: bool):
        with self._lock:
            if "mcpServers" in self.data and name in self.data["mcpServers"]:
                self.data["mcpServers"][name]["enabled"] = enabled
        self.save()


# ---------------------------------------------------------------------------
# 4. SKILLS MANAGER (.md / .txt skills in BASE_DIR/skills)
# ---------------------------------------------------------------------------

def extract_skill_id_and_title(file_path: Path) -> tuple[str, str]:
    """Extracts a unique skill ID and human-readable title from a skill file.

    1. Checks for YAML frontmatter (--- ... name: <title> ... ---).
    2. Checks for a top '# Heading'.
    3. If filename is generic ('skill.md', 'readme.md', 'instructions.md'), uses parent directory name.
    4. If filename is specific ('my_custom_skill.md'), uses file stem.
    """
    p = Path(file_path)
    content = ""
    try:
        content = p.read_text(encoding="utf-8", errors="ignore")
    except Exception:
        pass

    extracted_name = ""

    # 1. YAML frontmatter check
    fm_match = re.search(r"^---\s*\n(.*?)\n---", content, re.DOTALL)
    if fm_match:
        yaml_text = fm_match.group(1)
        name_match = re.search(r"^name:\s*['\"]?(.*?)['\"]?\s*$", yaml_text, re.MULTILINE | re.IGNORECASE)
        if name_match:
            extracted_name = name_match.group(1).strip()

    # 2. Top # Heading check if no frontmatter name
    if not extracted_name:
        heading_match = re.search(r"^#\s+(.+)$", content, re.MULTILINE)
        if heading_match:
            cand = heading_match.group(1).strip()
            cand = re.sub(r"[#*`_\[\]]", "", cand).strip()
            if cand and len(cand) <= 60 and not cand.lower().startswith("table of contents"):
                extracted_name = cand

    generic_names = {"skill.md", "readme.md", "instructions.md", "prompt.md", "skill.txt", "instructions.txt"}
    is_generic = p.name.lower() in generic_names or p.stem.lower() in ("skill", "readme", "instructions")

    if extracted_name:
        skill_title = extracted_name
        clean_id = re.sub(r"[^\w\-]", "-", extracted_name).strip("-")
        clean_id = re.sub(r"-+", "-", clean_id)
        if not clean_id or len(clean_id) < 2:
            clean_id = p.parent.name if is_generic else p.stem
    elif is_generic:
        parent_name = p.parent.name
        if parent_name.lower() in ("skills", "skill", ".", "") and len(p.parts) > 2:
            parent_name = f"{p.parts[-3]}-{parent_name}"
        clean_id = re.sub(r"[^\w\-]", "-", parent_name).strip("-")
        clean_id = re.sub(r"-+", "-", clean_id)
        skill_title = parent_name
    else:
        clean_id = re.sub(r"[^\w\-]", "-", p.stem).strip("-")
        clean_id = re.sub(r"-+", "-", clean_id)
        skill_title = p.stem

    if not clean_id:
        clean_id = f"skill-{int(time.time())}"

    return clean_id, skill_title


class SkillsManager:
    """Manages skill files (.md / .txt) in BASE_DIR/skills and registers them in config.json."""

    def __init__(self, config_mgr: ConfigManager, skills_dir: Path = None):
        self.config_mgr = config_mgr
        self.skills_dir = skills_dir or SKILLS_DIR
        self.skills_dir.mkdir(parents=True, exist_ok=True)
        self._sync_skills()

    def _sync_skills(self):
        saved_skills = self.config_mgr.get("skills", {})
        changed = False
        for f in self.skills_dir.rglob("*.*"):
            if f.is_file() and f.suffix.lower() in (".md", ".txt"):
                skill_id, skill_title = extract_skill_id_and_title(f)
                if skill_id not in saved_skills:
                    saved_skills[skill_id] = {
                        "path": str(f.resolve()),
                        "enabled": True,
                        "source": "local",
                        "title": skill_title
                    }
                    changed = True
        if changed:
            self.config_mgr.set("skills", saved_skills)

    def get_skills(self) -> dict:
        return self.config_mgr.get("skills", {})

    def add_skill_file(self, file_path: str | Path, name: str = None, source: str = "local") -> dict:
        p = Path(file_path).resolve()
        if not p.exists():
            raise FileNotFoundError(f"File not found: {file_path}")

        skill_id, skill_title = extract_skill_id_and_title(p)
        if name:
            clean_name = re.sub(r"[^\w\-]", "-", name.strip()).strip("-")
            clean_name = re.sub(r"-+", "-", clean_name)
            if clean_name:
                skill_id = clean_name
                skill_title = name

        # Collision-Free Storage: save into unique file BASE_DIR / "skills" / f"{skill_id}.md"
        target_path = self.skills_dir / f"{skill_id}{p.suffix if p.suffix.lower() in ('.md', '.txt') else '.md'}"
        if target_path.resolve() != p:
            shutil.copyfile(p, target_path)

        skills = self.get_skills()
        skills[skill_id] = {
            "path": str(target_path.resolve()),
            "enabled": True,
            "source": source,
            "title": skill_title
        }
        self.config_mgr.set("skills", skills)
        return skills[skill_id]

    def scan_and_register_repo_skills(self, repo_dir: Path, repo_name: str) -> list[str]:
        """Recursively scans repo_dir for all skill files and registers them in config.json."""
        registered_ids = []
        if not repo_dir.exists():
            return registered_ids

        ignored_parts = {".git", "__pycache__", ".venv", "venv", "build", "dist", "node_modules"}

        for p in repo_dir.rglob("*"):
            if not p.is_file():
                continue
            rel_parts = [part.lower() for part in p.relative_to(repo_dir).parts]
            if any(ign in rel_parts for ign in ignored_parts):
                continue

            name_lower = p.name.lower()
            ext = p.suffix.lower()
            if ext not in (".md", ".txt"):
                continue

            is_skill = False
            if name_lower == "skill.md" or name_lower.endswith(".skill.md"):
                is_skill = True
            elif "skills" in rel_parts or "skill" in rel_parts:
                is_skill = True
            elif name_lower in ("instructions.md", "prompt.md"):
                is_skill = True

            if is_skill:
                try:
                    res = self.add_skill_file(p, source=repo_name)
                    skill_id = res.get("title", p.name)
                    registered_ids.append(skill_id)
                except Exception as e:
                    print(f"[Skills Scan Error] {p}: {e}")

        return registered_ids

    def create_custom_skill(self, name: str, content: str) -> dict:
        clean_name = re.sub(r"[^\w\-]", "-", name.strip()).strip("-")
        clean_name = re.sub(r"-+", "-", clean_name)
        if not clean_name:
            raise ValueError("Skill name cannot be empty.")
        target_path = self.skills_dir / f"{clean_name}.md"
        with open(target_path, "w", encoding="utf-8") as f:
            f.write(content)
        skills = self.get_skills()
        skills[clean_name] = {
            "path": str(target_path.resolve()),
            "enabled": True,
            "source": "custom",
            "title": name.strip()
        }
        self.config_mgr.set("skills", skills)
        return skills[clean_name]

    def install_skill_from_online(self, source: str, name: str = None, log_cb=None) -> dict:
        """Installs a skill from an online URL (GitHub, Gist, raw HTTP/MD) or pasted raw Markdown."""
        def log(msg):
            if log_cb:
                log_cb(msg)

        source = source.strip()
        if not source:
            raise ValueError("Skill source cannot be empty.")

        # Case 1: Online HTTP / HTTPS URL
        if source.startswith("http://") or source.startswith("https://"):
            url = source
            parsed = urllib.parse.urlparse(url)
            parts = [p for p in parsed.path.strip("/").split("/") if p]

            raw_urls = [url]
            if "github.com" in url and "raw.githubusercontent.com" not in url:
                if "/blob/" in url:
                    raw_urls = [url.replace("github.com", "raw.githubusercontent.com").replace("/blob/", "/")]
                elif len(parts) >= 2:
                    owner, repo = parts[0], parts[1].removesuffix(".git")
                    raw_urls = [
                        f"https://raw.githubusercontent.com/{owner}/{repo}/main/SKILL.md",
                        f"https://raw.githubusercontent.com/{owner}/{repo}/master/SKILL.md",
                        f"https://raw.githubusercontent.com/{owner}/{repo}/main/skill.md",
                        f"https://raw.githubusercontent.com/{owner}/{repo}/main/instructions.md",
                    ]

            content = None
            for u in raw_urls:
                try:
                    log(f"[Skill-Install] Fetching {u} ...")
                    req = urllib.request.Request(u, headers={"User-Agent": "ALP-Terminal/1.0"})
                    with urllib.request.urlopen(req, timeout=20) as r:
                        content = r.read().decode("utf-8", errors="ignore")
                    break
                except Exception:
                    continue

            if not content:
                raise RuntimeError(f"Could not retrieve skill text from URL: {url}")

            title = name or (parts[1].removesuffix(".git") if len(parts) >= 2 else "remote_skill")
            for line in content.splitlines()[:10]:
                if line.startswith("# "):
                    title = line.lstrip("# ").strip()
                    break

            clean_name = re.sub(r"[^\w\-]", "-", (name or title).strip()).strip("-")
            clean_name = re.sub(r"-+", "-", clean_name) or "online-skill"
            res = self.create_custom_skill(clean_name, content)
            log(f"[Skill-Install] Successfully installed skill: '{title}' ({clean_name})")
            return res

        # Case 2: Pasted raw Markdown content
        content = source
        title = name or "Custom Skill"
        for line in content.splitlines()[:10]:
            if line.startswith("# "):
                title = line.lstrip("# ").strip()
                break

        clean_name = re.sub(r"[^\w\-]", "-", (name or title).strip()).strip("-")
        clean_name = re.sub(r"-+", "-", clean_name) or f"custom-skill-{int(time.time())}"
        res = self.create_custom_skill(clean_name, content)
        log(f"[Skill-Install] Successfully saved custom skill: '{title}' ({clean_name})")
        return res

    def install_from_url(self, url: str) -> dict:
        return self.install_skill_from_online(url)

    def toggle_skill(self, name: str, enabled: bool):
        skills = self.get_skills()
        if name in skills:
            skills[name]["enabled"] = enabled
            self.config_mgr.set("skills", skills)

    def remove_skill(self, name: str):
        skills = self.get_skills()
        if name in skills:
            path_str = skills[name].get("path", "")
            if path_str and Path(path_str).exists():
                try:
                    Path(path_str).unlink(missing_ok=True)
                except Exception:
                    pass
            del skills[name]
            self.config_mgr.set("skills", skills)

    def get_enabled_skills_text(self) -> str:
        skills = self.get_skills()
        blocks = []
        for name, info in skills.items():
            if not info.get("enabled", True):
                continue
            path_str = info.get("path", "")
            if path_str and Path(path_str).exists():
                try:
                    with open(path_str, "r", encoding="utf-8") as f:
                        text = f.read(4000)
                        title = info.get("title", name)
                        blocks.append(f"### Skill: {title} ({name})\n{text}")
                except Exception:
                    pass
        return "\n\n".join(blocks)


# ---------------------------------------------------------------------------
# 5. PERSISTENT CONVERSATION MANAGER (conversations.json)
# ---------------------------------------------------------------------------

class ConversationManager:
    """Manages persistent multi-turn conversations stored in conversations.json."""

    def __init__(self, path: Path = CONVERSATIONS_PATH):
        self.path = path
        self._lock = threading.RLock()
        self.active_id: str | None = None
        self.conversations: list[dict] = []
        self._load()

    def _load(self):
        if self.path.exists():
            try:
                with open(self.path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    self.conversations = data.get("conversations", [])
                    self.active_id = data.get("active_id", None)
            except Exception as e:
                print(f"[ConversationManager] Load error: {e}")

        if not self.conversations:
            self.create_conversation("New Conversation")

    def save(self):
        with self._lock:
            try:
                with open(self.path, "w", encoding="utf-8") as f:
                    json.dump({
                        "active_id": self.active_id,
                        "conversations": self.conversations
                    }, f, indent=2, ensure_ascii=False)
            except Exception as e:
                print(f"[ConversationManager] Save error: {e}")

    def create_conversation(self, initial_title: str = "New Conversation") -> dict:
        with self._lock:
            cid = f"conv_{int(time.time() * 1000)}"
            conv = {
                "id": cid,
                "title": initial_title,
                "created_at": time.time(),
                "updated_at": time.time(),
                "messages": []
            }
            self.conversations.insert(0, conv)
            self.active_id = cid
        self.save()
        return conv

    def get_active(self) -> dict:
        with self._lock:
            for c in self.conversations:
                if c["id"] == self.active_id:
                    return c
            if self.conversations:
                self.active_id = self.conversations[0]["id"]
                return self.conversations[0]
        return self.create_conversation()

    def set_active(self, cid: str) -> dict | None:
        found = None
        with self._lock:
            for c in self.conversations:
                if c["id"] == cid:
                    self.active_id = cid
                    found = c
                    break
        if found:
            self.save()
        return found

    def rename_conversation(self, cid: str, new_title: str):
        with self._lock:
            for c in self.conversations:
                if c["id"] == cid:
                    c["title"] = new_title.strip() or "Untitled"
                    c["updated_at"] = time.time()
                    break
        self.save()

    def delete_conversation(self, cid: str):
        with self._lock:
            self.conversations = [c for c in self.conversations if c["id"] != cid]
            if not self.conversations:
                cid_new = f"conv_{int(time.time() * 1000)}"
                self.conversations.append({
                    "id": cid_new,
                    "title": "New Conversation",
                    "created_at": time.time(),
                    "updated_at": time.time(),
                    "messages": []
                })
                self.active_id = cid_new
            elif self.active_id == cid:
                self.active_id = self.conversations[0]["id"]
        self.save()

    def clear_all_conversations(self):
        with self._lock:
            self.conversations = []
            cid_new = f"conv_{int(time.time() * 1000)}"
            self.conversations.append({
                "id": cid_new,
                "title": "New Conversation",
                "created_at": time.time(),
                "updated_at": time.time(),
                "messages": []
            })
            self.active_id = cid_new
        self.save()

    def add_message(self, role: str, text: str, metrics: dict = None, tool_meta: dict = None):
        with self._lock:
            active = None
            for c in self.conversations:
                if c["id"] == self.active_id:
                    active = c
                    break
            if not active:
                return

            msg_item = {
                "role": role,
                "text": text,
                "timestamp": time.time()
            }
            if metrics:
                msg_item["metrics"] = metrics
            if tool_meta:
                msg_item["tool_meta"] = tool_meta

            active["messages"].append(msg_item)
            active["updated_at"] = time.time()

            if role == "user" and (active["title"] in ("New Conversation", "Untitled") or not active["title"]):
                first_line = text.strip().split("\n")[0].strip()
                if first_line:
                    truncated = first_line[:32] + ("..." if len(first_line) > 32 else "")
                    active["title"] = truncated
        self.save()

    # Compatibility aliases
    create = create_conversation
    delete = delete_conversation
    clear_all = clear_all_conversations


# ---------------------------------------------------------------------------
# 6. DYNAMIC GEMINI MODEL DISCOVERY & RUNTIME FAILOVER
# ---------------------------------------------------------------------------

def rank_gemini_models(model_names: list[str]) -> list[str]:
    priority_order = [
        "gemini-flash-lite-latest",
        "gemini-3.5-flash-lite",
        "gemini-3.6-flash",
        "gemini-3-flash-preview",
        "gemini-3.1-flash-lite-preview",
        "gemini-flash-latest",
        "gemini-pro-latest"
    ]
    exclude_patterns = [r"tts", r"preview-tts", r"transcribe", r"robotics", r"clip", r"image", r"banana", r"antigravity", r"computer-use", r"deep-research"]
    clean_list = [
        m for m in model_names
        if not any(re.search(pat, m, re.IGNORECASE) for pat in exclude_patterns)
        and not re.match(r"^gemini-(?:1\.|2\.0|2\.5-flash$|2\.5-pro$|2\.5-flash-lite$)", m)
    ]
    ranked = []
    for pm in priority_order:
        if pm in clean_list:
            ranked.append(pm)
    for m in clean_list:
        if m not in ranked:
            ranked.append(m)
    return ranked if ranked else list(priority_order)


def sanitize_gemini_turns(contents: list[dict]) -> list[dict]:
    """Sanitizes chat history for Google Gemini generateContent API:
    - Map 'assistant' / 'model' -> 'model'
    - Map 'user' / 'tool' / 'cmd' / 'system' -> 'user'
    - Merge consecutive turns with the same role into one turn
    - Ensure all text parts are non-empty
    - Ensure conversation starts with 'user' role
    """
    if not contents:
        return [{"role": "user", "parts": [{"text": "Hello"}]}]

    merged: list[dict] = []
    for turn in contents:
        r = turn.get("role", "user")
        target_role = "model" if r in ("model", "assistant") else "user"
        parts = turn.get("parts", [])

        text_pieces = []
        image_parts = []
        for p in parts:
            if "text" in p:
                t = p.get("text", "")
                if t and str(t).strip():
                    text_pieces.append(str(t).strip())
            elif "inlineData" in p:
                image_parts.append(p)

        turn_parts = list(image_parts)
        if text_pieces:
            turn_parts.append({"text": "\n\n".join(text_pieces)})
        elif not turn_parts:
            turn_parts.append({"text": "..."})

        if merged and merged[-1]["role"] == target_role:
            prev_parts = merged[-1]["parts"]
            prev_texts = [p["text"] for p in prev_parts if "text" in p]
            prev_images = [p for p in prev_parts if "inlineData" in p]
            new_texts = [p["text"] for p in turn_parts if "text" in p]
            new_images = [p for p in turn_parts if "inlineData" in p]

            all_images = prev_images + new_images
            all_text = "\n\n".join(prev_texts + new_texts)
            combined = list(all_images)
            combined.append({"text": all_text.strip() if all_text.strip() else "..."})
            merged[-1]["parts"] = combined
        else:
            merged.append({"role": target_role, "parts": turn_parts})

    while merged and merged[0]["role"] != "user":
        merged.pop(0)

    if not merged:
        return [{"role": "user", "parts": [{"text": "Hello"}]}]

    return merged


class ProviderQuotaExhaustedError(RuntimeError):
    """Raised when all free models on a provider have hit quota or rate limits."""
    def __init__(self, provider_key: str, provider_name: str, detail: str = ""):
        super().__init__(f"Quota on {provider_name} exhausted: {detail}")
        self.provider_key = provider_key
        self.provider_name = provider_name
        self.detail = detail


class GeminiClient:
    """Client for Google Gemini with 60s timeout and automatic runtime failover."""

    DEFAULT_FALLBACK_MODELS = [
        "gemini-flash-lite-latest",
        "gemini-3.5-flash-lite",
        "gemini-3.6-flash",
        "gemini-3-flash-preview",
        "gemini-3.1-flash-lite-preview",
        "gemini-flash-latest",
        "gemini-pro-latest",
    ]

    def __init__(self, config_mgr: ConfigManager):
        self.config_mgr = config_mgr
        self.last_stats: dict = {}
        self.ranked_models: list[str] = []
        self.current_model_idx: int = 0

        gemini_cfg = config_mgr.get("gemini", {})
        saved_models = gemini_cfg.get("discovered_models", [])
        if saved_models:
            self.ranked_models = rank_gemini_models(saved_models)
            current = gemini_cfg.get("current_model", "")
            if current in self.ranked_models:
                self.current_model_idx = self.ranked_models.index(current)
            else:
                self.current_model_idx = 0
        else:
            self.ranked_models = list(self.DEFAULT_FALLBACK_MODELS)
            self.current_model_idx = 0

    @property
    def current_model(self) -> str:
        sel = self.config_mgr.get("gemini", {}).get("selected_model", "Auto (Best Available)")
        is_auto = (not sel or sel.startswith("⚡") or "auto" in sel.lower())
        if not is_auto and sel in self.ranked_models:
            return sel

        if 0 <= self.current_model_idx < len(self.ranked_models):
            return self.ranked_models[self.current_model_idx]
        return self.ranked_models[0] if self.ranked_models else "gemini-flash-lite-latest"

    def discover_models(self, api_key: str) -> list[str]:
        if not api_key:
            raise ValueError("API Key is empty.")

        url = f"https://generativelanguage.googleapis.com/v1beta/models?key={api_key}"
        req = urllib.request.Request(
            url,
            headers={"User-Agent": "ALP-Terminal/1.0", "x-goog-api-key": api_key}
        )
        try:
            with urllib.request.urlopen(req, timeout=15) as response:
                data = json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            err_msg = e.read().decode("utf-8", errors="ignore")
            raise RuntimeError(f"Gemini API HTTP {e.code}: {err_msg}")
        except Exception as e:
            raise RuntimeError(f"Failed to query Gemini models: {e}")

        models_raw = data.get("models", [])
        filtered = []
        exclude_keywords = ["tts", "image", "banana", "transcribe", "live", "embedding", "aqa", "vision", "robotics", "clip", "antigravity", "computer-use", "deep-research"]

        for m in models_raw:
            name = m.get("name", "").replace("models/", "")
            methods = m.get("supportedGenerationMethods", [])
            if "generateContent" not in methods:
                continue
            name_lower = name.lower()
            if any(k in name_lower for k in exclude_keywords):
                continue
            filtered.append(name)

        ranked = rank_gemini_models(filtered) if filtered else list(self.DEFAULT_FALLBACK_MODELS)
        self.ranked_models = ranked
        self.current_model_idx = 0
        self.config_mgr.update_gemini(api_key=api_key, current_model=self.current_model, discovered_models=ranked)
        return ranked

    def generate_content(self, contents: list[dict], system_prompt: str, on_failover=None, on_resp=None) -> tuple[str, str]:
        contents = sanitize_gemini_turns(contents)
        api_key = self.config_mgr.get("gemini", {}).get("api_key", "").strip()
        if not api_key:
            raise ValueError("Gemini API key is not configured. Please paste your key in Settings.")

        if not self.ranked_models:
            self.ranked_models = list(self.DEFAULT_FALLBACK_MODELS)

        max_attempts = max(3, len(self.ranked_models))
        attempts = 0

        # Determine starting model
        sel = self.config_mgr.get("gemini", {}).get("selected_model", "Auto (Best Available)")
        is_auto = (not sel or sel.startswith("⚡") or "auto" in sel.lower())

        default_model = self.ranked_models[0] if self.ranked_models else "gemini-flash-lite-latest"
        if is_auto:
            active_model = self.ranked_models[self.current_model_idx] if (0 <= self.current_model_idx < len(self.ranked_models)) else default_model
        else:
            active_model = sel if sel in self.ranked_models else default_model

        while attempts < max_attempts:
            model = active_model
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"

            payload = {
                "contents": contents,
                "systemInstruction": {
                    "parts": [{"text": system_prompt}]
                },
                "generationConfig": {
                    "temperature": 0.6,
                    "maxOutputTokens": 65536
                }
            }

            req_data = json.dumps(payload).encode("utf-8")
            req = urllib.request.Request(
                url,
                data=req_data,
                headers={
                    "Content-Type": "application/json",
                    "User-Agent": "ALP-Terminal/1.0",
                    "x-goog-api-key": api_key
                },
                method="POST"
            )

            try:
                resp = urllib.request.urlopen(req, timeout=60)
                if on_resp:
                    on_resp(resp)
                try:
                    res_body = json.loads(resp.read().decode("utf-8"))
                    usage = res_body.get("usageMetadata", {})
                    p_tok = usage.get("promptTokenCount", 0)
                    e_tok = usage.get("candidatesTokenCount", 0)
                    t_tok = usage.get("totalTokenCount", p_tok + e_tok)
                    self.last_stats = {
                        "prompt_tokens": p_tok,
                        "eval_tokens": e_tok,
                        "total_tokens": t_tok
                    }
                    candidates = res_body.get("candidates", [])
                    if candidates:
                        parts = candidates[0].get("content", {}).get("parts", [])
                        text = "".join(p.get("text", "") for p in parts)
                        return text, model
                    else:
                        return "[Alp: Received empty response from Gemini]", model
                finally:
                    if on_resp:
                        on_resp(None)
                    resp.close()

            except urllib.error.HTTPError as e:
                err_text = e.read().decode("utf-8", errors="ignore")
                if e.code in (400, 404, 429, 500, 503) and len(self.ranked_models) > 1:
                    prev_model = model
                    self.current_model_idx = (self.current_model_idx + 1) % len(self.ranked_models)
                    active_model = self.ranked_models[self.current_model_idx]
                    new_model = active_model
                    self.config_mgr.update_gemini(api_key=None, current_model=new_model)
                    if on_failover:
                        on_failover(prev_model, new_model, f"HTTP {e.code}", err_text)
                    attempts += 1
                    time.sleep(1.0)
                    continue
                else:
                    raise RuntimeError(f"Gemini API HTTP {e.code}: {err_text}")

            except Exception as e:
                err_str = str(e).lower()
                is_timeout = (
                    isinstance(e, (TimeoutError, urllib.error.URLError))
                    or "timed out" in err_str
                    or "timeout" in err_str
                    or "remotedisconnected" in err_str
                    or "connection reset" in err_str
                )
                if is_timeout and len(self.ranked_models) > 1:
                    prev_model = model
                    self.current_model_idx = (self.current_model_idx + 1) % len(self.ranked_models)
                    active_model = self.ranked_models[self.current_model_idx]
                    new_model = active_model
                    self.config_mgr.update_gemini(api_key=None, current_model=new_model)
                    if on_failover:
                        on_failover(prev_model, new_model, "Timeout/Network", str(e))
                    attempts += 1
                    time.sleep(1.0)
                    continue
                else:
                    raise RuntimeError(f"Gemini connection error: {e}")

        raise ProviderQuotaExhaustedError("gemini", "Google Gemini", "All available Gemini models in failover chain exhausted due to rate limit or congestion.")


# ---------------------------------------------------------------------------
# 7. LOCAL LLM BRAIN (WSL / Ollama / llama.cpp)
# ---------------------------------------------------------------------------

def clean_local_model_name(name: str) -> str:
    """Strips UI prefixes (💻, Local:) and size suffixes (e.g. ' (1.8 GB)') from a model name."""
    if not name:
        return ""
    cleaned = re.sub(r'^[💻\s]*(?:Local:\s*)?', '', str(name).strip(), flags=re.IGNORECASE).strip()
    cleaned = re.sub(r'\s*\([^)]*\)\s*$', '', cleaned).strip()
    return cleaned


class LocalLLMClient:
    """Client for local LLMs via Ollama with dynamic model discovery, size-adaptive memory, and token streaming."""

    def __init__(self, config_mgr: ConfigManager):
        self.config_mgr = config_mgr
        self.last_stats: dict = {}
        self.local_models_meta: dict = dict(self.config_mgr.get("local_models_meta", {}))

    @property
    def endpoint(self) -> str:
        return self.config_mgr.get("local", {}).get("endpoint", "http://localhost:11434").rstrip("/")

    @property
    def current_model(self) -> str:
        return self.config_mgr.get("local", {}).get("current_model", "")

    def detect_wsl_ollama(self, endpoint: str, log_cb=None) -> dict:
        def log(msg):
            if log_cb:
                log_cb(msg)

        log("[WSL-Detect] Probing endpoint: " + endpoint + "/api/tags ...")
        res = self._check_ollama(endpoint)
        if res["success"]:
            log(f"[WSL-Detect] Connected to Ollama: Found {len(res['models'])} model(s).")
            self._save_success(endpoint, res["models"])
            return res

        log("[WSL-Detect] Probing WSL2 internal network address...")
        wsl_ip = self._get_wsl_ip()
        if wsl_ip:
            wsl_endpoint = f"http://{wsl_ip}:11434"
            log(f"[WSL-Detect] Probing WSL2 IP: {wsl_endpoint}/api/tags ...")
            res_wsl = self._check_ollama(wsl_endpoint)
            if res_wsl["success"]:
                log(f"[WSL-Detect] Connected to Ollama on WSL2 IP ({wsl_ip}).")
                self._save_success(wsl_endpoint, res_wsl["models"])
                return res_wsl

        log("[WSL-Detect] Ollama not responding. Attempting to launch 'ollama serve' in WSL...")
        try:
            subprocess.Popen(
                ["wsl", "-e", "bash", "-c", "nohup ollama serve >/dev/null 2>&1 &"],
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0)
            )
            time.sleep(2.5)
        except Exception as e:
            log(f"[WSL-Detect] WSL launch notice: {e}")

        res = self._check_ollama(endpoint)
        if res["success"]:
            log("[WSL-Detect] Ollama service booted successfully on localhost!")
            self._save_success(endpoint, res["models"])
            return res

        return {
            "success": False,
            "models": [],
            "error": "Could not connect to Ollama. Ensure Ollama is running (ollama serve)."
        }

    def _get_wsl_ip(self) -> str:
        try:
            proc = subprocess.run(
                ["wsl", "hostname", "-I"],
                capture_output=True,
                text=True,
                timeout=4,
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0)
            )
            if proc.returncode == 0:
                ips = proc.stdout.strip().split()
                if ips:
                    return ips[0]
        except Exception:
            pass
        return ""

    def _check_ollama(self, endpoint: str) -> dict:
        url = f"{endpoint.rstrip('/')}/api/tags"
        req = urllib.request.Request(url, headers={"User-Agent": "ALP-Terminal/1.0"})
        try:
            with urllib.request.urlopen(req, timeout=2.5) as r:
                data = json.loads(r.read().decode("utf-8"))
                models = []
                for m in data.get("models", []):
                    name = m.get("name", "")
                    if not name:
                        continue
                    models.append(name)
                    size_bytes = m.get("size", 0)
                    size_gb = round(size_bytes / (1024 ** 3), 1) if size_bytes else 0.0
                    details = m.get("details", {}) or {}
                    param_size = details.get("parameter_size", "")
                    self.local_models_meta[name] = {
                        "name": name,
                        "size": size_bytes,
                        "size_bytes": size_bytes,
                        "size_gb": size_gb,
                        "parameter_size": param_size
                    }
                if self.local_models_meta:
                    self.config_mgr.set("local_models_meta", self.local_models_meta)
                return {"success": True, "models": models, "error": None}
        except Exception as e:
            return {"success": False, "models": [], "error": str(e)}

    def _save_success(self, endpoint: str, models: list[str]):
        cur = self.config_mgr.get("local", {}).get("current_model", "")
        if cur and cur in models:
            chosen_model = cur
        elif models:
            chosen_model = models[0]
        else:
            chosen_model = cur or "qwen2.5:3b"
        self.config_mgr.update_local(endpoint=endpoint, current_model=chosen_model, discovered_models=models)

    def unload_model(self, model_name: str, async_mode: bool = True):
        """Immediately unloads a local model from RAM via Ollama keep_alive: 0."""
        clean_name = clean_local_model_name(model_name)
        if not clean_name:
            return

        def _do_unload():
            try:
                url = f"{self.endpoint}/api/chat"
                payload = {"model": clean_name, "messages": [], "keep_alive": 0}
                req = urllib.request.Request(
                    url,
                    data=json.dumps(payload).encode("utf-8"),
                    headers={"Content-Type": "application/json", "User-Agent": "ALP-Terminal/1.0"},
                    method="POST"
                )
                with urllib.request.urlopen(req, timeout=5) as r:
                    r.read()
            except Exception:
                pass

        if async_mode:
            threading.Thread(target=_do_unload, daemon=True).start()
        else:
            _do_unload()

    def prewarm_model(self, model_name: str, is_idle_fn=None):
        """Pre-warms local model with a tiny request only when user is idle."""
        clean_name = clean_local_model_name(model_name)
        if not clean_name:
            return
        if is_idle_fn and not is_idle_fn():
            return

        def _do_prewarm():
            if is_idle_fn and not is_idle_fn():
                return
            try:
                url = f"{self.endpoint}/api/generate"
                payload = {"model": clean_name, "prompt": "", "keep_alive": -1}
                req = urllib.request.Request(
                    url,
                    data=json.dumps(payload).encode("utf-8"),
                    headers={"Content-Type": "application/json", "User-Agent": "ALP-Terminal/1.0"},
                    method="POST"
                )
                with urllib.request.urlopen(req, timeout=10) as r:
                    r.read()
            except Exception:
                pass

        threading.Thread(target=_do_prewarm, daemon=True).start()

    def generate_content(self, messages: list[dict], system_prompt: str, on_token=None, on_resp=None, tools=None) -> str:
        endpoint = self.endpoint
        raw_model = self.current_model
        if not raw_model:
            p_cfg = self.config_mgr.get_provider("local")
            raw_model = p_cfg.get("selected_model") or p_cfg.get("current_model", "")
            if not raw_model and p_cfg.get("discovered_models"):
                raw_model = p_cfg.get("discovered_models")[0]
            if not raw_model:
                raw_model = "alp-brain:latest"
        model = clean_local_model_name(raw_model)

        meta = self.local_models_meta.get(model, {})
        size_bytes = meta.get("size_bytes") or meta.get("size", 0)
        size_gb = meta.get("size_gb")
        if size_gb is None or size_gb == 0.0:
            if size_bytes:
                size_gb = size_bytes / (1024 ** 3)
            else:
                cfg_meta = self.config_mgr.get("local_models_meta", {}).get(model, {})
                size_bytes = cfg_meta.get("size_bytes") or cfg_meta.get("size", 0)
                size_gb = cfg_meta.get("size_gb", (size_bytes / (1024 ** 3)) if size_bytes else 0.0)

        # Dynamic hardware-adaptive options (preserves deep context on DDR4/DDR5 while preventing CPU freeze on legacy dual-core DDR3):
        local_cfg = self.config_mgr.get_provider("local")
        user_num_ctx = local_cfg.get("num_ctx")
        if user_num_ctx and isinstance(user_num_ctx, int) and user_num_ctx > 0:
            dyn_num_ctx = user_num_ctx
            dyn_keep_alive = "15m" if size_gb > 3.5 else -1
        else:
            try:
                cpu_threads = os.cpu_count() or 4
            except Exception:
                cpu_threads = 4

            if cpu_threads <= 4:
                # Low-power / dual-core legacy CPU (e.g. DDR3): prevent memory thrashing & multi-minute prompt eval
                dyn_num_ctx = 4096
                dyn_keep_alive = -1
            elif cpu_threads <= 8:
                # Mid-tier modern quad/hexa-core (e.g. DDR4)
                dyn_num_ctx = 8192
                dyn_keep_alive = -1 if size_gb <= 3.5 else "15m"
            else:
                # High-end multi-core (e.g. DDR5 / workstations / GPUs): full deep context
                dyn_num_ctx = 32768 if size_gb <= 3.5 else 16384
                dyn_keep_alive = -1 if size_gb <= 3.5 else "15m" 

        ollama_messages = [{"role": "system", "content": system_prompt}]
        for m in messages:
            ollama_messages.append({
                "role": m.get("role", "user"),
                "content": m.get("content", "")
            })

        url = f"{endpoint}/api/chat"
        payload = {
            "model": model,
            "messages": ollama_messages,
            "stream": True,
            "keep_alive": dyn_keep_alive,
            "options": {
                "num_ctx": dyn_num_ctx,
                "temperature": 0.6,
                "top_p": 0.95,
                "top_k": 20,
                "repeat_penalty": 1.05,
                "stop": ["</mcp_tool>", "</tool_call>"]
            }
        }
        if tools:
            payload["tools"] = tools

        data = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(
            url,
            data=data,
            headers={"Content-Type": "application/json", "User-Agent": "ALP-Terminal/1.0"},
            method="POST"
        )
        try:
            resp = urllib.request.urlopen(req, timeout=600)
            if on_resp:
                on_resp(resp)
            try:
                accumulated = []
                for raw_line in resp:
                    line = raw_line.decode("utf-8", errors="ignore").strip()
                    if not line:
                        continue
                    try:
                        chunk = json.loads(line)
                    except json.JSONDecodeError:
                        continue

                    msg_obj = chunk.get("message", {})
                    thinking_tok = msg_obj.get("thinking", "")
                    if thinking_tok:
                        think_wrapped = f"<think>{thinking_tok}</think>"
                        accumulated.append(think_wrapped)
                        if on_token:
                            on_token(think_wrapped)

                    token = msg_obj.get("content", "")
                    if token:
                        accumulated.append(token)
                        if on_token:
                            on_token(token)

                    # Handle native Ollama tool_calls
                    tool_calls = msg_obj.get("tool_calls", [])
                    for tc in tool_calls:
                        fn = tc.get("function", {})
                        fn_name = fn.get("name", "")
                        fn_args = fn.get("arguments", {})
                        if isinstance(fn_args, dict):
                            args_str = json.dumps(fn_args, ensure_ascii=False)
                        else:
                            args_str = str(fn_args)
                        tag_str = f'\n<mcp_tool name="{fn_name}">{args_str}</mcp_tool>\n'
                        accumulated.append(tag_str)
                        if on_token:
                            on_token(tag_str)

                    if chunk.get("done", False):
                        p_tok = chunk.get("prompt_eval_count", 0)
                        e_tok = chunk.get("eval_count", 0)
                        if not e_tok and accumulated:
                            e_tok = max(1, len("".join(accumulated).split()) * 4 // 3)
                        self.last_stats = {
                            "prompt_tokens": p_tok,
                            "eval_tokens": e_tok,
                            "total_tokens": p_tok + e_tok
                        }
                        break

                accumulated_str = "".join(accumulated)
                if accumulated_str.count("<mcp_tool") > accumulated_str.count("</mcp_tool>"):
                    accumulated_str += "</mcp_tool>"
                if accumulated_str.count("<tool_call") > accumulated_str.count("</tool_call>"):
                    accumulated_str += "</tool_call>"
                return accumulated_str
            finally:
                if on_resp:
                    on_resp(None)
                resp.close()

        except urllib.error.HTTPError:
            if tools:
                return self.generate_content(messages, system_prompt, on_token=on_token, on_resp=on_resp, tools=None)
            return self._call_openai_compat(endpoint, model, ollama_messages, on_token=on_token, on_resp=on_resp)
        except Exception as e:
            raise RuntimeError(f"Local LLM error: {e}")

    def _call_openai_compat(self, endpoint: str, model: str, messages: list[dict], on_token=None, on_resp=None) -> str:
        url = f"{endpoint}/v1/chat/completions"
        payload = {
            "model": model,
            "messages": messages,
            "stream": True,
            "temperature": 0.6
        }
        data = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(
            url,
            data=data,
            headers={"Content-Type": "application/json", "User-Agent": "ALP-Terminal/1.0"},
            method="POST"
        )
        try:
            resp = urllib.request.urlopen(req, timeout=600)
            if on_resp:
                on_resp(resp)
            try:
                accumulated = []
                for raw_line in resp:
                    line = raw_line.decode("utf-8", errors="ignore").strip()
                    if not line:
                        continue
                    if line.startswith("data: "):
                        content_str = line[6:].strip()
                        if content_str == "[DONE]":
                            break
                        try:
                            chunk = json.loads(content_str)
                            choices = chunk.get("choices", [])
                            if choices:
                                delta = choices[0].get("delta", {})
                                token = delta.get("content", "")
                                if token:
                                    accumulated.append(token)
                                    if on_token:
                                        on_token(token)
                        except json.JSONDecodeError:
                            continue
                accumulated_str = "".join(accumulated)
                if accumulated_str.count("<mcp_tool") > accumulated_str.count("</mcp_tool>"):
                    accumulated_str += "</mcp_tool>"
                if accumulated_str.count("<tool_call") > accumulated_str.count("</tool_call>"):
                    accumulated_str += "</tool_call>"
                return accumulated_str
            finally:
                if on_resp:
                    on_resp(None)
                resp.close()
        except Exception as e:
            raise RuntimeError(f"Local LLM OpenAI-compat error: {e}")


# ---------------------------------------------------------------------------
# 8. OPENAI-COMPATIBLE MULTI-PROVIDER ENGINE & LLM MANAGER
# ---------------------------------------------------------------------------

def verify_openai_compatible_endpoint(base_url: str, api_key: str, extra_headers: dict = None) -> tuple[bool, str, list[str]]:
    """Tests connection to an OpenAI-compatible endpoint and returns (success, message, discovered_models)."""
    try:
        url = f"{base_url.rstrip('/')}/models"
        headers = {
            "User-Agent": "ALP-Terminal/1.0"
        }
        if api_key:
            headers["Authorization"] = f"Bearer {api_key}"
        if extra_headers:
            headers.update(extra_headers)
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, timeout=12) as resp:
            raw_body = resp.read().decode("utf-8", errors="ignore").strip()
            try:
                data = json.loads(raw_body)
            except json.JSONDecodeError:
                if "models.github.ai" in base_url or "azure.com" in base_url:
                    return False, "Service Retired by GitHub (July 2026). GitHub Models is no longer available.", []
                return False, f"Server returned non-JSON text ({raw_body[:40]})", []
            m_list = [m["id"] for m in data.get("data", []) if "id" in m]
            return True, f"Connected ({len(m_list)} models available)", m_list
    except urllib.error.HTTPError as he:
        return False, f"HTTP {he.code}: {he.reason}", []
    except Exception as e:
        err_msg = str(e)
        if "getaddrinfo failed" in err_msg or "Non-existent domain" in err_msg:
            return False, "DNS Error: Endpoint domain no longer exists or is offline.", []
        return False, f"Error: {err_msg}", []


class OpenAICompatibleClient:
    """Universal client for OpenAI-compatible LLM endpoints:
    - GroqCloud (https://api.groq.com/openai/v1)
    - OpenRouter (https://openrouter.ai/api/v1)
    - Custom OpenAI / DeepSeek / Qwen / Anthropic endpoints
    Includes automatic free-tier model rotation on HTTP 429/503/timeout,
    token extraction, and raises ProviderQuotaExhaustedError when all free models are exhausted.
    """
    def __init__(self, provider_key: str, provider_name: str, config_mgr: ConfigManager, default_models: list[str]):
        self.provider_key = provider_key
        self.provider_name = provider_name
        self.config_mgr = config_mgr
        self.default_models = list(default_models)
        self.last_stats: dict = {}

    @property
    def current_model(self) -> str:
        p_cfg = self.config_mgr.get_provider(self.provider_key)
        sel = p_cfg.get("selected_model", "")
        if sel and not sel.startswith("⚡"):
            return sel
        cur = p_cfg.get("current_model", "")
        if cur and not cur.startswith("⚡"):
            return cur
        candidates = self.get_candidate_models()
        return candidates[0] if candidates else "default"

    def get_candidate_models(self) -> list[str]:
        p_cfg = self.config_mgr.get_provider(self.provider_key)
        all_m = list(p_cfg.get("models", []))
        if not all_m:
            all_m = list(self.default_models)
        discovered = p_cfg.get("discovered_models", [])
        for dm in discovered:
            if dm not in all_m:
                all_m.append(dm)
        real_models = [m for m in all_m if not m.startswith("⚡")]
        if self.provider_key == "groq":
            excluded = ("whisper", "prompt-guard", "safeguard", "orpheus")
            real_models = [m for m in real_models if not any(x in m.lower() for x in excluded)]
            priority = ["openai/gpt-oss-120b", "openai/gpt-oss-20b", "qwen/qwen3.8-27b", "allam-2-7b"]
            real_models = [m for m in priority if m in real_models] + [m for m in real_models if m not in priority]
        return real_models if real_models else ["default"]

    def discover_models(self) -> list[str]:
        p_cfg = self.config_mgr.get_provider(self.provider_key)
        api_key = (p_cfg.get("api_key", "") or p_cfg.get("token", "")).strip()
        base_url = (p_cfg.get("base_url", "") or p_cfg.get("endpoint", "")).strip().rstrip("/")
        if not base_url:
            raise ValueError(f"{self.provider_name} Base URL is not configured.")

        extra_headers = {}
        if self.provider_key == "openrouter":
            extra_headers["HTTP-Referer"] = "https://github.com/alp"
            extra_headers["X-Title"] = "ALP Agentic Terminal"

        success, msg, models = verify_openai_compatible_endpoint(base_url, api_key, extra_headers)
        if not success:
            raise RuntimeError(msg)

        if self.provider_key == "openrouter":
            free_m = [m for m in models if ":free" in m.lower()]
            if free_m:
                models = free_m
        elif self.provider_key == "groq":
            excluded = ("whisper", "prompt-guard", "safeguard", "orpheus")
            models = [m for m in models if not any(x in m.lower() for x in excluded)]
            priority = ["openai/gpt-oss-120b", "openai/gpt-oss-20b", "qwen/qwen3.8-27b", "allam-2-7b"]
            models = [m for m in priority if m in models] + [m for m in models if m not in priority]

        if models:
            self.config_mgr.update_provider(self.provider_key, discovered_models=models)
        return models

    def generate_content(self, history: list[dict], system_prompt: str, on_failover=None, on_resp=None, on_token=None, tools=None, max_tokens: int = 16384, should_stop=None) -> tuple[str, str]:
        p_cfg = self.config_mgr.get_provider(self.provider_key)
        api_key = (p_cfg.get("api_key", "") or p_cfg.get("token", "")).strip()
        base_url = (p_cfg.get("base_url", "") or p_cfg.get("endpoint", "")).strip().rstrip("/")
        if not base_url:
            raise ValueError(f"{self.provider_name} Base URL is not configured.")
        if not api_key and self.provider_key != "custom":
            raise ValueError(f"{self.provider_name} API Key / Token is not configured. Please paste it in Settings.")

        candidate_models = self.get_candidate_models()
        sel = p_cfg.get("selected_model", "")
        if sel and not sel.startswith("⚡") and sel in candidate_models:
            active_list = [sel] + [m for m in candidate_models if m != sel]
        else:
            cur = p_cfg.get("current_model", "")
            if cur in candidate_models:
                cur_idx = candidate_models.index(cur)
                active_list = candidate_models[cur_idx:] + candidate_models[:cur_idx]
            else:
                active_list = list(candidate_models)

        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})

        raw_turns = []
        for turn in history:
            t_role = turn.get("role", "user")
            if t_role in ("user", "tool", "cmd"):
                role = "user"
            elif t_role == "system":
                role = "system"
            else:
                role = "assistant"
            content = turn.get("content")
            if content is None:
                content = turn.get("text", "")
            content_str = str(content).strip()
            if not content_str:
                continue
            raw_turns.append({"role": role, "content": content_str})

        # CRITICAL: Merge consecutive messages with the same role to prevent OpenRouter HTTP 400
        merged_turns = []
        for turn in raw_turns:
            if merged_turns and merged_turns[-1]["role"] == turn["role"]:
                merged_turns[-1]["content"] += "\n\n" + turn["content"]
            else:
                merged_turns.append(dict(turn))

        # Ensure that after system prompt, the first turn is user
        if merged_turns and merged_turns[0]["role"] != "user":
            merged_turns.insert(0, {"role": "user", "content": "Hello"})

        # Ensure the last turn is user
        if merged_turns and merged_turns[-1]["role"] != "user":
            merged_turns.append({"role": "user", "content": "Please proceed with the next step or summarize."})

        messages.extend(merged_turns)

        headers = {
            "Content-Type": "application/json",
            "User-Agent": "ALP-Terminal/1.0"
        }
        if api_key:
            headers["Authorization"] = f"Bearer {api_key}"
        if self.provider_key == "openrouter":
            headers["HTTP-Referer"] = "https://github.com/alp"
            headers["X-Title"] = "ALP Agentic Terminal"

        url = f"{base_url}/chat/completions"

        for idx, model in enumerate(active_list):
            payload = {
                "model": model,
                "messages": messages,
                "temperature": 0.6,
                "max_tokens": int(max_tokens or 16384),
                "stream": bool(on_token)
            }
            if tools:
                payload["tools"] = tools

            req_data = json.dumps(payload).encode("utf-8")
            req = urllib.request.Request(url, data=req_data, headers=headers, method="POST")

            try:
                resp = urllib.request.urlopen(req, timeout=75)
                if on_resp:
                    on_resp(resp)
                try:
                    if on_token:
                        accumulated = []
                        tool_call_chunks = []
                        for raw_line in resp:
                            if should_stop and should_stop():
                                break
                            line = raw_line.decode("utf-8", errors="ignore").strip()
                            if not line or not line.startswith("data: "):
                                continue
                            data_str = line[6:].strip()
                            if data_str == "[DONE]":
                                break
                            try:
                                chunk = json.loads(data_str)
                            except json.JSONDecodeError:
                                continue
                            choices = chunk.get("choices", [])
                            if not choices:
                                continue
                            delta = choices[0].get("delta", {})
                            content = delta.get("content", "")
                            if content:
                                accumulated.append(content)
                                if should_stop and should_stop():
                                    break
                                on_token(content)
                                # Automatic repetition-loop circuit breaker (stops runaway hallucination tables)
                                if len(accumulated) > 40 and len(accumulated) % 12 == 0:
                                    tail = "".join(accumulated[-140:])
                                    if len(tail) >= 360:
                                        seg = tail[-70:]
                                        if tail.count(seg) >= 3:
                                            accumulated.append("\n\n[Stopped: repetition loop detected]")
                                            on_token("\n\n[Stopped: repetition loop detected]")
                                            break
                            if "tool_calls" in delta:
                                tool_call_chunks.extend(delta["tool_calls"])
                            if "usage" in chunk and chunk["usage"]:
                                u = chunk["usage"]
                                self.last_stats = {
                                    "prompt_tokens": u.get("prompt_tokens", 0),
                                    "eval_tokens": u.get("completion_tokens", 0),
                                    "total_tokens": u.get("total_tokens", 0)
                                }

                        final_text = "".join(accumulated).strip()
                        if tool_call_chunks:
                            # Group tool call chunks by index (OpenAI/OpenRouter streaming specification)
                            tool_calls_by_idx = {}
                            for tc in tool_call_chunks:
                                idx = tc.get("index", 0)
                                if idx not in tool_calls_by_idx:
                                    tool_calls_by_idx[idx] = {"name": "", "arguments": ""}
                                fn = tc.get("function", {})
                                f_name = fn.get("name")
                                if f_name:
                                    tool_calls_by_idx[idx]["name"] = f_name
                                f_args = fn.get("arguments")
                                if f_args:
                                    tool_calls_by_idx[idx]["arguments"] += f_args

                            for idx in sorted(tool_calls_by_idx.keys()):
                                tc_data = tool_calls_by_idx[idx]
                                fname = tc_data["name"]
                                fargs = tc_data["arguments"]
                                if fname and f'<mcp_tool name="{fname}"' not in final_text:
                                    tag = f'\n<mcp_tool name="{fname}">{fargs}</mcp_tool>\n'
                                    final_text += tag
                                    if on_token:
                                        on_token(tag)

                        # If streaming produced 0 tokens, attempt non-streaming fallback before giving up
                        if not final_text:
                            try:
                                payload_sync = dict(payload)
                                payload_sync["stream"] = False
                                req_sync_data = json.dumps(payload_sync).encode("utf-8")
                                req_sync = urllib.request.Request(url, data=req_sync_data, headers=headers, method="POST")
                                with urllib.request.urlopen(req_sync, timeout=30) as s_resp:
                                    s_json = json.loads(s_resp.read().decode("utf-8"))
                                    s_choices = s_json.get("choices", [])
                                    if s_choices:
                                        msg_obj = s_choices[0].get("message", {})
                                        final_text = (msg_obj.get("content") or "").strip()
                                        if "tool_calls" in msg_obj:
                                            for tc in msg_obj["tool_calls"]:
                                                fn = tc.get("function", {})
                                                fname = fn.get("name", "")
                                                fargs = fn.get("arguments", "{}")
                                                if fname:
                                                    tag = f'\n<mcp_tool name="{fname}">{fargs}</mcp_tool>\n'
                                                    final_text += tag
                                        if final_text and on_token:
                                            on_token(final_text)
                            except Exception:
                                pass

                        # If model produced 0 tokens, failover to next model in candidate chain!
                        if not final_text and idx + 1 < len(active_list):
                            prev_m = model
                            next_m = active_list[idx + 1]
                            if on_failover:
                                on_failover(prev_m, next_m, "Empty generation", "Model produced 0 output tokens")
                            time.sleep(0.5)
                            continue

                        if final_text.count("<mcp_tool") > final_text.count("</mcp_tool>"):
                            final_text += "</mcp_tool>"
                        if final_text.count("<tool_call") > final_text.count("</tool_call>"):
                            final_text += "</tool_call>"
                        if not self.last_stats.get("eval_tokens"):
                            p_cnt = sum(len(m["content"].split()) for m in messages) * 4 // 3
                            e_cnt = max(1, len(final_text.split()) * 4 // 3)
                            self.last_stats = {"prompt_tokens": p_cnt, "eval_tokens": e_cnt, "total_tokens": p_cnt + e_cnt}
                        return final_text, model
                    else:
                        raw_body = resp.read().decode("utf-8")
                        res_json = json.loads(raw_body)
                        u = res_json.get("usage", {})
                        self.last_stats = {
                            "prompt_tokens": u.get("prompt_tokens", 0),
                            "eval_tokens": u.get("completion_tokens", 0),
                            "total_tokens": u.get("total_tokens", 0)
                        }
                        choices = res_json.get("choices", [])
                        if choices:
                            msg_obj = choices[0].get("message", {})
                            content = msg_obj.get("content", "")
                            tool_calls = msg_obj.get("tool_calls", [])
                            if tool_calls:
                                for tc in tool_calls:
                                    fn = tc.get("function", {})
                                    content += f'\n<mcp_tool name="{fn.get("name")}">{fn.get("arguments", "{}")}</mcp_tool>\n'
                            return content, model
                        return "[Empty response from API]", model
                finally:
                    if on_resp:
                        on_resp(None)
                    resp.close()

            except urllib.error.HTTPError as e:
                err_body = e.read().decode("utf-8", errors="ignore")
                if e.code in (429, 402, 500, 502, 503, 504) and idx + 1 < len(active_list):
                    prev_m = model
                    next_m = active_list[idx + 1]
                    if on_failover:
                        on_failover(prev_m, next_m, f"HTTP {e.code}", err_body)
                    time.sleep(1.0)
                    continue
                elif e.code in (429, 402):
                    raise ProviderQuotaExhaustedError(
                        self.provider_key,
                        self.provider_name,
                        f"HTTP {e.code}: Rate Limit / Quota Exhausted ({err_body[:120]})"
                    )
                else:
                    raise RuntimeError(f"{self.provider_name} API HTTP {e.code}: {err_body[:200]}")

            except Exception as e:
                err_str = str(e).lower()
                is_timeout = (
                    isinstance(e, (TimeoutError, urllib.error.URLError))
                    or "timed out" in err_str
                    or "timeout" in err_str
                    or "connection reset" in err_str
                )
                if is_timeout and idx + 1 < len(active_list):
                    prev_m = model
                    next_m = active_list[idx + 1]
                    if on_failover:
                        on_failover(prev_m, next_m, "Timeout", str(e))
                    time.sleep(1.0)
                    continue
                elif is_timeout:
                    raise ProviderQuotaExhaustedError(
                        self.provider_key,
                        self.provider_name,
                        f"Timeout / Provider unresponsive ({e})"
                    )
                else:
                    raise RuntimeError(f"{self.provider_name} error: {e}")

        raise ProviderQuotaExhaustedError(self.provider_key, self.provider_name, "All models in failover chain exhausted.")


class LLMManager:
    """Coordinates multi-provider LLM clients, free model rotation, and execution."""
    def __init__(self, config_mgr: ConfigManager):
        self.config_mgr = config_mgr
        self.gemini_client = GeminiClient(config_mgr)
        self.local_client = LocalLLMClient(config_mgr)
        self.groq_client = OpenAICompatibleClient("groq", "GroqCloud", config_mgr, [
            "⚡ Auto (Groq Free Rotation)",
            "qwen/qwen3.8-27b",
            "openai/gpt-oss-120b",
            "openai/gpt-oss-20b",
            "allam-2-7b"
        ])
        self.openrouter_client = OpenAICompatibleClient("openrouter", "OpenRouter", config_mgr, [
            "⚡ Auto (OpenRouter :free Rotation)",
            "cohere/north-mini-code:free",
            "dots-studio/dots-3-note-preview:free",
            "google/gemma-4-31b-it:free"
        ])
        self.custom_client = OpenAICompatibleClient("custom", "Custom API", config_mgr, [
            "deepseek-chat",
            "deepseek-reasoner",
            "claude-3-5-sonnet-latest",
            "qwen-max"
        ])
        self.colab_client = OpenAICompatibleClient("colab", "Colab GPU", config_mgr, [
            "hf.co/netizen4-bit/Chat-bit-1.7B-Quant:Q8_0",
            "hf.co/netizen4-bit/Chat-bit-1.7B-Quant:Q4_K_M"
        ])
        self.clients = {
            "gemini": self.gemini_client,
            "groq": self.groq_client,
            "openrouter": self.openrouter_client,
            "custom": self.custom_client,
            "local": self.local_client,
            "colab": self.colab_client
        }

    def get_client(self, provider_key: str):
        return self.clients.get(provider_key, self.gemini_client)


# ---------------------------------------------------------------------------
# 8. MCP JSON-RPC 2.0 BRIDGE & MANAGER (FastMCP Compatible)
# ---------------------------------------------------------------------------

class MCPClientProcess:
    """Manages an active MCP process with JSON-RPC 2.0 communication over STDIO."""

    def __init__(self, name: str, command: str, args: list[str], cwd: Path, env: dict | None = None):
        self.name = name
        self.command = command
        self.args = args
        self.cwd = cwd
        self.extra_env = env or {}
        self.process: subprocess.Popen | None = None
        self.out_queue: queue.Queue = queue.Queue()
        self.stderr_lines: list[str] = []
        self.tools: list[dict] = []
        self._req_id = 0
        self._lock = threading.Lock()
        self.is_alive = False

    def start(self, timeout: float = 15.0) -> bool:
        cmd_list = [self.command] + self.args
        if getattr(sys, "frozen", False) and (cmd_list[0] == sys.executable or "ALP.exe" in cmd_list[0]):
            cmd_list[0] = get_python_executable()

        env = get_clean_subproc_env()
        if self.extra_env:
            env.update({str(k): str(v) for k, v in self.extra_env.items()})

        # Resolve exact binary path so Windows CreateProcessW executes .CMD / .BAT files (e.g. npx, uvx)
        resolved_cmd = shutil.which(cmd_list[0], path=env.get("PATH")) or shutil.which(cmd_list[0])
        if not resolved_cmd:
            py_scripts = Path(get_python_executable()).parent / "Scripts"
            candidate = py_scripts / f"{cmd_list[0]}.exe"
            if candidate.exists():
                resolved_cmd = str(candidate)
            elif env.get("APPDATA"):
                py_ver = f"Python{sys.version_info.major}{sys.version_info.minor}"
                user_cand = Path(env["APPDATA"]) / "Python" / py_ver / "Scripts" / f"{cmd_list[0]}.exe"
                if user_cand.exists():
                    resolved_cmd = str(user_cand)
        cmd_list[0] = resolved_cmd or cmd_list[0]

        try:
            self.process = subprocess.Popen(
                cmd_list,
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                encoding="utf-8",
                errors="replace",
                cwd=str(self.cwd),
                bufsize=1,
                env=env,
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0)
            )
            self.is_alive = True

            threading.Thread(target=self._stdout_reader, daemon=True).start()
            threading.Thread(target=self._stderr_reader, daemon=True).start()

            # Fast startup pulse check (give the process 0.15s to catch immediate crashes)
            time.sleep(0.15)
            if self.process.poll() is not None:
                err_msg = "\n".join(self.stderr_lines) or f"Process exited immediately with code {self.process.returncode}"
                print(f"[MCPProcess:{self.name}] Boot failure: {err_msg}")
                self.terminate()
                return False

            init_res = self._send_request(
                "initialize",
                {
                    "protocolVersion": "2024-11-05",
                    "capabilities": {},
                    "clientInfo": {"name": "Alp", "version": "1.0.0"}
                },
                timeout=timeout
            )
            if not init_res:
                self.terminate()
                return False

            self._send_notification("notifications/initialized", {})

            tools_res = self._send_request("tools/list", {}, timeout=timeout)
            if tools_res and "tools" in tools_res:
                self.tools = tools_res["tools"]
            return True

        except Exception as e:
            print(f"[MCPProcess:{self.name}] Initialization error: {e}")
            self.terminate()
            return False

    def _stdout_reader(self):
        try:
            for line in self.process.stdout:
                line_str = line.strip()
                if not line_str:
                    continue
                try:
                    parsed = json.loads(line_str)
                    self.out_queue.put(parsed)
                except json.JSONDecodeError:
                    pass
        except Exception:
            pass
        finally:
            self.is_alive = False

    def _stderr_reader(self):
        try:
            for line in self.process.stderr:
                line_str = line.strip()
                if line_str:
                    self.stderr_lines.append(line_str)
                    if len(self.stderr_lines) > 25:
                        self.stderr_lines.pop(0)
                    if "error" in line_str.lower() or "exception" in line_str.lower():
                        print(f"[MCP:{self.name}:stderr] {line_str}")
        except Exception:
            pass

    def _next_id(self) -> int:
        with self._lock:
            self._req_id += 1
            return self._req_id

    def _send_request(self, method: str, params: dict, timeout: float = 25.0) -> dict | None:
        if not self.process or self.process.poll() is not None:
            return None
        req_id = self._next_id()
        payload = {
            "jsonrpc": "2.0",
            "id": req_id,
            "method": method,
            "params": params
        }
        msg = json.dumps(payload) + "\n"
        try:
            self.process.stdin.write(msg)
            self.process.stdin.flush()
        except Exception as e:
            print(f"[MCPProcess:{self.name}] Write error: {e}")
            return None

        end_time = time.time() + timeout
        buffered = []
        while time.time() < end_time:
            if self.process and self.process.poll() is not None and self.out_queue.empty():
                break
            try:
                item = self.out_queue.get(timeout=0.1)
                if isinstance(item, dict) and item.get("id") == req_id:
                    for b in buffered:
                        self.out_queue.put(b)
                    if "error" in item:
                        raise RuntimeError(item["error"].get("message", "Unknown MCP error"))
                    return item.get("result", {})
                else:
                    buffered.append(item)
            except queue.Empty:
                continue

        for b in buffered:
            self.out_queue.put(b)
        return None

    def _send_notification(self, method: str, params: dict = None):
        if not self.process or self.process.poll() is not None:
            return
        payload = {
            "jsonrpc": "2.0",
            "method": method,
            "params": params or {}
        }
        try:
            self.process.stdin.write(json.dumps(payload) + "\n")
            self.process.stdin.flush()
        except Exception:
            pass

    def call_tool(self, tool_name: str, arguments: dict, timeout: float = 60.0) -> str:
        if timeout == 60.0 and any(kw in tool_name.lower() for kw in ("google_maps", "browser", "playwright", "crawl", "find_distributors", "enrich")):
            timeout = 240.0
        if isinstance(arguments, dict) and hasattr(self, "tools") and self.tools:
            for t in self.tools:
                if t.get("name") == tool_name:
                    schema = t.get("inputSchema", {})
                    props = schema.get("properties", {})
                    req = set(schema.get("required", []))
                    if isinstance(props, dict) and props:
                        arguments = {
                            k: v for k, v in arguments.items()
                            if k in props and not ((v is None or v == "null") and k not in req)
                        }
                    break

        try:
            res = self._send_request(
                "tools/call",
                {"name": tool_name, "arguments": arguments},
                timeout=timeout
            )
        except Exception as e:
            err_detail = str(e)
            if self.stderr_lines:
                recent_err = [l for l in self.stderr_lines[-5:] if any(k in l.lower() for k in ("error", "exception", "failed", "not found"))]
                if recent_err:
                    err_detail += f" — {'; '.join(recent_err[-2:])}"
            return f"[MCP Error calling '{tool_name}': {err_detail}]"

        if not res:
            err_detail = f"[MCP Error: No response or timeout calling tool '{tool_name}']"
            if self.stderr_lines:
                recent_err = [l for l in self.stderr_lines[-5:] if any(k in l.lower() for k in ("error", "exception", "failed", "not found"))]
                if recent_err:
                    err_detail += f"\n[Upstream Stderr]: {'; '.join(recent_err[-2:])}"
            return err_detail

        contents = res.get("content", [])
        out_texts = []
        for c in contents:
            if isinstance(c, dict):
                if c.get("type") == "text":
                    out_texts.append(c.get("text", ""))
                else:
                    out_texts.append(json.dumps(c))
            else:
                out_texts.append(str(c))

        res_text = "\n".join(out_texts) if out_texts else json.dumps(res)
        is_err = res.get("isError", False) or "error executing tool" in res_text.lower()
        if is_err and self.stderr_lines:
            recent_exceptions = [
                line for line in self.stderr_lines[-8:]
                if any(k in line.lower() for k in ("error", "exception", "failed", "not found", "invalid", "unavailable"))
            ]
            if recent_exceptions:
                clean_err_detail = " | ".join(recent_exceptions[-2:])
                if clean_err_detail not in res_text:
                    res_text += f"\n[Upstream Detail]: {clean_err_detail}"

        return res_text

    def terminate(self):
        self.is_alive = False
        if self.process:
            try:
                self.process.terminate()
                self.process.wait(timeout=1.5)
            except Exception:
                try:
                    self.process.kill()
                except Exception:
                    pass
            self.process = None


def is_mcp_server_file(file_path: Path | str) -> bool:
    """Inspects a Python file to verify if it contains genuine MCP server code.

    Only registers a .py file as an MCP Server if it actually contains:
    - 'FastMCP'
    - 'mcp.server'
    - 'Server('
    - 'stdio_server'

    Helper modules (e.g., lead_hunter.py, run_search.py) or standalone CLI scripts
    (e.g., agent.py) that do not contain these MCP server indicators are rejected.
    """
    try:
        p = Path(file_path).resolve()
        if not p.is_file() or p.suffix.lower() != ".py":
            return False

        try:
            content = p.read_text(encoding="utf-8", errors="ignore")
        except Exception:
            with open(p, "r", encoding="utf-8", errors="ignore") as f:
                content = f.read()

        indicators = ["FastMCP", "mcp.server", "Server(", "stdio_server"]
        return any(ind in content for ind in indicators)
    except Exception:
        return False


def compute_quant_analytics(rows: list[dict], all_cols: list[str]) -> str:
    """Pure-Python 4-Pillar Quantitative Calculus Engine.
    Computes financial time-series metrics, economic concentration (HHI),
    econometric elasticity (QME), and Pareto concentration without external libraries.
    """
    if not rows or len(rows) < 3:
        return ""

    def _to_float(val):
        if val is None or isinstance(val, bool):
            return None
        if isinstance(val, (int, float)):
            if math.isnan(val) or math.isinf(val):
                return None
            return float(val)
        if isinstance(val, str):
            clean = val.replace("$", "").replace("%", "").replace(",", "").strip()
            if not clean:
                return None
            try:
                f = float(clean)
                if math.isnan(f) or math.isinf(f):
                    return None
                return f
            except (ValueError, TypeError):
                return None
        return None

    # Detect numeric columns and label column
    cols = list(all_cols) if all_cols else []
    for r in rows[:20]:
        for k in r.keys():
            if k not in cols:
                cols.append(k)

    numeric_cols = []
    for c in cols:
        valid_cnt = sum(1 for r in rows if _to_float(r.get(c)) is not None)
        if valid_cnt >= 3:
            numeric_cols.append(c)

    if not numeric_cols:
        return ""

    # Label column detection
    label_prio = ("date", "datetime", "timestamp", "period", "ticker", "symbol", "name", "sector", "industry", "company", "category")
    label_col = None
    for lp in label_prio:
        for c in cols:
            if c.lower() == lp or c.lower().startswith(lp):
                label_col = c
                break
        if label_col:
            break

    if not label_col:
        for c in cols:
            if c not in numeric_cols:
                label_col = c
                break
    if not label_col:
        label_col = "Item"

    output_lines = []

    # -------------------------------------------------------------
    # PILLAR 1: Quantitative Finance (Time-Series / Price / Value / Macro Series)
    # -------------------------------------------------------------
    series_col = None
    try:
        series_candidates = ("close", "adj close", "price", "value", "last", "current", "rate", "index", "nav", "level")
        for sc in series_candidates:
            for c in numeric_cols:
                if c.lower() == sc or sc in c.lower():
                    series_col = c
                    break
            if series_col:
                break

        if not series_col and any(d_kw in label_col.lower() for d_kw in ("date", "time", "period")):
            series_col = numeric_cols[0]

        is_time_series = any(d_kw in label_col.lower() for d_kw in ("date", "time", "period", "year", "month", "day", "timestamp")) or (
            series_col and any(sc in series_col.lower() for sc in ("close", "adj close", "price", "nav", "rate", "index", "level"))
        )

        if series_col and is_time_series:
            paired_series = []
            for i, r in enumerate(rows):
                f_val = _to_float(r.get(series_col))
                if f_val is not None:
                    lbl = str(r.get(label_col, i))
                    paired_series.append((lbl, f_val))

            if len(paired_series) >= 3:
                # Chronological order check: if newest-first (descending date strings), reverse
                if len(paired_series) >= 2 and any(d_kw in label_col.lower() for d_kw in ("date", "time", "period")):
                    if str(paired_series[0][0]) > str(paired_series[-1][0]):
                        paired_series.reverse()

                P = [v for _, v in paired_series]
                n = len(P)
                P_1 = P[0]
                P_n = P[-1]

                # Total Return (%)
                ret = ((P_n - P_1) / abs(P_1) * 100.0) if P_1 != 0 else 0.0

                # Period Returns
                returns = []
                for t in range(1, n):
                    prev = P[t-1]
                    if prev != 0:
                        returns.append((P[t] - prev) / abs(prev))

                ann_factor = 252 if n > 35 else 12
                ann_vol = 0.0
                sharpe = 0.0
                sortino = 0.0
                var95 = 0.0

                if len(returns) >= 2:
                    mean_r = statistics.mean(returns)
                    std_r = statistics.stdev(returns)
                    ann_vol = std_r * math.sqrt(ann_factor) * 100.0

                    if std_r > 0:
                        sharpe = (mean_r / std_r) * math.sqrt(ann_factor)
                        var95 = (mean_r - 1.645 * std_r) * 100.0

                    neg_returns = [r for r in returns if r < 0]
                    if neg_returns:
                        downside_dev = math.sqrt(sum(r**2 for r in neg_returns) / len(returns))
                        if downside_dev > 0:
                            sortino = (mean_r / downside_dev) * math.sqrt(ann_factor)

                # Maximum Drawdown (%)
                mdd = 0.0
                peak = P[0]
                for p_val in P:
                    if p_val > peak:
                        peak = p_val
                    if peak > 0:
                        dd = ((p_val - peak) / peak) * 100.0
                        if dd < mdd:
                            mdd = dd

                # OLS Linear Trend Slope & R²
                t_vals = list(range(1, n + 1))
                mean_t = (n + 1) / 2.0
                mean_P = sum(P) / n
                ss_tt = sum((t - mean_t)**2 for t in t_vals)
                sp_tP = sum((t - mean_t) * (p - mean_P) for t, p in zip(t_vals, P))
                ss_tot = sum((p - mean_P)**2 for p in P)

                slope = (sp_tP / ss_tt) if ss_tt > 0 else 0.0
                r2 = ((sp_tP**2) / (ss_tt * ss_tot)) if (ss_tt > 0 and ss_tot > 0) else 0.0

                if r2 >= 0.60:
                    regime = "STRONG_UPTREND" if slope > 0 else "STRONG_DOWNTREND"
                elif r2 >= 0.25:
                    regime = "MODEST_UPTREND" if slope > 0 else "MODEST_DOWNTREND"
                else:
                    regime = "MEAN_REVERTING_SIDEWAYS"

                output_lines.append(
                    f"[QUANT FINANCE: N={n} | Start={P_1:.2f} | Latest={P_n:.2f} | Return={ret:+.2f}% | "
                    f"Ann_Vol={ann_vol:.2f}% | Sharpe={sharpe:.2f} | Sortino={sortino:.2f} | "
                    f"Max_Drawdown={mdd:.2f}% | VaR_95={var95:.2f}% | OLS_Trend={regime} (R²={r2:.2f})]"
                )
    except Exception:
        pass

    # -------------------------------------------------------------
    # PILLAR 2: Quantitative Economics & Market Structure (HHI, Outliers, Rankings)
    # -------------------------------------------------------------
    try:
        econ_col = series_col if series_col else numeric_cols[0]
        labeled_vals = []
        for i, r in enumerate(rows):
            fv = _to_float(r.get(econ_col))
            if fv is not None:
                lbl = str(r.get(label_col, f"Row_{i}"))[:20]
                labeled_vals.append((lbl, fv))

        if len(labeled_vals) >= 3:
            vals = [v for _, v in labeled_vals]
            mean_v = statistics.mean(vals)
            med_v = statistics.median(vals)
            std_v = statistics.stdev(vals) if len(vals) >= 2 else 0.0

            # Rank rows
            sorted_by_val = sorted(labeled_vals, key=lambda x: x[1], reverse=True)
            top3 = ", ".join(f"{lbl}({v:.2f})" for lbl, v in sorted_by_val[:3])
            bot3 = ", ".join(f"{lbl}({v:.2f})" for lbl, v in sorted_by_val[-3:])

            # Z-score outliers (|z| >= 1.96)
            outliers = []
            if std_v > 0:
                for lbl, v in sorted_by_val:
                    z = (v - mean_v) / std_v
                    if abs(z) >= 1.96:
                        outliers.append(f"{lbl}(z={z:+.1f})")
            outliers_str = ", ".join(outliers[:3]) if outliers else "None"

            # HHI
            if all(v > 0 for v in vals) and len(vals) >= 3:
                tot_val = sum(vals)
                if tot_val > 0:
                    hhi = sum(((v / tot_val) * 100.0)**2 for v in vals)
                    if hhi < 1500:
                        hhi_label = "COMPETITIVE"
                    elif hhi <= 2500:
                        hhi_label = "MODERATE_CONCENTRATION"
                    else:
                        hhi_label = "HIGH_CONCENTRATION_OLIGOPOLY"
                    hhi_str = f"{hhi:.0f} ({hhi_label})"
                else:
                    hhi_str = "N/A"
            else:
                hhi_str = "N/A"

            output_lines.append(
                f"[ECON & STRUCTURE: Mean={mean_v:.2f} | Median={med_v:.2f} | Std={std_v:.2f} | "
                f"HHI={hhi_str} | Top_3={top3} | Bottom_3={bot3} | Outliers_95%={outliers_str}]"
            )
    except Exception:
        pass

    # -------------------------------------------------------------
    # PILLAR 3 & 4: QME Elasticity & Sales/Marketing Analytics (Multi-Variable, Correlation, Pareto)
    # -------------------------------------------------------------
    try:
        if len(numeric_cols) >= 2:
            x_col = None
            y_col = None
            x_hints = ("price", "cost", "spend", "ad_spend", "cpc", "fee", "rate", "risk", "beta", "open", "high", "low")
            y_hints = ("volume", "vol", "revenue", "sales", "units", "conversions", "clicks", "return", "profit", "shares", "close")

            for c in numeric_cols:
                c_low = c.lower()
                if not x_col and any(h in c_low for h in x_hints):
                    x_col = c
                elif not y_col and any(h in c_low for h in y_hints):
                    y_col = c

            if not x_col or not y_col or x_col == y_col:
                x_col = numeric_cols[0]
                y_col = numeric_cols[1]

            paired_xy = []
            for r in rows:
                vx = _to_float(r.get(x_col))
                vy = _to_float(r.get(y_col))
                if vx is not None and vy is not None:
                    paired_xy.append((vx, vy))

            if len(paired_xy) >= 4:
                n_xy = len(paired_xy)
                xs = [p[0] for p in paired_xy]
                ys = [p[1] for p in paired_xy]

                mx = statistics.mean(xs)
                my = statistics.mean(ys)
                sx = statistics.stdev(xs)
                sy = statistics.stdev(ys)

                if sx > 0 and sy > 0:
                    cov = sum((x - mx) * (y - my) for x, y in paired_xy) / (n_xy - 1)
                    r_corr = max(-1.0, min(1.0, cov / (sx * sy)))
                    r2_corr = r_corr ** 2

                    # Empirical Elasticity: slope * (x_bar / y_bar)
                    slope_yx = cov / (sx ** 2)
                    if my != 0:
                        elasticity = slope_yx * (mx / my)
                        el_label = "ELASTIC (|ε|>1)" if abs(elasticity) > 1.0 else "INELASTIC (|ε|<1)"
                        el_str = f"{elasticity:+.2f} ({el_label})"
                    else:
                        el_str = "N/A"

                    # Pareto 80/20 on positive Y
                    pos_y = [v for v in ys if v > 0]
                    if pos_y:
                        tot_y = sum(pos_y)
                        sorted_y = sorted(pos_y, reverse=True)
                        top_20_count = max(1, int(math.ceil(len(pos_y) * 0.2)))
                        pareto_share = (sum(sorted_y[:top_20_count]) / tot_y) * 100.0
                        pareto_str = f"{pareto_share:.1f}%"
                    else:
                        pareto_str = "N/A"

                    output_lines.append(
                        f"[QME & SALES ANALYTICS: Corr({x_col},{y_col})={r_corr:+.2f} (R²={r2_corr:.2f}) | "
                        f"Elasticity(ε)={el_str} | Top_20%_Share={pareto_str}]"
                    )
    except Exception:
        pass

    return "\n".join(output_lines)


def compress_mcp_tool_output(tool_name: str, raw_output: str) -> str:
    """Intercepts massive raw JSON payloads from MCP tools (especially yfinance, lead gen, jobs)
    and converts them into compact, high-signal Markdown or pruned JSON before feeding to the LLM.
    """
    if not isinstance(raw_output, str) or len(raw_output) < 120:
        return raw_output

    try:
        data = json.loads(raw_output)
    except Exception:
        # Check if wrapped in standard MCP [{ "type": "text", "text": "..." }]
        try:
            m = re.search(r'\[\s*\{\s*"type"\s*:\s*"text"\s*,\s*"text"\s*:\s*"(.*)"\s*\}\s*\]', raw_output, re.DOTALL)
            if m:
                unquoted = json.loads(f'"{m.group(1)}"')
                data = json.loads(unquoted)
            else:
                return raw_output
        except Exception:
            return raw_output

    BLOAT_KEYS = {
        "companyofficers", "uuid", "messageboardid", "gmtoffsetmilliseconds",
        "maxage", "governanceepochdate", "compensationasofepochdate"
    }

    def prune_noise(obj):
        if isinstance(obj, dict):
            cleaned = {}
            has_short = bool(obj.get("shortBusinessSummary"))
            for k, v in obj.items():
                k_lower = str(k).lower()
                if k_lower in BLOAT_KEYS:
                    continue
                if k == "longBusinessSummary":
                    if has_short:
                        continue
                    if isinstance(v, str) and len(v) > 300:
                        v = v[:300] + "..."
                pv = prune_noise(v)
                PROTECTED_CONTACT_KEYS = {"whatsapp", "email", "phone", "linkedin", "facebook", "instagram", "tiktok", "social_profiles", "direct_emails"}
                if pv not in (None, "", [], {}, "N/A", "None", "null", "NULL") or k_lower in PROTECTED_CONTACT_KEYS:
                    cleaned[k] = pv if pv is not None else ""
            return cleaned
        elif isinstance(obj, list):
            cleaned = [prune_noise(item) for item in obj]
            return [it for it in cleaned if it not in (None, "", [], {}, "N/A", "None", "null", "NULL")]
        elif isinstance(obj, float):
            return round(obj, 2)
        return obj

    cleaned_data = prune_noise(data)

    # Check for Tabular / Time-Series structure
    rows = None
    list_key_used = None

    if isinstance(cleaned_data, list) and cleaned_data and all(isinstance(x, dict) for x in cleaned_data):
        rows = cleaned_data
    elif isinstance(cleaned_data, dict):
        if cleaned_data and all(isinstance(v, dict) for v in cleaned_data.values()):
            date_like = any(re.search(r'\d{4}[-/]\d{2}', str(k)) for k in list(cleaned_data.keys())[:3])
            if date_like:
                rows = []
                for dt, row_dict in cleaned_data.items():
                    rows.append({"Date": str(dt), **row_dict})
        else:
            LIST_KEYS = (
                "prices", "history", "historical", "quotes", "results", "items", "data", "rows",
                "data_points", "observations", "series", "records", "sectors", "industries",
                "companies", "leads", "jobs", "allocations", "weights"
            )
            for list_key in LIST_KEYS:
                if isinstance(cleaned_data.get(list_key), list) and cleaned_data[list_key] and all(isinstance(x, dict) for x in cleaned_data[list_key]):
                    rows = cleaned_data[list_key]
                    list_key_used = list_key
                    break

        # Single-Object Dicts check (e.g. weights, factor exposures, correlation matrices)
        if rows is None:
            for inner_k, inner_v in cleaned_data.items():
                if isinstance(inner_v, dict) and len(inner_v) >= 3:
                    num_cnt = sum(1 for v in inner_v.values() if isinstance(v, (int, float)) and not isinstance(v, bool))
                    if num_cnt >= 3:
                        rows = [{"Asset": str(k), "Value": v} for k, v in inner_v.items()]
                        list_key_used = inner_k
                        break

            if rows is None and len(cleaned_data) >= 3:
                num_cnt = sum(1 for v in cleaned_data.values() if isinstance(v, (int, float)) and not isinstance(v, bool))
                if num_cnt >= 3:
                    rows = [{"Asset": str(k), "Value": v} for k, v in cleaned_data.items()]

    meta_header = ""
    if isinstance(cleaned_data, dict):
        meta_parts = []
        for mk, mv in cleaned_data.items():
            if mk != list_key_used and isinstance(mv, (str, int, float, bool)):
                meta_parts.append(f"{mk}={mv}")
        if meta_parts:
            meta_header = f"[META: {' | '.join(meta_parts[:10])}]\n"

    if rows and len(rows) > 0:
        all_cols = []
        for r in rows[:15]:
            for k in r.keys():
                if k not in all_cols:
                    all_cols.append(k)

        date_col = next((c for c in all_cols if c.lower() in ("date", "datetime", "timestamp", "time", "period")), all_cols[0] if all_cols else "Row")
        close_col = next((c for c in all_cols if c.lower() in ("close", "adj close", "price", "last", "current")), None)

        total_rows = len(rows)
        summary_header = ""
        if total_rows > 15:
            first_label = str(rows[0].get(date_col, "Start"))
            last_label = str(rows[-1].get(date_col, "End"))
            closes = []
            if close_col:
                for r in rows:
                    val = r.get(close_col)
                    try:
                        closes.append(float(val))
                    except (ValueError, TypeError):
                        pass

            if closes:
                min_c = round(min(closes), 2)
                max_c = round(max(closes), 2)
                f_c = closes[0]
                l_c = closes[-1]
                pct = round(((l_c - f_c) / f_c) * 100, 2) if f_c != 0 else 0.0
                pct_str = f"+{pct}%" if pct > 0 else f"{pct}%"
                summary_header = f"[SUMMARY: Total Rows={total_rows} | Start={first_label} | End={last_label} | Min={min_c} | Max={max_c} | Change={pct_str}]\n"
            else:
                summary_header = f"[SUMMARY: Total Rows={total_rows} | Start={first_label} | End={last_label}]\n"

            table_rows = rows[-10:]
        else:
            table_rows = rows

        quant_block = ""
        if len(rows) >= 3:
            try:
                quant_block = compute_quant_analytics(rows, all_cols)
            except Exception:
                quant_block = ""
        quant_header = (quant_block + "\n") if quant_block else ""
        summary_header = meta_header + quant_header + summary_header

        # Solution C: Hybrid Dynamic Column Selection (Domain Presets + Entropy Fallback)
        col_set = set(str(c).lower().replace(" ", "_") for c in all_cols)
        DOMAIN_SCHEMAS = [
            # Financial & Market Time-Series (yfinance, crypto, alpha_vantage)
            (
                {"open", "high", "low", "close", "adj_close", "volume"},
                ["date", "datetime", "timestamp", "open", "high", "low", "close", "adj_close", "adj close", "volume", "asset", "value"]
            ),
            # B2B Lead Generation & Outreach (LeadDirect, Apollo, Hunter)
            (
                {"domain", "email", "phone", "whatsapp", "linkedin"},
                ["company", "company_name", "domain", "email", "phone", "whatsapp", "linkedin", "facebook", "instagram", "tiktok", "address", "category", "status"]
            ),
            # E-Commerce & Retail (Amazon, eBay, Shopify)
            (
                {"price", "rating", "reviews", "asin", "sku", "stock"},
                ["title", "name", "price", "rating", "reviews", "stock", "availability", "asin", "sku", "url"]
            ),
            # DevOps & System Monitoring (Docker, K8s, AWS)
            (
                {"container", "image", "status", "ports", "uptime", "cpu", "memory"},
                ["name", "container_id", "image", "status", "ports", "uptime", "cpu", "memory"]
            ),
            # Code & Repositories (GitHub, GitLab)
            (
                {"stars", "forks", "issues", "commits", "author", "repo"},
                ["name", "repo", "stars", "forks", "issues", "author", "branch", "updated_at"]
            ),
            # Weather & Meteorological
            (
                {"temp", "temperature", "humidity", "weather", "forecast", "wind"},
                ["city", "location", "temperature", "temp", "weather", "humidity", "wind", "forecast"]
            ),
        ]

        matched_order = None
        for sig_keys, pref_order in DOMAIN_SCHEMAS:
            if len(col_set.intersection(sig_keys)) >= 2:
                matched_order = pref_order
                break

        def _get_preset_idx(c_name, pref_list):
            c_low = str(c_name).lower()
            c_norm = c_low.replace(" ", "_")
            for idx, pref in enumerate(pref_list):
                if pref in (c_low, c_norm) or c_low.startswith(pref) or c_norm.startswith(pref):
                    return idx
            return 99

        if matched_order:
            ordered_cols = sorted(all_cols, key=lambda c: _get_preset_idx(c, matched_order))[:7]
        else:
            # Universal Entropy & Density Fallback for Unknown Custom MCP Tools
            PRIMARY_IDS = {"id", "name", "title", "key", "code", "date", "symbol", "ticker", "item", "user"}
            def _col_entropy_score(c):
                c_low = str(c).lower().replace(" ", "_")
                score = 0.0
                if c_low in PRIMARY_IDS or any(c_low.endswith(f"_{x}") for x in PRIMARY_IDS):
                    score += 100.0
                if not table_rows:
                    return score
                vals = [r.get(c) for r in table_rows]
                non_empty = [v for v in vals if v not in (None, "", "N/A", "None", "null", "NULL", [], {})]
                fill_rate = len(non_empty) / max(len(vals), 1)
                score += fill_rate * 50.0
                distinct_cnt = len(set(str(v) for v in non_empty))
                distinct_rate = distinct_cnt / max(len(non_empty), 1)
                score += distinct_rate * 25.0
                avg_len = sum(len(str(v)) for v in non_empty) / max(len(non_empty), 1) if non_empty else 0
                if avg_len > 80:
                    score -= 30.0
                return score

            ordered_cols = sorted(all_cols, key=_col_entropy_score, reverse=True)[:7]

        header_line = "| " + " | ".join(str(c).title() for c in ordered_cols) + " |"
        sep_line = "| " + " | ".join("---" for _ in ordered_cols) + " |"
        data_lines = []
        for r in table_rows:
            row_vals = []
            for c in ordered_cols:
                v = r.get(c, "")
                if isinstance(v, float):
                    v = f"{v:.2f}"
                row_vals.append(str(v).replace("|", "/"))
            data_lines.append("| " + " | ".join(row_vals) + " |")

        md_table = summary_header + header_line + "\n" + sep_line + "\n" + "\n".join(data_lines)
        if len(md_table) > 4500:
            md_table = md_table[:4500] + "\n...[truncated for context limit]"
        return md_table

    compact_json = json.dumps(cleaned_data, separators=(',', ':'), ensure_ascii=False)
    if len(compact_json) > 4500:
        compact_json = compact_json[:4500] + "\n...[truncated for context limit]"
    return compact_json

class MCPManager:
    """Manages MCP server installation, discovery, protocol lifecycle, and config.json sync."""

    def __init__(self, config_mgr: ConfigManager, skills_mgr: SkillsManager = None, cache_path: Path = None):
        self.config_mgr = config_mgr
        self.skills_mgr = skills_mgr
        self.cache_path = cache_path or MCP_CACHE_PATH
        self.active_clients: dict[str, MCPClientProcess] = {}
        self.active_clients_lru: list[str] = []
        self.max_active_servers: int = 5
        self.tools_catalog: dict[str, tuple[str, dict]] = {}  # tool_name -> (server_name, tool_def)
        self.skills_text: str = ""
        self._browser_engine = None
        self._lock = threading.RLock()
        self._start_lock = threading.Lock()

    def set_browser_engine(self, engine):
        """Registers built-in live Playwright + Crawl4AI CDP browser tools."""
        self._browser_engine = engine
        if engine is not None:
            for t_name, entry in engine.get_tool_definitions().items():
                self.tools_catalog[t_name] = entry

    def _load_schema_cache(self) -> dict:
        if self.cache_path.exists():
            try:
                with open(self.cache_path, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception as e:
                print(f"[MCP Cache] Error reading cache: {e}")
        return {}

    def _save_schema_cache(self, cache_data: dict):
        try:
            self.cache_path.parent.mkdir(parents=True, exist_ok=True)
            with open(self.cache_path, "w", encoding="utf-8") as f:
                json.dump(cache_data, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"[MCP Cache] Error saving cache: {e}")

    def _probe_server_tools(self, name: str, info: dict, log_cb=None) -> tuple[list[dict], str]:
        """Probes a newly configured MCP server once to extract tool schemas and skill markdown for the offline cache."""
        def log(msg):
            if log_cb:
                log_cb(msg)

        cmd = info.get("command", "python")
        if getattr(sys, "frozen", False) and (cmd == sys.executable or "ALP.exe" in cmd):
            cmd = get_python_executable()

        args = info.get("args", [])
        entry_path = info.get("entry_script") or ""
        check_file = entry_path or (args[0] if (args and str(args[0]).endswith(".py")) else "")
        if check_file and Path(check_file).suffix.lower() == ".py" and not is_mcp_server_file(check_file):
            log(f"[MCP-Probe] Notice: '{name}' entry script ({Path(check_file).name}) is not a verified MCP server file.")
            return [], ""

        cwd = Path(info.get("cwd", str(BASE_DIR)))
        server_env = info.get("env", {})
        skill_md_text = ""
        skill_md = info.get("skill_md", "")
        if skill_md and Path(skill_md).exists():
            try:
                with open(skill_md, "r", encoding="utf-8") as sf:
                    skill_md_text = sf.read(4000)
            except Exception:
                pass

        log(f"[MCP-Probe] Inspecting schema for server '{name}'...")
        client = MCPClientProcess(name, cmd, args, cwd, env=server_env)
        ok = client.start(timeout=90.0)
        tools = []
        if ok:
            tools = list(client.tools)
            client.terminate()
            log(f"[MCP-Probe] Cached {len(tools)} tool(s) from '{name}'.")
            tools_cfg = self.config_mgr.get("mcp_tools_config", {})
            updated_cfg = False
            for t in tools:
                t_name = t.get("name")
                if t_name and t_name in tools_cfg and tools_cfg[t_name].get("removed"):
                    tools_cfg[t_name]["removed"] = False
                    tools_cfg[t_name]["enabled"] = True
                    updated_cfg = True
            if updated_cfg:
                self.config_mgr.set("mcp_tools_config", tools_cfg)
        else:
            err_detail = f" ({client.stderr_lines[-1]})" if getattr(client, "stderr_lines", None) else ""
            log(f"[MCP-Probe] Warning: '{name}' probe failed{err_detail}.")
            client.terminate()
        return tools, skill_md_text

    def install_from_online(self, source: str, log_cb=None) -> dict:
        """Universal Online MCP Installer supporting:
        1. Package Commands: `uvx mcp-server-sqlite ...`, `npx -y @modelcontextprotocol/...`
        2. JSON Config snippets: `{"mcpServers": ...}` or `{"command": ..., "args": ...}`
        3. Smithery / Glama identifiers or URLs: `smithery install ...`, `https://smithery.ai/...`
        4. GitHub Repositories: `https://github.com/user/repo`
        5. Direct raw script URLs / Gists: `https://.../server.py`
        """
        def log(msg):
            if log_cb:
                log_cb(msg)

        source = source.strip()
        if not source:
            raise ValueError("MCP source cannot be empty.")

        # 1. JSON Configuration Snippet
        if source.startswith("{") and source.endswith("}"):
            try:
                cfg_data = json.loads(source)
                servers = cfg_data.get("mcpServers", cfg_data)
                added = []
                if isinstance(servers, dict):
                    for s_name, s_def in servers.items():
                        if isinstance(s_def, dict) and "command" in s_def:
                            server_info = {
                                "command": s_def.get("command", "python"),
                                "args": s_def.get("args", []),
                                "cwd": s_def.get("cwd", str(BASE_DIR)),
                                "env": s_def.get("env", {}),
                                "enabled": True,
                                "source": "json"
                            }
                            self.config_mgr.set_mcp_server(s_name, server_info)
                            added.append(s_name)
                            log(f"[MCP-Install] Configured server '{s_name}' from JSON.")
                    if added:
                        return {"type": "json", "servers": added}
                elif "command" in cfg_data:
                    s_name = cfg_data.get("name", "custom-mcp")
                    server_info = {
                        "command": cfg_data.get("command", "python"),
                        "args": cfg_data.get("args", []),
                        "cwd": cfg_data.get("cwd", str(BASE_DIR)),
                        "env": cfg_data.get("env", {}),
                        "enabled": True,
                        "source": "json"
                    }
                    self.config_mgr.set_mcp_server(s_name, server_info)
                    log(f"[MCP-Install] Configured server '{s_name}' from JSON.")
                    return {"type": "json", "servers": [s_name]}
            except Exception as e:
                log(f"[MCP-Install] JSON parse notice: {e}")

        # 2. Smithery Registry URL or Command
        if "smithery.ai" in source or source.startswith("@smithery") or source.startswith("smithery "):
            pkg = source
            if "smithery.ai/server/" in pkg:
                pkg = pkg.split("smithery.ai/server/")[-1].strip("/")
            elif pkg.startswith("smithery install "):
                pkg = pkg.replace("smithery install ", "").strip()

            clean_name = pkg.split("/")[-1].replace("@", "")
            server_info = {
                "command": "npx",
                "args": ["-y", "@smithery/cli@latest", "run", pkg],
                "cwd": str(BASE_DIR),
                "enabled": True,
                "source": "smithery"
            }
            self.config_mgr.set_mcp_server(clean_name, server_info)
            log(f"[MCP-Install] Registered Smithery MCP server '{clean_name}' (npx -y @smithery/cli run {pkg})")
            return {"type": "smithery", "server": clean_name}

        # 3. Direct Raw Python Script URL / Gist
        if (source.startswith("http://") or source.startswith("https://")) and (source.endswith(".py") or "/raw/" in source or "gist." in source):
            url = source
            if "github.com" in url and "/blob/" in url:
                url = url.replace("github.com", "raw.githubusercontent.com").replace("/blob/", "/")
            log(f"[MCP-Install] Downloading raw MCP server script from {url} ...")
            req = urllib.request.Request(url, headers={"User-Agent": "ALP-Terminal/1.0"})
            with urllib.request.urlopen(req, timeout=30) as resp:
                content = resp.read().decode("utf-8", errors="ignore")

            parsed = urllib.parse.urlparse(url)
            script_name = Path(parsed.path).name or "server.py"
            stem = Path(script_name).stem
            dest_dir = MCP_SERVERS_DIR / stem
            dest_dir.mkdir(parents=True, exist_ok=True)
            script_file = dest_dir / script_name
            with open(script_file, "w", encoding="utf-8") as f:
                f.write(content)

            server_info = {
                "command": get_python_executable(),
                "args": [str(script_file.resolve())],
                "cwd": str(dest_dir.resolve()),
                "enabled": True,
                "entry_script": str(script_file.resolve()),
                "source": url
            }
            self.config_mgr.set_mcp_server(stem, server_info)
            log(f"[MCP-Install] Registered MCP server '{stem}' from raw script URL.")
            return {"type": "script", "server": stem}

        # 4. Standard GitHub Repository URL
        if "github.com" in source:
            return self.install_from_github(source, log_cb=log_cb)

        # 5. Online Package Command (uvx / npx / pipx / python)
        try:
            tokens = shlex.split(source)
        except Exception:
            tokens = source.split()

        if tokens:
            cmd = tokens[0]
            args = tokens[1:]

            clean_p = get_clean_subproc_env().get("PATH")
            py_ver_tag = f"Python{sys.version_info.major}{sys.version_info.minor}"
            user_uvx = Path(os.environ.get("APPDATA", "")) / "Python" / py_ver_tag / "Scripts" / "uvx.exe"
            if cmd == "uvx" and not (shutil.which("uvx", path=clean_p) or shutil.which("uvx")):
                py_scripts = Path(get_python_executable()).parent / "Scripts"
                if not (py_scripts / "uvx.exe").exists() and not user_uvx.exists():
                    log("[MCP-Install] 'uvx' not detected. Auto-bootstrapping 'uv' via pip...")
                    try:
                        subprocess.run([get_python_executable(), "-m", "pip", "install", "uv"], check=True)
                        log("[MCP-Install] Successfully installed 'uv'.")
                    except Exception as e:
                        log(f"[MCP-Install] Warning: Failed to auto-install 'uv': {e}")

            server_name = "online-server"
            if cmd in ("uvx", "pipx") and args:
                pkg_token = args[0]
                server_name = pkg_token.replace("mcp-server-", "").replace("server-", "")
            elif cmd == "npx" and args:
                for a in args:
                    if not a.startswith("-"):
                        server_name = a.split("/")[-1].replace("server-", "")
                        break
            elif args:
                server_name = Path(args[0]).stem

            clean_name = re.sub(r"[^\w\-]", "-", server_name).strip("-") or f"mcp-{int(time.time())}"
            server_info = {
                "command": cmd,
                "args": args,
                "cwd": str(BASE_DIR),
                "enabled": True,
                "source": "command"
            }
            self.config_mgr.set_mcp_server(clean_name, server_info)
            log(f"[MCP-Install] Registered MCP server '{clean_name}' with command: {cmd} {' '.join(args)}")
            return {"type": "package", "server": clean_name}

        raise ValueError(f"Unrecognized MCP source: {source}")

    def install_from_github(self, repo_url: str, log_cb=None) -> dict:
        def log(msg):
            if log_cb:
                log_cb(msg)

        repo_url = repo_url.strip()
        parsed = urllib.parse.urlparse(repo_url)
        path_parts = [p for p in parsed.path.strip("/").split("/") if p]
        if len(path_parts) < 2:
            raise ValueError(f"Invalid GitHub repository URL: {repo_url}")

        owner = path_parts[0]
        repo_name = path_parts[1].removesuffix(".git")
        target_dir = MCP_SERVERS_DIR / repo_name

        # Terminate any active client and wipe stale directory before clean reinstall
        if repo_name in self.active_clients:
            try:
                self.active_clients.pop(repo_name).terminate()
            except Exception:
                pass
        if repo_name in self.active_clients_lru:
            try:
                self.active_clients_lru.remove(repo_name)
            except Exception:
                pass
        if target_dir.exists():
            log(f"[MCP-Install] Cleaning previous directory: {target_dir}")
            if not _safe_rmtree(target_dir):
                # Fallback: rename locked folder aside so clean install never fails
                backup_dir = MCP_SERVERS_DIR / f".old_{repo_name}_{int(time.time())}"
                try:
                    target_dir.rename(backup_dir)
                except Exception:
                    pass
        target_dir.mkdir(parents=True, exist_ok=True)

        log(f"[MCP-Install] Preparing target directory: {target_dir}")

        git_success = False
        try:
            log(f"[MCP-Install] Cloning {repo_url} via git...")
            res = subprocess.run(
                ["git", "clone", "--depth", "1", repo_url, str(target_dir)],
                capture_output=True,
                text=True,
                timeout=60,
                env=get_clean_subproc_env(),
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0)
            )
            if res.returncode == 0:
                git_success = True
                log("[MCP-Install] Git clone succeeded.")
        except Exception:
            pass

        if not git_success:
            if target_dir.exists():
                _safe_rmtree(target_dir)
                target_dir.mkdir(parents=True, exist_ok=True)
            log("[MCP-Install] Git clone unavailable. Downloading zip archive from GitHub...")
            self._download_github_zip(owner, repo_name, target_dir, log)

        # Check if the repository is wrapped inside a single nested subdirectory (e.g. repo-main/)
        subdirs = [p for p in target_dir.iterdir() if p.is_dir() and p.name not in {".git", "__pycache__"}]
        files = [p for p in target_dir.iterdir() if p.is_file()]
        if len(subdirs) == 1 and not files:
            nested = subdirs[0]
            log(f"[MCP-Install] Flattening nested directory '{nested.name}' into target root...")
            for item in list(nested.iterdir()):
                dest = target_dir / item.name
                if dest.exists():
                    if dest.is_dir():
                        shutil.rmtree(dest, ignore_errors=True)
                    else:
                        try:
                            dest.unlink(missing_ok=True)
                        except Exception:
                            pass
                shutil.move(str(item), str(dest))
            shutil.rmtree(nested, ignore_errors=True)

        req_file = target_dir / "requirements.txt"
        if not req_file.exists():
            req_candidates = [
                p for p in target_dir.rglob("requirements.txt")
                if not any(x in p.parts for x in [".venv", "venv", ".git", "build", "dist"])
            ]
            if req_candidates:
                req_file = req_candidates[0]

        if req_file and req_file.exists():
            log(f"[MCP-Install] Found requirements.txt at {req_file.name}. Installing dependencies...")
            self._install_requirements(req_file, log)

        # 1. Detect & Register MCP server entry point
        entry_script = self._detect_entry_script(target_dir, log=log)
        server_info = None
        if entry_script:
            skill_path = self._detect_skill_md(target_dir)
            server_info = {
                "command": get_python_executable(),
                "args": [str(entry_script.resolve())],
                "cwd": str(entry_script.parent.resolve()),
                "enabled": True,
                "repo_url": repo_url,
                "skill_md": str(skill_path.resolve()) if skill_path else "",
                "entry_script": str(entry_script.resolve())
            }
            self.config_mgr.set_mcp_server(repo_name, server_info)
            log(f"[MCP-Install] Registered MCP server '{repo_name}' with entry point: {entry_script.name}")
        else:
            log(f"[MCP-Install] Notice: No MCP server entry script found in {repo_name}.")

        # 2. Detect & Register All Bundled Skills
        discovered_skills = []
        if self.skills_mgr:
            discovered_skills = self.skills_mgr.scan_and_register_repo_skills(target_dir, repo_name)
            for s_id in discovered_skills:
                log(f"[Skills-Install] Discovered and registered skill: {s_id}")

        if not server_info and not discovered_skills:
            raise RuntimeError(
                f"No valid MCP server entry script or skills found in {target_dir}.\n"
                f"MCP servers require code containing ('FastMCP', 'mcp.server', 'Server(', or 'stdio_server').\n"
                f"Skills require files matching SKILL.md, *.skill.md, or inside a skills/ subfolder."
            )

        return {"server": repo_name, "server_info": server_info, "skills": discovered_skills}

    def _download_github_zip(self, owner: str, repo: str, target_dir: Path, log):
        zip_urls = [
            f"https://github.com/{owner}/{repo}/archive/refs/heads/main.zip",
            f"https://github.com/{owner}/{repo}/archive/refs/heads/master.zip",
        ]
        with tempfile.TemporaryDirectory() as tmp_dir:
            tmp_path = Path(tmp_dir)
            temp_zip = tmp_path / "_archive.zip"
            downloaded = False

            for url in zip_urls:
                try:
                    log(f"[MCP-Install] Fetching {url} ...")
                    req = urllib.request.Request(url, headers={"User-Agent": "ALP-Terminal/1.0"})
                    with urllib.request.urlopen(req, timeout=45) as r:
                        with open(temp_zip, "wb") as f:
                            f.write(r.read())
                    downloaded = True
                    break
                except Exception:
                    continue

            if not downloaded:
                raise RuntimeError(f"Failed to download repository zip from GitHub for {owner}/{repo}")

            log("[MCP-Install] Extracting zip archive...")
            extract_folder = tmp_path / "extracted"
            extract_folder.mkdir(parents=True, exist_ok=True)
            with zipfile.ZipFile(temp_zip, "r") as z:
                z.extractall(extract_folder)

            # Discover and flatten GitHub top-level archive directory wrapper (<repo>-<branch>)
            extracted_items = list(extract_folder.iterdir())
            if len(extracted_items) == 1 and extracted_items[0].is_dir():
                source_root = extracted_items[0]
                log(f"[MCP-Install] Flattening top-level zip wrapper '{source_root.name}'...")
            else:
                source_root = extract_folder

            target_dir.mkdir(parents=True, exist_ok=True)
            for item in list(source_root.iterdir()):
                dest = target_dir / item.name
                if dest.exists():
                    if dest.is_dir():
                        shutil.rmtree(dest, ignore_errors=True)
                    else:
                        try:
                            dest.unlink(missing_ok=True)
                        except Exception:
                            pass
                shutil.move(str(item), str(dest))
            log(f"[MCP-Install] Extracted and flattened files into: {target_dir}")

    def _install_requirements(self, req_file: Path, log):
        cmd = [get_python_executable(), "-m", "pip", "install", "-r", str(req_file)]
        try:
            proc = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                env=get_clean_subproc_env(),
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0)
            )
            for line in proc.stdout:
                line_str = line.strip()
                if line_str and ("Installing" in line_str or "Successfully" in line_str or "Requirement" in line_str):
                    log(f"  [pip] {line_str}")
            proc.wait(timeout=180)
            log("[MCP-Install] Dependencies installed successfully.")
        except Exception as e:
            log(f"[MCP-Install] Pip notice: {e}")

    def _detect_entry_script(self, target_dir: Path, log=None) -> Path | None:
        """Recursively scans target_dir using rglob('*.py') for verified MCP server entry points.

        Inspects file contents to ensure only genuine MCP servers (containing FastMCP,
        mcp.server, Server(, or stdio_server) are registered, rejecting helper modules
        and standalone CLI scripts.
        """
        if not target_dir.exists():
            return None

        ignored_dirs = {
            "__pycache__", ".git", ".venv", "venv", "env", ".env",
            "build", "dist", ".pytest_cache", ".tox", ".eggs", "site-packages"
        }

        all_py_files: list[Path] = []
        for p in target_dir.rglob("*.py"):
            try:
                rel_parts = p.relative_to(target_dir).parts
                if any(ignored in rel_parts for ignored in ignored_dirs):
                    continue
                all_py_files.append(p)
            except Exception:
                continue

        verified_mcp_files: list[Path] = []
        for p in all_py_files:
            if is_mcp_server_file(p):
                verified_mcp_files.append(p)
            else:
                if log:
                    log(f"  [MCP-Scan] Skipped non-MCP helper script: {p.name}")

        if not verified_mcp_files:
            return None

        def score_mcp_file(p: Path) -> int:
            score = 50
            name = p.name.lower()
            rel_parts = p.relative_to(target_dir).parts
            depth = len(rel_parts)

            preferred_names = {
                "server.py": 100,
                "mcp_server.py": 95,
                "main.py": 85,
                "app.py": 80,
                "index.py": 75,
                "run.py": 70
            }
            score += preferred_names.get(name, 40)

            # Heavy penalty for test files
            if "test" in name or any("test" in part.lower() for part in rel_parts[:-1]):
                score -= 200

            # Prefer shallower files (closer to root)
            score -= depth * 5

            # Bonus for running entrypoints (contains if __name__ == '__main__' or .run)
            try:
                text = p.read_text(encoding="utf-8", errors="ignore")
                if "__name__" in text and "__main__" in text:
                    score += 25
                if ".run(" in text or "mcp.run" in text:
                    score += 20
            except Exception:
                pass

            return score

        verified_mcp_files.sort(key=score_mcp_file, reverse=True)
        chosen = verified_mcp_files[0]
        if log:
            log(f"[MCP-Scan] Selected verified MCP server entry point: {chosen.relative_to(target_dir)}")
        return chosen

    def _detect_skill_md(self, target_dir: Path) -> Path | None:
        for c in ["SKILL.md", "skill.md", "instructions.md"]:
            p = target_dir / c
            if p.exists():
                return p
        for c in ["SKILL.md", "skill.md", "instructions.md"]:
            for p in target_dir.rglob(c):
                if not any(x in p.parts for x in [".git", ".venv", "venv", "build", "dist", "node_modules"]):
                    return p
        readme = target_dir / "README.md"
        if readme.exists():
            return readme
        return None

    def add_local_script(self, file_path: str) -> dict:
        p = Path(file_path).resolve()
        if not p.exists():
            raise FileNotFoundError(f"File not found: {file_path}")
        if not p.is_file() or p.suffix.lower() != ".py":
            raise ValueError(f"Selected file is not a Python script: {p.name}")
        if not is_mcp_server_file(p):
            raise ValueError(
                f"Selected file '{p.name}' is not a valid MCP Server.\n\n"
                f"The script must contain genuine MCP server code ('FastMCP', 'mcp.server', 'Server(', or 'stdio_server').\n"
                f"Helper modules (such as lead_hunter.py, run_search.py) and standalone CLI scripts (such as agent.py) cannot be registered as MCP servers."
            )
        name = p.stem
        server_info = {
            "command": get_python_executable(),
            "args": [str(p)],
            "cwd": str(p.parent),
            "enabled": True,
            "repo_url": "",
            "skill_md": "",
            "entry_script": str(p)
        }
        skill = self._detect_skill_md(p.parent)
        if skill:
            server_info["skill_md"] = str(skill.resolve())

        self.config_mgr.set_mcp_server(name, server_info)
        return server_info

    def start_servers(self, log_cb=None, force_refresh: bool = False):
        """Loads all MCP tool schemas into self.tools_catalog using the offline schema cache.
        Zero subprocesses are launched at startup (Lazy-Start enabled).
        """
        def log(msg):
            if log_cb:
                log_cb(msg)

        if not self._start_lock.acquire(blocking=False):
            log("[MCP] Server initialization already in progress, skipping redundant start.")
            return

        try:
            self.stop_all()
            self.tools_catalog.clear()
            skills_accum = []

            cache = {} if force_refresh else self._load_schema_cache()
            cache_modified = False

            mcp_servers = self.config_mgr.get("mcpServers", {})
            tools_cfg = self.config_mgr.get("mcp_tools_config", {})

            for name, info in mcp_servers.items():
                if not info.get("enabled", True):
                    continue

                server_cached = cache.get(name)
                cached_tools = server_cached.get("tools") if server_cached else None

                if cached_tools is None:
                    # Server not yet cached: probe once to extract schemas
                    probed_tools, probed_skill = self._probe_server_tools(name, info, log_cb=log_cb)
                    cache[name] = {
                        "tools": probed_tools,
                        "skill_text": probed_skill,
                        "updated_at": time.time()
                    }
                    cached_tools = probed_tools
                    cache_modified = True

                # Extract skill text
                skill_md = info.get("skill_md", "")
                skill_text = ""
                if skill_md and Path(skill_md).exists():
                    try:
                        with open(skill_md, "r", encoding="utf-8") as sf:
                            skill_text = sf.read(4000)
                    except Exception:
                        pass
                if not skill_text and server_cached:
                    skill_text = server_cached.get("skill_text", "")

                if skill_text:
                    skills_accum.append(f"### Skill from {name}:\n{skill_text}")

                # Register cached tools in tools_catalog
                for t in (cached_tools or []):
                    t_name = t.get("name")
                    if t_name:
                        t_meta = tools_cfg.get(t_name, {})
                        if t_meta.get("removed", False):
                            continue
                        self.tools_catalog[t_name] = (name, t)

            if cache_modified:
                self._save_schema_cache(cache)

            if self._browser_engine is not None:
                for t_name, entry in self._browser_engine.get_tool_definitions().items():
                    self.tools_catalog[t_name] = entry

            self.skills_text = "\n\n".join(skills_accum)
            log(f"[MCP] Loaded {len(self.tools_catalog)} tool(s) from {len(mcp_servers)} server(s) (Lazy-Start enabled).")
        finally:
            self._start_lock.release()

    def refresh_server(self, name: str, log_cb=None) -> tuple[list[dict], str]:
        """Targeted single-server re-probe & cache refresh (preserves all other cached servers)."""
        def log(msg):
            if log_cb:
                log_cb(msg)

        with self._lock:
            old_c = self.active_clients.pop(name, None)
            if old_c:
                try:
                    old_c.terminate()
                except Exception:
                    pass
            if name in self.active_clients_lru:
                self.active_clients_lru.remove(name)

            mcp_servers = self.config_mgr.get("mcpServers", {})
            info = mcp_servers.get(name)
            if not info:
                return [], f"Server '{name}' is not registered in config.json."

            # Remove stale catalog entries for this server only
            for tk in [k for k, (srv, _) in self.tools_catalog.items() if srv == name]:
                del self.tools_catalog[tk]

            # Probe with 1 automatic retry for slow cold Python/FastMCP imports
            probed_tools, probed_skill = self._probe_server_tools(name, info, log_cb=log_cb)
            if not probed_tools:
                log(f"[MCP-Probe] First probe for '{name}' returned 0 tools; retrying once...")
                time.sleep(1.0)
                probed_tools, probed_skill = self._probe_server_tools(name, info, log_cb=log_cb)

            # Update cache ONLY for this server
            cache = self._load_schema_cache()
            if probed_tools:
                cache[name] = {
                    "tools": probed_tools,
                    "skill_text": probed_skill,
                    "updated_at": time.time(),
                }
            elif name in cache:
                del cache[name]
            self._save_schema_cache(cache)

            # Clear any stale 'removed' tombstones for newly discovered tools & register them
            tools_cfg = self.config_mgr.get("mcp_tools_config", {})
            cfg_changed = False
            for t in probed_tools:
                t_name = t.get("name")
                if not t_name:
                    continue
                if t_name in tools_cfg and tools_cfg[t_name].get("removed"):
                    tools_cfg[t_name]["removed"] = False
                    tools_cfg[t_name]["enabled"] = True
                    cfg_changed = True
                self.tools_catalog[t_name] = (name, t)
            if cfg_changed:
                self.config_mgr.set("mcp_tools_config", tools_cfg)

            if self._browser_engine is not None:
                for t_name, entry in self._browser_engine.get_tool_definitions().items():
                    self.tools_catalog[t_name] = entry

            if not probed_tools:
                return [], f"Server '{name}' started or exited without exposing any tools."
            return probed_tools, ""

    def get_or_start_client(self, name: str, log_cb=None) -> MCPClientProcess | None:
        """On-demand (Lazy-Start) launcher with LRU pool management & 1-shot cold-start retry."""
        with self._lock:
            # 1. If already active and alive, update LRU and return
            client = self.active_clients.get(name)
            if client and getattr(client, "is_alive", False) and client.process and (client.process.poll() is None):
                if name in self.active_clients_lru:
                    self.active_clients_lru.remove(name)
                self.active_clients_lru.append(name)
                return client
            elif name in self.active_clients:
                # Evict stale/dead client cleanly before respawning
                dead = self.active_clients.pop(name, None)
                if dead:
                    try:
                        dead.terminate()
                    except Exception:
                        pass

            # 2. Check server configuration
            mcp_servers = self.config_mgr.get("mcpServers", {})
            info = mcp_servers.get(name)
            if not info or not info.get("enabled", True):
                return None

            # 3. LRU Pool Eviction: If at capacity, gracefully terminate the oldest idle server
            while len(self.active_clients) >= self.max_active_servers and self.active_clients_lru:
                oldest = self.active_clients_lru.pop(0)
                if oldest != name and oldest in self.active_clients:
                    old_c = self.active_clients.pop(oldest, None)
                    if old_c:
                        try:
                            old_c.terminate()
                        except Exception:
                            pass

            # 4. Spawn the target server process (with 60s timeout + 1 clean retry)
            cmd = info.get("command", "python")
            if getattr(sys, "frozen", False) and (cmd == sys.executable or "ALP.exe" in cmd):
                cmd = get_python_executable()

            args = info.get("args", [])
            entry_path = info.get("entry_script") or ""
            check_file = entry_path or (args[0] if (args and str(args[0]).endswith(".py")) else "")
            if check_file and Path(check_file).suffix.lower() == ".py" and not is_mcp_server_file(check_file):
                return None

            cwd = Path(info.get("cwd", str(BASE_DIR)))
            server_env = info.get("env", {})

            for attempt in range(2):
                msg = f"[MCP-Lazy] Spawning server '{name}' on demand" + (" (retry)..." if attempt else "...")
                if log_cb:
                    log_cb(msg)
                else:
                    print(msg)

                new_client = MCPClientProcess(name, cmd, args, cwd, env=server_env)
                ok = new_client.start(timeout=60.0)
                if ok:
                    self.active_clients[name] = new_client
                    if name in self.active_clients_lru:
                        self.active_clients_lru.remove(name)
                    self.active_clients_lru.append(name)

                    # Update cache if tools were obtained
                    if new_client.tools:
                        cache = self._load_schema_cache()
                        existing = cache.get(name, {})
                        existing["tools"] = new_client.tools
                        existing["updated_at"] = time.time()
                        cache[name] = existing
                        self._save_schema_cache(cache)

                    return new_client
                try:
                    new_client.terminate()
                except Exception:
                    pass
                if attempt == 0:
                    time.sleep(0.8)
            return None

    def call_tool(self, *args, **kwargs) -> str:
        """Calls an MCP tool with schema-based argument sanitization, universal enum/type coercion,
        and built-in search_mcp_tools discovery.
        Supports both signatures:
        - call_tool(server_name, tool_name, arguments)
        - call_tool(tool_name, arguments)
        """
        server_name = kwargs.get("server_name")
        tool_name = kwargs.get("tool_name")
        arguments = kwargs.get("arguments")

        if len(args) == 3:
            server_name, tool_name, arguments = args[0], args[1], args[2]
        elif len(args) == 2:
            if isinstance(args[1], dict) or args[1] is None:
                tool_name, arguments = args[0], args[1]
            else:
                server_name, tool_name = args[0], args[1]
                arguments = kwargs.get("arguments", {})
        elif len(args) == 1:
            tool_name = args[0]

        if not isinstance(arguments, dict):
            arguments = {}

        # Built-in Live Chromium Browser + Playwright + Crawl4AI Engine
        if self._browser_engine is not None and self._browser_engine.is_browser_tool(tool_name):
            return self._browser_engine.call_tool(tool_name, arguments)

        # Built-in Universal Meta-Tool: search_mcp_tools (in-memory, 0 subprocesses spawned)
        if tool_name == "search_mcp_tools":
            query = str(arguments.get("query") or arguments.get("q") or "").strip()
            target_server = str(arguments.get("server") or "").strip().lower()
            # Permissive server handling: treat "default", "mcp", "all", or unmapped names as wildcard
            if target_server in {"default", "mcp", "all", "any", "*", "none", "tools", "tool", "server"}:
                target_server = ""
            if target_server and not any(target_server in s_k.lower() for _, (s_k, _) in self.tools_catalog.items()):
                target_server = ""
            q_tokens = [tok for tok in re.findall(r'[a-zA-Z0-9_]{2,}', query.lower()) if tok not in {"tool", "tools", "mcp", "get", "find", "search"}]

            scored_matches = []
            for t_k, (s_k, t_d) in self.tools_catalog.items():
                if target_server and target_server not in s_k.lower():
                    continue
                match_score = 0
                t_k_lower = t_k.lower()
                s_k_lower = s_k.lower()
                desc_lower = (t_d.get("description") or "").lower()
                props_lower = " ".join((t_d.get("inputSchema", {}).get("properties", {})).keys()).lower()

                if query.lower() in t_k_lower:
                    match_score += 40
                if any(tok in t_k_lower for tok in q_tokens):
                    match_score += 25
                t_parts = set(t_k_lower.split("_"))
                for tok in q_tokens:
                    if tok in t_parts:
                        match_score += 20
                    if tok in desc_lower:
                        match_score += 10
                    if tok in props_lower:
                        match_score += 8
                    if tok in s_k_lower:
                        match_score += 15

                if not q_tokens or match_score > 0:
                    scored_matches.append((match_score, t_k, s_k, t_d))

            scored_matches.sort(key=lambda x: x[0], reverse=True)
            top_matches = scored_matches[:15]
            if not top_matches:
                return f"[search_mcp_tools]: No tools found matching query '{query}'" + (f" on server '{target_server}'." if target_server else ".")

            lines = [f"[search_mcp_tools]: Found {len(scored_matches)} matching tools for '{query}' (top {len(top_matches)} shown):"]
            for _, t_k, s_k, t_d in top_matches:
                schema_obj = t_d.get("inputSchema", {})
                props = schema_obj.get("properties", {})
                reqs = set(schema_obj.get("required", []))
                param_parts = []
                for p_k, p_v in props.items():
                    p_type = p_v.get("type", "str")
                    req_mark = "*" if p_k in reqs else ""
                    param_parts.append(f'"{p_k}"{req_mark}:{p_type}')
                param_str = ", ".join(param_parts) if param_parts else "none"
                desc_short = (t_d.get("description") or "No description").strip().split("\n")[0][:120]
                lines.append(f"- `{t_k}`({param_str}) [Server: {s_k}] — {desc_short}")
            return "\n".join(lines)

        if not tool_name or tool_name not in self.tools_catalog:
            return f"[Error: MCP Tool '{tool_name}' not found or its server is disabled.]"

        registered_server, tool_def = self.tools_catalog[tool_name]
        target_server = server_name or registered_server

        client = self.get_or_start_client(target_server)
        if not client:
            return f"[Error: MCP server '{target_server}' could not be started or is disabled.]"

        # Universal Schema-Driven Parameter Mapping & Aliasing
        if isinstance(arguments, dict) and isinstance(tool_def, dict):
            arguments = dict(arguments)
            input_schema = tool_def.get("inputSchema", {}) if isinstance(tool_def, dict) else {}
            properties = input_schema.get("properties", {}) if isinstance(input_schema, dict) else {}
            required_keys = list(input_schema.get("required", [])) if isinstance(input_schema, dict) else []

            # 1. Universal Single-Required-Parameter Fallback:
            # If the schema has exactly 1 required property (e.g. "ticker", "domain", "query")
            # and the LLM passed a single argument under a different key name, automatically map that value.
            if len(required_keys) == 1 and isinstance(properties, dict):
                single_req = required_keys[0]
                if (single_req not in arguments or arguments[single_req] is None or arguments[single_req] == "") and len(arguments) == 1:
                    arguments[single_req] = list(arguments.values())[0]

            if isinstance(properties, dict):
                # 2. Universal & Domain-Specific Aliases
                ticker_prop = next((p for p in ("ticker", "symbol", "ticker_symbol") if p in properties), None)
                if ticker_prop:
                    if ticker_prop not in arguments or not arguments[ticker_prop]:
                        for alias in ("ticker", "symbol", "ticker_symbol", "stock", "code", "company"):
                            if alias in arguments and arguments[alias]:
                                arguments[ticker_prop] = arguments[alias]
                                break
                    if ticker_prop in arguments and isinstance(arguments[ticker_prop], str):
                        arguments[ticker_prop] = arguments[ticker_prop].upper().strip()

                # Market (e.g. yfinance get_market_summary / get_market_status requires uppercase "US", "GB", etc.)
                if "market" in properties:
                    if "market" not in arguments or not arguments["market"]:
                        for alias in ("market", "market_name", "country", "region"):
                            if alias in arguments and arguments[alias]:
                                arguments["market"] = arguments[alias]
                                break
                    if "market" in arguments and isinstance(arguments["market"], str):
                        arguments["market"] = arguments["market"].upper().strip()

                # Region / Country
                region_prop = next((p for p in ("region", "country") if p in properties), None)
                if region_prop:
                    if region_prop not in arguments or not arguments[region_prop]:
                        for alias in ("region", "country", "market"):
                            if alias in arguments and arguments[alias]:
                                arguments[region_prop] = arguments[alias]
                                break
                    if region_prop in arguments and isinstance(arguments[region_prop], str):
                        arguments[region_prop] = arguments[region_prop].upper().strip()

                # Period
                if "period" in properties:
                    if "period" not in arguments or not arguments["period"]:
                        for alias in ("period", "time_period", "range", "days", "duration"):
                            if alias in arguments and arguments[alias]:
                                arguments["period"] = arguments[alias]
                                break
                    if "period" in arguments and isinstance(arguments["period"], str):
                        p_val = arguments["period"].lower().strip()
                        PERIOD_MAP = {
                            "1 day": "1d", "1day": "1d", "daily": "1d", "1d": "1d",
                            "5 days": "5d", "5days": "5d", "1 week": "5d", "1week": "5d", "5d": "5d", "1w": "5d",
                            "1 month": "1mo", "1month": "1mo", "1mo": "1mo", "1m": "1mo", "monthly": "1mo",
                            "3 months": "3mo", "3months": "3mo", "3mo": "3mo", "3m": "3mo", "quarterly": "3mo",
                            "6 months": "6mo", "6months": "6mo", "6mo": "6mo", "6m": "6mo",
                            "1 year": "1y", "1year": "1y", "1y": "1y", "annual": "1y", "yearly": "1y",
                            "ytd": "ytd", "max": "max"
                        }
                        arguments["period"] = PERIOD_MAP.get(p_val, p_val)

                # Interval
                if "interval" in properties:
                    if "interval" not in arguments or not arguments["interval"]:
                        for alias in ("interval", "timeframe", "granularity"):
                            if alias in arguments and arguments[alias]:
                                arguments["interval"] = arguments[alias]
                                break
                    if "interval" in arguments and isinstance(arguments["interval"], str):
                        i_val = arguments["interval"].lower().strip()
                        INTERVAL_MAP = {
                            "daily": "1d", "1 day": "1d", "1d": "1d",
                            "hourly": "1h", "1 hour": "1h", "1h": "1h",
                            "weekly": "1wk", "1 week": "1wk", "1wk": "1wk", "1w": "1wk",
                            "monthly": "1mo", "1 month": "1mo", "1mo": "1mo", "1m": "1mo"
                        }
                        arguments["interval"] = INTERVAL_MAP.get(i_val, i_val)

                # Query
                if "query" in properties:
                    if "query" not in arguments or not arguments["query"]:
                        for alias in ("query", "search_query", "keyword", "keywords", "q", "role", "job_title"):
                            if alias in arguments and arguments[alias]:
                                arguments["query"] = arguments[alias]
                                break

                # Domain (e.g. LeadDirect osint_recon_domain / enrich_and_verify_contact)
                domain_prop = next((p for p in ("domain", "target_domain", "website_url", "url") if p in properties), None)
                if domain_prop:
                    if domain_prop not in arguments or not arguments[domain_prop]:
                        for alias in ("domain", "domains", "target_domain", "target_domains", "url", "urls", "website", "websites", "website_url", "host"):
                            if alias in arguments and arguments[alias]:
                                arguments[domain_prop] = arguments[alias]
                                break
                    if domain_prop in arguments and arguments[domain_prop]:
                        val = arguments[domain_prop]
                        if isinstance(val, list) and len(val) > 0:
                            val = str(val[0]).strip()
                        elif isinstance(val, str):
                            val = val.strip().split(",")[0].strip()
                            val = re.sub(r'^https?://', '', val, flags=re.IGNORECASE).split('/')[0].strip()
                        arguments[domain_prop] = val

        # Universal uppercase normalization for short market/ticker/region codes
        if isinstance(arguments, dict):
            for code_k in ("market", "region", "country", "exchange", "ticker", "symbol"):
                if code_k in arguments and isinstance(arguments[code_k], str) and len(arguments[code_k].strip()) <= 6:
                    arguments[code_k] = arguments[code_k].strip().upper()

        # Schema-Based Argument Sanitizer:
        # 1. Look up the target tool's registered inputSchema.properties
        # 2. Filter arguments so ONLY keys defined in inputSchema.properties are kept
        # 3. Strip optional keys whose value is None / null (unless in inputSchema.required)
        sanitized_args = {}
        if isinstance(arguments, dict):
            input_schema = tool_def.get("inputSchema", {}) if isinstance(tool_def, dict) else {}
            properties = input_schema.get("properties", {}) if isinstance(input_schema, dict) else {}
            required_keys = set(input_schema.get("required", [])) if isinstance(input_schema, dict) else set()

            if isinstance(properties, dict) and properties:
                allowed_keys = set(properties.keys())
                # Auto-map plural keys to singular schema properties if missing (e.g. domains -> domain, queries -> query)
                for k in list(arguments.keys()):
                    if k not in allowed_keys:
                        singular = k[:-1] if k.endswith("s") and k[:-1] in allowed_keys else None
                        if singular and singular not in arguments:
                            val = arguments[k]
                            if isinstance(val, list) and len(val) > 0 and properties.get(singular, {}).get("type") == "string":
                                arguments[singular] = val[0]
                            else:
                                arguments[singular] = val
                for k, v in arguments.items():
                    if k not in allowed_keys:
                        continue
                    if (v is None or v == "null") and k not in required_keys:
                        continue
                    sanitized_args[k] = v
            else:
                for k, v in arguments.items():
                    if (v is None or v == "null") and k not in required_keys:
                        continue
                    sanitized_args[k] = v

            # Universal Schema-Driven Type & Enum Coercion:
            if isinstance(sanitized_args, dict) and isinstance(properties, dict):
                for k, v in list(sanitized_args.items()):
                    prop_spec = properties.get(k, {})
                    prop_type = prop_spec.get("type")
                    enum_vals = prop_spec.get("enum")

                    # 1. Case-Insensitive Enum Matching with spaces/hyphens normalized
                    if enum_vals and isinstance(enum_vals, list) and isinstance(v, str):
                        def _norm_enum(s):
                            return re.sub(r'[\s_\-]+', '', str(s)).lower()

                        norm_v = _norm_enum(v)
                        matched_enum = next((ev for ev in enum_vals if _norm_enum(ev) == norm_v), None)
                        if matched_enum is not None:
                            sanitized_args[k] = matched_enum
                            v = matched_enum

                    # 2. Universal Array <-> String Coercion
                    if prop_type == "array":
                        if isinstance(v, str):
                            v_clean = v.strip()
                            if v_clean.startswith("[") and v_clean.endswith("]"):
                                try:
                                    parsed_arr = json.loads(v_clean)
                                    if isinstance(parsed_arr, list):
                                        sanitized_args[k] = parsed_arr
                                        v = parsed_arr
                                except Exception:
                                    pass
                            if isinstance(sanitized_args[k], str):
                                sanitized_args[k] = [x.strip() for x in v.split(",") if x.strip()]
                    elif prop_type == "string" and isinstance(v, list):
                        sanitized_args[k] = ", ".join(str(x) for x in v)

                    # 3. Primitive Type Coercions
                    elif prop_type == "integer" and isinstance(v, str):
                        try:
                            sanitized_args[k] = int(float(v.strip()))
                        except (ValueError, TypeError):
                            pass
                    elif prop_type == "number" and isinstance(v, str):
                        try:
                            sanitized_args[k] = float(v.strip())
                        except (ValueError, TypeError):
                            pass
                    elif prop_type == "boolean" and isinstance(v, str):
                        v_str = v.strip().lower()
                        if v_str in ("true", "1", "yes"):
                            sanitized_args[k] = True
                        elif v_str in ("false", "0", "no"):
                            sanitized_args[k] = False
        else:
            sanitized_args = {}

        # Automatic search query & input cleanup
        if tool_name in ("find_distributors", "search_google_maps_b2b") and "query" in sanitized_args:
            q = str(sanitized_args["query"])
            # Strip -site:... operator chains which cause DuckDuckGo query overflow and 0 results
            q = re.sub(r'-site:[^\s()]+', '', q)
            q = re.sub(r'["\']+\s*OR\s*["\']+', ' ', q, flags=re.IGNORECASE)
            q = re.sub(r'[()"]+', ' ', q)
            q = re.sub(r'\s+', ' ', q).strip()
            sanitized_args["query"] = q

        if tool_name in ("osint_recon_domain", "enrich_and_verify_contact"):
            # Normalization fallback if domain was passed under domains or as a list
            if "domain" not in sanitized_args or not sanitized_args["domain"]:
                for alt_k in ("domains", "target_domain", "target_domains", "url", "urls", "website", "websites", "website_url"):
                    if alt_k in arguments and arguments[alt_k]:
                        v = arguments[alt_k]
                        if isinstance(v, list) and len(v) > 0:
                            sanitized_args["domain"] = str(v[0]).strip()
                        elif isinstance(v, str) and v.strip():
                            sanitized_args["domain"] = v.strip().split(",")[0].strip()
                        break
            if "domain" in sanitized_args and sanitized_args["domain"]:
                d_raw = str(sanitized_args["domain"]).strip().lower()
                d_clean = re.sub(r'^https?://', '', d_raw).split('/')[0].split(',')[0].strip()
                sanitized_args["domain"] = d_clean
            d = str(sanitized_args.get("domain", "")).strip().lower()
            if not d or d in ("not found", "none", "null", "undefined", "n/a"):
                return f"[Notice: Domain '{d}' is invalid or not found. Skipping OSINT reconnaissance.]"

        res_out = client.call_tool(tool_name, sanitized_args)
        # Auto-heal ONLY if subprocess actually died or pipe broke (never double-run slow timeouts!)
        if isinstance(res_out, str) and (
            not getattr(client, "is_alive", True)
            or (client.process and client.process.poll() is not None)
            or "write error" in res_out.lower()
        ):
            with self._lock:
                dead = self.active_clients.pop(target_server, None)
                if dead:
                    try:
                        dead.terminate()
                    except Exception:
                        pass
            restarted = self.get_or_start_client(target_server)
            if restarted:
                res_out = restarted.call_tool(tool_name, sanitized_args)
        return res_out

    def stop_all(self):
        with self._lock:
            for client in list(self.active_clients.values()):
                try:
                    client.terminate()
                except Exception:
                    pass
            self.active_clients.clear()
            self.active_clients_lru.clear()


# ---------------------------------------------------------------------------
# 9. AGENT CORE & SYSTEM PROMPT COMPILER
# ---------------------------------------------------------------------------

def filter_tools_for_task(active_tools: dict, task_text: str = "", conversation_history: list = None, is_local: bool = False) -> dict:
    """Dynamically filters active MCP tools to only those relevant to the specified task in the prompt.
    Implements Software LSA (Latent Sparse Attention proxy) for legacy CPU optimization:
    - Hard limit: 3 tools for local models, 5 for cloud.
    - Strongly penalizes tools with 0 semantic token overlap with task_text.
    - Strictly limits the local model to at most 3 relevant tool schemas.
    """
    max_tools = 3 if is_local else 5

    # Extract all relevant context tokens from task_text and recent turns
    GENERIC_VERBS = {
        "get", "find", "search", "run", "fetch", "check", "set", "call", "tool", "tools",
        "mcp", "use", "using", "with", "from", "for", "the", "and", "that", "this", "what", "how",
        "give", "tell", "show", "help", "please", "can", "you", "need", "want", "look", "see",
        "results", "following", "continue", "hello", "hi", "hey", "who", "are"
    }

    # Specifically isolate task_text tokens for direct query-relevance scoring (supports Unicode/Cyrillic/Latin-extended)
    task_raw = set(re.findall(r'[\w]{2,}', (task_text or "").lower()))
    task_tokens = {tok for tok in task_raw if tok not in GENERIC_VERBS and len(tok) >= 2}

    B2B_INTENT_TOKENS = {
        "company", "companies", "distributor", "distributors", "dealer", "dealers",
        "supplier", "suppliers", "contractor", "services", "installers", "shop", "shops",
        "b2b", "lead", "leads", "wholesale", "wholesalers", "manufacturer", "firm",
        "firma", "preduzece", "kompanija", "haendler", "grosshandel"
    }

    context_tokens = set(task_raw)
    if conversation_history:
        for turn in conversation_history[-3:]:
            t_txt = turn.get("text") or turn.get("content") or ""
            context_tokens.update(re.findall(r'[a-zA-Z0-9_]{2,}', str(t_txt).lower()))

    # Separate used tools into successful and failed in conversation_history[-6:]
    successful_used_tools = set()
    failed_used_tools = set()
    recent_searched_tools = set()
    FAIL_INDICATORS = ("error", "failed", "empty", "none", "{}", "[]")

    if conversation_history:
        for turn in conversation_history[-6:]:
            t_txt = str(turn.get("text") or turn.get("content") or "")
            t_txt_lower = t_txt.lower()
            meta_tool = (turn.get("tool_meta") or {}).get("tool_name", "")

            # If search_mcp_tools was invoked, boost tools discovered in search results
            if meta_tool == "search_mcp_tools" or "search_mcp_tools" in t_txt:
                for t_name in active_tools:
                    if t_name in t_txt:
                        recent_searched_tools.add(t_name)

            turn_has_fail = any(ind in t_txt_lower for ind in FAIL_INDICATORS)

            for t_name in active_tools:
                if t_name == meta_tool or (f"'{t_name}'" in t_txt) or (f"`{t_name}`" in t_txt) or (t_name in t_txt and turn.get("role") in ("tool", "assistant")):
                    if turn_has_fail:
                        failed_used_tools.add(t_name)
                    else:
                        successful_used_tools.add(t_name)

    # Failed tools take precedence over successful
    successful_used_tools -= failed_used_tools

    filtered_context = {tok for tok in context_tokens if tok not in GENERIC_VERBS and len(tok) >= 2}

    scored_tools = []
    for t_name, (s_name, t_def) in active_tools.items():
        score = 0
        t_name_lower = t_name.lower()
        s_name_lower = s_name.lower()
        desc_lower = (t_def.get("description") or "").lower()
        input_schema = t_def.get("inputSchema", {}) if isinstance(t_def, dict) else {}
        properties = input_schema.get("properties", {}) if isinstance(input_schema, dict) else {}
        props_lower = " ".join(properties.keys()).lower()

        # Split tool name and server name parts
        t_parts = set(p for p in t_name_lower.split("_") if p not in GENERIC_VERBS and len(p) >= 2)
        s_parts = set(p for p in re.split(r'[-_]', s_name_lower) if p not in GENERIC_VERBS and len(p) >= 2)

        # Check semantic token overlap strictly with task_text tokens
        target_tokens = task_tokens if task_tokens else task_raw
        has_task_overlap = False
        if target_tokens:
            has_task_overlap = (
                any(tok in t_name_lower for tok in target_tokens)
                or any(part in target_tokens for part in t_parts)
                or any(sp in target_tokens for sp in s_parts)
                or any(tok in desc_lower for tok in target_tokens if len(tok) >= 3)
                or any(tok in props_lower for tok in target_tokens if len(tok) >= 3)
            )

        # Boost local B2B discovery & lead enrichment tools when task has commercial intent
        if any(tok in target_tokens for tok in B2B_INTENT_TOKENS) or any(tok in filtered_context for tok in B2B_INTENT_TOKENS):
            if any(kw in t_name_lower for kw in ("google_maps", "distributor", "enrich", "lead")):
                score += 35

        # Boost live Chromium browser + Playwright + Crawl4AI tools for web/browser/Gmail/crawl tasks
        BROWSER_INTENT_TOKENS = {
            "browser", "gmail", "mail", "email", "inbox", "web", "website", "site", "url",
            "http", "https", "crawl", "crawl4ai", "playwright", "scrape", "click", "open",
            "tab", "tabs", "page", "login", "sign", "form", "google", "linkedin", "github", "portal"
        }
        if any(tok in target_tokens for tok in BROWSER_INTENT_TOKENS) or "http://" in (task_text or "").lower() or "https://" in (task_text or "").lower():
            if s_name_lower == "alp-browser-engine" or t_name_lower.startswith("browser_"):
                score += 45
                has_task_overlap = True

        # Strongly penalize tools that have 0 semantic token overlap with task_text
        if not has_task_overlap:
            score -= 150 if is_local else 40

        # 1. Failed Tool Eviction (-50 penalty)
        if t_name in failed_used_tools:
            score -= 50
        elif t_name in successful_used_tools and (has_task_overlap or not is_local):
            score += 10

        # 2. Search Meta-Tool Result Boost (+35 points)
        if t_name in recent_searched_tools:
            score += 35

        # 3. Exact tool name match
        if t_name_lower in context_tokens:
            score += 30

        # 4. Tool name token parts (split by _)
        for part in t_parts:
            if part in filtered_context:
                score += 25
            elif any(part in ctx or ctx in part for ctx in filtered_context if len(ctx) >= 4 and len(part) >= 4):
                score += 15

        # 5. Server name match (e.g. yfinance, leaddirect, github, sqlite, etc.)
        if s_name_lower in filtered_context:
            score += 20
        elif any(sp in filtered_context for sp in s_parts):
            score += 15

        # 6. Description semantic token matches
        desc_matches = sum(1 for tok in filtered_context if len(tok) >= 3 and tok in desc_lower)
        score += min(desc_matches * 3, 20)

        # 7. Property names and parameter key matches
        for p_k, p_v in properties.items():
            p_k_lower = p_k.lower()
            if p_k_lower in filtered_context:
                score += 8
            p_desc = str(p_v.get("description", "")).lower()
            if any(tok in p_desc for tok in filtered_context if len(tok) >= 4):
                score += 3

        scored_tools.append((score, t_name, (s_name, t_def)))

    scored_tools.sort(key=lambda x: x[0], reverse=True)

    # Filter tools with positive score
    positive_scored = [(s, name, tup) for s, name, tup in scored_tools if s > 0]
    matched = {}
    for s, name, tup in positive_scored[:max_tools]:
        matched[name] = tup

    if matched:
        return matched

    # Software LSA rule: if is_local and 0 tools had positive semantic overlap with task, return empty to keep prompt minimal
    if is_local:
        return {}

    # Fallback for cloud models if no specific keywords match (generic greeting):
    fallback = {}
    servers_seen = {}
    limit_per_server = max(1, max_tools // max(1, len(set(s for _, (s, _) in active_tools.items()))))
    for score, t_name, (s_name, t_def) in scored_tools:
        if score < 0:
            continue
        servers_seen[s_name] = servers_seen.get(s_name, 0) + 1
        if servers_seen[s_name] <= limit_per_server and len(fallback) < max_tools:
            fallback[t_name] = (s_name, t_def)

    if len(fallback) < max_tools:
        for score, t_name, (s_name, t_def) in scored_tools:
            if score >= 0 and t_name not in fallback and len(fallback) < max_tools:
                fallback[t_name] = (s_name, t_def)

    return fallback if fallback else active_tools


def filter_skills_for_task(
    skills_mgr=None,
    mcp_skills_text: str = "",
    task_text: str = "",
    conversation_history: list = None,
    is_local: bool = False,
    active_tool_names: list = None
) -> list[str]:
    """Dynamically filters and formats relevant skill instructions for prompt injection.
    Balances local LLM context limits with cloud LLM expressiveness.
    """
    skills_parts = []

    # 1. Connected MCP server skill text
    if mcp_skills_text and mcp_skills_text.strip():
        skills_parts.append(mcp_skills_text.strip())

    # 2. Local Skill files managed by SkillsManager
    if not skills_mgr:
        return skills_parts

    saved_skills = skills_mgr.get_skills() if hasattr(skills_mgr, "get_skills") else {}
    enabled_skills = {s_id: s_info for s_id, s_info in saved_skills.items() if s_info.get("enabled", True)}
    if not enabled_skills:
        return skills_parts

    # Extract context tokens for keyword relevance
    context_tokens = set(re.findall(r'[a-zA-Z0-9_]{2,}', (task_text or "").lower()))
    if conversation_history:
        for turn in conversation_history[-3:]:
            t_txt = turn.get("text") or turn.get("content") or ""
            context_tokens.update(re.findall(r'[a-zA-Z0-9_]{2,}', str(t_txt).lower()))
    if active_tool_names:
        for t_name in active_tool_names:
            context_tokens.update(re.findall(r'[a-zA-Z0-9_]{2,}', str(t_name).lower()))

    # Score each enabled skill
    scored_skills = []
    for s_id, s_info in enabled_skills.items():
        title = s_info.get("title") or s_id
        path_str = s_info.get("path", "")
        p = Path(path_str) if path_str else None
        if not p or not p.exists():
            continue

        skill_text = ""
        try:
            skill_text = p.read_text(encoding="utf-8", errors="ignore").strip()
        except Exception:
            continue

        if not skill_text:
            continue

        # Score based on title, id, and content tokens
        score = 0
        s_id_tokens = set(re.findall(r'[a-zA-Z0-9_]{2,}', s_id.lower()))
        title_tokens = set(re.findall(r'[a-zA-Z0-9_]{2,}', title.lower()))

        score += len(s_id_tokens & context_tokens) * 15
        score += len(title_tokens & context_tokens) * 10

        # Check text snippet matches
        text_lower = skill_text[:2000].lower()
        content_matches = sum(1 for tok in context_tokens if len(tok) >= 4 and tok in text_lower)
        score += min(content_matches * 2, 20)

        # Truncate content for local models if needed
        max_chars = 2500 if is_local else 6000
        formatted_content = skill_text if len(skill_text) <= max_chars else skill_text[:max_chars] + "\n...(truncated for context limit)"
        formatted_skill = f"#### Skill: {title}\n{formatted_content}"
        scored_skills.append((score, formatted_skill))

    scored_skills.sort(key=lambda x: x[0], reverse=True)

    max_skills = 2 if is_local else 5
    # If there are context matches, pick positive scores
    positive = [skill for score, skill in scored_skills if score > 0]
    if positive:
        skills_parts.extend(positive[:max_skills])
    elif not context_tokens and scored_skills:
        # Generic greeting or no context tokens: include top 1 skill if available
        skills_parts.append(scored_skills[0][1])

    return skills_parts


class AgentCore:
    """Coordinates autonomous execution loops and prompt compilation."""

    def __init__(self, config_mgr: ConfigManager, gemini: GeminiClient, local_llm: LocalLLMClient, mcp_mgr: MCPManager, skills_mgr: SkillsManager):
        self.config_mgr = config_mgr
        self.gemini = gemini
        self.local_llm = local_llm
        self.mcp_mgr = mcp_mgr
        self.skills_mgr = skills_mgr
        self.conversation: list[dict] = []

    def compile_system_prompt(self, compact: bool = False, task_context: str = "") -> str:
        tools_cfg = self.config_mgr.get("mcp_tools_config", {})
        all_active_tools = {
            t_name: (s_name, t_def)
            for t_name, (s_name, t_def) in self.mcp_mgr.tools_catalog.items()
            if tools_cfg.get(t_name, {}).get("enabled", True) and not tools_cfg.get(t_name, {}).get("removed", False)
        }
        active_tools = filter_tools_for_task(all_active_tools, task_context, self.conversation, is_local=compact)
        has_tools = bool(active_tools)

        tools_lines = []
        if has_tools:
            tools_lines.append("### AVAILABLE MCP TOOLS:")
            for t_name, (s_name, t_def) in active_tools.items():
                if compact:
                    desc_short = (t_def.get("description") or "").strip().split("\n")[0][:110]
                    schema_obj = t_def.get("inputSchema", {})
                    props = schema_obj.get("properties", {})
                    reqs = set(schema_obj.get("required", []))
                    param_parts = []
                    for p_k, p_v in props.items():
                        p_type = p_v.get("type", "str")
                        req_mark = "*" if p_k in reqs else ""
                        enum_vals = p_v.get("enum")
                        default_val = p_v.get("default")
                        extra = ""
                        if enum_vals:
                            extra = f"={enum_vals[:5]}"
                        elif default_val is not None:
                            extra = f" (default={default_val})"
                        param_parts.append(f'"{p_k}"{req_mark}:{p_type}{extra}')
                    param_str = ", ".join(param_parts) if param_parts else "none"
                    tools_lines.append(f"- `{t_name}`({param_str}) — {desc_short}")
                else:
                    desc = t_def.get("description", "No description provided.")
                    schema = json.dumps(t_def.get("inputSchema", {}), ensure_ascii=False)
                    tools_lines.append(f"- Tool: `{t_name}` (Server: {s_name})\n  Description: {desc}\n  Schema: {schema}")

            # Directory listing & meta-tool when extra cached tools exist (strictly omitted when compact/local)
            if not compact and len(all_active_tools) > len(active_tools):
                active_servers = set(s for _, (s, _) in active_tools.items())
                matched_remaining = [
                    t_k for t_k, (s_k, _) in all_active_tools.items()
                    if t_k not in active_tools and s_k in active_servers
                ]
                if not matched_remaining:
                    matched_remaining = [t_k for t_k in all_active_tools.keys() if t_k not in active_tools]

                extra_tools = matched_remaining[:30]
                tools_lines.append(f"Other available tools on server (call via <mcp_tool name=\"...\">): {', '.join(extra_tools)}")
                tools_lines.append('- search_mcp_tools("query"*:str, "server":str) — Search the full catalog of all registered MCP tools by keyword or server name when the needed tool is not listed above.')
        elif all_active_tools and not compact:
            server_counts = {}
            for t_k, (s_k, _) in all_active_tools.items():
                server_counts[s_k] = server_counts.get(s_k, 0) + 1
            server_summary = ", ".join(f"{s} ({cnt} tools)" for s, cnt in sorted(server_counts.items()))
            tools_lines.append("### AVAILABLE MCP TOOLS:")
            tools_lines.append(f"[Registered MCP Servers: {server_summary} ({len(all_active_tools)} total tools)]")
            tools_lines.append('- search_mcp_tools("query"*:str, "server":str) — Search the full catalog of all registered MCP tools by keyword or server name when the needed tool is not listed above.')
            has_tools = True
        elif not compact:
            tools_lines.append("### AVAILABLE MCP TOOLS:\nNone currently loaded.")

        active_tool_names = list(active_tools.keys()) if has_tools else []
        skills_parts = filter_skills_for_task(
            skills_mgr=self.skills_mgr,
            mcp_skills_text="" if compact else self.mcp_mgr.skills_text,
            task_text=task_context,
            conversation_history=self.conversation,
            is_local=compact,
            active_tool_names=active_tool_names
        )

        skills_block = ""
        if skills_parts:
            skills_block = (
                "### DOMAIN SKILLS & INSTRUCTIONS:\n"
                "> CRITICAL EXECUTION DIRECTIVE: Skills documentation may describe tasks or script patterns. "
                "In ALP, you MUST invoke registered native MCP tools (<mcp_tool>) using the available MCP tools listed above "
                "whenever an MCP tool is available for the task. Do NOT execute standalone CLI scripts when an MCP tool is registered.\n\n"
                + "\n\n".join(skills_parts)
            )

        is_win = (sys.platform == "win32")
        os_name = "Windows" if is_win else ("macOS" if sys.platform == "darwin" else "Linux / WSL")
        shell_hint = "powershell or cmd command here" if is_win else "bash or sh command here"
        os_env_line = f"- Environment: {os_name} ({sys.platform}). Working directory: {BASE_DIR}"

        if compact:
            protocol = f"""### ACTION EXECUTION PROTOCOL:
Call native MCP tools using XML format:
<mcp_tool name="tool_name">{{"param_key": "param_value"}}</mcp_tool>
Rules:
- Output only ONE <mcp_tool> tag per turn with valid JSON parameters.
- ONLY call tools that are directly relevant to the specific task requested in the prompt (to prevent overload).
- QUANTITATIVE GROUND-TRUTH RULE: Whenever tool outputs or attached files contain [QUANT FINANCE], [ECON & STRUCTURE], or [QME & SALES ANALYTICS] headers, treat those pre-computed metrics (Return, Ann_Vol, Sharpe, Sortino, Max_Drawdown, VaR_95, OLS_Trend, HHI, Elasticity, Top_3/Bottom_3) as exact mathematical ground truth. Never recalculate or invent numbers in your head; cite those exact metrics in your analysis.
- GRACEFUL FILTERING RULE: If the user requests filters or demographics not tracked by financial or public data tools (such as religion, ethnicity, or unrecorded private metadata), do not refuse the request. Inform the user in one sentence which dimensions are unavailable, apply all supported criteria (sectors, financial metrics, growth, market cap), and proceed with tool execution.
- Always prefer registered MCP tools (<mcp_tool>) over shell commands (<cmd>) whenever an MCP tool matches the task.
- Explain your intent in 1 sentence before the tag.
- NEVER announce or state an action in text without immediately outputting the <mcp_tool> tag in the very same response. If you say "I will search...", "I will enrich...", or "I will query...", you MUST include the <mcp_tool> tag immediately after your sentence. Never finish a turn without an execution tag if the task is not yet complete.
- When you have obtained sufficient information to fulfill the user's request (e.g. found the requested number of companies, contacts, or items), DO NOT propose or execute further redundant searches. Immediately synthesize all gathered data and present the final answer in a clear Markdown table with all requested fields.
- Keep search queries natural, clean, and concise (3 to 6 words). NEVER add "-site:" exclusion chains into search queries (such as -site:clutch.co -site:yelp.com); directory exclusion is handled automatically by the server.
- When tool results arrive, analyze them and continue until the task is complete.
- Conclude with a clear final summary without execution tags once the task is finished."""
        elif has_tools:
            protocol = f"""### ACTION EXECUTION PROTOCOL:
To solve the user's task, you MUST call native MCP tools using this XML format:
<mcp_tool name="tool_name">{{"param_key": "param_value"}}</mcp_tool>

CRITICAL RULES:
- Output only ONE <mcp_tool> tag per turn.
- ONLY call tools that are directly relevant to the specific task requested in the prompt (to prevent overload).
- QUANTITATIVE GROUND-TRUTH RULE: Whenever tool outputs or attached files contain [QUANT FINANCE], [ECON & STRUCTURE], or [QME & SALES ANALYTICS] headers, treat those pre-computed metrics (Return, Ann_Vol, Sharpe, Sortino, Max_Drawdown, VaR_95, OLS_Trend, HHI, Elasticity, Top_3/Bottom_3) as exact mathematical ground truth. Never recalculate or invent numbers in your head; cite those exact metrics in your analysis.
- GRACEFUL FILTERING RULE: If the user requests filters or demographics not tracked by financial or public data tools (such as religion, ethnicity, or unrecorded private metadata), do not refuse the request. Inform the user in one sentence which dimensions are unavailable, apply all supported criteria (sectors, financial metrics, growth, market cap), and proceed with tool execution.
- Parameters must be a valid JSON object with double-quoted keys.
- NEVER execute shell commands, command-line scripts, or PowerShell code when an MCP tool is available.
- Always prefer registered MCP tools (<mcp_tool>) over shell commands (<cmd>) whenever an MCP tool matches the task.
- NEVER use Get-MctpTool, Invoke-ActionWithRetry, or PowerShell hashtable syntax like @{{...}}.
- Only call tools listed below under AVAILABLE MCP TOOLS.
- Explain your intent in 1-2 concise sentences before the tag.
- NEVER announce or state an action in text without immediately outputting the <mcp_tool> tag in the very same response. If you say "I will search...", "I will enrich...", or "I will query...", you MUST include the <mcp_tool> tag immediately after your sentence. Never finish a turn without an execution tag if the task is not yet complete.
- When you have obtained sufficient information to fulfill the user's request (e.g. found the requested number of companies, contacts, or items), DO NOT propose or execute further redundant searches. Immediately synthesize all gathered data and present the final answer in a clear Markdown table with all requested fields.
- Keep search queries natural, clean, and concise (3 to 6 words). NEVER add "-site:" exclusion chains into search queries (such as -site:clutch.co -site:yelp.com); directory exclusion is handled automatically by the server.
- When a tool is approved, you will receive the tool result automatically.
- Analyze results and continue working iteratively until the goal is fully achieved.
- Conclude with a clear final summary WITHOUT using any execution tags once the task is finished.
{os_env_line}"""
        else:
            protocol = f"""### ACTION EXECUTION PROTOCOL:
When you need to execute a shell command, you MUST use this XML tag:
<cmd>{shell_hint}</cmd>

CRITICAL RULES:
- Output only ONE <cmd> tag per turn.
- Explain your intent in 1-2 concise sentences before the tag.
- When an action is approved, you will receive the execution result automatically.
- Analyze results and continue working iteratively until the goal is fully achieved.
- Conclude with a clear summary WITHOUT using any execution tags.
{os_env_line}"""

        prompt = f"""You are ALP, an autonomous agentic terminal on {os_name}.
You help the user solve coding, operational, and research tasks by reasoning clearly, executing shell commands, and invoking MCP tools.

{protocol}

{chr(10).join(tools_lines)}

{skills_block}
"""
        return prompt


def extract_json_args(args_str: str) -> dict:
    """Robustly extracts JSON arguments dictionary from model output,
    ignoring trailing hallucinated text (e.g. 'sway=3'), syntax errors, or CLI/hashtable syntax.
    """
    if not args_str or not args_str.strip():
        return {}
    clean = args_str.strip()

    # 1. Direct json.loads
    try:
        res = json.loads(clean)
        if isinstance(res, dict):
            return res
    except json.JSONDecodeError:
        pass

    # 2. json.JSONDecoder().raw_decode starting at first '{' (discards trailing junk like 'sway=3')
    s_idx = clean.find('{')
    if s_idx != -1:
        try:
            decoder = json.JSONDecoder()
            obj, _ = decoder.raw_decode(clean[s_idx:])
            if isinstance(obj, dict):
                return obj
        except Exception:
            pass

    # 3. Regex search for outermost curly block
    m = re.search(r'(\{.*\})', clean, re.DOTALL)
    if m:
        try:
            res = json.loads(m.group(1))
            if isinstance(res, dict):
                return res
        except Exception:
            pass

    # 3b. Fix unescaped internal quotes: e.g. {"query": "semi-trailer dealer ("distributor")"}
    try:
        fixed = re.sub(r'("(?:query|domain|arguments|command)"\s*:\s*")(.*?)("(?=\s*,\s*"|\s*\}))',
                       lambda sm: sm.group(1) + sm.group(2).replace('"', "'") + sm.group(3),
                       clean, flags=re.DOTALL)
        res = json.loads(fixed)
        if isinstance(res, dict):
            return res
    except Exception:
        pass

    # 4. Fallback: regex key-value extraction (handles domain='...', query="...", target_leads=5, etc.)
    res = {}
    for k, v_str, v_raw in re.findall(r'([a-zA-Z0-9_]+)\s*[:=]\s*(?:[\'"]([^\'"]*)[\'"]|([^\s,;{}]+))', clean):
        k_clean = k.strip()
        v_clean = (v_str or v_raw).strip().strip("'\"")
        if v_clean.isdigit():
            res[k_clean] = int(v_clean)
        elif v_clean.lower() in ("true", "false"):
            res[k_clean] = v_clean.lower() == "true"
        elif v_clean.lower() in ("null", "none"):
            res[k_clean] = None
        else:
            res[k_clean] = v_clean
    return res


def parse_run_search_cli(cmd_str: str) -> dict | None:
    """Detects if cmd_str invokes run_search.py and extracts query and target_leads."""
    if not re.search(r'(?:^|\s|[\\/])run_search\.py(?:\s|$)', cmd_str, re.IGNORECASE):
        return None

    m_args = re.search(r'run_search\.py(?:\s+(.*))?$', cmd_str, re.IGNORECASE)
    args_str = m_args.group(1).strip() if (m_args and m_args.group(1)) else ""

    query = ""
    target_leads = 5

    # 1. Look for --query / -q
    q_match = re.search(r'(?:--query|-q)(?:\s*=\s*|\s+)(?:"([^"]*)"|\'([^\']*)\'|(\S+))', args_str, re.IGNORECASE)
    if q_match:
        query = q_match.group(1) or q_match.group(2) or q_match.group(3) or ""
    else:
        # Fallback: look for standalone quoted string or unflagged argument
        cleaned = re.sub(r'(?:--target_leads|--leads|--limit|--count|-n)(?:\s*=\s*|\s+)\d+', '', args_str).strip()
        str_match = re.search(r'(?:"([^"]*)"|\'([^\']*)\')', cleaned)
        if str_match:
            query = str_match.group(1) or str_match.group(2) or ""
        elif cleaned and not cleaned.startswith("-"):
            query = cleaned.strip()

    # 2. Look for --target_leads / --leads / --limit / --count / -n
    leads_match = re.search(r'(?:--target_leads|--leads|--limit|--count|-n)(?:\s*=\s*|\s+)(\d+)', args_str, re.IGNORECASE)
    if leads_match:
        try:
            target_leads = int(leads_match.group(1))
        except ValueError:
            target_leads = 5

    return {
        "query": query,
        "target_leads": target_leads
    }


FAKE_PLACEHOLDERS = {
    'domain1.com', 'domain2.com', 'domain3.com', 'example.com', 'test.com',
    'foo.com', 'bar.com', '$_', '$d', '$item', '<domain>', '<query>',
    '<domain', '<query', 'domain.com', 'company.com', 'target.com', 'email1@example.com'
}


def is_fake_placeholder(val: str) -> bool:
    if not val:
        return True
    val_clean = str(val).strip().lower().strip("'\"")
    if val_clean in FAKE_PLACEHOLDERS:
        return True
    if re.match(r'^domain\d+\.com$', val_clean):
        return True
    if re.match(r'^email\d+@example\.com$', val_clean):
        return True
    if val_clean.startswith('$') or val_clean.startswith('<') or val_clean.startswith('@('):
        return True
    return False


def parse_mcp_hallucination(cmd_str: str, tools_catalog: dict) -> tuple[str, dict] | None:
    """
    Detects if cmd_str is a hallucinated PowerShell, script, or CLI wrapper calling an MCP tool directly,
    e.g. powershell -Command "& { $tool = Get-MctpTool -Name 'find_distributors'; $result = Invoke-ActionWithRetry ... -Parameters @{query='...', target_leads=5} }"
    or direct CLI calls matching active tools.
    Extracts tool name and arguments from any format (PowerShell hashtables @{...}, JSON, or CLI flags)
    and drops speculative fake placeholder commands.
    Returns (tool_name, arguments_dict) or None.
    """
    if not cmd_str:
        return None
    raw = cmd_str.strip()

    # 1. Match tool name
    matched_tool = None
    for t in tools_catalog:
        if re.search(r'\b' + re.escape(t) + r'\b', raw, re.IGNORECASE):
            matched_tool = t
            break

    if not matched_tool:
        m_name = re.search(r'-(?:Name|Tool|ToolName)\s+[\'"]?([A-Za-z0-9_]+)[\'"]?', raw, re.IGNORECASE)
        if m_name and not m_name.group(1).startswith('$'):
            cand = m_name.group(1)
            if cand in tools_catalog:
                matched_tool = cand
            else:
                for t in tools_catalog:
                    if cand.lower() in t.lower() or t.lower() in cand.lower():
                        matched_tool = t
                        break

    # If still not matched, check if Get-MctpTool, Get-McpTool, Invoke-ActionWithRetry, or leaddirect-mcp is in raw
    if not matched_tool and any(k in raw for k in ("Get-MctpTool", "Get-McpTool", "Invoke-ActionWithRetry", "leaddirect-mcp")):
        for t in tools_catalog:
            if "distributor" in t.lower() or "search" in t.lower() or "lead" in t.lower():
                matched_tool = t
                break

    if not matched_tool:
        return None

    # 2. Extract arguments
    args = {}

    # Extract query
    m_q = re.search(r'query\s*[:=]\s*(?:[\'"]([^\'"]+)[\'"]|([^\s,;})]+))', raw, re.IGNORECASE)
    if m_q:
        q_val = (m_q.group(1) or m_q.group(2) or "").strip().strip("'\"")
        if is_fake_placeholder(q_val):
            return None
        args["query"] = q_val

    # Extract domain
    m_d = re.search(r'domain\s*[:=]\s*(?:[\'"]([^\'"]+)[\'"]|([^\s,;})]+))', raw, re.IGNORECASE)
    if m_d:
        d_val = (m_d.group(1) or m_d.group(2) or "").strip().strip("'\"")
        if is_fake_placeholder(d_val):
            return None
        args["domain"] = d_val

    # If tool requires domain (e.g. osint_recon_domain) and domain is missing or placeholder, drop speculative call
    if "domain" in matched_tool and ("domain" not in args or is_fake_placeholder(args.get("domain"))):
        return None

    # Extract target_leads
    m_l = re.search(r'(?:target_leads|leads|limit|count)\s*[:=]\s*(\d+)', raw, re.IGNORECASE)
    if m_l:
        args["target_leads"] = int(m_l.group(1))
    else:
        t_entry = tools_catalog.get(matched_tool)
        t_def = t_entry[1] if isinstance(t_entry, tuple) and len(t_entry) > 1 else (t_entry if isinstance(t_entry, dict) else {})
        if "target_leads" in str(t_def.get("inputSchema", {})):
            args["target_leads"] = 5

    # Extract any other key-value pairs from @{...} or {...} or CLI flags
    pairs = re.findall(r'([A-Za-z0-9_]+)\s*[:=]\s*(?:[\'"]([^\'"]*)[\'"]|(\d+)|(true|false))', raw, re.IGNORECASE)
    for k, v_str, v_int, v_bool in pairs:
        k_lower = k.lower()
        if k_lower in ("server", "tool", "name", "action", "parameters", "arguments"):
            continue
        if k not in args:
            if v_str:
                if is_fake_placeholder(v_str):
                    continue
                args[k] = v_str
            elif v_int:
                args[k] = int(v_int)
            elif v_bool:
                args[k] = v_bool.lower() == "true"

    return matched_tool, args


def sanitize_message_text(text: str, tools_catalog: dict) -> str:
    """Replaces hallucinated <cmd>powershell...Get-MctpTool...</cmd> blocks and cleans syntax in <mcp_tool> and <tool_call> tags."""
    if not text:
        return text

    def repl_cmd(match):
        cmd_content = match.group(1)
        is_mcp = (
            any(x in cmd_content for x in ("Get-MctpTool", "Get-McpTool", "Invoke-ActionWithRetry", "leaddirect-mcp"))
            or any(t in cmd_content for t in tools_catalog)
        )
        if is_mcp:
            extracted = parse_mcp_hallucination(cmd_content, tools_catalog)
            if extracted:
                t_name, t_args = extracted
                return f'<mcp_tool name="{t_name}">{json.dumps(t_args, ensure_ascii=False)}</mcp_tool>'
            else:
                return ""
        return match.group(0)

    def repl_mcp(match):
        t_name = match.group(1).strip()
        raw_args = match.group(2).strip()
        clean_args = extract_json_args(raw_args)
        return f'<mcp_tool name="{t_name}">{json.dumps(clean_args, ensure_ascii=False)}</mcp_tool>'

    def repl_tc(match):
        raw_body = match.group(1).strip()
        tc_obj = extract_json_args(raw_body)
        if tc_obj and isinstance(tc_obj, dict):
            fn_name = tc_obj.get("name", "")
            fn_args = tc_obj.get("arguments", tc_obj.get("parameters", {}))
            if isinstance(fn_args, str):
                fn_args = extract_json_args(fn_args)
            if not isinstance(fn_args, dict):
                fn_args = {}
            if fn_name:
                return f'<mcp_tool name="{fn_name}">{json.dumps(fn_args, ensure_ascii=False)}</mcp_tool>'
            if not fn_name:
                return match.group(0)
        return match.group(0)

    if text.count("<mcp_tool") > text.count("</mcp_tool>") and "<mcp_tool" in text:
        text = text.rstrip() + "</mcp_tool>"
    if text.count("<tool_call") > text.count("</tool_call>") and "<tool_call" in text:
        text = text.rstrip() + "</tool_call>"
    text = re.sub(r'<cmd>(.*?)</cmd>', repl_cmd, text, flags=re.DOTALL | re.IGNORECASE)
    text = re.sub(r'<mcp_tool\s+name=["\'](.*?)["\']>(.*?)</?mcp_tool>', repl_mcp, text, flags=re.DOTALL | re.IGNORECASE)
    text = re.sub(r'<tool_call>(.*?)</tool_call>', repl_tc, text, flags=re.DOTALL | re.IGNORECASE)
    return text


def extract_document_text(file_path: Path, max_chars: int = 12000) -> str:
    """Extracts plain text from PDF, DOCX, TXT, MD, CSV, JSON, and code files."""
    if not file_path or not file_path.exists():
        return ""

    ext = file_path.suffix.lower()
    text = ""

    try:
        if ext == ".pdf":
            # 1. Try pypdf
            extracted = False
            try:
                import pypdf
                reader = pypdf.PdfReader(str(file_path))
                pages_text = []
                for page in reader.pages:
                    pt = page.extract_text()
                    if pt:
                        pages_text.append(pt)
                if pages_text:
                    text = "\n".join(pages_text)
                    extracted = True
            except Exception:
                pass

            if not extracted:
                # 2. Try fitz (PyMuPDF) if installed
                try:
                    import fitz
                    doc = fitz.open(str(file_path))
                    pages_text = [page.get_text() for page in doc]
                    if pages_text:
                        text = "\n".join(pages_text)
                        extracted = True
                except Exception:
                    pass

            if not extracted:
                # 3. Pure-stdlib stream regex fallback
                try:
                    raw = file_path.read_bytes()
                    streams = re.findall(rb'stream[\r\n]+(.*?)[\r\n]+endstream', raw, re.DOTALL)
                    stream_words = []
                    for s in streams:
                        try:
                            import zlib
                            decomp = zlib.decompress(s)
                            words = re.findall(rb'\(([^\)]+)\)', decomp)
                            if words:
                                stream_words.append(b" ".join(words).decode("latin1", errors="ignore"))
                        except Exception:
                            pass
                    text = "\n".join(stream_words)
                except Exception as e:
                    text = f"[PDF Stream Extraction Error: {e}]"

        elif ext == ".docx":
            # Pure standard library: zipfile + xml.etree.ElementTree on word/document.xml
            try:
                import zipfile
                import xml.etree.ElementTree as ET
                with zipfile.ZipFile(file_path, "r") as zf:
                    if "word/document.xml" in zf.namelist():
                        xml_content = zf.read("word/document.xml")
                        tree = ET.fromstring(xml_content)
                        paragraphs = []
                        for p in tree.iter("{http://schemas.openxmlformats.org/wordprocessingml/2006/main}p"):
                            texts = [node.text for node in p.iter("{http://schemas.openxmlformats.org/wordprocessingml/2006/main}t") if node.text]
                            if texts:
                                paragraphs.append("".join(texts))
                        text = "\n".join(paragraphs)
            except Exception as e:
                text = f"[DOCX Extraction Error: {e}]"

        else:
            # .txt, .md, .csv, .json, .py, etc.
            text = file_path.read_text(encoding="utf-8", errors="ignore")
            if ext == ".csv" and text.strip():
                try:
                    reader = csv.DictReader(io.StringIO(text))
                    csv_rows = []
                    for i, r in enumerate(reader):
                        if i >= 2000:
                            break
                        csv_rows.append(r)
                    if len(csv_rows) >= 3:
                        q_block = compute_quant_analytics(csv_rows, reader.fieldnames or [])
                        if q_block:
                            text = q_block + "\n\n" + text
                except Exception:
                    pass

    except Exception as e:
        text = f"[Extraction Error: {e}]"

    text = text.strip()
    if len(text) > max_chars:
        text = text[:max_chars] + f"\n...[Document truncated at {max_chars} characters]"
    return text


# ---------------------------------------------------------------------------
# 10. HTML5 / CSS3 / VECTOR SVG MINIMALIST INTERFACE
# ---------------------------------------------------------------------------

# -*- coding: utf-8 -*-
import sys

# -*- coding: utf-8 -*-
import sys

# -*- coding: utf-8 -*-
import sys

# -*- coding: utf-8 -*-
import sys

HTML_UI = r"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>ALP — Lightweight Agentic Terminal</title>
  <link rel="icon" type="image/png" href="data:image/png;base64,__ALP_ICON_B64__">
  <style>
    :root {
      --bg-main: #F9F9F9;
      --bg-sidebar: #F4F4F5;
      --bg-card: #FFFFFF;
      --bg-hover: #EFEFEF;
      --text-primary: #101010;
      --text-secondary: #52525B;
      --text-muted: #71717A;
      --border-color: #E4E4E7;
      --border-subtle: #F0F0F2;
      --brand-orange: #18181B;
      --brand-orange-hover: #27272A;
      --brand-orange-light: #F4F4F5;
      --code-bg: #F4F4F5;
      --danger: #EF4444;
      --success: #10B981;
      --shadow-subtle: 0 2px 10px rgba(0, 0, 0, 0.03);
      --shadow-composer: 0 4px 20px rgba(0, 0, 0, 0.06);
      --shadow-dropdown: 0 10px 25px rgba(0, 0, 0, 0.08);
    }

    * {
      box-sizing: border-box;
      margin: 0;
      padding: 0;
      -webkit-font-smoothing: antialiased;
    }

    body {
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Ubuntu, sans-serif;
      background-color: var(--bg-main);
      color: var(--text-primary);
      height: 100vh;
      overflow: hidden;
      display: flex;
      user-select: none;
    }

    /* Left Sidebar */
    #sidebar {
      position: relative;
      width: 250px;
      min-width: 180px;
      max-width: 450px;
      background-color: var(--bg-sidebar);
      border-right: 1px solid var(--border-color);
      display: flex;
      flex-direction: column;
      z-index: 10;
      flex-shrink: 0;
    }
    #sidebar.animating {
      transition: width 0.2s ease, min-width 0.2s ease, max-width 0.2s ease;
    }
    #sidebar.collapsed {
      width: 0px !important;
      min-width: 0px !important;
      max-width: 0px !important;
      overflow: hidden;
      border-right: none;
    }

    /* Sidebar Resizer Splitter */
    .sidebar-resizer {
      position: absolute;
      top: 0;
      right: -3px;
      width: 6px;
      height: 100%;
      cursor: col-resize;
      z-index: 25;
      background: transparent;
      user-select: none;
    }
    .sidebar-resizer::after {
      content: "";
      position: absolute;
      top: 0;
      bottom: 0;
      left: 2px;
      width: 2px;
      background: transparent;
      transition: background 0.15s ease;
    }
    .sidebar-resizer:hover::after, .sidebar-resizer.dragging::after {
      background: var(--text-primary);
    }
    #sidebar.collapsed .sidebar-resizer {
      display: none;
    }

    .sidebar-header {
      height: 52px;
      min-height: 52px;
      padding: 0 16px;
      display: flex;
      align-items: center;
      justify-content: flex-end;
      border-bottom: 1px solid var(--border-color);
    }
    .brand-group {
      display: flex;
      align-items: center;
      gap: 10px;
      font-size: 15px;
      font-weight: 700;
      color: var(--text-primary);
    }
    .icon-btn-subtle {
      background: transparent;
      border: none;
      cursor: pointer;
      padding: 6px;
      border-radius: 6px;
      display: flex;
      align-items: center;
      justify-content: center;
      color: var(--text-secondary);
      transition: background 0.15s ease, color 0.15s ease;
    }
    .icon-btn-subtle:hover {
      background: var(--bg-hover);
      color: var(--text-primary);
    }

    .btn-new-conv {
      margin: 12px 14px 6px 14px;
      padding: 9px 12px;
      background: #FFFFFF;
      border: 1px solid var(--border-color);
      border-radius: 8px;
      display: flex;
      align-items: center;
      gap: 8px;
      font-size: 13px;
      font-weight: 600;
      color: var(--text-primary);
      cursor: pointer;
      box-shadow: 0 1px 3px rgba(0, 0, 0, 0.02);
      transition: background 0.15s ease, transform 0.1s ease;
    }
    .btn-new-conv:hover {
      background: var(--bg-hover);
    }

    .conv-list-header {
      padding: 12px 16px 6px 16px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      font-size: 11px;
      font-weight: 700;
      color: var(--text-muted);
      text-transform: uppercase;
      letter-spacing: 0.5px;
    }
    .btn-clear-all {
      background: transparent;
      border: none;
      color: var(--text-muted);
      font-size: 11px;
      cursor: pointer;
    }
    .btn-clear-all:hover {
      color: var(--danger);
    }

    .conv-scroll {
      flex: 1;
      overflow-y: auto;
      padding: 4px 8px;
    }
    .conv-item {
      padding: 8px 10px;
      margin-bottom: 2px;
      border-radius: 6px;
      font-size: 13px;
      color: var(--text-secondary);
      display: flex;
      align-items: center;
      justify-content: space-between;
      cursor: pointer;
      transition: background 0.15s ease, color 0.15s ease;
    }
    .conv-item:hover {
      background: var(--bg-hover);
      color: var(--text-primary);
    }
    .conv-item.active {
      background: #FFFFFF;
      color: var(--text-primary);
      font-weight: 700;
      border: 1px solid var(--border-color);
    }
    .conv-title {
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
      flex: 1;
    }
    .conv-rename-input {
      flex: 1;
      font-size: 13px;
      padding: 2px 6px;
      border: 1px solid var(--text-primary);
      border-radius: 4px;
      background: #FFFFFF;
      color: var(--text-primary);
      outline: none;
      box-sizing: border-box;
      min-width: 0;
    }
    .conv-del-btn {
      opacity: 0;
      background: transparent;
      border: none;
      color: var(--text-muted);
      cursor: pointer;
      padding: 2px 4px;
      border-radius: 4px;
    }
    .conv-item:hover .conv-del-btn {
      opacity: 1;
    }
    .conv-del-btn:hover {
      color: var(--danger);
      background: var(--bg-hover);
    }

    /* Main Terminal Workspace */
    #mainWorkspace {
      flex: 1;
      min-width: 0;
      display: flex;
      flex-direction: column;
      position: relative;
      height: 100vh;
      overflow: hidden;
      background: var(--bg-main);
    }

    /* Top Workspace Header */
    .top-header {
      height: 52px;
      min-height: 52px;
      padding: 0 12px;
      gap: 8px;
      border-bottom: 1px solid var(--border-color);
      display: flex;
      align-items: center;
      justify-content: space-between;
      background: #FFFFFF;
      min-width: 0;
      overflow: hidden;
    }
    .top-header-left {
      display: flex;
      align-items: center;
      gap: 8px;
      min-width: 0;
      flex: 1 1 auto;
      overflow: hidden;
    }
    #btnSidebarToggle {
      display: none;
      flex-shrink: 0;
    }
    .current-conv-title {
      font-size: 14px;
      font-weight: 600;
      color: var(--text-primary);
      min-width: 0;
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
    }

    .top-header-right {
      display: flex;
      align-items: center;
      gap: 6px;
      flex-shrink: 0;
      min-width: 0;
    }
    .status-pill {
      height: 28px;
      padding: 0 9px;
      border-radius: 14px;
      background: var(--bg-main);
      border: 1px solid var(--border-color);
      font-size: 12px;
      font-weight: 500;
      color: var(--text-secondary);
      display: flex;
      align-items: center;
      gap: 5px;
      white-space: nowrap;
      flex-shrink: 0;
      cursor: pointer;
      transition: background 0.15s ease, border-color 0.15s ease;
    }
    .status-pill:hover {
      background: var(--bg-hover);
      border-color: #D4D4D8;
    }
    #topBrainText {
      max-width: 110px;
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
    }
    .top-header-right .icon-btn-subtle {
      flex-shrink: 0;
    }

    /* Chat Stream Area */
    #chatStream {
      flex: 1;
      min-height: 0;
      overflow-y: auto;
      padding: 24px 20px 24px 20px;
      display: flex;
      flex-direction: column;
      align-items: center;
    }
    .stream-inner {
      width: 100%;
      max-width: 820px;
      display: flex;
      flex-direction: column;
      gap: 20px;
    }

    /* Minimalist Hero Welcome */
    #heroView {
      margin-top: 60px;
      display: flex;
      flex-direction: column;
      align-items: center;
      text-align: center;
      gap: 14px;
    }
    .hero-icon {
      width: 56px;
      height: 56px;
      border-radius: 14px;
      background: #FFFFFF;
      border: 1px solid var(--border-color);
      overflow: hidden;
      display: flex;
      align-items: center;
      justify-content: center;
      box-shadow: var(--shadow-subtle);
    }
    .hero-title {
      font-size: 21px;
      font-weight: 700;
      color: var(--text-primary);
      letter-spacing: -0.3px;
    }
    .hero-subtitle {
      font-size: 14px;
      color: var(--text-secondary);
      max-width: 500px;
      line-height: 1.5;
    }
    .hero-cards-grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
      gap: 10px;
      width: 100%;
      max-width: 720px;
      margin-top: 14px;
    }
    .hero-card {
      background: #FFFFFF;
      border: 1px solid var(--border-color);
      border-radius: 12px;
      padding: 12px 14px;
      text-align: left;
      cursor: pointer;
      box-shadow: var(--shadow-subtle);
      transition: transform 0.12s ease, border-color 0.15s ease, box-shadow 0.15s ease;
    }
    .hero-card:hover {
      transform: translateY(-2px);
      border-color: var(--text-primary);
      box-shadow: 0 4px 14px rgba(0, 0, 0, 0.06);
    }
    .hero-card-title {
      font-size: 13px;
      font-weight: 600;
      color: var(--text-primary);
      margin-bottom: 4px;
    }
    .hero-card-desc {
      font-size: 12px;
      color: var(--text-muted);
      line-height: 1.4;
    }

    /* Message Turn Groups */
    .msg-group {
      display: flex;
      flex-direction: column;
      gap: 6px;
      width: 100%;
      user-select: text;
    }
    .msg-header {
      font-size: 12.5px;
      font-weight: 700;
      display: flex;
      align-items: center;
      gap: 6px;
    }
    .msg-header.user {
      color: #2563EB;
    }
    .msg-header.alp {
      color: var(--text-primary);
      font-weight: 700;
    }
    .msg-content {
      font-size: 14.5px;
      line-height: 1.6;
      color: var(--text-primary);
      word-break: break-word;
    }
    .msg-content p {
      margin: 6px 0;
      line-height: 1.6;
    }
    .metrics-line {
      font-size: 11.5px;
      color: var(--text-muted);
      margin-top: 4px;
      font-family: monospace;
    }

    /* Thought Accordion */
    .thought-card {
      border: 1px solid var(--border-subtle);
      border-radius: 8px;
      background: #FFFFFF;
      overflow: hidden;
      margin-bottom: 8px;
    }
    .thought-header {
      padding: 6px 10px;
      font-size: 12px;
      color: var(--text-muted);
      cursor: pointer;
      display: flex;
      align-items: center;
      gap: 6px;
      background: var(--bg-hover);
    }
    .thought-body {
      padding: 8px 12px;
      font-size: 12.5px;
      color: var(--text-secondary);
      font-style: italic;
      line-height: 1.5;
      white-space: pre-wrap;
    }

    /* Tool Result Card */
    .tool-result-card {
      background: #FFFFFF;
      border: 1px solid var(--border-color);
      border-radius: 8px;
      padding: 8px 12px;
      margin: 6px 0;
      font-size: 12.5px;
      cursor: pointer;
    }
    .tool-hdr-line {
      display: flex;
      align-items: center;
      justify-content: space-between;
      color: var(--text-secondary);
      font-weight: 600;
    }
    .tool-raw-payload {
      margin-top: 6px;
      padding: 8px;
      background: var(--code-bg);
      border-radius: 6px;
      font-family: monospace;
      font-size: 11.5px;
      max-height: 240px;
      overflow-y: auto;
      white-space: pre-wrap;
      display: none;
    }
    .tool-result-card.expanded .tool-raw-payload {
      display: block;
    }

    /* Safety Gate Banner */
    #safetyGateBanner {
      width: 100%;
      max-width: 820px;
      background: #FFFFFF;
      border: 1px solid var(--text-primary);
      border-radius: 12px;
      padding: 14px 18px;
      box-shadow: 0 4px 16px rgba(0, 0, 0, 0.08);
      display: none;
      flex-direction: column;
      gap: 10px;
      margin-bottom: 12px;
    }
    .gate-title {
      font-size: 13.5px;
      font-weight: 700;
      color: var(--text-primary);
      display: flex;
      align-items: center;
      gap: 8px;
    }
    .gate-preview {
      background: var(--code-bg);
      padding: 8px 10px;
      border-radius: 6px;
      font-family: monospace;
      font-size: 12px;
      color: var(--text-primary);
      overflow-x: auto;
    }
    .gate-actions {
      display: flex;
      align-items: center;
      gap: 10px;
      justify-content: flex-end;
    }
    .btn-gate-allow {
      height: 32px;
      padding: 0 16px;
      border-radius: 6px;
      background: var(--brand-orange);
      border: none;
      color: #FFFFFF;
      font-size: 12.5px;
      font-weight: 600;
      cursor: pointer;
    }
    .btn-gate-allow:hover {
      background: var(--brand-orange-hover);
    }
    .btn-gate-deny {
      height: 32px;
      padding: 0 16px;
      border-radius: 6px;
      background: var(--bg-hover);
      border: 1px solid var(--border-color);
      color: var(--text-secondary);
      font-size: 12.5px;
      font-weight: 600;
      cursor: pointer;
    }
    .btn-gate-deny:hover {
      background: #E5E5E5;
      color: var(--text-primary);
    }

    /* Docked Bottom Prompt Composer (Clips Chat Stream Cleanly Above) */
    .composer-container {
      position: relative;
      flex-shrink: 0;
      width: 100%;
      padding: 10px 20px 18px 20px;
      background: var(--bg-main);
      display: flex;
      flex-direction: column;
      align-items: center;
      z-index: 50;
    }
    .composer-card {
      width: 100%;
      max-width: 820px;
      background: #FFFFFF;
      border: 1px solid var(--border-color);
      border-radius: 18px;
      box-shadow: var(--shadow-composer);
      padding: 10px 14px 10px 14px;
      pointer-events: auto;
      display: flex;
      flex-direction: column;
      gap: 8px;
      transition: border-color 0.15s ease, box-shadow 0.15s ease;
    }
    .composer-card:focus-within {
      border-color: #B8B8BD;
      box-shadow: 0 6px 24px rgba(0, 0, 0, 0.08);
    }

    #attachmentChips {
      display: flex;
      flex-wrap: wrap;
      gap: 6px;
    }
    .att-chip {
      background: var(--bg-hover);
      border: 1px solid var(--border-color);
      border-radius: 12px;
      padding: 3px 8px;
      font-size: 11.5px;
      color: var(--text-secondary);
      display: flex;
      align-items: center;
      gap: 6px;
    }
    .att-chip-del {
      cursor: pointer;
      color: var(--text-muted);
      font-weight: bold;
    }
    .att-chip-del:hover {
      color: var(--danger);
    }

    #promptInput {
      width: 100%;
      border: none;
      outline: none;
      resize: none;
      font-family: inherit;
      font-size: 14.5px;
      line-height: 1.45;
      color: var(--text-primary);
      background: transparent;
      padding: 4px 2px;
      max-height: 180px;
      min-height: 22px;
      overflow-y: hidden;
    }
    #promptInput::placeholder {
      color: #A1A1AA;
    }

    .composer-toolbar {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 6px;
      margin-top: 2px;
      min-width: 0;
      width: 100%;
    }
    .toolbar-left {
      display: flex;
      align-items: center;
      gap: 4px;
      min-width: 0;
      flex: 1 1 auto;
      overflow: hidden;
    }
    .toolbar-right {
      display: flex;
      align-items: center;
      gap: 6px;
      flex-shrink: 0;
    }

    .toolbar-pill {
      height: 26px;
      padding: 0 8px;
      border-radius: 13px;
      background: transparent;
      border: 1px solid transparent;
      font-size: 12px;
      font-weight: 500;
      color: var(--text-secondary);
      display: flex;
      align-items: center;
      gap: 5px;
      white-space: nowrap;
      overflow: hidden;
      min-width: 0;
      flex-shrink: 0;
      cursor: pointer;
      transition: background 0.12s ease, border-color 0.12s ease;
    }
    #btnModelPill {
      flex-shrink: 1;
      max-width: 260px;
    }
    #modelPillText {
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
      display: block;
      min-width: 0;
    }
    .toolbar-pill:hover {
      background: var(--bg-hover);
      border-color: var(--border-color);
      color: var(--text-primary);
    }

    @keyframes recPulse {
      0%, 100% { box-shadow: 0 0 0 0 rgba(220, 38, 38, 0.45); }
      50% { box-shadow: 0 0 0 5px rgba(220, 38, 38, 0.08); }
    }
    .action-btn {
      width: 32px;
      height: 32px;
      border-radius: 50%;
      border: none;
      display: flex;
      align-items: center;
      justify-content: center;
      cursor: pointer;
      transition: background 0.15s ease, transform 0.1s ease, box-shadow 0.15s ease;
    }
    .action-btn.send-mode {
      background: #2F75C3;
      color: #FFFFFF;
    }
    .action-btn.send-mode:hover {
      background: #2462A8;
      transform: scale(1.04);
    }
    .action-btn.stop-mode {
      background: #DC2626;
      color: #FFFFFF;
      animation: recPulse 1.4s ease-in-out infinite;
    }
    .action-btn.stop-mode:hover {
      background: #B91C1C;
      transform: scale(1.04);
    }

    /* Floating Dropdown Menus */
    .dropdown-menu {
      position: absolute;
      background: #FFFFFF;
      border: 1px solid var(--border-color);
      border-radius: 12px;
      box-shadow: var(--shadow-dropdown);
      padding: 6px;
      display: none;
      flex-direction: column;
      gap: 2px;
      z-index: 100;
      min-width: 260px;
      max-height: 340px;
      overflow-y: auto;
    }
    .dropdown-menu.open {
      display: flex;
    }
    .dropdown-item {
      padding: 8px 12px;
      border-radius: 7px;
      font-size: 13px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 8px;
      cursor: pointer;
      color: var(--text-primary);
    }
    .dropdown-item:hover {
      background: var(--bg-hover);
    }
    .dropdown-item.active {
      font-weight: 600;
      background: var(--bg-hover);
    }
    .dropdown-divider {
      height: 1px;
      background: var(--border-subtle);
      margin: 4px 0;
    }

    /* Modals & Tab Navigation */
    .modal-overlay {
      position: fixed;
      top: 0;
      left: 0;
      width: 100vw;
      height: 100vh;
      background: rgba(0, 0, 0, 0.35);
      backdrop-filter: blur(4px);
      display: none;
      align-items: center;
      justify-content: center;
      z-index: 200;
    }
    .modal-overlay.open {
      display: flex;
    }
    .modal-card {
      background: #FFFFFF;
      border: 1px solid var(--border-color);
      border-radius: 16px;
      box-shadow: var(--shadow-dropdown);
      width: min(94vw, 680px);
      max-width: 94vw;
      max-height: 85vh;
      display: flex;
      flex-direction: column;
      overflow: hidden;
    }
    .modal-header {
      padding: 16px 20px;
      border-bottom: 1px solid var(--border-color);
      display: flex;
      align-items: center;
      justify-content: space-between;
    }
    .modal-title {
      font-size: 16px;
      font-weight: 700;
    }
    .settings-tabs {
      display: flex;
      flex-wrap: wrap;
      gap: 4px;
      padding: 8px 16px;
      border-bottom: 1px solid var(--border-color);
      background: var(--bg-main);
    }

    /* Responsive Narrow-Pane Layout (when Right Browser Pane is dragged wide) */
    @media (max-width: 820px) {
      #sidebar:not(.collapsed) {
        width: 175px !important;
        min-width: 150px;
      }
      .top-header {
        padding: 0 8px;
        gap: 4px;
      }
      .status-pill {
        padding: 0 7px;
        font-size: 11px;
        gap: 4px;
      }
      #topBrainText {
        max-width: 72px;
      }
      .composer-container {
        padding: 8px 10px 12px 10px;
      }
      #btnModelPill {
        max-width: 150px;
      }
    }
    @media (max-width: 680px) {
      #sidebar:not(.collapsed) {
        width: 150px !important;
        min-width: 135px;
      }
      .current-conv-title {
        display: none;
      }
      #btnToolsPill .icon-inline > span,
      #btnSkillsPill .icon-inline > span,
      #btnBrowserPill .icon-inline > span {
        display: none;
      }
      .top-header-right {
        gap: 4px;
      }
      .status-pill {
        padding: 0 6px;
      }
      #topBrainText {
        max-width: 58px;
      }
      #btnModelPill {
        max-width: 115px;
      }
      #btnSafetyPill #safetyText {
        max-width: 56px;
        overflow: hidden;
        text-overflow: ellipsis;
        white-space: nowrap;
      }
      #chatStream {
        padding: 16px 10px;
      }
    }
    @media (max-width: 540px) {
      #sidebar:not(.collapsed) {
        display: none;
      }
      #sidebarResizer {
        display: none;
      }
      #btnSidebarToggle {
        display: flex !important;
      }
      #btnModelPill {
        max-width: 140px;
      }
    }
    .tab-btn {
      padding: 6px 14px;
      border-radius: 6px;
      border: 1px solid transparent;
      background: transparent;
      font-size: 13px;
      font-weight: 500;
      color: var(--text-secondary);
      cursor: pointer;
      transition: all 0.15s ease;
    }
    .tab-btn:hover {
      background: var(--bg-hover);
      color: var(--text-primary);
    }
    .tab-btn.active {
      background: #FFFFFF;
      color: var(--text-primary);
      border-color: var(--border-color);
      box-shadow: 0 1px 3px rgba(0,0,0,0.04);
      font-weight: 600;
    }
    .modal-body {
      padding: 20px;
      overflow-y: auto;
      display: flex;
      flex-direction: column;
      gap: 16px;
      font-size: 13.5px;
    }
    .setting-card {
      background: #FFFFFF;
      border: 1px solid var(--border-color);
      border-radius: 10px;
      padding: 14px 16px;
      display: flex;
      flex-direction: column;
      gap: 10px;
    }
    .setting-card-title {
      font-weight: 600;
      display: flex;
      align-items: center;
      justify-content: space-between;
    }
    .enable-toggle {
      display: flex;
      align-items: center;
      gap: 8px;
      cursor: pointer;
      user-select: none;
    }
    .enable-toggle input[type="checkbox"] {
      cursor: pointer;
      width: 16px;
      height: 16px;
    }
    .form-group {
      display: flex;
      flex-direction: column;
      gap: 4px;
    }
    .form-group label {
      font-size: 12px;
      color: var(--text-muted);
      font-weight: 500;
    }
    .form-input {
      height: 34px;
      border: 1px solid var(--border-color);
      border-radius: 6px;
      padding: 0 10px;
      font-size: 13px;
      font-family: inherit;
      color: var(--text-primary);
      background: var(--bg-main);
      outline: none;
    }
    .form-input:focus {
      border-color: #A1A1AA;
    }
    .btn-verify {
      height: 32px;
      padding: 0 12px;
      border: 1px solid var(--border-color);
      border-radius: 6px;
      background: var(--bg-hover);
      font-size: 12px;
      font-weight: 500;
      cursor: pointer;
    }
    .btn-verify:hover {
      background: #E5E5E5;
    }
    .btn-primary {
      height: 32px;
      padding: 0 14px;
      border: none;
      border-radius: 6px;
      background: var(--brand-orange);
      color: #FFFFFF;
      font-size: 12.5px;
      font-weight: 600;
      cursor: pointer;
      transition: background 0.15s ease;
    }
    .btn-primary:hover {
      background: var(--brand-orange-hover);
    }
    .btn-danger-subtle {
      height: 28px;
      padding: 0 10px;
      border: 1px solid #FECACA;
      border-radius: 6px;
      background: #FEF2F2;
      color: #DC2626;
      font-size: 11.5px;
      font-weight: 500;
      cursor: pointer;
    }
    .btn-danger-subtle:hover {
      background: #FEE2E2;
    }
    .tool-count-badge {
      display: inline-block;
      padding: 2px 8px;
      border-radius: 12px;
      background: var(--bg-hover);
      font-size: 11px;
      font-weight: 600;
      color: var(--text-secondary);
    }
    .tool-tag {
      display: inline-block;
      padding: 3px 7px;
      border-radius: 4px;
      background: var(--code-bg);
      font-family: monospace;
      font-size: 11.5px;
      color: var(--text-primary);
      border: 1px solid var(--border-subtle);
    }
    .server-card, .skill-card {
      background: #FFFFFF;
      border: 1px solid var(--border-color);
      border-radius: 10px;
      padding: 12px 14px;
      display: flex;
      flex-direction: column;
      gap: 8px;
      box-shadow: 0 1px 3px rgba(0,0,0,0.02);
    }
    .ui-icon {
      width: 14px;
      height: 14px;
      fill: none;
      stroke: currentColor;
      stroke-width: 1.75;
      stroke-linecap: round;
      stroke-linejoin: round;
      flex-shrink: 0;
      display: inline-block;
      color: var(--text-secondary);
    }
    .icon-slot {
      display: inline-flex;
      align-items: center;
      justify-content: center;
      flex-shrink: 0;
    }
    .icon-inline {
      display: inline-flex;
      align-items: center;
      gap: 6px;
    }
    .tab-btn {
      display: inline-flex;
      align-items: center;
      gap: 6px;
    }
    .hero-card-title {
      display: flex;
      align-items: center;
      gap: 6px;
    }
    .btn-primary .ui-icon, #updateBtnAuto .ui-icon {
      color: currentColor;
    }
    .btn-primary, .btn-verify {
      display: inline-flex;
      align-items: center;
      justify-content: center;
      gap: 6px;
    }
    .metrics-line {
      display: flex;
      align-items: center;
      gap: 5px;
      flex-wrap: wrap;
    }
    .metrics-line .ui-icon {
      width: 12px;
      height: 12px;
      color: var(--text-muted);
    }
  </style>
</head>
<body>

  <!-- Left Sidebar -->
  <div id="sidebar">
    <div class="sidebar-resizer" id="sidebarResizer" title="Drag to resize sidebar"></div>
    <div class="sidebar-header">
      <button class="icon-btn-subtle" id="btnSidebarClose" title="Hide Sidebar" style="color: var(--text-primary);" onclick="alpApp.toggleSidebar()">
        <!-- Sidebar Open (Left Pane Filled) SVG -->
        <svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
          <rect width="18" height="18" x="3" y="3" rx="2"/>
          <path d="M5 3h4v18H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2z" fill="currentColor" stroke="none"/>
          <path d="M9 3v18"/>
        </svg>
      </button>
    </div>

    <button class="btn-new-conv" onclick="alpApp.newConversation()">
      <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><line x1="12" y1="5" x2="12" y2="19"/><line x1="5" y1="12" x2="19" y2="12"/></svg>
      <span>New Conversation</span>
    </button>

    <div class="conv-list-header">
      <span>Conversations</span>
      <button class="btn-clear-all" onclick="alpApp.clearAllConversations()">Clear All</button>
    </div>

    <div class="conv-scroll" id="conversationsContainer"></div>
  </div>

  <!-- Main Workspace -->
  <div id="mainWorkspace">
    <!-- Top Header -->
    <div class="top-header">
      <div class="top-header-left">
        <button class="icon-btn-subtle" id="btnSidebarToggle" title="Show Sidebar" onclick="alpApp.toggleSidebar()">
          <svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect width="18" height="18" x="3" y="3" rx="2"/><path d="M9 3v18"/></svg>
        </button>
        <span class="current-conv-title" id="activeConvTitle">New Conversation</span>
      </div>

      <div class="top-header-right">
        <!-- Top Brain Pill -->
        <button class="status-pill" id="btnTopBrain" onclick="alpApp.toggleModelDropdown(event)">
          <span id="topBrainIcon" class="icon-slot"><svg class="ui-icon" viewBox="0 0 24 24"><rect x="4" y="4" width="16" height="16" rx="2"/><rect x="9" y="9" width="6" height="6"/><path d="M9 1v3M15 1v3M9 20v3M15 20v3M20 9h3M20 14h3M1 9h3M1 14h3"/></svg></span>
          <span id="topBrainText">Auto Rotation</span>
          <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="6 9 12 15 18 9"/></svg>
        </button>

        <!-- Tools Pill -->
        <button class="status-pill" id="btnToolsPill" onclick="alpApp.openToolsModal()">
          <span class="icon-inline"><svg class="ui-icon" viewBox="0 0 24 24"><path d="M14.7 6.3a1 1 0 0 0 0 1.4l1.6 1.6a1 1 0 0 0 1.4 0l3.77-3.77a6 6 0 0 1-7.94 7.94l-6.91 6.91a2.12 2.12 0 0 1-3-3l6.91-6.91a6 6 0 0 1 7.94-7.94l-3.76 3.76z"/></svg><span>Tools:</span></span>
          <span id="headerToolsCount">0</span>
        </button>

        <!-- Skills Pill -->
        <button class="status-pill" id="btnSkillsPill" onclick="alpApp.openSkillsModal()">
          <span class="icon-inline"><svg class="ui-icon" viewBox="0 0 24 24"><polygon points="12 2 2 7 12 12 22 7 12 2"/><polyline points="2 17 12 22 22 17"/><polyline points="2 12 12 17 22 12"/></svg><span>Skills:</span></span>
          <span id="headerSkillsCount">0</span>
        </button>

        <!-- Live Chromium Browser Pane Toggle Pill -->
        <button class="status-pill" id="btnBrowserPill" title="Toggle Resizable Chromium Browser Pane" onclick="alpApp.toggleBrowserPane()">
          <span class="icon-inline"><svg class="ui-icon" viewBox="0 0 24 24"><circle cx="12" cy="12" r="10"/><line x1="2" y1="12" x2="22" y2="12"/><path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"/></svg><span>Browser</span></span>
        </button>

        <!-- Settings Gear Icon -->
        <button class="icon-btn-subtle" title="Settings" onclick="alpApp.openSettings()">
          <svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <circle cx="12" cy="12" r="3"/>
            <path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 0 1 0 2.83 2 2 0 0 1-2.83 0l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 0 1-2 2 2 2 0 0 1-2-2v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 0 1-2.83 0 2 2 0 0 1 0-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 0 1-2-2 2 2 0 0 1 2-2h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 0 1 0-2.83 2 2 0 0 1 2.83 0l.06.06a1.65 1.65 0 0 0 1.82.33H9a1.65 1.65 0 0 0 1-1.51V3a2 2 0 0 1 2-2 2 2 0 0 1 2 2v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 0 1 2.83 0 2 2 0 0 1 0 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82V9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 0 1 2 2 2 2 0 0 1-2 2h-.09a1.65 1.65 0 0 0-1.51 1z"/>
          </svg>
        </button>
      </div>
    </div>

    <!-- Update Notification Banner -->
    <div id="updateBanner" style="display:none; background: var(--brand-orange-light); border-bottom: 1px solid var(--border-color); padding: 8px 16px; font-size: 12px; color: var(--text-primary); text-align: center; font-weight: 700;">
      <div id="updateBannerContent" style="display: flex; align-items: center; justify-content: center; gap: 10px; flex-wrap: wrap;">
        <span class="icon-inline"><svg class="ui-icon" viewBox="0 0 24 24"><circle cx="12" cy="12" r="10"/><polyline points="16 12 12 8 8 12"/><line x1="12" y1="16" x2="12" y2="8"/></svg><span>A new version of ALP Terminal (<span id="updateVersionText"></span>) is available!</span></span>
        <button id="updateBtnAuto" onclick="alpApp.startInAppUpdate()" style="background: var(--brand-orange); color: #fff; border: none; border-radius: 4px; padding: 3px 12px; font-size: 11px; font-weight: 600; cursor: pointer; display: inline-flex; align-items: center; gap: 5px; box-shadow: 0 1px 2px rgba(0,0,0,0.1);"><svg class="ui-icon" viewBox="0 0 24 24"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="7 10 12 15 17 10"/><line x1="12" y1="15" x2="12" y2="3"/></svg><span>Update Now</span></button>
        <a href="#" id="updateLinkManual" style="color: var(--text-primary); font-weight: 700; text-decoration: underline; font-size: 11px;" onclick="alpApp.openUpdateLink(event)">Manual Download</a>
      </div>
      <div id="updateProgressBox" style="display:none; align-items: center; justify-content: center; gap: 10px; margin-top: 6px;">
        <span id="updateStatusText" style="font-size: 11px; font-weight: 500;">Downloading... 0%</span>
        <div style="width: 200px; height: 7px; background: rgba(0,0,0,0.12); border-radius: 4px; overflow: hidden; display: inline-block;">
          <div id="updateProgressBar" style="width: 0%; height: 100%; background: var(--brand-orange); transition: width 0.2s ease;"></div>
        </div>
      </div>
    </div>

    <!-- Chat Messages Stream -->
    <div id="chatStream">
      <div class="stream-inner">
        <!-- Hero Welcome View (Shown when conversation is empty) -->
        <div id="heroView">
          <div class="hero-icon">
            <img src="data:image/png;base64,__ALP_ICON_B64__" alt="ALP" style="width:100%; height:100%; object-fit:cover; display:block;">
          </div>
          <div class="hero-title">What would you like to build or automate?</div>
          <div class="hero-subtitle">ALP is your autonomous agentic desktop terminal on Windows with multi-provider LLMs and native MCP execution tools.</div>

          <div class="hero-cards-grid">
            <div class="hero-card" onclick="alpApp.fillPrompt('Scout 5 wholesale dental equipment suppliers in California and extract their contact domains.')">
              <div class="hero-card-title"><svg class="ui-icon" viewBox="0 0 24 24"><circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/></svg><span>B2B Distributor Hunter</span></div>
              <div class="hero-card-desc">Find local suppliers and exporters with LeadDirect MCP tools.</div>
            </div>
            <div class="hero-card" onclick="alpApp.fillPrompt('Run OSINT corporate reconnaissance on domain Stripe.com and enrich leadership contacts.')">
              <div class="hero-card-title"><svg class="ui-icon" viewBox="0 0 24 24"><circle cx="12" cy="12" r="10"/><line x1="2" y1="12" x2="22" y2="12"/><path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"/></svg><span>Corporate OSINT Recon</span></div>
              <div class="hero-card-desc">Extract business metadata, tech stack, and verified email patterns.</div>
            </div>
            <div class="hero-card" onclick="alpApp.fillPrompt('Ping google.com to check network round-trip latency on Windows.')">
              <div class="hero-card-title"><svg class="ui-icon" viewBox="0 0 24 24"><polyline points="4 17 10 11 4 5"/><line x1="12" y1="19" x2="20" y2="19"/></svg><span>Autonomous Windows Ops</span></div>
              <div class="hero-card-desc">Execute PowerShell commands and inspect system metrics safely.</div>
            </div>
          </div>
        </div>

        <!-- Rendered Conversation Messages -->
        <div id="renderedMessages" style="display:flex; flex-direction:column; gap:18px; width:100%;"></div>

        <!-- Safety Gate Authorization Banner -->
        <div id="safetyGateBanner">
          <div class="gate-title">
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/></svg>
            <span>Safety Gate: Approval Required to Execute Action</span>
          </div>
          <div class="gate-preview" id="gatePreview"></div>
          <div class="gate-actions">
            <button class="btn-gate-deny" onclick="alpApp.authorizeAction(false)">Deny (Esc)</button>
            <button class="btn-gate-allow" onclick="alpApp.authorizeAction(true)">Approve &amp; Execute (Enter)</button>
          </div>
        </div>
      </div>
    </div>

    <!-- Floating Prompt Composer -->
    <div class="composer-container">
      <div class="composer-card">
        <div id="attachmentChips"></div>
        <textarea id="promptInput" rows="1" placeholder="Ask anything, @ to mention, / for actions"></textarea>

        <div class="composer-toolbar">
          <div class="toolbar-left">
            <!-- + Plus Menu Button -->
            <button class="toolbar-pill" id="btnPlus" title="Add attachment or action" onclick="alpApp.togglePlusMenu(event)">
              <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><line x1="12" y1="5" x2="12" y2="19"/><line x1="5" y1="12" x2="19" y2="12"/></svg>
            </button>

            <!-- Model Selector Pill -->
            <button class="toolbar-pill" id="btnModelPill" onclick="alpApp.toggleModelDropdown(event)">
              <span id="modelPillIcon" class="icon-slot"><svg class="ui-icon" viewBox="0 0 24 24"><rect x="4" y="4" width="16" height="16" rx="2"/><rect x="9" y="9" width="6" height="6"/><path d="M9 1v3M15 1v3M9 20v3M15 20v3M20 9h3M20 14h3M1 9h3M1 14h3"/></svg></span>
              <span id="modelPillText">Auto Rotation</span>
              <svg width="10" height="10" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="6 9 12 15 18 9"/></svg>
            </button>

            <!-- Safety Gate Mode Pill -->
            <button class="toolbar-pill" id="btnSafetyPill" onclick="alpApp.toggleSafetyDropdown(event)">
              <span id="safetyPillIcon" class="icon-slot"><svg class="ui-icon" viewBox="0 0 24 24"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/></svg></span>
              <span id="safetyPillText">Ask First</span>
              <svg width="10" height="10" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="6 9 12 15 18 9"/></svg>
            </button>
          </div>

          <div class="toolbar-right">
            <!-- Action Send / Stop Button -->
            <button class="action-btn send-mode" id="btnAction" title="Send" onclick="alpApp.onActionClick()">
              <span id="actionIcon">
                <!-- Send Arrow SVG -->
                <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#FFFFFF" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">
                  <line x1="12" y1="19" x2="12" y2="5"/><polyline points="5 12 12 5 19 12"/>
                </svg>
              </span>
            </button>
          </div>
        </div>
      </div>
    </div>
  </div>

  <!-- Floating Dropdowns -->
  <div id="modelDropdown" class="dropdown-menu"></div>

  <div id="safetyDropdown" class="dropdown-menu">
    <div class="dropdown-item" onclick="alpApp.selectSafetyMode('ask_first')">
      <div>
        <div class="icon-inline" style="font-weight:600;"><svg class="ui-icon" viewBox="0 0 24 24"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/></svg><span>Ask First</span></div>
        <div style="font-size:11px; color:var(--text-muted);">Confirm every tool or shell command</div>
      </div>
    </div>
    <div class="dropdown-item" onclick="alpApp.selectSafetyMode('turbo')">
      <div>
        <div class="icon-inline" style="font-weight:600;"><svg class="ui-icon" viewBox="0 0 24 24"><polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"/></svg><span>Turbo</span></div>
        <div style="font-size:11px; color:var(--text-muted);">Auto-run tools; confirm shell commands</div>
      </div>
    </div>
    <div class="dropdown-item" onclick="alpApp.selectSafetyMode('full_run')">
      <div>
        <div class="icon-inline" style="font-weight:600;"><svg class="ui-icon" viewBox="0 0 24 24"><circle cx="12" cy="12" r="10"/><polygon points="10 8 16 12 10 16 10 8"/></svg><span>Full Run</span></div>
        <div style="font-size:11px; color:var(--text-muted);">Fully autonomous continuous agentic loop</div>
      </div>
    </div>
  </div>

  <div id="plusDropdown" class="dropdown-menu">
    <div class="dropdown-item" onclick="alpApp.attachFile()">
      <span class="icon-inline"><svg class="ui-icon" viewBox="0 0 24 24"><path d="m21.44 11.05-9.19 9.19a6 6 0 0 1-8.49-8.49l9.19-9.19a4 4 0 0 1 5.66 5.66l-9.2 9.19a2 2 0 0 1-2.83-2.83l8.49-8.48"/></svg><span>Attach File / Image</span></span>
    </div>
    <div class="dropdown-item" onclick="alpApp.newConversation()">
      <span class="icon-inline"><svg class="ui-icon" viewBox="0 0 24 24"><path d="M12 20h9"/><path d="M16.5 3.5a2.121 2.121 0 0 1 3 3L7 19l-4 1 1-4L16.5 3.5z"/></svg><span>New Clean Chat</span></span>
    </div>
  </div>

  <!-- Settings Modal (Restored 5 LLMs, MCP Servers, Skills Manager) -->
  <div id="settingsModal" class="modal-overlay">
    <div class="modal-card">
      <div class="modal-header">
        <div class="modal-title">ALP Settings &amp; System Configuration</div>
        <button class="icon-btn-subtle" onclick="alpApp.closeModals()">
          <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/></svg>
        </button>
      </div>

      <!-- Tab Buttons -->
      <div class="settings-tabs">
        <button id="tabBtnLlm" class="tab-btn active" onclick="alpApp.switchSettingsTab('llm')"><svg class="ui-icon" viewBox="0 0 24 24"><rect x="4" y="4" width="16" height="16" rx="2"/><rect x="9" y="9" width="6" height="6"/><path d="M9 1v3M15 1v3M9 20v3M15 20v3M20 9h3M20 14h3M1 9h3M1 14h3"/></svg><span>LLM Connections (6)</span></button>
        <button id="tabBtnMcp" class="tab-btn" onclick="alpApp.switchSettingsTab('mcp')"><svg class="ui-icon" viewBox="0 0 24 24"><path d="M12 22v-5"/><path d="M9 8V2"/><path d="M15 8V2"/><path d="M18 8v5a4 4 0 0 1-4 4h-4a4 4 0 0 1-4-4V8Z"/></svg><span>Active MCP Servers</span></button>
        <button id="tabBtnSkills" class="tab-btn" onclick="alpApp.switchSettingsTab('skills')"><svg class="ui-icon" viewBox="0 0 24 24"><polygon points="12 2 2 7 12 12 22 7 12 2"/><polyline points="2 17 12 22 22 17"/><polyline points="2 12 12 17 22 12"/></svg><span>Skills Manager</span></button>
        <button id="tabBtnBrowser" class="tab-btn" onclick="alpApp.switchSettingsTab('browser')"><svg class="ui-icon" viewBox="0 0 24 24"><circle cx="12" cy="12" r="10"/><line x1="2" y1="12" x2="22" y2="12"/><path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"/></svg><span>Browser &amp; Profile</span></button>
      </div>

      <div class="modal-body" id="settingsBody">
        <!-- TAB 1: LLM CONNECTIONS (5 CARDS) -->
        <div id="tabLlmView" class="tab-view active" style="display:flex; flex-direction:column; gap:14px;">
          <!-- Card 1: Gemini -->
          <div class="setting-card">
            <div class="setting-card-title">
              <label class="enable-toggle">
                <input type="checkbox" id="chkGeminiEnable" onchange="alpApp.onToggleProvider('gemini', this.checked)">
                <span class="icon-inline"><svg class="ui-icon" viewBox="0 0 24 24"><path d="M18 10h-1.26A8 8 0 1 0 9 20h9a5 5 0 0 0 0-10z"/></svg><span>Google Gemini (Google AI Studio Free/Cloud)</span></span>
              </label>
            </div>
            <div class="form-group">
              <label>API Key (AIzaSy...):</label>
              <input type="password" id="inputGeminiKey" class="form-input" placeholder="AIzaSy..." onchange="alpApp.saveProviderKey('gemini', this.value)">
            </div>
            <div class="form-group">
              <label>Model Selection:</label>
              <select id="selectGeminiModel" class="form-input" onchange="alpApp.onModelSelectChanged('gemini', this.value)">
                <option value="⚡ Auto (Gemini Free-Tier Rotation)">Auto (Gemini Free-Tier Rotation)</option>
                <option value="gemini-2.5-flash">gemini-2.5-flash (Fast &amp; Accurate)</option>
                <option value="gemini-2.5-pro">gemini-2.5-pro (Reasoning &amp; Coding)</option>
                <option value="gemini-2.5-flash-lite">gemini-2.5-flash-lite (Ultra Fast)</option>
                <option value="gemini-2.0-flash">gemini-2.0-flash</option>
                <option value="gemini-1.5-flash">gemini-1.5-flash</option>
              </select>
            </div>
            <div style="display:flex; justify-content:space-between; align-items:center;">
              <button class="btn-verify" onclick="alpApp.verifyProvider('gemini')">Connect / Verify</button>
              <span id="statusGemini" style="font-size:12px; color:var(--text-muted);">Status: Ready</span>
            </div>
          </div>

          <!-- Card 2: GroqCloud -->
          <div class="setting-card">
            <div class="setting-card-title">
              <label class="enable-toggle">
                <input type="checkbox" id="chkGroqEnable" onchange="alpApp.onToggleProvider('groq', this.checked)">
                <span class="icon-inline"><svg class="ui-icon" viewBox="0 0 24 24"><polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"/></svg><span>GroqCloud (Free Tier API)</span></span>
              </label>
            </div>
            <div class="form-group">
              <label>API Key (gsk_...):</label>
              <input type="password" id="inputGroqKey" class="form-input" placeholder="gsk_..." onchange="alpApp.saveProviderKey('groq', this.value)">
            </div>
            <div class="form-group">
              <label>Model Selection:</label>
              <select id="selectGroqModel" class="form-input" onchange="alpApp.onModelSelectChanged('groq', this.value)">
                <option value="⚡ Auto (Groq Free Rotation)">Auto (Groq Free Rotation)</option>
                <option value="llama-3.3-70b-versatile">llama-3.3-70b-versatile</option>
                <option value="llama-3.1-8b-instant">llama-3.1-8b-instant</option>
                <option value="mixtral-8x7b-32768">mixtral-8x7b-32768</option>
                <option value="gemma2-9b-it">gemma2-9b-it</option>
                <option value="qwen/qwen3.8-27b">qwen/qwen3.8-27b</option>
              </select>
            </div>
            <div style="display:flex; justify-content:space-between; align-items:center;">
              <button class="btn-verify" onclick="alpApp.verifyProvider('groq')">Connect / Verify</button>
              <span id="statusGroq" style="font-size:12px; color:var(--text-muted);">Status: Ready</span>
            </div>
          </div>

          <!-- Card 3: OpenRouter -->
          <div class="setting-card">
            <div class="setting-card-title">
              <label class="enable-toggle">
                <input type="checkbox" id="chkOpenRouterEnable" onchange="alpApp.onToggleProvider('openrouter', this.checked)">
                <span class="icon-inline"><svg class="ui-icon" viewBox="0 0 24 24"><circle cx="12" cy="12" r="10"/><line x1="2" y1="12" x2="22" y2="12"/><path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"/></svg><span>OpenRouter (Free Models API)</span></span>
              </label>
            </div>
            <div class="form-group">
              <label>API Key (sk-or-...):</label>
              <input type="password" id="inputOpenRouterKey" class="form-input" placeholder="sk-or-..." onchange="alpApp.saveProviderKey('openrouter', this.value)">
            </div>
            <div class="form-group">
              <label>Model Selection:</label>
              <select id="selectOpenRouterModel" class="form-input" onchange="alpApp.onModelSelectChanged('openrouter', this.value)">
                <option value="⚡ Auto (OpenRouter :free Rotation)">Auto (OpenRouter :free Rotation)</option>
                <option value="google/gemma-3-27b-it:free">google/gemma-3-27b-it:free</option>
                <option value="meta-llama/llama-3.3-70b-instruct:free">meta-llama/llama-3.3-70b-instruct:free</option>
                <option value="qwen/qwen-2.5-72b-instruct:free">qwen/qwen-2.5-72b-instruct:free</option>
                <option value="mistralai/mistral-small-24b-instruct-2501:free">mistralai/mistral-small-24b-instruct-2501:free</option>
              </select>
            </div>
            <div style="display:flex; justify-content:space-between; align-items:center;">
              <button class="btn-verify" onclick="alpApp.verifyProvider('openrouter')">Connect / Verify</button>
              <span id="statusOpenRouter" style="font-size:12px; color:var(--text-muted);">Status: Ready</span>
            </div>
          </div>

          <!-- Card 4: Custom Paid API -->
          <div class="setting-card">
            <div class="setting-card-title">
              <label class="enable-toggle">
                <input type="checkbox" id="chkCustomEnable" onchange="alpApp.onToggleProvider('custom', this.checked)">
                <span class="icon-inline"><svg class="ui-icon" viewBox="0 0 24 24"><line x1="4" y1="21" x2="4" y2="14"/><line x1="4" y1="10" x2="4" y2="3"/><line x1="12" y1="21" x2="12" y2="12"/><line x1="12" y1="8" x2="12" y2="3"/><line x1="20" y1="21" x2="20" y2="16"/><line x1="20" y1="12" x2="20" y2="3"/><line x1="1" y1="14" x2="7" y2="14"/><line x1="9" y1="8" x2="15" y2="8"/><line x1="17" y1="16" x2="23" y2="16"/></svg><span>Custom Paid API (OpenAI / DeepSeek / Anthropic / Qwen)</span></span>
              </label>
            </div>
            <div class="form-group">
              <label>Base URL:</label>
              <input type="text" id="inputCustomBaseUrl" class="form-input" placeholder="https://api.deepseek.com/v1" onchange="alpApp.saveCustomConfig()">
            </div>
            <div class="form-group">
              <label>API Key:</label>
              <input type="password" id="inputCustomKey" class="form-input" placeholder="sk-..." onchange="alpApp.saveCustomConfig()">
            </div>
            <div class="form-group">
              <label>Model Name:</label>
              <input type="text" id="inputCustomModel" class="form-input" placeholder="deepseek-chat" onchange="alpApp.saveCustomConfig()">
            </div>
            <div style="display:flex; justify-content:space-between; align-items:center;">
              <button class="btn-verify" onclick="alpApp.verifyProvider('custom')">Connect / Verify</button>
              <span id="statusCustom" style="font-size:12px; color:var(--text-muted);">Status: Ready</span>
            </div>
          </div>

          <!-- Card 5: WSL Local Ollama -->
          <div class="setting-card">
            <div class="setting-card-title">
              <label class="enable-toggle">
                <input type="checkbox" id="chkLocalEnable" onchange="alpApp.onToggleProvider('local', this.checked)">
                <span class="icon-inline"><svg class="ui-icon" viewBox="0 0 24 24"><rect x="2" y="3" width="20" height="14" rx="2"/><line x1="8" y1="21" x2="16" y2="21"/><line x1="12" y1="17" x2="12" y2="21"/></svg><span>WSL Local Brain (Ollama)</span></span>
              </label>
            </div>
            <div class="form-group">
              <label>Endpoint URL:</label>
              <input type="text" id="inputLocalEp" class="form-input" value="http://localhost:11434" onchange="alpApp.saveLocalConfig()">
            </div>
            <div style="display:flex; justify-content:space-between; align-items:center;">
              <button class="btn-verify" onclick="alpApp.verifyProvider('local')">Detect WSL / Ollama</button>
              <span id="statusLocal" style="font-size:12px; color:var(--text-muted);">Status: Ready</span>
            </div>
            <div id="localModelsList" style="font-size:12px; color:var(--text-secondary); margin-top:4px;"></div>
          </div>

          <!-- Card 6: Google Colab Free T4 GPU (Hugging Face GGUF Auto-Launcher) -->
          <div class="setting-card">
            <div class="setting-card-title">
              <label class="enable-toggle">
                <input type="checkbox" id="chkColabEnable" onchange="alpApp.onToggleProvider('colab', this.checked)">
                <span class="icon-inline"><svg class="ui-icon" viewBox="0 0 24 24"><polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"/></svg><span>Google Colab GPU (Free T4 / Hugging Face GGUF)</span></span>
              </label>
            </div>
            <div style="font-size:12px; color:var(--text-muted); margin-bottom:6px;">
              Runs your Hugging Face GGUF models on Google Colab's free T4 GPU — zero local download, automatic connection via ALP's built-in browser.
            </div>
            <div class="form-group">
              <label>Hugging Face Author (auto-discovers your published models):</label>
              <div style="display:flex; gap:8px;">
                <input type="text" id="inputColabAuthor" class="form-input" style="flex:1;" value="netizen4-bit" placeholder="netizen4-bit">
                <button class="btn-verify" style="white-space:nowrap;" onclick="alpApp.refreshColabHfModels()">↻ Refresh Models</button>
              </div>
            </div>
            <div class="form-group">
              <label>Select Model (or type any Hugging Face GGUF repo below):</label>
              <select id="selectColabModelRepo" class="form-input" onchange="alpApp.onColabRepoDropdownChanged(this.value)">
                <option value="netizen4-bit/Chat-bit-1.7B-Quant">netizen4-bit/Chat-bit-1.7B-Quant (Default 1.7B)</option>
              </select>
            </div>
            <div class="form-group">
              <label>Hugging Face Repo ID (manual override allowed):</label>
              <input type="text" id="inputColabRepo" class="form-input" value="netizen4-bit/Chat-bit-1.7B-Quant" onchange="alpApp.onColabManualRepoChanged(this.value)">
            </div>
            <div class="form-group">
              <label>GGUF Quantization (with T4 15GB VRAM fit check):</label>
              <select id="selectColabQuant" class="form-input" onchange="alpApp.saveColabConfig()">
                <option value="Q8_0">Q8_0 — High Quality (~1.5 GB • Fits Free T4)</option>
                <option value="Q4_K_M">Q4_K_M — Ultra Fast (~0.9 GB • Fits Free T4)</option>
              </select>
            </div>
            <div style="display:flex; gap:8px; flex-wrap:wrap; align-items:center;">
              <button class="btn-primary" onclick="alpApp.launchColabGpu()">▶ Launch &amp; Connect Colab GPU</button>
              <button class="btn-verify" onclick="alpApp.swapColabModel()">Hot-Swap Model</button>
              <button class="btn-verify" onclick="alpApp.checkColabHealth()">Check Health</button>
            </div>
            <div id="statusColab" style="font-size:12px; color:var(--text-secondary); margin-top:6px; font-weight:600;">Status: Standby (click Launch &amp; Connect Colab GPU)</div>
          </div>
        </div>

        <!-- TAB 2: ACTIVE MCP SERVERS & 1-CLICK INSTALLER -->
        <div id="tabMcpView" class="tab-view" style="display:none; flex-direction:column; gap:14px;">
          <div class="setting-card">
            <div class="setting-card-title"><span class="icon-inline"><svg class="ui-icon" viewBox="0 0 24 24"><path d="M12 22v-5"/><path d="M9 8V2"/><path d="M15 8V2"/><path d="M18 8v5a4 4 0 0 1-4 4h-4a4 4 0 0 1-4-4V8Z"/></svg><span>1-Click FastMCP Auto-Installer &amp; Binder</span></span></div>
            <div class="form-group">
              <label>GitHub repository URL, uvx package, or local folder:</label>
              <input type="text" id="inputMcpSource" class="form-input" value="https://github.com/netizen4-bit2/leaddirect-mcp">
            </div>
            <div style="display:flex; justify-content:space-between; align-items:center;">
              <button class="btn-primary" onclick="alpApp.installMcp()"><svg class="ui-icon" viewBox="0 0 24 24"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="7 10 12 15 17 10"/><line x1="12" y1="15" x2="12" y2="3"/></svg><span>Auto-Install &amp; Bind</span></button>
              <span id="statusMcpInstall" style="font-size:12px; color:var(--text-muted);">Ready</span>
            </div>
          </div>

          <div style="margin-top:6px;">
            <div style="font-weight:600; font-size:14px; margin-bottom:8px;">Currently Connected FastMCP Servers:</div>
            <div id="activeMcpServersList" style="display:flex; flex-direction:column; gap:10px;"></div>
          </div>
        </div>

        <!-- TAB 3: SKILLS MANAGER -->
        <div id="tabSkillsView" class="tab-view" style="display:none; flex-direction:column; gap:16px;">
          <!-- 1-Click / Browse Skill Importer Card -->
          <div class="setting-card">
            <div class="setting-card-title">
              <span class="icon-inline" style="font-weight:600; font-size:14px;">
                <svg class="ui-icon" viewBox="0 0 24 24"><polygon points="12 2 2 7 12 12 22 7 12 2"/><polyline points="2 17 12 22 22 17"/><polyline points="2 12 12 17 22 12"/></svg>
                <span>Add / Import Agentic Skill (`SKILL.md`)</span>
              </span>
            </div>
            <div style="font-size:12px; color:var(--text-muted); margin-bottom:10px;">
              Choose a local <code>SKILL.md</code> file from disk, enter a file path, or paste a GitHub URL:
            </div>
            <div style="display:flex; gap:8px; margin-bottom:10px;">
              <input type="text" id="inputSkillSource" class="form-input" style="flex:1;" placeholder="C:\path\to\SKILL.md or https://github.com/owner/repo/raw/main/SKILL.md">
              <button class="btn-verify" style="white-space:nowrap; padding:7px 14px;" onclick="alpApp.browseSkillFile()"><svg class="ui-icon" viewBox="0 0 24 24"><path d="M22 19a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h5l2 3h9a2 2 0 0 1 2 2z"/></svg><span>Browse File...</span></button>
            </div>
            <div style="display:flex; justify-content:space-between; align-items:center;">
              <button class="btn-primary" onclick="alpApp.installSkill()">+ Add Skill</button>
              <span id="statusSkillInstall" style="font-size:12px; color:var(--text-muted);"></span>
            </div>
          </div>

          <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:4px;">
            <span style="font-weight:600; font-size:14px;">Discovered Agentic Skills (`SKILL.md`):</span>
            <span id="skillsCountBadge" class="tool-count-badge">0 Skills</span>
          </div>
          <div id="skillsManagerList" style="display:flex; flex-direction:column; gap:10px;"></div>
        </div>

        <!-- TAB 4: LIVE CHROMIUM BROWSER, PROFILE IMPORT & ENCRYPTED VAULT -->
        <div id="tabBrowserView" class="tab-view" style="display:none; flex-direction:column; gap:14px;">
          <div class="setting-card">
            <div class="setting-card-title" style="display:flex; justify-content:space-between; align-items:center;">
              <span style="font-weight:700; font-size:14px;">Live Chromium + Playwright + Crawl4AI Engine</span>
              <button class="btn-primary" style="padding:5px 12px; font-size:12px;" onclick="alpApp.toggleBrowserPane()">Toggle Right Browser</button>
            </div>
            <div id="browserEngineStatusBox" style="font-size:12px; color:var(--text-secondary); line-height:1.6;">Loading browser engine status...</div>
          </div>

          <div class="setting-card">
            <div class="setting-card-title" style="font-weight:700; font-size:14px;">1-Click Import Bookmarks &amp; History (Chrome, Edge, Firefox, Brave)</div>
            <div style="font-size:12px; color:var(--text-muted); margin-bottom:8px;">
              Safely imports Bookmarks and Browsing History from your installed browsers (read-only copy; never touches running browser locks).
            </div>
            <div id="detectedProfilesList" style="display:flex; flex-direction:column; gap:8px;"></div>
            <div id="statusProfileImport" style="font-size:12px; color:var(--text-primary); font-weight:600; margin-top:8px;"></div>
          </div>

          <div class="setting-card">
            <div class="setting-card-title" style="font-weight:700; font-size:14px;">Safe 2-Step Password Migration &amp; DPAPI Encrypted Vault</div>
            <div style="font-size:12px; color:var(--text-secondary); line-height:1.5; margin-bottom:8px;">
              <b>Step 1:</b> In Chrome, Edge, or Firefox → Settings → Passwords → <b>Export Passwords (.csv)</b>.<br>
              <b>Step 2:</b> Click <b>Import Passwords CSV</b> below. Passwords are encrypted locally with Windows DPAPI and <b>never</b> exposed to AI prompts. Use the <b>Key</b> button in the browser toolbar to autofill logins.
            </div>
            <label class="enable-toggle" style="font-size:12px; margin-bottom:10px;">
              <input type="checkbox" id="chkShredCsv" checked>
              <span>Securely overwrite &amp; delete the CSV file immediately after import</span>
            </label>
            <div style="display:flex; align-items:center; gap:10px; margin-bottom:10px;">
              <button class="btn-primary" onclick="alpApp.importPasswordsCsv()">Import Passwords CSV...</button>
              <span id="statusVaultImport" style="font-size:12px; color:var(--text-primary); font-weight:600;"></span>
            </div>
            <div style="font-size:12px; font-weight:600; color:var(--text-secondary); margin-bottom:6px;">
              Saved Vault Accounts (<span id="vaultCountBadge">0</span>):
            </div>
            <div id="vaultAccountsList" style="display:flex; flex-direction:column; gap:6px; max-height:180px; overflow-y:auto;"></div>
          </div>
        </div>
      </div>
    </div>
  </div>

  <!-- Tools Modal -->
  <div id="toolsModal" class="modal-overlay">
    <div class="modal-card">
      <div class="modal-header">
        <div class="modal-title">Registered MCP Tools</div>
        <button class="icon-btn-subtle" onclick="alpApp.closeModals()">
          <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/></svg>
        </button>
      </div>
      <div class="modal-body" id="toolsListBody"></div>
    </div>
  </div>

  <!-- Skills Modal -->
  <div id="skillsModal" class="modal-overlay">
    <div class="modal-card">
      <div class="modal-header">
        <div class="modal-title">Active Domain Skills</div>
        <button class="icon-btn-subtle" onclick="alpApp.closeModals()">
          <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/></svg>
        </button>
      </div>
      <div class="modal-body" id="skillsListBody"></div>
    </div>
  </div>

  <!-- JavaScript Client Controller -->
  <script>
    // Neutral Outline (Unfilled) Vector Icon Set
    const ALP_ICONS = {
      cpu: '<svg class="ui-icon" viewBox="0 0 24 24"><rect x="4" y="4" width="16" height="16" rx="2"/><rect x="9" y="9" width="6" height="6"/><path d="M9 1v3M15 1v3M9 20v3M15 20v3M20 9h3M20 14h3M1 9h3M1 14h3"/></svg>',
      monitor: '<svg class="ui-icon" viewBox="0 0 24 24"><rect x="2" y="3" width="20" height="14" rx="2"/><line x1="8" y1="21" x2="16" y2="21"/><line x1="12" y1="17" x2="12" y2="21"/></svg>',
      cloud: '<svg class="ui-icon" viewBox="0 0 24 24"><path d="M18 10h-1.26A8 8 0 1 0 9 20h9a5 5 0 0 0 0-10z"/></svg>',
      zap: '<svg class="ui-icon" viewBox="0 0 24 24"><polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"/></svg>',
      globe: '<svg class="ui-icon" viewBox="0 0 24 24"><circle cx="12" cy="12" r="10"/><line x1="2" y1="12" x2="22" y2="12"/><path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"/></svg>',
      sliders: '<svg class="ui-icon" viewBox="0 0 24 24"><line x1="4" y1="21" x2="4" y2="14"/><line x1="4" y1="10" x2="4" y2="3"/><line x1="12" y1="21" x2="12" y2="12"/><line x1="12" y1="8" x2="12" y2="3"/><line x1="20" y1="21" x2="20" y2="16"/><line x1="20" y1="12" x2="20" y2="3"/><line x1="1" y1="14" x2="7" y2="14"/><line x1="9" y1="8" x2="15" y2="8"/><line x1="17" y1="16" x2="23" y2="16"/></svg>',
      shield: '<svg class="ui-icon" viewBox="0 0 24 24"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/></svg>',
      play: '<svg class="ui-icon" viewBox="0 0 24 24"><circle cx="12" cy="12" r="10"/><polygon points="10 8 16 12 10 16 10 8"/></svg>',
      paperclip: '<svg class="ui-icon" viewBox="0 0 24 24"><path d="m21.44 11.05-9.19 9.19a6 6 0 0 1-8.49-8.49l9.19-9.19a4 4 0 0 1 5.66 5.66l-9.2 9.19a2 2 0 0 1-2.83-2.83l8.49-8.48"/></svg>',
      user: '<svg class="ui-icon" viewBox="0 0 24 24"><path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/><circle cx="12" cy="7" r="4"/></svg>',
      alp: '<svg class="ui-icon" viewBox="0 0 24 24"><path d="m12 3-1.9 5.8a2 2 0 0 1-1.3 1.3L3 12l5.8 1.9a2 2 0 0 1 1.3 1.3L12 21l1.9-5.8a2 2 0 0 1 1.3-1.3L21 12l-5.8-1.9a2 2 0 0 1-1.3-1.3Z"/></svg>',
      thought: '<svg class="ui-icon" viewBox="0 0 24 24"><path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/></svg>',
      tool: '<svg class="ui-icon" viewBox="0 0 24 24"><path d="M14.7 6.3a1 1 0 0 0 0 1.4l1.6 1.6a1 1 0 0 0 1.4 0l3.77-3.77a6 6 0 0 1-7.94 7.94l-6.91 6.91a2.12 2.12 0 0 1-3-3l6.91-6.91a6 6 0 0 1 7.94-7.94l-3.76 3.76z"/></svg>',
      terminal: '<svg class="ui-icon" viewBox="0 0 24 24"><polyline points="4 17 10 11 4 5"/><line x1="12" y1="19" x2="20" y2="19"/></svg>',
      layers: '<svg class="ui-icon" viewBox="0 0 24 24"><polygon points="12 2 2 7 12 12 22 7 12 2"/><polyline points="2 17 12 22 22 17"/><polyline points="2 12 12 17 22 12"/></svg>',
      clock: '<svg class="ui-icon" viewBox="0 0 24 24"><circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/></svg>',
      hash: '<svg class="ui-icon" viewBox="0 0 24 24"><line x1="4" y1="9" x2="20" y2="9"/><line x1="4" y1="15" x2="20" y2="15"/><line x1="10" y1="3" x2="8" y2="21"/><line x1="16" y1="3" x2="14" y2="21"/></svg>',
      settings: '<svg class="ui-icon" viewBox="0 0 24 24"><circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 0 1 0 2.83 2 2 0 0 1-2.83 0l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 0 1-2 2 2 2 0 0 1-2-2v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 0 1-2.83 0 2 2 0 0 1 0-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 0 1-2-2 2 2 0 0 1 2-2h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 0 1 0-2.83 2 2 0 0 1 2.83 0l.06.06a1.65 1.65 0 0 0 1.82.33H9a1.65 1.65 0 0 0 1-1.51V3a2 2 0 0 1 2-2 2 2 0 0 1 2 2v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 0 1 2.83 0 2 2 0 0 1 0 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82V9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 0 1 2 2 2 2 0 0 1-2 2h-.09a1.65 1.65 0 0 0-1.51 1z"/></svg>',
      check: '<svg class="ui-icon" viewBox="0 0 24 24" style="color:var(--text-primary);"><polyline points="20 6 9 17 4 12"/></svg>'
    };

    // Prompt Composer Auto-Expand & Shrink Resizer
    function resizeComposer() {
      const el = document.getElementById('promptInput');
      if (!el) return;
      el.style.height = 'auto';
      const h = Math.min(el.scrollHeight, 180);
      el.style.height = (h || 22) + 'px';
      el.style.overflowY = el.scrollHeight > 180 ? 'auto' : 'hidden';
    }

    const promptInput = document.getElementById('promptInput');
    promptInput.addEventListener('input', resizeComposer);
    promptInput.addEventListener('paste', () => setTimeout(resizeComposer, 10));
    promptInput.addEventListener('keydown', (e) => {
      if (e.key === 'Enter' && !e.shiftKey) {
        e.preventDefault();
        alpApp.submitPrompt();
      }
    });

    // Close dropdowns on outside click
    document.addEventListener('click', (e) => {
      if (!e.target.closest('#btnModelPill') && !e.target.closest('#btnTopBrain') && !e.target.closest('#modelDropdown')) {
        document.getElementById('modelDropdown').classList.remove('open');
      }
      if (!e.target.closest('#btnSafetyPill') && !e.target.closest('#safetyDropdown')) {
        document.getElementById('safetyDropdown').classList.remove('open');
      }
      if (!e.target.closest('#btnPlus') && !e.target.closest('#plusDropdown')) {
        document.getElementById('plusDropdown').classList.remove('open');
      }
    });

    class AlpApp {
      constructor() {
        this.state = {};
        this.currentStreamGroup = null;
        this.currentStreamText = null;
        this.currentStreamThought = null;
        this.updateUrl = null;
        this.updateVersion = null;
      }

      showUpdateBanner(version, url) {
        this.updateVersion = version;
        this.updateUrl = url;
        const verEl = document.getElementById('updateVersionText');
        const bannerEl = document.getElementById('updateBanner');
        if (verEl) verEl.innerText = version;
        if (bannerEl) bannerEl.style.display = 'block';
      }

      startInAppUpdate() {
        const btn = document.getElementById('updateBtnAuto');
        const progBox = document.getElementById('updateProgressBox');
        const statText = document.getElementById('updateStatusText');
        if (btn) {
          btn.disabled = true;
          btn.style.opacity = '0.5';
          btn.style.cursor = 'wait';
        }
        if (progBox) progBox.style.display = 'flex';
        if (statText) statText.innerText = 'Connecting to update server...';

        if (window.pywebview && window.pywebview.api && window.pywebview.api.start_auto_update) {
          window.pywebview.api.start_auto_update(this.updateVersion);
        } else {
          this.openUpdateLink();
        }
      }

      onUpdateProgress(percent, text) {
        const bar = document.getElementById('updateProgressBar');
        const statText = document.getElementById('updateStatusText');
        if (bar) bar.style.width = percent + '%';
        if (statText) statText.innerText = text || (`Downloading... ${percent}%`);
      }

      onUpdateError(errMsg) {
        const statText = document.getElementById('updateStatusText');
        const btn = document.getElementById('updateBtnAuto');
        if (statText) statText.innerText = 'Update failed: ' + errMsg;
        if (btn) {
          btn.disabled = false;
          btn.style.opacity = '1.0';
          btn.style.cursor = 'pointer';
          btn.innerText = 'Retry Update';
        }
      }

      openUpdateLink(e) {
        if (e && e.preventDefault) e.preventDefault();
        if (this.updateUrl && window.pywebview && window.pywebview.api && window.pywebview.api.open_external_url) {
          window.pywebview.api.open_external_url(this.updateUrl);
        } else if (this.updateUrl) {
          window.open(this.updateUrl, '_blank');
        }
      }

      init() {
        this.initSidebarResizer();
        if (window.pywebview && window.pywebview.api) {
          window.pywebview.api.get_state().then(st => this.syncState(st));
        }
      }

      initSidebarResizer() {
        const sidebar = document.getElementById('sidebar');
        const resizer = document.getElementById('sidebarResizer');
        if (!sidebar || !resizer) return;

        try {
          const savedW = localStorage.getItem('alp_sidebar_width');
          if (savedW) {
            const w = parseInt(savedW, 10);
            if (w >= 180 && w <= 450) {
              sidebar.style.width = w + 'px';
            }
          }
        } catch (e) {}

        let isDragging = false;
        let startX = 0;
        let startWidth = 0;

        const onMouseDown = (e) => {
          if (sidebar.classList.contains('collapsed')) return;
          isDragging = true;
          startX = e.clientX;
          startWidth = sidebar.getBoundingClientRect().width;
          resizer.classList.add('dragging');
          sidebar.classList.remove('animating');
          document.body.style.cursor = 'col-resize';
          document.body.style.userSelect = 'none';

          document.addEventListener('mousemove', onMouseMove);
          document.addEventListener('mouseup', onMouseUp);
        };

        const onMouseMove = (e) => {
          if (!isDragging) return;
          const deltaX = e.clientX - startX;
          let newWidth = startWidth + deltaX;
          if (newWidth < 180) newWidth = 180;
          if (newWidth > 450) newWidth = 450;
          sidebar.style.width = newWidth + 'px';
        };

        const onMouseUp = () => {
          if (!isDragging) return;
          isDragging = false;
          resizer.classList.remove('dragging');
          document.body.style.cursor = '';
          document.body.style.userSelect = '';

          try {
            const currentW = Math.round(sidebar.getBoundingClientRect().width);
            localStorage.setItem('alp_sidebar_width', currentW);
          } catch (e) {}

          document.removeEventListener('mousemove', onMouseMove);
          document.removeEventListener('mouseup', onMouseUp);
        };

        resizer.addEventListener('mousedown', onMouseDown);
      }

      startRenamingConv(convId, itemEl) {
        if (!itemEl) return;
        const titleSpan = itemEl.querySelector('.conv-title');
        if (!titleSpan) return;
        if (itemEl.querySelector('.conv-rename-input')) return;

        const oldTitle = titleSpan.innerText.trim();
        const input = document.createElement('input');
        input.type = 'text';
        input.className = 'conv-rename-input';
        input.value = oldTitle;
        input.autofocus = true;
        input.onclick = (e) => e.stopPropagation();
        input.ondblclick = (e) => e.stopPropagation();

        let finished = false;
        const finishRename = () => {
          if (finished) return;
          finished = true;
          const newTitle = input.value.trim() || oldTitle;
          titleSpan.innerText = newTitle;
          if (input.parentNode === itemEl) {
            itemEl.replaceChild(titleSpan, input);
          }
          if (newTitle !== oldTitle && window.pywebview && window.pywebview.api) {
            window.pywebview.api.rename_conversation(convId, newTitle).then(() => {
              window.pywebview.api.get_state().then(st => this.syncState(st));
            });
          }
        };

        input.onkeydown = (e) => {
          if (e.key === 'Enter') {
            e.preventDefault();
            finishRename();
          } else if (e.key === 'Escape') {
            e.preventDefault();
            finished = true;
            if (input.parentNode === itemEl) {
              itemEl.replaceChild(titleSpan, input);
            }
          }
        };

        input.onblur = finishRename;

        itemEl.replaceChild(input, titleSpan);
        input.focus();
        input.select();
      }

      syncState(st) {
        if (!st) return;
        this.state = st;

        // 1. Conversations list
        const convContainer = document.getElementById('conversationsContainer');
        convContainer.innerHTML = '';
        (st.conversations || []).forEach(c => {
          const item = document.createElement('div');
          item.className = 'conv-item' + (c.id === st.active_conv_id ? ' active' : '');
          item.setAttribute('ondblclick', `alpApp.startRenamingConv('${c.id}', this)`);
          item.innerHTML = `
            <span class="conv-title">${escapeHtml(c.title)}</span>
            <button class="conv-del-btn" title="Delete conversation" onclick="alpApp.deleteConversation('${c.id}', event)">&#10005;</button>
          `;

          let clickTimer = null;
          item.onclick = (e) => {
            if (e.target.closest('.conv-del-btn') || e.target.closest('.conv-rename-input')) return;
            if (clickTimer) {
              clearTimeout(clickTimer);
              clickTimer = null;
            }
            clickTimer = setTimeout(() => {
              clickTimer = null;
              alpApp.selectConversation(c.id);
            }, 220);
          };

          convContainer.appendChild(item);
        });

        // 2. Active Title
        const activeTitleEl = document.getElementById('activeConvTitle');
        const brPill = document.getElementById('btnBrowserPill');
        if (brPill) {
          if (st.browser_pane_open) {
            brPill.style.background = '#18181B';
            brPill.style.color = '#FFFFFF';
            brPill.style.borderColor = '#18181B';
          } else {
            brPill.style.background = '';
            brPill.style.color = '';
            brPill.style.borderColor = '';
          }
        }
        if (st.active_conv) {
          activeTitleEl.innerText = st.active_conv.title || 'New Conversation';
        }

        // 3. Top Brain & Bottom Model Pill (Main model name only)
        const activeP = st.active_provider || 'gemini';
        const activeM = st.active_model || 'Auto';
        const pNames = {
          gemini: 'Google Gemini',
          groq: 'GroqCloud',
          openrouter: 'OpenRouter',
          custom: 'Custom API',
          local: 'WSL Local',
          colab: 'Colab GPU'
        };
        const pDisplay = pNames[activeP] || activeP;

        let brainPill = '';
        let providerIcon = ALP_ICONS.cpu;
        if (activeP === 'local') {
          const meta = (st.local_models_meta || {})[activeM] || {};
          const sizeGb = meta.size_gb ? ` (${meta.size_gb} GB)` : '';
          brainPill = `Local: ${activeM || 'Ollama'}${sizeGb}`;
          providerIcon = ALP_ICONS.monitor;
        } else if (activeP === 'colab') {
          const colabM = (st.all_providers?.colab?.hf_repo || st.all_providers?.colab?.current_model || 'Chat-bit-1.7B-Quant').split('/').pop();
          const colabLive = st.colab_connected ? ' (T4 Live)' : ' (Launch in Settings)';
          brainPill = `Colab GPU: ${colabM}${colabLive}`;
          providerIcon = ALP_ICONS.zap;
        } else if (activeP === 'gemini') {
          brainPill = 'Google Gemini';
          providerIcon = ALP_ICONS.cloud;
        } else if (activeP === 'groq') {
          brainPill = 'GroqCloud';
          providerIcon = ALP_ICONS.zap;
        } else if (activeP === 'openrouter') {
          brainPill = 'OpenRouter';
          providerIcon = ALP_ICONS.globe;
        } else if (activeP === 'custom') {
          const custM = st.all_providers?.custom?.selected_model || st.all_providers?.custom?.current_model || 'Custom';
          brainPill = `Custom: ${custM}`;
          providerIcon = ALP_ICONS.sliders;
        } else {
          brainPill = pDisplay;
        }

        const topBrainIconEl = document.getElementById('topBrainIcon');
        if (topBrainIconEl) topBrainIconEl.innerHTML = providerIcon;
        const modelPillIconEl = document.getElementById('modelPillIcon');
        if (modelPillIconEl) modelPillIconEl.innerHTML = providerIcon;
        document.getElementById('topBrainText').innerText = pDisplay;
        document.getElementById('modelPillText').innerText = brainPill;

        // 4. Tools & Skills Count Badges
        document.getElementById('headerToolsCount').innerText = st.tools_count || 0;
        document.getElementById('headerSkillsCount').innerText = (st.skills_list || []).length;

        // 5. Safety Mode Pill
        const safetyMode = st.execution_mode || 'ask_first';
        const safetyLabels = {
          ask_first: 'Ask First',
          turbo: 'Turbo',
          full_run: 'Full Run'
        };
        const safetyIcons = {
          ask_first: ALP_ICONS.shield,
          turbo: ALP_ICONS.zap,
          full_run: ALP_ICONS.play
        };
        const safetyIconEl = document.getElementById('safetyPillIcon');
        if (safetyIconEl) safetyIconEl.innerHTML = safetyIcons[safetyMode] || ALP_ICONS.shield;
        document.getElementById('safetyPillText').innerText = safetyLabels[safetyMode] || 'Ask First';

        // 6. Action Button (Send vs Stop)
        const btnAction = document.getElementById('btnAction');
        const iconSpan = document.getElementById('actionIcon');
        if (st.is_running) {
          btnAction.className = 'action-btn stop-mode';
          btnAction.title = 'Stop Execution';
          iconSpan.innerHTML = `
            <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="#FFFFFF" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">
              <rect x="4" y="4" width="16" height="16" rx="2"/>
            </svg>
          `;
        } else {
          btnAction.className = 'action-btn send-mode';
          btnAction.title = 'Send';
          iconSpan.innerHTML = `
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#FFFFFF" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">
              <line x1="12" y1="19" x2="12" y2="5"/><polyline points="5 12 12 5 19 12"/>
            </svg>
          `;
        }

        // 7. Attached files chips
        const attContainer = document.getElementById('attachmentChips');
        attContainer.innerHTML = '';
        (st.attached_files || []).forEach((fname, idx) => {
          const chip = document.createElement('div');
          chip.className = 'att-chip';
          chip.innerHTML = `
            <span class="icon-inline">${ALP_ICONS.paperclip}<span>${escapeHtml(fname)}</span></span>
            <span class="att-chip-del" onclick="window.pywebview.api.remove_attachment(${idx})">✕</span>
          `;
          attContainer.appendChild(chip);
        });

        // 8. Messages rendering
        const messages = (st.active_conv && st.active_conv.messages) ? st.active_conv.messages : [];
        const heroView = document.getElementById('heroView');
        const rendered = document.getElementById('renderedMessages');

        if (messages.length === 0) {
          heroView.style.display = 'flex';
          rendered.innerHTML = '';
        } else {
          heroView.style.display = 'none';
          this.renderMessages(messages);
        }

        // 9. Safety Gate Pending Action
        const safetyBanner = document.getElementById('safetyGateBanner');
        if (st.pending_action) {
          safetyBanner.style.display = 'flex';
          const act = st.pending_action;
          let summary = '';
          if (act.type === 'mcp_tool') {
            summary = `<mcp_tool name="${act.tool_name}"> ${JSON.stringify(act.arguments)} </mcp_tool>`;
          } else {
            summary = `<cmd> ${act.command} </cmd>`;
          }
          document.getElementById('gatePreview').innerText = summary;
        } else {
          safetyBanner.style.display = 'none';
        }
      }

      renderMessages(messages) {
        this.finishTurn();
        const container = document.getElementById('renderedMessages');
        container.innerHTML = '';
        messages.forEach(m => {
          const group = document.createElement('div');
          group.className = 'msg-group';

          if (m.role === 'user') {
            group.innerHTML = `
              <div class="msg-header user">${ALP_ICONS.user}<span>You</span></div>
              <div class="msg-content">${formatMarkdown(m.text)}</div>
            `;
          } else if (m.role === 'model') {
            let bodyHtml = '';
            if (m.text && m.text.includes('<think>') && m.text.includes('</think>')) {
              const thinkPart = m.text.substring(m.text.indexOf('<think>') + 7, m.text.indexOf('</think>')).trim();
              const remaining = m.text.substring(m.text.indexOf('</think>') + 8).trim();
              bodyHtml += `
                <div class="thought-card" onclick="this.classList.toggle('expanded')">
                  <div class="thought-header">
                    <span class="icon-inline">${ALP_ICONS.thought}<span>Thought process...</span></span>
                    <span style="font-size:10px; margin-left:auto;">click to toggle</span>
                  </div>
                  <div class="thought-body" style="display:none;">${escapeHtml(thinkPart)}</div>
                </div>
              `;
              bodyHtml += formatMarkdown(remaining);
            } else {
              bodyHtml += formatMarkdown(m.text || '');
            }

            let metricsHtml = '';
            if (m.metrics) {
              metricsHtml = `<div class="metrics-line">[${ALP_ICONS.clock}<span>${m.metrics.duration}s</span><span>•</span>${ALP_ICONS.hash}<span>${m.metrics.total_tokens} tokens (${m.metrics.gen_tokens} gen ${m.metrics.speed})</span>]</div>`;
            }

            group.innerHTML = `
              <div class="msg-header alp">${ALP_ICONS.alp}<span>ALP</span></div>
              <div class="msg-content">${bodyHtml}</div>
              ${metricsHtml}
            `;
          } else if (m.role === 'tool' && m.tool_meta) {
            const tm = m.tool_meta;
            group.innerHTML = `
              <div class="tool-result-card" onclick="this.classList.toggle('expanded')">
                <div class="tool-hdr-line">
                  <span class="icon-inline">${ALP_ICONS.tool}<span>Tool Executed: ${escapeHtml(tm.tool_name)} (${escapeHtml(tm.arg_summary)}) — ${tm.elapsed}s</span></span>
                  <span class="btn-toggle-raw" style="color:var(--text-primary); font-weight:700; font-size:11px;">[Toggle Raw Output]</span>
                </div>
                <div class="tool-raw-payload">${escapeHtml(tm.raw_output)}</div>
              </div>
            `;
          } else if (m.role === 'cmd') {
            group.innerHTML = `
              <div class="tool-result-card" onclick="this.classList.toggle('expanded')">
                <div class="tool-hdr-line">
                  <span class="icon-inline">${ALP_ICONS.terminal}<span>Command Executed</span></span>
                </div>
                <div class="tool-raw-payload" style="display:block;">${escapeHtml(m.text)}</div>
              </div>
            `;
          }
          container.appendChild(group);
        });

        const stream = document.getElementById('chatStream');
        stream.scrollTop = stream.scrollHeight;
      }

      onTurnStarted() {
        document.getElementById('heroView').style.display = 'none';
        const container = document.getElementById('renderedMessages');
        const group = document.createElement('div');
        group.className = 'msg-group';
        group.innerHTML = `
          <div class="msg-header alp">${ALP_ICONS.alp}<span>ALP</span></div>
          <div class="msg-content current-stream">
            <div class="thought-stream-slot"></div>
            <div class="text-stream-slot" style="white-space:pre-wrap;"></div>
          </div>
        `;
        container.appendChild(group);
        this.currentStreamGroup = group;
        this.currentStreamText = group.querySelector('.text-stream-slot');
        this.currentStreamThought = group.querySelector('.thought-stream-slot');
        const stream = document.getElementById('chatStream');
        stream.scrollTop = stream.scrollHeight;
      }

      appendStreamToken(token) {
        if (!this.currentStreamText) {
          this.onTurnStarted();
        }
        // Append TextNode to completely avoid innerText layout recalculation or one-word-per-line wrapping!
        this.currentStreamText.appendChild(document.createTextNode(token));
        const stream = document.getElementById('chatStream');
        stream.scrollTop = stream.scrollHeight;
      }

      appendThoughtIndicator() {
        if (!this.currentStreamThought) {
          this.onTurnStarted();
        }
        if (!this.currentStreamThought.querySelector('.thought-card')) {
          const box = document.createElement('div');
          box.className = 'thought-card';
          box.innerHTML = `<div class="thought-header"><span class="icon-inline">${ALP_ICONS.thought}<span>Thought process...</span></span></div>`;
          this.currentStreamThought.appendChild(box);
        }
      }

      finishTurn() {
        this.currentStreamGroup = null;
        this.currentStreamText = null;
        this.currentStreamThought = null;
      }

      enablePromptInput() {
        this.state.is_running = false;
        const el = document.getElementById('promptInput');
        if (el) {
          el.disabled = false;
          el.focus();
        }
        const btnAction = document.getElementById('btnAction');
        if (btnAction) {
          btnAction.className = 'action-btn send-mode';
          btnAction.title = 'Send';
          document.getElementById('actionIcon').innerHTML = `
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#FFFFFF" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">
              <line x1="12" y1="19" x2="12" y2="5"/><polyline points="5 12 12 5 19 12"/>
            </svg>
          `;
        }
      }

      appendSystemLog(msg) {
        const container = document.getElementById('renderedMessages');
        const div = document.createElement('div');
        div.style.fontSize = '12px';
        div.style.color = 'var(--text-muted)';
        div.style.fontFamily = 'monospace';
        div.innerText = msg;
        container.appendChild(div);
      }

      appendErrorLog(msg) {
        const container = document.getElementById('renderedMessages');
        const div = document.createElement('div');
        div.style.fontSize = '12.5px';
        div.style.color = 'var(--danger)';
        div.innerText = msg;
        container.appendChild(div);
      }

      submitPrompt() {
        if (this.state.is_running) return;
        const el = document.getElementById('promptInput');
        const text = el.value.trim();
        if (!text && (!this.state.attached_files || this.state.attached_files.length === 0)) return;

        // Auto-shrink back to 1 line immediately
        el.value = '';
        resizeComposer();

        // Turn send button RED immediately while processing
        const btnAction = document.getElementById('btnAction');
        if (btnAction) {
          btnAction.className = 'action-btn stop-mode';
          btnAction.title = 'Stop Execution';
          document.getElementById('actionIcon').innerHTML = `
            <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="#FFFFFF" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">
              <rect x="4" y="4" width="16" height="16" rx="2"/>
            </svg>
          `;
        }

        window.pywebview.api.send_prompt(text);
      }

      fillPrompt(text) {
        const el = document.getElementById('promptInput');
        el.value = text;
        resizeComposer();
        el.focus();
      }

      onActionClick() {
        if (this.state.is_running) {
          window.pywebview.api.stop_turn();
        } else {
          this.submitPrompt();
        }
      }

      authorizeAction(decision) {
        window.pywebview.api.authorize_action(decision);
      }

      toggleSidebar() {
        const sb = document.getElementById('sidebar');
        sb.classList.add('animating');
        sb.classList.toggle('collapsed');
        const isCollapsed = sb.classList.contains('collapsed');
        const btnToggle = document.getElementById('btnSidebarToggle');
        if (btnToggle) {
          btnToggle.style.display = isCollapsed ? 'flex' : 'none';
        }
        setTimeout(() => sb.classList.remove('animating'), 250);
      }

      newConversation() {
        window.pywebview.api.new_conversation().then(() => {
          window.pywebview.api.get_state().then(st => this.syncState(st));
        });
      }

      selectConversation(id) {
        if (!id || id === this.state.active_conv_id) return;
        window.pywebview.api.select_conversation(id).then(() => {
          window.pywebview.api.get_state().then(st => this.syncState(st));
        });
      }

      deleteConversation(id, e) {
        if (e) e.stopPropagation();
        window.pywebview.api.delete_conversation(id).then(() => {
          window.pywebview.api.get_state().then(st => this.syncState(st));
        });
      }

      clearAllConversations() {
        window.pywebview.api.clear_all_conversations().then(() => {
          window.pywebview.api.get_state().then(st => this.syncState(st));
        });
      }

      attachFile() {
        document.getElementById('plusDropdown').classList.remove('open');
        window.pywebview.api.attach_file();
      }

      toggleModelDropdown(e) {
        e.stopPropagation();
        const dd = document.getElementById('modelDropdown');
        if (dd.classList.contains('open')) {
          dd.classList.remove('open');
          return;
        }

        dd.innerHTML = '';
        const providers = this.state.enabled_providers || [];
        const activeP = this.state.active_provider;
        const activeM = this.state.active_model;
        const localMeta = this.state.local_models_meta || {};

        if (!providers.length) {
          dd.innerHTML = '<div class="dropdown-item" style="color:var(--text-muted); padding:10px 14px;">No enabled AI brains. Open Settings to enable.</div>';
        } else {
          // List ONLY Main provider names. Automatic switching happens in background.
          providers.forEach((p, idx) => {
            if (p.key === 'local') {
              const models = p.models || [];
              if (models.length === 0) {
                const item = document.createElement('div');
                const isSelected = (activeP === 'local');
                item.className = 'dropdown-item' + (isSelected ? ' active' : '');
                item.innerHTML = `
                  <div style="display:flex; align-items:center; gap:8px;">
                    <span class="icon-slot">${ALP_ICONS.monitor}</span>
                    <div>
                      <div style="font-weight:600;">WSL Local Brain</div>
                      <div style="font-size:11px; color:var(--text-muted);">No local models detected</div>
                    </div>
                  </div>
                  ${isSelected ? `<span class="icon-slot">${ALP_ICONS.check}</span>` : ''}
                `;
                item.onclick = () => {
                  this.selectModel('local', null);
                  dd.classList.remove('open');
                };
                dd.appendChild(item);
              } else {
                models.forEach(m => {
                  const item = document.createElement('div');
                  const isSelected = (activeP === 'local' && (activeM === m || (!activeM && idx === 0)));
                  const meta = localMeta[m] || {};
                  const sizeGb = meta.size_gb ? ` (${meta.size_gb} GB)` : (meta.parameter_size ? ` (${meta.parameter_size})` : '');
                  item.className = 'dropdown-item' + (isSelected ? ' active' : '');
                  item.innerHTML = `
                    <div style="display:flex; align-items:center; gap:8px;">
                      <span class="icon-slot">${ALP_ICONS.monitor}</span>
                      <div>
                        <div style="font-weight:600;">${escapeHtml(m)}${sizeGb}</div>
                        <div style="font-size:11px; color:var(--text-muted);">WSL Local Brain</div>
                      </div>
                    </div>
                    ${isSelected ? `<span class="icon-slot">${ALP_ICONS.check}</span>` : ''}
                  `;
                  item.onclick = () => {
                    this.selectModel('local', m);
                    dd.classList.remove('open');
                  };
                  dd.appendChild(item);
                });
              }
            } else {
              // Cloud Providers: ONLY Main model name listed.
              const item = document.createElement('div');
              const isSelected = (p.key === activeP);
              
              let icon = ALP_ICONS.cloud;
              let subtitle = 'Autonomous Cloud Brain';
              if (p.key === 'gemini') { icon = ALP_ICONS.cloud; subtitle = 'Google Gemini'; }
              else if (p.key === 'groq') { icon = ALP_ICONS.zap; subtitle = 'GroqCloud'; }
              else if (p.key === 'openrouter') { icon = ALP_ICONS.globe; subtitle = 'OpenRouter'; }
              else if (p.key === 'custom') {
                icon = ALP_ICONS.sliders;
                const custM = this.state.all_providers?.custom?.selected_model || this.state.all_providers?.custom?.current_model || 'Custom Model';
                subtitle = `Custom Model: ${custM}`;
              }
              else if (p.key === 'colab') {
                icon = ALP_ICONS.zap;
                const cRepo = this.state.all_providers?.colab?.hf_repo || 'netizen4-bit/Chat-bit-1.7B-Quant';
                subtitle = this.state.colab_connected ? `T4 GPU Live: ${cRepo}` : `Free T4 GPU (${cRepo}) — Click Launch in Settings`;
              }

              item.className = 'dropdown-item' + (isSelected ? ' active' : '');
              item.innerHTML = `
                <div style="display:flex; align-items:center; gap:8px;">
                  <span class="icon-slot">${icon}</span>
                  <div>
                    <div style="font-weight:600;">${escapeHtml(p.name)}</div>
                    <div style="font-size:11px; color:var(--text-muted);">${subtitle}</div>
                  </div>
                </div>
                ${isSelected ? `<span class="icon-slot">${ALP_ICONS.check}</span>` : ''}
              `;
              item.onclick = () => {
                this.selectModel(p.key, '⚡ Auto');
                dd.classList.remove('open');
              };
              dd.appendChild(item);
            }
          });

          const div = document.createElement('div');
          div.className = 'dropdown-divider';
          dd.appendChild(div);

          const manageItem = document.createElement('div');
          manageItem.className = 'dropdown-item';
          manageItem.style.color = 'var(--text-muted)';
          manageItem.style.fontSize = '12px';
          manageItem.innerHTML = `<span class="icon-inline">${ALP_ICONS.settings}<span>Manage AI Connections in Settings...</span></span>`;
          manageItem.onclick = () => {
            this.openSettings();
            dd.classList.remove('open');
          };
          dd.appendChild(manageItem);
        }

        const isTop = e && e.target && e.target.closest('#btnTopBrain');
        const btn = isTop ? document.getElementById('btnTopBrain') : document.getElementById('btnModelPill');
        const targetBtn = btn || document.getElementById('btnModelPill') || document.getElementById('btnTopBrain');
        const rect = targetBtn.getBoundingClientRect();
        dd.style.left = Math.max(10, Math.min(window.innerWidth - 300, rect.left)) + 'px';
        if (isTop) {
          dd.style.top = (rect.bottom + 8) + 'px';
          dd.style.bottom = 'auto';
        } else {
          dd.style.bottom = (window.innerHeight - rect.top + 8) + 'px';
          dd.style.top = 'auto';
        }
        dd.classList.add('open');
      }

      selectModel(provider, model) {
        window.pywebview.api.select_provider(provider, model).then(() => {
          window.pywebview.api.get_state().then(st => this.syncState(st));
        });
      }

      toggleSafetyDropdown(e) {
        e.stopPropagation();
        const dd = document.getElementById('safetyDropdown');
        if (dd.classList.contains('open')) {
          dd.classList.remove('open');
          return;
        }
        const btn = document.getElementById('btnSafetyPill');
        const rect = btn.getBoundingClientRect();
        dd.style.left = rect.left + 'px';
        dd.style.bottom = (window.innerHeight - rect.top + 8) + 'px';
        dd.style.top = 'auto';
        dd.classList.add('open');
      }

      selectSafetyMode(mode) {
        window.pywebview.api.set_safety_mode(mode).then(() => {
          window.pywebview.api.get_state().then(st => this.syncState(st));
        });
        document.getElementById('safetyDropdown').classList.remove('open');
      }

      togglePlusMenu(e) {
        e.stopPropagation();
        const dd = document.getElementById('plusDropdown');
        if (dd.classList.contains('open')) {
          dd.classList.remove('open');
          return;
        }
        const btn = document.getElementById('btnPlus');
        const rect = btn.getBoundingClientRect();
        dd.style.left = rect.left + 'px';
        dd.style.bottom = (window.innerHeight - rect.top + 8) + 'px';
        dd.style.top = 'auto';
        dd.classList.add('open');
      }

      // Settings Modal Tabs & Operations
      switchSettingsTab(tab) {
        document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
        document.querySelectorAll('.tab-view').forEach(v => v.style.display = 'none');

        if (tab === 'llm') {
          document.getElementById('tabBtnLlm').classList.add('active');
          document.getElementById('tabLlmView').style.display = 'flex';
        } else if (tab === 'mcp') {
          document.getElementById('tabBtnMcp').classList.add('active');
          document.getElementById('tabMcpView').style.display = 'flex';
          this.renderMcpServers();
        } else if (tab === 'skills') {
          document.getElementById('tabBtnSkills').classList.add('active');
          document.getElementById('tabSkillsView').style.display = 'flex';
          this.renderSkillsManager();
        } else if (tab === 'browser') {
          document.getElementById('tabBtnBrowser').classList.add('active');
          document.getElementById('tabBrowserView').style.display = 'flex';
          this.renderBrowserProfileTab();
        }
      }

      toggleBrowserPane() {
        if (window.pywebview && window.pywebview.api && window.pywebview.api.toggle_browser_pane) {
          window.pywebview.api.toggle_browser_pane().then(() => {
            window.pywebview.api.get_state().then(st => this.syncState(st));
          });
        }
      }

      openBrowserImportSettings() {
        this.openSettings();
        this.switchSettingsTab('browser');
      }

      renderBrowserProfileTab() {
        if (!window.pywebview || !window.pywebview.api || !window.pywebview.api.get_browser_pilot_info) return;
        window.pywebview.api.get_browser_pilot_info().then(info => {
          const stBox = document.getElementById('browserEngineStatusBox');
          if (stBox && info) {
            const eng = info.engine || {};
            const cdpBadge = eng.cdp_alive ? '<b style="color:#15803D;">LIVE</b>' : '<b style="color:#6B7280;">Standby</b>';
            stBox.innerHTML = `
              <div><b>Chromium Engine:</b> ${escapeHtml(eng.browser_version || 'Microsoft Edge WebView2 (Persistent Profile)')}</div>
              <div><b>CDP Bridge:</b> ${cdpBadge} (${escapeHtml(eng.cdp_url || 'pending')})</div>
              <div><b>Playwright + Crawl4AI:</b> ${escapeHtml(eng.crawl_engine || 'Ready')}</div>
              <div><b>Persistent Profile:</b> <code>${escapeHtml(info.profile_dir || '')}</code></div>
              <div><b>Imported Data:</b> ${info.bookmarks_count || 0} bookmarks • ${info.history_count || 0} history items • ${info.vault_count || 0} encrypted vault logins</div>
            `;
          }

          const pList = document.getElementById('detectedProfilesList');
          if (pList) {
            const profiles = (info && info.detected_profiles) || [];
            if (!profiles.length) {
              pList.innerHTML = '<div style="font-size:12px; color:var(--text-muted);">No Chrome, Edge, Brave, or Firefox profiles detected on this PC.</div>';
            } else {
              pList.innerHTML = profiles.map(p => `
                <div style="display:flex; justify-content:space-between; align-items:center; padding:8px 10px; background:#FAFAFA; border:1px solid var(--border-subtle); border-radius:8px;">
                  <div>
                    <div style="font-size:13px; font-weight:600; color:var(--text-primary);">${escapeHtml(p.label)}</div>
                    <div style="font-size:11px; color:var(--text-muted);">${p.has_bookmarks ? 'Bookmarks' : ''}${p.has_bookmarks && p.has_history ? ' + ' : ''}${p.has_history ? 'History' : ''}</div>
                  </div>
                  <button class="btn-verify" onclick="alpApp.importBrowserProfile('${escapeHtml(p.id)}')">Import</button>
                </div>
              `).join('');
            }
          }

          const vBadge = document.getElementById('vaultCountBadge');
          if (vBadge) vBadge.innerText = String((info && info.vault_count) || 0);

          const vList = document.getElementById('vaultAccountsList');
          if (vList) {
            const entries = (info && info.vault_entries) || [];
            if (!entries.length) {
              vList.innerHTML = '<div style="font-size:12px; color:var(--text-muted);">No vault credentials imported yet. Passwords saved natively in Chromium also persist automatically in your profile.</div>';
            } else {
              vList.innerHTML = entries.map(e => `
                <div style="display:flex; justify-content:space-between; align-items:center; padding:6px 10px; background:#FAFAFA; border:1px solid var(--border-subtle); border-radius:6px;">
                  <div style="font-size:12px;"><b>${escapeHtml(e.domain || e.name)}</b> — ${escapeHtml(e.username)}</div>
                  <button class="btn-danger-subtle" style="padding:2px 8px; font-size:11px;" onclick="alpApp.deleteVaultEntry('${escapeHtml(e.id)}')">Delete</button>
                </div>
              `).join('');
            }
          }
        });
      }

      importBrowserProfile(profileId) {
        const st = document.getElementById('statusProfileImport');
        if (st) st.innerText = 'Importing bookmarks & history...';
        window.pywebview.api.import_browser_profile(profileId).then(res => {
          if (res && res.ok) {
            if (st) st.innerText = `Imported from ${res.source}: +${res.bookmarks_added} bookmarks, +${res.history_added} history items!`;
            this.renderBrowserProfileTab();
          } else {
            if (st) st.innerText = 'Import error: ' + ((res && res.error) || 'Unknown error');
          }
        });
      }

      importPasswordsCsv() {
        const shred = document.getElementById('chkShredCsv') ? document.getElementById('chkShredCsv').checked : true;
        const st = document.getElementById('statusVaultImport');
        if (st) st.innerText = 'Select exported passwords CSV...';
        window.pywebview.api.import_passwords_csv_dialog(shred).then(res => {
          if (res && res.ok) {
            const shredNote = res.source_shredded ? ' (source CSV securely deleted)' : '';
            if (st) st.innerText = `Encrypted & imported ${res.imported} accounts${shredNote}!`;
            this.renderBrowserProfileTab();
          } else if (res && res.cancelled) {
            if (st) st.innerText = '';
          } else {
            if (st) st.innerText = 'Import error: ' + ((res && res.error) || 'Unknown error');
          }
        });
      }

      deleteVaultEntry(credId) {
        window.pywebview.api.delete_vault_credential(credId).then(() => {
          this.renderBrowserProfileTab();
        });
      }

      openSettings() {
        this.closeModals();
        const pCfg = this.state.all_providers || {};

        // Gemini
        if (pCfg.gemini) {
          document.getElementById('chkGeminiEnable').checked = pCfg.gemini.enabled !== false;
          document.getElementById('inputGeminiKey').value = pCfg.gemini.api_key || '';
          if (pCfg.gemini.selected_model) document.getElementById('selectGeminiModel').value = pCfg.gemini.selected_model;
        }
        // Groq
        if (pCfg.groq) {
          document.getElementById('chkGroqEnable').checked = pCfg.groq.enabled !== false;
          document.getElementById('inputGroqKey').value = pCfg.groq.api_key || '';
          
          if (pCfg.groq.selected_model) document.getElementById('selectGroqModel').value = pCfg.groq.selected_model;
        }
        // OpenRouter
        if (pCfg.openrouter) {
          document.getElementById('chkOpenRouterEnable').checked = pCfg.openrouter.enabled !== false;
          document.getElementById('inputOpenRouterKey').value = pCfg.openrouter.api_key || '';
          
          if (pCfg.openrouter.selected_model) document.getElementById('selectOpenRouterModel').value = pCfg.openrouter.selected_model;
        }
        // Custom
        if (pCfg.custom) {
          document.getElementById('chkCustomEnable').checked = pCfg.custom.enabled !== false;
          document.getElementById('inputCustomBaseUrl').value = pCfg.custom.base_url || 'https://api.deepseek.com/v1';
          document.getElementById('inputCustomKey').value = pCfg.custom.api_key || '';
          document.getElementById('inputCustomModel').value = pCfg.custom.selected_model || pCfg.custom.current_model || 'deepseek-chat';
        }
        // Local
        if (pCfg.local) {
          document.getElementById('chkLocalEnable').checked = pCfg.local.enabled !== false;
          document.getElementById('inputLocalEp').value = pCfg.local.endpoint || 'http://localhost:11434';
        }
        // Colab GPU
        if (pCfg.colab) {
          const chkC = document.getElementById('chkColabEnable');
          if (chkC) chkC.checked = pCfg.colab.enabled !== false;
          const inpA = document.getElementById('inputColabAuthor');
          if (inpA) inpA.value = pCfg.colab.hf_author || 'netizen4-bit';
          const inpR = document.getElementById('inputColabRepo');
          if (inpR) inpR.value = pCfg.colab.hf_repo || 'netizen4-bit/Chat-bit-1.7B-Quant';
          const stC = document.getElementById('statusColab');
          if (stC) {
            stC.innerText = this.state.colab_status_text || (this.state.colab_connected ? 'Status: Connected (Colab T4 GPU)' : 'Status: Standby (click Launch & Connect Colab GPU)');
          }
          this.refreshColabHfModels(true);
        }

        // Local models metadata
        const mList = document.getElementById('localModelsList');
        const meta = this.state.local_models_meta || {};
        const mNames = Object.keys(meta);
        if (mNames.length) {
          mList.innerHTML = 'Installed models: ' + mNames.map(m => `<b>${escapeHtml(m)}</b> (${meta[m].size_gb || 0} GB)`).join(', ');
        } else {
          mList.innerText = 'No local models detected yet.';
        }

        this.renderMcpServers();
        this.renderSkillsManager();
        document.getElementById('settingsModal').classList.add('open');
      }

      onToggleProvider(pk, enabled) {
        window.pywebview.api.toggle_provider(pk, enabled);
      }

      saveProviderKey(pk, key) {
        window.pywebview.api.save_provider_config(pk, { api_key: key.trim() });
      }

      saveProviderBaseUrl(pk, url) {
        window.pywebview.api.save_provider_config(pk, { base_url: url.trim() });
      }

      onModelSelectChanged(pk, model) {
        window.pywebview.api.save_provider_config(pk, { selected_model: model });
      }

      saveCustomConfig() {
        const url = document.getElementById('inputCustomBaseUrl').value.trim();
        const key = document.getElementById('inputCustomKey').value.trim();
        const model = document.getElementById('inputCustomModel').value.trim();
        window.pywebview.api.save_provider_config('custom', { base_url: url, api_key: key, selected_model: model, current_model: model });
      }

      saveLocalConfig() {
        const ep = document.getElementById('inputLocalEp').value.trim();
        window.pywebview.api.save_provider_config('local', { endpoint: ep });
      }

      saveColabConfig() {
        const author = (document.getElementById('inputColabAuthor')?.value || 'netizen4-bit').trim();
        const repo = (document.getElementById('inputColabRepo')?.value || 'netizen4-bit/Chat-bit-1.7B-Quant').trim();
        const quant = (document.getElementById('selectColabQuant')?.value || 'Q8_0').trim();
        window.pywebview.api.save_provider_config('colab', { hf_author: author, hf_repo: repo, gguf_quant: quant });
      }

      onColabStatus(phase, msg) {
        const st = document.getElementById('statusColab');
        if (st) {
          st.innerText = 'Status: ' + msg;
          st.style.color = phase === 'connected' ? '#15803D' : (phase === 'error' ? '#DC2626' : 'var(--text-primary)');
        }
      }

      refreshColabHfModels(silent = false) {
        if (!window.pywebview || !window.pywebview.api || !window.pywebview.api.colab_list_hf_models) return;
        const author = (document.getElementById('inputColabAuthor')?.value || 'netizen4-bit').trim();
        const curRepo = (document.getElementById('inputColabRepo')?.value || 'netizen4-bit/Chat-bit-1.7B-Quant').trim();
        if (!silent) this.onColabStatus('loading', `Fetching public models from huggingface.co/${author}...`);
        window.pywebview.api.colab_list_hf_models(author).then(models => {
          const sel = document.getElementById('selectColabModelRepo');
          if (sel && Array.isArray(models) && models.length) {
            sel.innerHTML = '';
            let hasCur = false;
            models.forEach(m => {
              const opt = document.createElement('option');
              opt.value = m.id;
              opt.textContent = m.id + (m.id === 'netizen4-bit/Chat-bit-1.7B-Quant' ? ' (Default 1.7B)' : '');
              if (m.id === curRepo) { opt.selected = true; hasCur = true; }
              sel.appendChild(opt);
            });
            if (!hasCur && curRepo) {
              const opt = document.createElement('option');
              opt.value = curRepo;
              opt.textContent = curRepo + ' (Custom)';
              opt.selected = true;
              sel.insertBefore(opt, sel.firstChild);
            }
          }
          if (!silent) this.onColabStatus('ready', `Loaded ${(models || []).length} Hugging Face model(s) from ${author}.`);
          this.refreshColabRepoGgufs(curRepo);
        });
      }

      onColabRepoDropdownChanged(repoId) {
        const inp = document.getElementById('inputColabRepo');
        if (inp) inp.value = repoId;
        this.saveColabConfig();
        this.refreshColabRepoGgufs(repoId);
      }

      onColabManualRepoChanged(repoId) {
        this.saveColabConfig();
        this.refreshColabRepoGgufs(repoId);
      }

      refreshColabRepoGgufs(repoId) {
        if (!window.pywebview || !window.pywebview.api || !window.pywebview.api.colab_list_repo_ggufs) return;
        const savedQ = this.state.all_providers?.colab?.gguf_quant || 'Q8_0';
        window.pywebview.api.colab_list_repo_ggufs(repoId).then(ggufs => {
          const sel = document.getElementById('selectColabQuant');
          if (!sel) return;
          if (Array.isArray(ggufs) && ggufs.length) {
            sel.innerHTML = '';
            ggufs.forEach(g => {
              const opt = document.createElement('option');
              opt.value = g.quant;
              opt.textContent = g.label;
              if (g.quant === savedQ) opt.selected = true;
              sel.appendChild(opt);
            });
          }
        });
      }

      launchColabGpu() {
        this.saveColabConfig();
        const repo = (document.getElementById('inputColabRepo')?.value || 'netizen4-bit/Chat-bit-1.7B-Quant').trim();
        const quant = (document.getElementById('selectColabQuant')?.value || 'Q8_0').trim();
        this.onColabStatus('opening', 'Opening Google Colab in ALP right browser pane...');
        this.closeModals();
        window.pywebview.api.colab_launch_and_connect(repo, quant);
      }

      swapColabModel() {
        this.saveColabConfig();
        const repo = (document.getElementById('inputColabRepo')?.value || 'netizen4-bit/Chat-bit-1.7B-Quant').trim();
        const quant = (document.getElementById('selectColabQuant')?.value || 'Q8_0').trim();
        this.onColabStatus('swapping', `Hot-swapping Colab GPU to ${repo}:${quant}...`);
        window.pywebview.api.colab_swap_model(repo, quant).then(res => {
          if (res && res.ok) {
            this.onColabStatus('connected', `Active Colab GPU model switched to: ${res.model}`);
            window.pywebview.api.get_state().then(st => this.syncState(st));
          } else {
            this.onColabStatus('error', (res && res.error) || 'Colab GPU not connected yet — click Launch first.');
          }
        });
      }

      checkColabHealth() {
        this.onColabStatus('checking', 'Checking Colab GPU tunnel health...');
        window.pywebview.api.colab_check_health().then(res => {
          if (res && res.ok) {
            this.onColabStatus('connected', `Connected (${res.gpu || 'T4 GPU'} • ${res.model || 'Ready'})`);
          } else {
            this.onColabStatus('error', 'Disconnected — click Launch & Connect Colab GPU to reconnect.');
          }
          window.pywebview.api.get_state().then(st => this.syncState(st));
        });
      }

      renderMcpServers() {
        const container = document.getElementById('activeMcpServersList');
        if (!container) return;
        container.innerHTML = '';
        const servers = this.state.mcp_servers || [];
        if (!servers.length) {
          container.innerHTML = '<div style="color:var(--text-muted); font-size:13px;">No MCP servers registered yet. Use 1-Click install above.</div>';
          return;
        }
        servers.forEach(srv => {
          const card = document.createElement('div');
          card.className = 'server-card';
          
          const tools = srv.tools || [];
          let toolsListHtml = '';
          if (!tools.length) {
            toolsListHtml = '<div style="color:var(--text-muted); font-size:12px; padding:4px 0;">No tools registered for this server.</div>';
          } else {
            toolsListHtml = tools.map(t => {
              const tName = typeof t === 'string' ? t : t.name;
              const tDesc = typeof t === 'object' && t.description ? t.description : '';
              const isEn = (typeof t === 'object' && t.enabled !== undefined) ? t.enabled : true;
              return `
                <div class="skill-card" style="background:#FAFAFA; border:1px solid var(--border-subtle); border-radius:8px; padding:10px 12px; margin-top:4px;">
                  <div style="display:flex; justify-content:space-between; align-items:center;">
                    <div style="display:flex; align-items:center; gap:8px;">
                      <span class="icon-inline" style="font-weight:600; font-size:13px; color:var(--text-primary);">${ALP_ICONS.tool}<span>${escapeHtml(tName)}</span></span>
                      <label class="enable-toggle" style="font-size:12px; color:var(--text-secondary);">
                        <input type="checkbox" ${isEn ? 'checked' : ''} onchange="alpApp.toggleMcpTool('${escapeHtml(tName)}', this.checked)">
                        <span>${isEn ? 'Active' : 'Disabled'}</span>
                      </label>
                    </div>
                    <button class="btn-danger-subtle" onclick="alpApp.removeMcpTool('${escapeHtml(tName)}')">Remove</button>
                  </div>
                  ${tDesc ? `<div style="font-size:12px; color:var(--text-secondary); line-height:1.4; margin-top:3px;">${escapeHtml(tDesc)}</div>` : ''}
                </div>
              `;
            }).join('');
          }

          card.innerHTML = `
            <div style="display:flex; justify-content:space-between; align-items:center;">
              <div style="display:flex; align-items:center; gap:8px;">
                <span style="font-weight:700; font-size:14px; color:var(--text-primary);">${escapeHtml(srv.name)}</span>
                <span class="tool-count-badge">${srv.tool_count !== undefined ? srv.tool_count : tools.length} Active / ${srv.total_count !== undefined ? srv.total_count : tools.length} Tools</span>
              </div>
              <button class="btn-danger-subtle" onclick="alpApp.removeMcpServer('${escapeHtml(srv.name)}')">Disconnect / Remove Server</button>
            </div>
            <div style="font-size:11.5px; font-family:monospace; color:var(--text-muted); overflow:hidden; text-overflow:ellipsis; white-space:nowrap;">Command: ${escapeHtml(srv.command || '')}</div>
            <div style="display:flex; flex-direction:column; gap:6px; margin-top:6px;">
              <div style="font-size:12px; font-weight:600; color:var(--text-secondary);">Server Tools:</div>
              ${toolsListHtml}
            </div>
          `;
          container.appendChild(card);
        });
      }

      toggleMcpTool(toolName, enabled) {
        window.pywebview.api.toggle_mcp_tool(toolName, enabled).then(() => {
          window.pywebview.api.get_state().then(st => {
            this.syncState(st);
            this.renderMcpServers();
          });
        });
      }

      removeMcpTool(toolName) {
        window.pywebview.api.remove_mcp_tool(toolName).then(() => {
          window.pywebview.api.get_state().then(st => {
            this.syncState(st);
            this.renderMcpServers();
          });
        });
      }

      removeMcpServer(serverName) {
        window.pywebview.api.remove_mcp_server(serverName).then(() => {
          window.pywebview.api.get_state().then(st => {
            this.syncState(st);
            this.renderMcpServers();
          });
        });
      }

      renderSkillsManager() {
        const container = document.getElementById('skillsManagerList');
        const countBadge = document.getElementById('skillsCountBadge');
        if (!container) return;
        container.innerHTML = '';
        const skills = this.state.skills_list || [];
        if (countBadge) countBadge.innerText = `${skills.length} Skills`;

        if (!skills.length) {
          container.innerHTML = '<div style="color:var(--text-muted); font-size:13px;">No skills discovered yet. Install an MCP repository with SKILL.md.</div>';
          return;
        }

        skills.forEach(sk => {
          const card = document.createElement('div');
          card.className = 'skill-card';
          const isEn = sk.enabled !== false;
          card.innerHTML = `
            <div style="display:flex; justify-content:space-between; align-items:center;">
              <div style="display:flex; align-items:center; gap:8px;">
                <span class="icon-inline" style="font-weight:600; font-size:13.5px;">${ALP_ICONS.layers}<span>${escapeHtml(sk.name || sk.id)}</span></span>
                <label class="enable-toggle" style="font-size:12px; color:var(--text-secondary);">
                  <input type="checkbox" ${isEn ? 'checked' : ''} onchange="alpApp.toggleSkill('${escapeHtml(sk.id)}', this.checked)">
                  <span>${isEn ? 'Active' : 'Disabled'}</span>
                </label>
              </div>
              <button class="btn-danger-subtle" onclick="alpApp.removeSkill('${escapeHtml(sk.id)}')">Remove</button>
            </div>
            <div style="font-size:12px; color:var(--text-secondary); line-height:1.4;">${escapeHtml(sk.description || 'No description provided')}</div>
            <div style="font-size:11px; font-family:monospace; color:var(--text-muted); overflow:hidden; text-overflow:ellipsis; white-space:nowrap;">Path: ${escapeHtml(sk.path || '')}</div>
          `;
          container.appendChild(card);
        });
      }

      browseSkillFile() {
        const statusEl = document.getElementById('statusSkillInstall');
        if (statusEl) {
          statusEl.innerText = 'Opening file picker...';
          statusEl.style.color = 'var(--text-muted)';
        }
        if (window.pywebview && window.pywebview.api) {
          window.pywebview.api.browse_skill_file().then(res => {
            if (res && res.success) {
              if (statusEl) {
                statusEl.innerText = 'Skill added successfully!';
                statusEl.style.color = 'var(--success)';
              }
              const inputEl = document.getElementById('inputSkillSource');
              if (inputEl && res.path) inputEl.value = res.path;
            } else if (res && res.message) {
              if (statusEl) {
                statusEl.innerText = (res.message === 'No file selected.') ? '' : ('Error: ' + res.message);
                statusEl.style.color = 'var(--danger)';
              }
            }
          }).catch(err => {
            if (statusEl) {
              statusEl.innerText = 'Error: ' + String(err);
              statusEl.style.color = 'var(--danger)';
            }
          });
        }
      }

      installSkill() {
        const inputEl = document.getElementById('inputSkillSource');
        const statusEl = document.getElementById('statusSkillInstall');
        const source = (inputEl ? inputEl.value : '').trim();
        if (!source) {
          if (statusEl) {
            statusEl.innerText = 'Please select a file or enter a path/URL';
            statusEl.style.color = 'var(--danger)';
          }
          return;
        }

        if (statusEl) {
          statusEl.innerText = 'Adding skill...';
          statusEl.style.color = 'var(--text-primary)';
          statusEl.style.fontWeight = '700';
        }

        if (window.pywebview && window.pywebview.api) {
          window.pywebview.api.install_skill(source).then(res => {
            if (res && res.success) {
              if (statusEl) {
                statusEl.innerText = 'Skill added successfully!';
                statusEl.style.color = 'var(--success)';
              }
              if (inputEl) inputEl.value = '';
            } else {
              if (statusEl) {
                statusEl.innerText = 'Error: ' + ((res && res.message) || 'Failed to add skill');
                statusEl.style.color = 'var(--danger)';
              }
            }
          }).catch(err => {
            if (statusEl) {
              statusEl.innerText = 'Error: ' + String(err);
              statusEl.style.color = 'var(--danger)';
            }
          });
        }
      }

      toggleSkill(skillId, enabled) {
        window.pywebview.api.toggle_skill(skillId, enabled).then(() => {
          window.pywebview.api.get_state().then(st => {
            this.syncState(st);
            this.renderSkillsManager();
          });
        });
      }

      removeSkill(skillId) {
        window.pywebview.api.remove_skill(skillId).then(() => {
          window.pywebview.api.get_state().then(st => {
            this.syncState(st);
            this.renderSkillsManager();
          });
        });
      }

      installMcp() {
        const src = document.getElementById('inputMcpSource').value.trim();
        if (!src) return;
        const statusEl = document.getElementById('statusMcpInstall');
        if (statusEl) {
          statusEl.innerText = 'Installing & binding server...';
          statusEl.style.color = 'var(--text-primary)';
          statusEl.style.fontWeight = '700';
        }
        window.pywebview.api.install_mcp(src).then(res => {
          if (statusEl) {
            if (res && res.status === 'success') {
              statusEl.innerText = res.message || 'Installation complete!';
              statusEl.style.color = 'var(--success)';
            } else {
              statusEl.innerText = 'Error: ' + ((res && res.message) || 'Failed');
              statusEl.style.color = 'var(--danger)';
            }
          }
          this.renderMcpServers();
          this.renderSkillsManager();
        }).catch(err => {
          if (statusEl) {
            statusEl.innerText = 'Error: ' + String(err);
            statusEl.style.color = 'var(--danger)';
          }
        });
      }

      openToolsModal() {
        this.closeModals();
        const body = document.getElementById('toolsListBody');
        body.innerHTML = '';
        const tools = this.state.tools_catalog || [];
        if (!tools.length) {
          body.innerHTML = '<div style="color:var(--text-muted);">No MCP tools registered yet. Install a server in Settings.</div>';
        } else {
          tools.forEach(t => {
            const card = document.createElement('div');
            card.className = 'skill-card';
            const isEn = t.enabled !== false;
            card.innerHTML = `
              <div style="display:flex; justify-content:space-between; align-items:center;">
                <div style="display:flex; align-items:center; gap:8px;">
                  <span class="icon-inline" style="font-weight:600; font-size:13px; color:var(--text-primary);">${ALP_ICONS.tool}<span>${escapeHtml(t.name)}</span></span>
                  <label class="enable-toggle" style="font-size:12px; color:var(--text-secondary);">
                    <input type="checkbox" ${isEn ? 'checked' : ''} onchange="alpApp.toggleMcpTool('${escapeHtml(t.name)}', this.checked)">
                    <span>${isEn ? 'Active' : 'Disabled'}</span>
                  </label>
                </div>
                <button class="btn-danger-subtle" onclick="alpApp.removeMcpTool('${escapeHtml(t.name)}')">Remove</button>
              </div>
              <div style="font-size:12px; color:var(--text-secondary); line-height:1.4; margin-top:3px;">${escapeHtml(t.description || 'No description')}</div>
              <div style="font-size:11px; font-family:monospace; color:var(--text-muted); overflow:hidden; text-overflow:ellipsis; white-space:nowrap;">Server: ${escapeHtml(t.server)}</div>
            `;
            body.appendChild(card);
          });
        }
        document.getElementById('toolsModal').classList.add('open');
      }

      openSkillsModal() {
        this.closeModals();
        const body = document.getElementById('skillsListBody');
        body.innerHTML = '';
        const skills = this.state.skills_list || [];
        if (!skills.length) {
          body.innerHTML = '<div style="color:var(--text-muted);">No skills installed.</div>';
        } else {
          skills.forEach(s => {
            const card = document.createElement('div');
            card.className = 'setting-card';
            const en = s.enabled !== false;
            card.innerHTML = `
              <div class="setting-card-title">
                <span class="icon-inline">${ALP_ICONS.layers}<span>${escapeHtml(s.name || s.id)}</span></span>
                <input type="checkbox" ${en ? 'checked' : ''} onchange="window.pywebview.api.toggle_skill('${escapeHtml(s.id)}', this.checked)">
              </div>
              <div style="font-size:12.5px; color:var(--text-secondary);">${escapeHtml(s.description || '')}</div>
            `;
            body.appendChild(card);
          });
        }
        document.getElementById('skillsModal').classList.add('open');
      }

      closeModals() {
        document.querySelectorAll('.modal-overlay').forEach(m => m.classList.remove('open'));
      }

      verifyProvider(pk) {
        let data = {};
        if (pk === 'gemini') data.api_key = document.getElementById('inputGeminiKey').value.trim();
        if (pk === 'groq') {
          data.api_key = document.getElementById('inputGroqKey').value.trim();
          
        }
        if (pk === 'openrouter') {
          data.api_key = document.getElementById('inputOpenRouterKey').value.trim();
          
        }
        if (pk === 'custom') {
          data.base_url = document.getElementById('inputCustomBaseUrl').value.trim();
          data.api_key = document.getElementById('inputCustomKey').value.trim();
          data.selected_model = document.getElementById('inputCustomModel').value.trim();
          data.current_model = data.selected_model;
        }
        if (pk === 'local') data.endpoint = document.getElementById('inputLocalEp').value.trim();

        const statusMap = {
          gemini: 'statusGemini',
          groq: 'statusGroq',
          openrouter: 'statusOpenRouter',
          custom: 'statusCustom',
          local: 'statusLocal'
        };
        const statusEl = document.getElementById(statusMap[pk] || ('status' + pk.charAt(0).toUpperCase() + pk.slice(1)));
        if (statusEl) {
          statusEl.innerText = 'Verifying...';
          statusEl.style.color = 'var(--text-muted)';
        }

        window.pywebview.api.verify_provider(pk, data).then(res => {
          if (statusEl) {
            statusEl.innerText = (res && res.success) ? `Connected! (${(res.models || []).length} models)` : `Error: ${(res && res.message) ? res.message : 'Failed'}`;
            statusEl.style.color = (res && res.success) ? 'var(--success)' : 'var(--danger)';
          }
        }).catch(err => {
          if (statusEl) {
            statusEl.innerText = 'Error: ' + String(err);
            statusEl.style.color = 'var(--danger)';
          }
        });
      }
    }

    // Markdown Parser & Lead Card Formatter
    function escapeHtml(text) {
      if (!text) return '';
      return String(text).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
    }

    function formatInline(str) {
      if (!str) return '';
      let s = escapeHtml(str);
      s = s.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');
      s = s.replace(/`([^`]+)`/g, '<code style="background:var(--code-bg); padding:2px 4px; border-radius:4px; font-size:12.5px;">$1</code>');
      return s;
    }

    function linkifyUrls(val) {
      if (!val) return '';
      const escaped = escapeHtml(val);
      return escaped.replace(/(https?:\/\/[^\s<]+)/g, '<a href="$1" target="_blank" style="color:var(--text-primary); font-weight:700; text-decoration:underline;">$1</a>');
    }

    function formatMarkdown(text) {
      if (!text) return '';
      let clean = text.replace(/```(?:xml|json|tool_call)?\s*<(?:mcp_tool|tool_call)\b[\s\S]*?<\/?(?:mcp_tool|tool_call)>\s*```/gis, '')
                      .replace(/<mcp_tool\s+name=["'].*?["']>[\s\S]*?(?:<\/?mcp_tool>|$)/gis, '')
                      .replace(/<tool_call>[\s\S]*?(?:<\/?tool_call>|$)/gis, '')
                      .replace(/```[a-zA-Z0-9_-]*\s*```/g, '');

      // Split into paragraphs by 2 or more newlines to preserve normal continuous sentences
      const blocks = clean.split(/\n\s*\n/);
      let out = [];

      for (const block of blocks) {
        const trimmed = block.trim();
        if (!trimmed) continue;

        const lines = trimmed.split('\n');

        // Check for table
        if (lines.length >= 2 && lines[0].trim().startsWith('|') && lines[0].trim().endsWith('|') && (lines[1].includes('---') || lines[1].includes('-|-'))) {
          out.push(renderTableOrCards(lines));
          continue;
        }

        // Check for headings
        if (trimmed.startsWith('### ')) {
          out.push(`<h4 style="margin:8px 0 4px 0; font-size:14px; font-weight:700;">${escapeHtml(trimmed.slice(4))}</h4>`);
          continue;
        } else if (trimmed.startsWith('## ')) {
          out.push(`<h3 style="margin:10px 0 4px 0; font-size:15px; font-weight:700;">${escapeHtml(trimmed.slice(3))}</h3>`);
          continue;
        } else if (trimmed.startsWith('# ')) {
          out.push(`<h2 style="margin:12px 0 6px 0; font-size:16px; font-weight:700;">${escapeHtml(trimmed.slice(2))}</h2>`);
          continue;
        }

        // Check for code blocks
        if (trimmed.startsWith('```')) {
          const codeLines = lines.slice(1, lines[lines.length - 1].startsWith('```') ? -1 : undefined);
          out.push(`<pre style="background:var(--code-bg); padding:10px; border-radius:8px; font-size:12.5px; overflow-x:auto;"><code>${escapeHtml(codeLines.join('\n'))}</code></pre>`);
          continue;
        }

        // Check for bullet list lines (* or -)
        const hasList = lines.some(l => /^\s*[\*\-]\s+/.test(l));
        if (hasList) {
          let listHtml = [];
          let inList = false;
          for (const line of lines) {
            const listMatch = line.match(/^\s*[\*\-]\s+(.*)$/);
            if (listMatch) {
              if (!inList) {
                listHtml.push('<ul style="margin:6px 0; padding-left:20px;">');
                inList = true;
              }
              const itemText = formatInline(listMatch[1]);
              listHtml.push(`<li style="margin:4px 0;">${itemText}</li>`);
            } else {
              if (inList) {
                listHtml.push('</ul>');
                inList = false;
              }
              if (line.trim()) {
                listHtml.push(`<p style="margin:6px 0; line-height:1.6;">${formatInline(line)}</p>`);
              }
            }
          }
          if (inList) {
            listHtml.push('</ul>');
          }
          out.push(listHtml.join(''));
          continue;
        }

        // Standard paragraph: inline bold & code formatting, preserving single newlines as <br>
        const p = formatInline(trimmed).replace(/\n/g, '<br>');
        out.push(`<p style="margin:6px 0; line-height:1.6;">${p}</p>`);
      }

      return out.join('');
    }

    function renderTableOrCards(tblLines) {
      const headers = tblLines[0].split('|').map(c => c.trim()).filter(Boolean);
      if (!headers.length) return '';

      const rows = [];
      for (let j = 2; j < tblLines.length; j++) {
        const line = tblLines[j].trim();
        if (!line || !line.includes('|')) continue;
        const rawCells = line.split('|').map(c => c.trim());
        if (line.startsWith('|') && rawCells.length > 0) rawCells.shift();
        if (line.endsWith('|') && rawCells.length > 0) rawCells.pop();

        const row = {};
        headers.forEach((h, idx) => {
          row[h] = (rawCells[idx] !== undefined) ? rawCells[idx] : '';
        });
        rows.push(row);
      }

      const firstHeader = headers[0];
      const otherHeaders = headers.slice(1);

      return rows.map(r => {
        const titleVal = r[firstHeader] || 'Item';
        const fieldsHtml = otherHeaders.map(h => {
          const val = r[h];
          if (!val || !val.trim()) return '';
          return `
            <div style="font-size:12.5px; margin:3px 0; display:flex; align-items:flex-start; gap:8px;">
              <span style="color:var(--text-muted); min-width:85px; font-weight:500;">${escapeHtml(h)}:</span>
              <span style="color:var(--text-primary); word-break:break-word;">${linkifyUrls(val)}</span>
            </div>
          `;
        }).filter(Boolean).join('');

        return `
          <div class="result-card" style="background:#FFFFFF; border:1px solid var(--border-color); border-radius:10px; padding:12px 14px; margin:8px 0; box-shadow:var(--shadow-subtle);">
            <div style="font-size:14px; font-weight:700; color:var(--text-primary); margin-bottom:6px;">${linkifyUrls(titleVal)}</div>
            ${fieldsHtml}
          </div>
        `;
      }).join('');
    }

    const alpApp = new AlpApp();
    window.alpApp = alpApp;
    if (window.pywebview) {
      alpApp.init();
    } else {
      window.addEventListener('pywebviewready', () => alpApp.init());
    }
  </script>
</body>
</html>
""".replace("__ALP_ICON_B64__", ALP_ICON_B64)

class AlpJsApi:
    """Python-to-JavaScript bridge for pywebview.
    
    IMPORTANT: All internal references and backend managers use leading underscores
    so pywebview's COM / PythonNet reflection only exposes the public API methods.
    Public methods omit type annotations to avoid reflection incompatibilities.
    """

    def __init__(self):
        self._cfg = ConfigManager()
        self._conv_mgr = ConversationManager()
        self._llm_mgr = LLMManager(self._cfg)
        self._skills_mgr = SkillsManager(self._cfg)
        self._mcp_mgr = MCPManager(self._cfg, skills_mgr=self._skills_mgr)
        self._agent = AgentCore(self._cfg, self._llm_mgr.gemini_client, self._llm_mgr.local_client, self._mcp_mgr, self._skills_mgr)
        self._agent.conversation = list(self._conv_mgr.get_active()["messages"])

        self._window = None
        self._is_running = False
        self._stop_requested = False
        self._pending_action = None
        self._active_proc = None
        self._active_turn_attachments = []
        self._worker_thread = None
        self._resuming_after_quota = False
        self._last_tool_call_state = None
        self._latest_release_data = None
        self._lock = threading.RLock()

        self._last_loaded_local_model = None
        if self._cfg.get_active_provider() == "local":
            self._last_loaded_local_model = self._llm_mgr.local_client.current_model

        # Initialize Live Chromium Browser Pilot (Data Store + Playwright/Crawl4AI Engine + Native Pane)
        self._browser_store = None
        self._browser_pane = None
        self._browser_engine = None
        if HAS_BROWSER_PILOT:
            try:
                self._browser_store = AlpBrowserDataStore(BROWSER_PROFILE_DIR)
                self._browser_pane = NativeChromiumBrowserPane(
                    profile_dir=BROWSER_PROFILE_DIR,
                    data_store=self._browser_store,
                    on_open_import_settings=lambda: self._eval_js("if (window.alpApp) alpApp.openBrowserImportSettings();"),
                    on_visibility_changed=lambda vis: self._push_state(),
                )
                self._browser_engine = AlpBrowserAgentEngine(
                    get_cdp_url=self._browser_pane.get_cdp_url,
                    ensure_pane_open=lambda: self._browser_pane.toggle_pane(True) if not self._browser_pane.is_visible() else None,
                    open_tab_cb=lambda u: self._browser_pane.open_url(u, new_tab=True),
                    get_active_url_cb=self._browser_pane.get_active_url,
                    is_tab_shielded_cb=self._browser_pane.is_active_tab_shielded,
                )
                self._mcp_mgr.set_browser_engine(self._browser_engine)
            except Exception as _binit_err:
                print(f"[ALP Pilot] Failed initializing browser pilot: {_binit_err}")

        # Initialize Google Colab GPU Automation & 30s Health Monitor
        self._colab_connected = False
        self._colab_status_text = "Status: Standby (click Launch & Connect Colab GPU)"
        self._colab_auto = None
        if HAS_COLAB_BRIDGE and self._browser_pane is not None:
            self._colab_auto = AlpColabAutomation(
                get_cdp_url=self._browser_pane.get_cdp_url,
                open_url_cb=lambda u, nt: self._browser_pane.open_url(u, new_tab=nt),
                on_status=self._on_colab_status_update,
                on_connected=self._on_colab_connected,
            )
            threading.Thread(target=self._colab_health_loop, daemon=True).start()

        # Connect configured MCP servers immediately so tools are active on launch
        try:
            self._mcp_mgr.start_servers()
        except Exception:
            pass

        # Background probe for local WSL/Ollama models with auto-prewarm
        threading.Thread(target=self._startup_check_local_brain, daemon=True).start()

        # Background auto-verification for enabled cloud LLMs
        threading.Thread(target=self._startup_auto_verify_providers, daemon=True).start()

        # Background update checker
        threading.Thread(target=self._check_for_updates, daemon=True).start()

    @staticmethod
    def _parse_version_tuple(version_str):
        parts = re.findall(r'\d+', str(version_str))
        return tuple(map(int, parts)) if parts else (0,)

    def _fetch_latest_release(self, timeout=5.0):
        """Checks all configured GitHub repositories and returns the highest reachable release."""
        best_data = None
        best_ver = None
        best_repo = None

        for repo in UPDATE_REPOS:
            try:
                req = urllib.request.Request(
                    f"https://api.github.com/repos/{repo}/releases/latest",
                    headers={"User-Agent": f"ALP-Terminal/{APP_VERSION}", "Accept": "application/vnd.github.v3+json"}
                )
                with urllib.request.urlopen(req, timeout=timeout) as resp:
                    data = json.loads(resp.read().decode("utf-8"))
                tag_name = data.get("tag_name", "").strip()
                if not tag_name:
                    continue
                ver = self._parse_version_tuple(tag_name)
                if best_ver is None or ver > best_ver:
                    best_ver = ver
                    best_data = data
                    best_repo = repo
            except Exception:
                continue

        return best_data, best_repo

    def _check_for_updates(self):
        """Checks for new releases on GitHub in the background and notifies the UI."""
        time.sleep(3)
        for _ in range(14):
            if self._window:
                break
            time.sleep(0.5)

        try:
            data, repo = self._fetch_latest_release(timeout=5.0)
            if not data:
                return

            self._latest_release_data = data
            tag_name = data.get("tag_name", "").strip()
            fallback_repo = repo or UPDATE_REPOS[0]
            html_url = data.get("html_url", f"https://github.com/{fallback_repo}/releases/latest")

            if tag_name:
                is_newer = self._parse_version_tuple(tag_name) > self._parse_version_tuple(APP_VERSION)
                if is_newer:
                    self._eval_js(f"if (window.alpApp) alpApp.showUpdateBanner('{tag_name}', '{html_url}');")
        except Exception:
            pass

    def _startup_check_local_brain(self):
        """Probes WSL/Ollama on launch; populates model metadata and pre-warms active model if WSL is ON."""
        try:
            local_ep = self._cfg.get_provider("local").get("endpoint", "http://localhost:11434")
            res = self._llm_mgr.local_client._check_ollama(local_ep)
            if res.get("success"):
                models = res.get("models", [])
                if models:
                    self._llm_mgr.local_client._save_success(local_ep, models)
                    active_p = self._cfg.get_active_provider()
                    cur_model = self._llm_mgr.local_client.current_model or models[0]
                    if active_p == "local":
                        self._last_loaded_local_model = cur_model
                        self._llm_mgr.local_client.prewarm_model(cur_model, is_idle_fn=lambda: not self._is_running)
                        self._eval_js(f"if (window.alpApp) alpApp.appendSystemLog('[WSL Local] Pre-warmed model: {cur_model}');")
                    self._push_state()
        except Exception:
            pass

    def _startup_auto_verify_providers(self):
        """Silently verifies enabled cloud providers on launch to fetch active models."""
        time.sleep(1.0)
        for pk in ["gemini", "groq", "openrouter", "custom"]:
            try:
                if self._cfg.is_provider_enabled(pk):
                    self.verify_provider(pk)
            except Exception:
                pass
        self._push_state()

    def set_window(self, win):
        self._window = win

    def _eval_js(self, js_code):
        """Thread-safe execution of JavaScript on pywebview window."""
        if self._window:
            try:
                return self._window.evaluate_js(js_code)
            except Exception:
                pass
        return None

    def _push_state(self):
        """Pushes complete synchronized state to JS AlpApp."""
        st = self.get_state()
        st_json = json.dumps(st, ensure_ascii=False)
        self._eval_js(f"if (window.alpApp) window.alpApp.syncState({st_json});")

    # -----------------------------------------------------------------------
    # PUBLIC BRIDGE API (Exposed to JavaScript via window.pywebview.api)
    # -----------------------------------------------------------------------

    def get_state(self):
        """Returns the synchronized application state to the UI."""
        with self._lock:
            active_p = self._cfg.get_active_provider()
            p_cfg = self._cfg.get_provider(active_p)
            cur_sel = p_cfg.get("selected_model", "")

            # 1. all_providers config for Settings modal
            all_providers = {}
            for pk in ["gemini", "groq", "openrouter", "custom", "local", "colab"]:
                p_data = self._cfg.get_provider(pk)
                m_list = p_data.get("discovered_models", []) or p_data.get("models", [])
                all_providers[pk] = {
                    "enabled": self._cfg.is_provider_enabled(pk),
                    "api_key": p_data.get("api_key", ""),
                    "base_url": p_data.get("base_url", "") or p_data.get("endpoint", ""),
                    "selected_model": p_data.get("selected_model", ""),
                    "current_model": p_data.get("current_model", ""),
                    "hf_author": p_data.get("hf_author", DEFAULT_HF_AUTHOR),
                    "hf_repo": p_data.get("hf_repo", DEFAULT_HF_REPO),
                    "gguf_quant": p_data.get("gguf_quant", DEFAULT_GGUF_QUANT),
                    "models": m_list
                }

            # 2. enabled_providers list for bottom chat composer
            enabled_providers = []
            for pk, pmeta in self._cfg.get_enabled_providers():
                p_info = self._cfg.get_provider(pk)
                m_list = p_info.get("discovered_models", []) or p_info.get("models", [])
                pname = pmeta.get("name", pk.title()) if isinstance(pmeta, dict) else str(pmeta)
                enabled_providers.append({
                    "key": pk,
                    "name": pname,
                    "models": m_list
                })

            local_meta = getattr(self._llm_mgr.local_client, "local_models_meta", {})

            # 3. mcp_servers list
            mcp_servers = []
            tools_cfg = self._cfg.get("mcp_tools_config", {})
            for s_name, s_info in self._cfg.get("mcpServers", {}).items():
                tools = []
                for t_name, (server, t_def) in self._mcp_mgr.tools_catalog.items():
                    if server == s_name:
                        t_meta = tools_cfg.get(t_name, {})
                        tools.append({
                            "name": t_name,
                            "description": t_def.get("description", ""),
                            "enabled": t_meta.get("enabled", True)
                        })
                enabled_count = len([t for t in tools if t.get("enabled", True)])
                mcp_servers.append({
                    "name": s_name,
                    "command": s_info.get("command", "") + " " + " ".join(s_info.get("args", [])),
                    "tools": tools,
                    "tool_count": enabled_count,
                    "total_count": len(tools),
                    "status": "connected" if s_name in self._mcp_mgr.active_clients else "ready"
                })

            # 4. skills_list
            skills_list = []
            import re
            for s_id, s_info in self._skills_mgr.get_skills().items():
                p_obj = Path(s_info.get("path", ""))
                desc = s_info.get("description", "")
                if not desc and p_obj.exists():
                    try:
                        c = p_obj.read_text(encoding="utf-8", errors="ignore")
                        fm = re.search(r"^---\s*\n(.*?)\n---", c, re.DOTALL)
                        if fm:
                            dm = re.search(r'^description:\s*["\']?(.*?)["\']?\s*$', fm.group(1), re.M | re.I)
                            if dm:
                                desc = dm.group(1).strip()
                        if not desc:
                            for line in c.splitlines():
                                line = line.strip()
                                if line and not line.startswith(("#", "-", "*", "`", "<")) and len(line) > 10:
                                    desc = line[:120]
                                    break
                    except Exception:
                        pass
                skills_list.append({
                    "id": s_id,
                    "name": s_info.get("title", s_id),
                    "description": desc or "Agentic instruction skill",
                    "path": str(s_info.get("path", "")),
                    "enabled": s_info.get("enabled", True)
                })

            # 5. conversations
            conv_list = []
            for c in self._conv_mgr.conversations:
                conv_list.append({
                    "id": c["id"],
                    "title": c.get("title", "New Conversation"),
                    "updated_at": c.get("updated_at", 0),
                    "msg_count": len(c.get("messages", []))
                })

            active_conv = self._conv_mgr.get_active()

            # 6. tools_catalog (exclude built-in alp-browser-engine so MCP Tools badge stays clean & noise-free)
            tools_list = []
            for t_name, (s_name, t_def) in self._mcp_mgr.tools_catalog.items():
                if s_name == "alp-browser-engine":
                    continue
                t_meta = tools_cfg.get(t_name, {})
                tools_list.append({
                    "name": t_name,
                    "server": s_name,
                    "description": t_def.get("description", ""),
                    "enabled": t_meta.get("enabled", True)
                })
            enabled_tools_count = len([t for t in tools_list if t.get("enabled", True)])

            return {
                "active_provider": active_p,
                "active_model": cur_sel,
                "all_providers": all_providers,
                "enabled_providers": enabled_providers,
                "local_models_meta": local_meta,
                "mcp_servers": mcp_servers,
                "skills_list": skills_list,
                "tools_catalog": tools_list,
                "tools_count": enabled_tools_count,
                "conversations": conv_list,
                "active_conv": active_conv,
                "active_conv_id": self._conv_mgr.active_id,
                "execution_mode": self._cfg.get("execution_mode", "ask_first"),
                "is_running": self._is_running,
                "pending_action": self._pending_action,
                "attached_files": [f["name"] for f in self._active_turn_attachments],
                "browser_pane_open": bool(self._browser_pane and self._browser_pane.is_visible()),
                "colab_connected": bool(getattr(self, "_colab_connected", False)),
                "colab_status_text": getattr(self, "_colab_status_text", ""),
            }

    def _on_colab_status_update(self, phase, msg):
        self._colab_status_text = f"Status: {msg}"
        if phase == "connected":
            self._colab_connected = True
        elif phase in ("error", "timeout"):
            self._colab_connected = False
        self._eval_js(
            f"if (window.alpApp) {{ alpApp.onColabStatus({json.dumps(phase)}, {json.dumps(msg)}); alpApp.appendSystemLog({json.dumps('[Colab GPU] ' + msg)}); }}"
        )

    def _on_colab_connected(self, info):
        self._colab_connected = True
        self._cfg.update_provider(
            "colab",
            enabled=True,
            base_url=info.get("base_url", ""),
            api_key=info.get("api_key", ""),
            selected_model=info.get("model", ""),
            current_model=info.get("model", ""),
            hf_repo=info.get("hf_repo", DEFAULT_HF_REPO),
            gguf_quant=info.get("gguf_quant", DEFAULT_GGUF_QUANT),
            discovered_models=[info.get("model", "")],
        )
        self._cfg.set_active_provider("colab")
        self._push_state()

    def _sync_colab_from_browser_tab(self):
        """Auto-syncs Colab tunnel URL & secret key from an already-open Colab tab (even if run manually)."""
        if not HAS_COLAB_BRIDGE or not self._browser_pane:
            return False
        cdp = self._browser_pane.get_cdp_url()
        if not cdp:
            return False
        found = scan_open_colab_tab(cdp)
        if not found or not found.get("base_url"):
            return False
        cur_url = self._cfg.get_provider("colab").get("base_url", "")
        health = check_colab_health(found["base_url"], timeout=4.0)
        if not health.get("ok"):
            return False
        if found["base_url"] != cur_url or not self._colab_connected:
            self._colab_connected = True
            self._colab_status_text = f"Status: Connected ({health.get('gpu','Colab GPU')} • {found['model']})"
            self._cfg.update_provider(
                "colab",
                enabled=True,
                base_url=found["base_url"],
                api_key=found["api_key"],
                selected_model=found["model"],
                current_model=found["model"],
                discovered_models=[found["model"]],
            )
            self._push_state()
            return True
        return True

    def _colab_health_loop(self):
        while True:
            time.sleep(20)
            try:
                p_cfg = self._cfg.get_provider("colab")
                burl = p_cfg.get("base_url", "")
                if burl and self._colab_connected:
                    res = check_colab_health(burl, timeout=4.0)
                    if res.get("ok"):
                        continue
                # If disconnected or URL went stale, silently scan open Colab tab for a fresh tunnel!
                if self._sync_colab_from_browser_tab():
                    continue
                if self._colab_connected:
                    self._colab_connected = False
                    self._colab_status_text = "Status: Disconnected (Colab idle timeout — click Launch to reconnect)"
                    self._eval_js(
                        "if (window.alpApp) { alpApp.onColabStatus('error', 'Colab GPU disconnected. Click Launch in Settings to reconnect.'); }"
                    )
                    self._push_state()
            except Exception:
                pass

    def colab_list_hf_models(self, author=None):
        if not HAS_COLAB_BRIDGE or not fetch_hf_author_models:
            return []
        return fetch_hf_author_models(author or DEFAULT_HF_AUTHOR)

    def colab_list_repo_ggufs(self, repo_id):
        if not HAS_COLAB_BRIDGE or not fetch_hf_repo_ggufs:
            return []
        return fetch_hf_repo_ggufs(repo_id or DEFAULT_HF_REPO)

    def colab_launch_and_connect(self, hf_repo=None, gguf_quant=None):
        if not self._colab_auto:
            return {"ok": False, "error": "Colab bridge unavailable"}
        p_cfg = self._cfg.get_provider("colab")
        repo = (hf_repo or p_cfg.get("hf_repo") or DEFAULT_HF_REPO).strip()
        quant = (gguf_quant or p_cfg.get("gguf_quant") or DEFAULT_GGUF_QUANT).strip()
        self._colab_auto.launch(hf_repo=repo, gguf_quant=quant)
        return {"ok": True}

    def colab_swap_model(self, hf_repo, gguf_quant):
        if not HAS_COLAB_BRIDGE or not hot_swap_colab_model:
            return {"ok": False, "error": "Colab bridge unavailable"}
        p_cfg = self._cfg.get_provider("colab")
        res = hot_swap_colab_model(
            p_cfg.get("base_url", ""),
            p_cfg.get("api_key", ""),
            str(hf_repo or DEFAULT_HF_REPO),
            str(gguf_quant or DEFAULT_GGUF_QUANT),
        )
        if res.get("ok") and res.get("model"):
            self._cfg.update_provider(
                "colab",
                selected_model=res["model"],
                current_model=res["model"],
                hf_repo=str(hf_repo or DEFAULT_HF_REPO),
                gguf_quant=str(gguf_quant or DEFAULT_GGUF_QUANT),
                discovered_models=[res["model"]],
            )
            self._push_state()
        return res

    def colab_check_health(self):
        if not HAS_COLAB_BRIDGE or not check_colab_health:
            return {"ok": False}
        self._sync_colab_from_browser_tab()
        p_cfg = self._cfg.get_provider("colab")
        res = check_colab_health(p_cfg.get("base_url", ""))
        self._colab_connected = bool(res.get("ok"))
        if self._colab_connected:
            self._colab_status_text = f"Status: Connected ({res.get('gpu','Colab GPU')} • {res.get('model','')})"
        else:
            self._colab_status_text = "Status: Disconnected (click Launch & Connect Colab GPU)"
        self._push_state()
        return res

    def _attach_browser_pane(self, start_open=True):
        if self._browser_pane is not None and self._window is not None:
            self._browser_pane.attach_to_window(self._window, start_open=start_open)

    def toggle_browser_pane(self, visible=None):
        """Toggles or sets visibility of the right-side resizable Chromium browser pane."""
        if self._browser_pane is None:
            return {"ok": False, "open": False}
        is_open = self._browser_pane.toggle_pane(visible)
        return {"ok": True, "open": is_open}

    def browser_open_url(self, url, new_tab=False):
        """Opens a URL directly inside ALP's right-side Chromium browser pane."""
        if self._browser_pane is None:
            return {"ok": False}
        self._browser_pane.open_url(str(url or ""), new_tab=bool(new_tab))
        return {"ok": True}

    def get_browser_pilot_info(self):
        """Returns live engine status, detected external browser profiles, and vault metadata (never passwords)."""
        if not HAS_BROWSER_PILOT or self._browser_store is None:
            return {"ok": False}
        return {
            "ok": True,
            "profile_dir": str(BROWSER_PROFILE_DIR),
            "engine": self._browser_engine.get_status() if self._browser_engine else {},
            "detected_profiles": detect_browser_profiles() if detect_browser_profiles else [],
            "bookmarks_count": len(self._browser_store.get_bookmarks()),
            "history_count": len(self._browser_store.get_history(limit=800)),
            "vault_entries": self._browser_store.list_vault_metadata(),
            "vault_count": len(self._browser_store.list_vault_metadata()),
        }

    def import_browser_profile(self, profile_id):
        """1-click read-only Bookmarks + Browsing History import from Chrome, Edge, Brave, or Firefox."""
        if self._browser_store is None:
            return {"ok": False, "error": "Browser store unavailable"}
        res = self._browser_store.import_from_profile(str(profile_id or ""))
        if res.get("ok") and self._browser_pane is not None:
            self._browser_pane.refresh_bookmarks_bar()
        return res

    def import_passwords_csv_dialog(self, delete_after=True):
        """Safe 2-step Password CSV import into ALP's DPAPI-encrypted local vault."""
        if self._browser_store is None or self._window is None:
            return {"ok": False, "error": "Browser vault unavailable"}
        try:
            res = self._window.create_file_dialog(
                webview.OPEN_DIALOG,
                allow_multiple=False,
                file_types=("CSV Password Exports (*.csv)", "All files (*.*)"),
            )
            if not res:
                return {"ok": False, "cancelled": True}
            csv_path = res[0] if isinstance(res, (list, tuple)) else str(res)
            return self._browser_store.import_passwords_csv(csv_path, delete_source_after=bool(delete_after))
        except Exception as exc:
            return {"ok": False, "error": str(exc)}

    def delete_vault_credential(self, cred_id):
        """Removes a saved credential from ALP's encrypted local vault."""
        if self._browser_store is None:
            return {"ok": False}
        return {"ok": self._browser_store.delete_credential(str(cred_id or ""))}

    def toggle_provider(self, provider, enabled):
        """Toggles enable/disable state for an LLM provider."""
        self._cfg.update_provider(provider, enabled=bool(enabled))
        self._push_state()
        return {"status": "ok"}

    def save_provider_config(self, provider, config_data):
        """Saves configuration for an LLM provider."""
        if not isinstance(config_data, dict):
            return {"status": "invalid"}
        self._cfg.update_provider(provider, **config_data)
        if self._cfg.get_active_provider() == provider and "selected_model" in config_data:
            self._cfg.set_active_provider(provider)
        self._push_state()
        return {"status": "ok"}

    def select_provider(self, provider, model=None):
        """Switches active LLM provider and optionally selects model with automatic RAM unload/prewarm."""
        prev_p = self._cfg.get_active_provider()
        prev_local = self._last_loaded_local_model

        with self._lock:
            self._cfg.set_active_provider(provider)
            if model:
                self._cfg.update_provider(provider, selected_model=model)
                if not model.startswith("⚡"):
                    self._cfg.update_provider(provider, current_model=model)

        # Automatic RAM management for local WSL/Ollama models:
        if provider == "local":
            cur_local = model if (model and not model.startswith("⚡")) else self._llm_mgr.local_client.current_model
            if not cur_local:
                models = self._cfg.get_provider("local").get("models", [])
                cur_local = models[0] if models else "qwen2.5:3b"
            # If switching from a different local model, unload previous
            if prev_local and prev_local != cur_local:
                self._llm_mgr.local_client.unload_model(prev_local, async_mode=True)
            # Pre-warm newly selected local model
            if cur_local:
                self._last_loaded_local_model = cur_local
                self._llm_mgr.local_client.prewarm_model(cur_local, is_idle_fn=lambda: not self._is_running)
        else:
            # Switched to a Cloud provider: unload any previously loaded local model from RAM
            if prev_local:
                self._llm_mgr.local_client.unload_model(prev_local, async_mode=True)
                self._last_loaded_local_model = None

        m_label = model if model else "Auto"
        self._eval_js(f"if (window.alpApp) alpApp.appendSystemLog('[Brain Switched] Active Brain: {provider.title()} ({m_label})');")
        self._push_state()
        return {"status": "ok"}

    def select_model(self, model_name):
        """Sets active model on current active provider."""
        active_p = self._cfg.get_active_provider()
        return self.select_provider(active_p, model_name)

    def verify_provider(self, provider, config_data=None):
        """Tests and verifies credentials for the specified provider."""
        if config_data and isinstance(config_data, dict):
            self.save_provider_config(provider, config_data)

        if provider == "gemini":
            p_cfg = self._cfg.get_provider("gemini")
            api_key = (config_data.get("api_key") if config_data else None) or p_cfg.get("api_key", "")
            try:
                models = self._llm_mgr.gemini_client.discover_models(api_key)
                self._eval_js(f"if (window.alpApp) alpApp.appendSystemLog('[Gemini Cloud] Verified successfully! Active Model: {self._llm_mgr.gemini_client.current_model}');")
                return {"success": True, "message": f"Connected ({len(models)} models available)", "models": models}
            except Exception as e:
                return {"success": False, "message": str(e), "models": []}

        elif provider == "local":
            p_cfg = self._cfg.get_provider("local")
            endpoint = (config_data.get("endpoint") if config_data else None) or p_cfg.get("endpoint", "http://localhost:11434")
            res = self._llm_mgr.local_client._check_ollama(endpoint)
            if res.get("success"):
                models = res.get("models", [])
                self._llm_mgr.local_client._save_success(endpoint, models)
                self._eval_js(f"if (window.alpApp) alpApp.appendSystemLog('[WSL Local] Verified successfully! Connected ({len(models)} models available)');")
                self._push_state()
                return {"success": True, "message": f"Connected ({len(models)} models available)", "models": models}
            else:
                return {"success": False, "message": res.get("error") or "Failed to connect to Ollama", "models": []}

        elif provider in ("groq", "openrouter", "custom", "colab"):
            p_cfg = self._cfg.get_provider(provider)
            api_key = (config_data.get("api_key") if config_data else None) or p_cfg.get("api_key", "")
            if provider == "groq":
                base_url = "https://api.groq.com/openai/v1"
            elif provider == "openrouter":
                base_url = "https://openrouter.ai/api/v1"
            else:
                base_url = (config_data.get("base_url") if config_data else None) or p_cfg.get("base_url", "")
            extra_headers = {}
            if provider == "openrouter":
                extra_headers = {"HTTP-Referer": "https://github.com/alp", "X-Title": "ALP Agentic Terminal"}
            ok, msg, models = verify_openai_compatible_endpoint(base_url, api_key, extra_headers)
            if ok:
                client = self._llm_mgr.get_client(provider)
                self._eval_js(f"if (window.alpApp) alpApp.appendSystemLog('[{client.provider_name}] Verified successfully! Connected ({len(models)} models available)');")
                if models:
                    p_cfg["discovered_models"] = models
                    self._cfg.set_provider(provider, p_cfg)
                self._push_state()
            return {"success": ok, "message": msg, "models": models}

        return {"success": False, "message": "Unknown provider", "models": []}

    def toggle_mcp_tool(self, tool_name, enabled):
        """Enables or disables an individual MCP tool."""
        self._cfg.set_mcp_tool_config(tool_name, enabled=bool(enabled))
        self._push_state()
        return {"status": "ok"}

    def remove_mcp_tool(self, tool_name):
        """Removes an individual MCP tool from active catalog and config."""
        self._cfg.set_mcp_tool_config(tool_name, enabled=False, removed=True)
        if tool_name in self._mcp_mgr.tools_catalog:
            del self._mcp_mgr.tools_catalog[tool_name]
        self._push_state()
        return {"status": "ok"}

    def remove_mcp_server(self, server_name):
        """Disconnects, purges cache/tombstones, removes cloned folder, and unregisters an MCP server."""
        if server_name in self._mcp_mgr.active_clients:
            try:
                self._mcp_mgr.active_clients[server_name].terminate()
            except Exception:
                pass
            del self._mcp_mgr.active_clients[server_name]

        if hasattr(self._mcp_mgr, "active_clients_lru") and server_name in self._mcp_mgr.active_clients_lru:
            try:
                self._mcp_mgr.active_clients_lru.remove(server_name)
            except Exception:
                pass

        try:
            cache = self._mcp_mgr._load_schema_cache()
            if server_name in cache:
                del cache[server_name]
                self._mcp_mgr._save_schema_cache(cache)
        except Exception:
            pass

        to_del = [t for t, (srv, _) in self._mcp_mgr.tools_catalog.items() if srv == server_name]
        for t in to_del:
            del self._mcp_mgr.tools_catalog[t]

        # Clear stale 'removed' tool tombstones so re-installing this server later restores all its tools
        try:
            tools_cfg = self._cfg.get("mcp_tools_config", {})
            changed_tcfg = False
            for t in to_del:
                if t in tools_cfg:
                    del tools_cfg[t]
                    changed_tcfg = True
            if changed_tcfg:
                self._cfg.set("mcp_tools_config", tools_cfg)
        except Exception:
            pass

        servers = self._cfg.get("mcpServers", {})
        srv_info = servers.get(server_name, {}) if isinstance(servers, dict) else {}
        if server_name in servers:
            del servers[server_name]
            self._cfg.set("mcpServers", servers)

        # Clean up managed folder under ~/.alp_terminal/mcp_servers/<server_name> so reinstalls start spotless
        try:
            managed_root = MCP_SERVERS_DIR.resolve()
            candidate_dirs = [MCP_SERVERS_DIR / server_name]
            if isinstance(srv_info, dict) and srv_info.get("cwd"):
                candidate_dirs.append(Path(srv_info["cwd"]))
            for cdir in candidate_dirs:
                try:
                    c_res = cdir.resolve()
                    if c_res != managed_root and managed_root in c_res.parents and c_res.exists():
                        _safe_rmtree(c_res)
                except Exception:
                    pass
        except Exception:
            pass

        self._eval_js(f"if (window.alpApp) alpApp.appendSystemLog('[MCP] Disconnected and cleanly removed server: {server_name}');")
        self._push_state()
        return {"status": "ok"}

    def browse_skill_file(self):
        """Opens a native Windows file dialog to select a SKILL.md file."""
        selected_file = None
        if self._window:
            try:
                res = self._window.create_file_dialog(
                    webview.OPEN_DIALOG,
                    file_types=('Skill Files (*.md;*.txt)', 'All Files (*.*)')
                )
                if res and len(res) > 0:
                    selected_file = res[0]
            except Exception as e:
                print(f"[File Dialog Error] {e}")

        if not selected_file:
            try:
                import tkinter as tk
                from tkinter import filedialog
                root = tk.Tk()
                root.withdraw()
                root.attributes("-topmost", True)
                selected_file = filedialog.askopenfilename(
                    title="Select SKILL.md or Markdown Skill File",
                    filetypes=[("Skill Markdown (*.md;*.txt)", "*.md;*.txt"), ("All Files (*.*)", "*.*")]
                )
                root.destroy()
            except Exception:
                pass

        if not selected_file:
            return {"success": False, "message": "No file selected."}

        try:
            skill = self._skills_mgr.add_skill_file(selected_file)
            self._push_state()
            self._eval_js(f"if (window.alpApp) alpApp.appendSystemLog('[Skill Added] Registered skill: {skill.get('title', 'Skill')}');")
            return {"success": True, "path": str(selected_file), "skill": skill}
        except Exception as e:
            return {"success": False, "message": str(e)}

    def install_skill(self, source, name=None):
        """Installs a skill from a local path, URL, or GitHub repository."""
        source = (source or "").strip()
        if not source:
            return {"success": False, "message": "Skill source cannot be empty."}

        try:
            p = Path(source)
            if p.exists() and p.is_file():
                skill = self._skills_mgr.add_skill_file(p, name=name)
                self._push_state()
                self._eval_js(f"if (window.alpApp) alpApp.appendSystemLog('[Skill Added] Registered skill: {skill.get('title', 'Skill')}');")
                return {"success": True, "skill": skill}

            # Online URL or raw markdown
            res = self._skills_mgr.install_skill_from_online(source, name=name)
            self._push_state()
            self._eval_js(f"if (window.alpApp) alpApp.appendSystemLog('[Skill Added] Registered skill: {res.get('title', 'Skill')}');")
            return {"success": True, "skill": res}
        except Exception as e:
            return {"success": False, "message": str(e)}

    def browse_skill_file(self):
        """Opens a native Windows file dialog to select a SKILL.md file."""
        selected_file = None
        if self._window:
            try:
                res = self._window.create_file_dialog(
                    webview.OPEN_DIALOG,
                    file_types=('Skill Files (*.md;*.txt)', 'All Files (*.*)')
                )
                if res and len(res) > 0:
                    selected_file = res[0]
            except Exception as e:
                print(f"[File Dialog Error] {e}")

        if not selected_file:
            try:
                import tkinter as tk
                from tkinter import filedialog
                root = tk.Tk()
                root.withdraw()
                root.attributes("-topmost", True)
                selected_file = filedialog.askopenfilename(
                    title="Select SKILL.md or Markdown Skill File",
                    filetypes=[("Skill Markdown (*.md;*.txt)", "*.md;*.txt"), ("All Files (*.*)", "*.*")]
                )
                root.destroy()
            except Exception:
                pass

        if not selected_file:
            return {"success": False, "message": "No file selected."}

        try:
            skill = self._skills_mgr.add_skill_file(selected_file)
            self._push_state()
            self._eval_js(f"if (window.alpApp) alpApp.appendSystemLog('[Skill Added] Registered skill: {skill.get('title', 'Skill')}');")
            return {"success": True, "path": str(selected_file), "skill": skill}
        except Exception as e:
            return {"success": False, "message": str(e)}

    def install_skill(self, source, name=None):
        """Installs a skill from a local path, URL, or GitHub repository."""
        source = (source or "").strip()
        if not source:
            return {"success": False, "message": "Skill source cannot be empty."}

        try:
            p = Path(source)
            if p.exists() and p.is_file():
                skill = self._skills_mgr.add_skill_file(p, name=name)
                self._push_state()
                self._eval_js(f"if (window.alpApp) alpApp.appendSystemLog('[Skill Added] Registered skill: {skill.get('title', 'Skill')}');")
                return {"success": True, "skill": skill}

            res = self._skills_mgr.install_skill_from_online(source, name=name)
            self._push_state()
            self._eval_js(f"if (window.alpApp) alpApp.appendSystemLog('[Skill Added] Registered skill: {res.get('title', 'Skill')}');")
            return {"success": True, "skill": res}
        except Exception as e:
            return {"success": False, "message": str(e)}

    def toggle_skill(self, skill_id, enabled):
        """Toggles a skill enabled or disabled."""
        self._skills_mgr.toggle_skill(skill_id, bool(enabled))
        self._push_state()
        return {"status": "ok"}

    def remove_skill(self, skill_id):
        """Removes a custom skill."""
        self._skills_mgr.remove_skill(skill_id)
        self._push_state()
        return {"status": "ok"}

    def set_safety_mode(self, mode):
        """Sets execution mode: ask_first, turbo, or full_run."""
        if mode in ("ask_first", "turbo", "full_run"):
            self._cfg.set("execution_mode", mode)
            self._push_state()
        return {"status": "ok"}

    def new_conversation(self):
        """Creates a fresh new conversation."""
        with self._lock:
            conv = self._conv_mgr.create_conversation()
            self._agent.conversation = list(conv["messages"])
        self._push_state()
        return {"status": "ok", "conv_id": conv["id"]}

    def select_conversation(self, conv_id):
        """Switches active conversation."""
        with self._lock:
            c = self._conv_mgr.set_active(conv_id)
            if c:
                self._agent.conversation = list(c["messages"])
        self._push_state()
        return {"status": "ok"}

    def rename_conversation(self, conv_id, new_title):
        """Renames a conversation."""
        with self._lock:
            self._conv_mgr.rename_conversation(conv_id, new_title)
            active_c = self._conv_mgr.get_active()
            if active_c and active_c.get("id") == conv_id:
                active_c["title"] = str(new_title).strip() or "Untitled"
        self._push_state()
        return {"status": "ok"}

    def delete_conversation(self, conv_id):
        """Deletes a conversation."""
        with self._lock:
            self._conv_mgr.delete_conversation(conv_id)
            self._agent.conversation = list(self._conv_mgr.get_active()["messages"])
        self._push_state()
        return {"status": "ok"}

    def clear_all_conversations(self):
        """Clears all conversation histories."""
        with self._lock:
            self._conv_mgr.clear_all_conversations()
            self._agent.conversation = list(self._conv_mgr.get_active()["messages"])
        self._push_state()
        return {"status": "ok"}

    def attach_file(self, file_path=None):
        """Attaches a local file or image to the upcoming prompt turn."""
        if not file_path and self._window:
            res = self._window.create_file_dialog(webview.OPEN_DIALOG, allow_multiple=True)
            if res:
                for p in res:
                    self._add_attachment_path(Path(p))
                self._push_state()
                return {"status": "ok", "count": len(res)}
            return {"status": "cancelled"}
        elif file_path:
            self._add_attachment_path(Path(file_path))
            self._push_state()
            return {"status": "ok"}
        return {"status": "failed"}

    def _add_attachment_path(self, p: Path):
        if not p.exists():
            return
        ext = p.suffix.lower()
        att_type = "image" if ext in (".png", ".jpg", ".jpeg", ".webp") else "file"
        self._active_turn_attachments.append({
            "name": p.name,
            "path": p,
            "type": att_type,
            "size": p.stat().st_size
        })

    def remove_attachment(self, idx):
        """Removes an attachment by index."""
        try:
            del self._active_turn_attachments[int(idx)]
        except Exception:
            pass
        self._push_state()
        return {"status": "ok"}

    def open_external_url(self, url):
        """Opens an external URL in the user's default system browser."""
        try:
            if url and (str(url).startswith("http://") or str(url).startswith("https://")):
                webbrowser.open(str(url))
                return {"status": "ok"}
        except Exception as e:
            return {"status": "error", "message": str(e)}
        return {"status": "error", "message": "Invalid URL"}

    def start_auto_update(self, target_version=None):
        """Downloads the latest release asset and performs an in-place silent background update."""
        threading.Thread(target=self._perform_in_app_update, args=(target_version,), daemon=True).start()
        return {"status": "ok", "message": "Update process started"}

    def _perform_in_app_update(self, target_version=None):
        """Worker thread to download the latest setup/binary and trigger seamless restart."""
        try:
            self._eval_js("if (window.alpApp) alpApp.onUpdateProgress(5, 'Connecting to update server...');")

            release_data = getattr(self, "_latest_release_data", None)
            if not release_data:
                release_data, _ = self._fetch_latest_release(timeout=10.0)
            if not release_data:
                raise RuntimeError("Unable to reach update servers.")

            assets = release_data.get("assets", [])
            if not assets:
                raise RuntimeError("No downloadable assets found in latest release.")

            download_url = None
            asset_filename = None
            total_size = 0

            if sys.platform == "win32":
                for a in assets:
                    name = a.get("name", "")
                    if name.lower() == "alp_setup_win64.exe":
                        download_url = a.get("browser_download_url")
                        asset_filename = name
                        total_size = a.get("size", 0)
                        break
                if not download_url:
                    for a in assets:
                        name = a.get("name", "")
                        if name.lower().endswith(".exe"):
                            download_url = a.get("browser_download_url")
                            asset_filename = name
                            total_size = a.get("size", 0)
                            break
            elif sys.platform == "darwin":
                for a in assets:
                    name = a.get("name", "")
                    if name.lower().endswith(".dmg") or name.lower().endswith(".zip"):
                        download_url = a.get("browser_download_url")
                        asset_filename = name
                        total_size = a.get("size", 0)
                        break
            else:
                for a in assets:
                    name = a.get("name", "")
                    if "linux_gui" in name.lower() and name.lower().endswith(".deb"):
                        download_url = a.get("browser_download_url")
                        asset_filename = name
                        total_size = a.get("size", 0)
                        break
                if not download_url:
                    for a in assets:
                        name = a.get("name", "")
                        if name.lower().endswith(".deb") or name.lower().endswith(".appimage") or name.lower().endswith(".tar.gz"):
                            download_url = a.get("browser_download_url")
                            asset_filename = name
                            total_size = a.get("size", 0)
                            break

            if not download_url:
                raise RuntimeError("Compatible update package for your operating system was not found.")

            self._eval_js(f"if (window.alpApp) alpApp.onUpdateProgress(10, 'Downloading {asset_filename}...');")

            temp_dir = Path(tempfile.gettempdir())
            temp_target = temp_dir / f"alp_update_{asset_filename}"

            dl_req = urllib.request.Request(
                download_url,
                headers={"User-Agent": f"ALP-Terminal/{APP_VERSION}", "Accept": "application/octet-stream"}
            )

            downloaded = 0
            last_report_time = time.time()
            chunk_size = 64 * 1024

            with urllib.request.urlopen(dl_req, timeout=30.0) as resp, open(temp_target, "wb") as out_file:
                content_len = resp.headers.get("Content-Length")
                if content_len:
                    total_size = int(content_len)

                while True:
                    chunk = resp.read(chunk_size)
                    if not chunk:
                        break
                    out_file.write(chunk)
                    downloaded += len(chunk)

                    now = time.time()
                    if now - last_report_time >= 0.25:
                        last_report_time = now
                        if total_size > 0:
                            pct = min(95, int((downloaded / total_size) * 85) + 10)
                            mb_down = downloaded / (1024 * 1024)
                            mb_tot = total_size / (1024 * 1024)
                            msg = f"Downloading... {pct}% ({mb_down:.1f} MB / {mb_tot:.1f} MB)"
                        else:
                            pct = 50
                            mb_down = downloaded / (1024 * 1024)
                            msg = f"Downloading... {mb_down:.1f} MB"
                        safe_msg = msg.replace("'", "\\'")
                        self._eval_js(f"if (window.alpApp) alpApp.onUpdateProgress({pct}, '{safe_msg}');")

            self._eval_js("if (window.alpApp) alpApp.onUpdateProgress(98, 'Verifying downloaded package integrity...');")

            # Integrity check: verify downloaded size & PE header (Windows .exe) before executing
            if not temp_target.exists() or temp_target.stat().st_size < 1024 * 100:
                raise RuntimeError("Downloaded update package is incomplete or empty.")
            if total_size > 0 and temp_target.stat().st_size != total_size:
                raise RuntimeError(
                    f"Download size mismatch ({temp_target.stat().st_size} vs expected {total_size} bytes). Please retry."
                )
            if sys.platform == "win32":
                with open(temp_target, "rb") as vf:
                    if vf.read(2) != b"MZ":
                        raise RuntimeError("Downloaded file is not a valid Windows executable (.exe).")

            self._eval_js("if (window.alpApp) alpApp.onUpdateProgress(100, 'Verified! Installing cleanly and restarting...');")
            time.sleep(0.8)

            if sys.platform == "win32":
                # Gracefully stop child MCP servers before exiting so no DLL/file handles remain locked
                try:
                    self._mcp_mgr.stop_all()
                except Exception:
                    pass

                bat_path = temp_dir / f"alp_in_app_updater_{os.getpid()}.bat"
                is_frozen = bool(getattr(sys, "frozen", False))
                current_exe = Path(sys.executable).resolve() if is_frozen else None
                default_exe = Path(os.environ.get("LOCALAPPDATA", "")) / "Programs" / "ALP Terminal" / "ALP_Terminal_Win64.exe"
                launch_exe = current_exe if (current_exe and current_exe.exists()) else default_exe
                old_pid = os.getpid()

                # Industry-standard updater script:
                # 1. Scrub PyInstaller _MEIPASS / Python env vars to prevent DLL load errors.
                # 2. Wait until old ALP PID exits completely (releasing all EXE/DLL locks).
                # 3. Run Inno Setup silently with /CLOSEAPPLICATIONS.
                # 4. Relaunch via explorer.exe so Windows starts the new binary with a 100% clean system environment.
                bat_content = f"""@echo off
chcp 65001 >nul
setlocal
set "_MEIPASS="
set "_MEIPASS2="
set "PYTHONHOME="
set "PYTHONPATH="
set "SETUP_PATH={temp_target}"
set "LAUNCH_EXE={launch_exe}"
set "DEFAULT_EXE={default_exe}"
set "OLD_PID={old_pid}"

set /a WAIT_COUNT=0
:wait_pid
tasklist /FI "PID eq %OLD_PID%" 2>nul | find "%OLD_PID%" >nul
if not errorlevel 1 (
    set /a WAIT_COUNT+=1
    if %WAIT_COUNT% LSS 30 (
        timeout /t 1 /nobreak >nul
        goto wait_pid
    )
)

timeout /t 1 /nobreak >nul

if exist "%SETUP_PATH%" (
    start /wait "" "%SETUP_PATH%" /VERYSILENT /SUPPRESSMSGBOXES /NORESTART /CLOSEAPPLICATIONS /RESTARTAPPLICATIONS
    del /f /q "%SETUP_PATH%" 2>nul
)

timeout /t 1 /nobreak >nul

if exist "%DEFAULT_EXE%" (
    explorer.exe "%DEFAULT_EXE%"
) else if exist "%LAUNCH_EXE%" (
    explorer.exe "%LAUNCH_EXE%"
)

(goto) 2>nul & del /f /q "%~f0"
"""
                bat_path.write_text(bat_content, encoding="utf-8")

                DETACHED_PROCESS = 0x00000008
                CREATE_NEW_PROCESS_GROUP = 0x00000200
                subprocess.Popen(
                    ["cmd.exe", "/c", str(bat_path)],
                    env=get_clean_subproc_env(),
                    creationflags=DETACHED_PROCESS | CREATE_NEW_PROCESS_GROUP,
                    close_fds=True
                )
                # Graceful window close first so PyInstaller bootloader cleans up _MEI temp DLLs
                try:
                    if self._window:
                        self._window.destroy()
                except Exception:
                    pass
                time.sleep(1.5)
                os._exit(0)
            elif sys.platform == "darwin":
                subprocess.Popen(["open", str(temp_target)])
                self._eval_js("if (window.alpApp) alpApp.onUpdateProgress(100, 'Package opened. Please complete installation.');")
            else:
                self._eval_js(f"if (window.alpApp) alpApp.onUpdateProgress(100, 'Package downloaded: {temp_target}');")

        except Exception as e:
            err_msg = str(e).replace("'", "\\'").replace("\n", " ")
            self._eval_js(f"if (window.alpApp) alpApp.onUpdateError('{err_msg}');")

    def install_mcp(self, source):
        """Installs or reinstalls an MCP server cleanly with targeted single-server schema refresh."""
        source = (source or "").strip()
        if not source:
            return {"status": "error", "message": "Source cannot be empty."}
        try:
            self._eval_js(f"if (window.alpApp) alpApp.appendSystemLog('[MCP Install] Starting install: {source}...');")
            res = self._mcp_mgr.install_from_online(
                source,
                log_cb=lambda msg: self._eval_js(f"if (window.alpApp) alpApp.appendSystemLog({json.dumps(msg)});")
            )
            # Handle JSON snippets registering multiple servers or single-server installs
            server_names = []
            if isinstance(res, dict):
                if isinstance(res.get("servers"), list):
                    server_names = [str(s) for s in res["servers"] if s]
                else:
                    srv_raw = res.get("server")
                    if isinstance(srv_raw, dict):
                        server_names = [str(srv_raw.get("name") or res.get("name") or "server")]
                    elif srv_raw:
                        server_names = [str(srv_raw)]
            if not server_names:
                server_names = ["server"]

            total_tools = 0
            last_err = ""
            for sname in server_names:
                self._eval_js(f"if (window.alpApp) alpApp.appendSystemLog('[MCP Install] Probing tools for: {sname}...');")
                probed_tools, err_detail = self._mcp_mgr.refresh_server(
                    sname,
                    log_cb=lambda m: self._eval_js(f"if (window.alpApp) alpApp.appendSystemLog({json.dumps(m)});")
                )
                total_tools += len(probed_tools)
                if err_detail:
                    last_err = err_detail

            server_label = ", ".join(server_names)
            self._push_state()
            if total_tools == 0:
                detail = f" ({last_err})" if last_err else ""
                return {
                    "status": "error",
                    "name": server_label,
                    "tool_count": 0,
                    "message": f"Server installed but 0 tools were registered{detail}."
                }
            return {
                "status": "success",
                "name": server_label,
                "tool_count": total_tools,
                "message": f"Connected ({total_tools} tools registered)"
            }
        except Exception as e:
            err_msg = str(e)
            self._eval_js(f"if (window.alpApp) alpApp.appendErrorLog('[MCP Install Failed] {err_msg}');")
            return {"status": "error", "message": err_msg}

    def send_prompt(self, prompt_text):
        """Sends user prompt, adds to active conversation, and runs agent turn."""
        if self._is_running:
            return {"status": "already_running"}

        clean_prompt = prompt_text.strip()
        if not clean_prompt and not self._active_turn_attachments:
            return {"status": "empty"}

        with self._lock:
            self._is_running = True
            self._stop_requested = False
            self._last_tool_call_state = None

            # Append user message
            self._conv_mgr.add_message("user", clean_prompt)
            active_conv = self._conv_mgr.get_active()
            self._agent.conversation = list(active_conv["messages"])

        # Push state to update conversation list and set is_running
        self._push_state()
        self._eval_js(f"if (window.alpApp) {{ alpApp.renderMessages({json.dumps(active_conv['messages'], ensure_ascii=False)}); alpApp.onTurnStarted(); }}")

        self._worker_thread = threading.Thread(target=self._worker_run_agent_turn, daemon=True)
        self._worker_thread.start()
        return {"status": "started"}

    def stop_turn(self):
        """Requests immediate stop of current turn, closing active HTTP stream and subprocess."""
        self._stop_requested = True
        if self._active_proc:
            try:
                self._active_proc.kill()
            except Exception:
                pass
        http_resp = getattr(self, "_active_http_resp", None)
        if http_resp is not None:
            try:
                http_resp.close()
            except Exception:
                pass
            self._active_http_resp = None
        self._is_running = False
        self._push_state()
        self._eval_js("if (window.alpApp) { alpApp.finishTurn(); alpApp.enablePromptInput(); alpApp.appendSystemLog('[Alp] Stopped by user.'); }")
        return {"status": "stopped"}

    def authorize_action(self, decision):
        """User approves or rejects pending tool call or command."""
        act = self._pending_action
        self._pending_action = None
        self._push_state()

        if not act:
            return {"status": "no_pending"}

        if not decision:
            self._conv_mgr.add_message("cmd", "[Action Denied by User]")
            self._agent.conversation = list(self._conv_mgr.get_active()["messages"])
            self._push_state()
            self._eval_js(f"if (window.alpApp) {{ alpApp.renderMessages({json.dumps(self._conv_mgr.get_active()['messages'], ensure_ascii=False)}); alpApp.finishTurn(); alpApp.enablePromptInput(); }}")
            return {"status": "denied"}

        self._is_running = True
        self._push_state()
        threading.Thread(target=self._worker_execute_authorized_action, args=(act,), daemon=True).start()
        return {"status": "executing"}

    # -----------------------------------------------------------------------
    # AGENTIC EXECUTION WORKERS
    # -----------------------------------------------------------------------

    def _worker_run_agent_turn(self):
        """Worker thread executing one LLM reasoning & generation turn."""
        if self._stop_requested:
            self._stop_requested = False
            self._is_running = False
            self._push_state()
            self._eval_js("if (window.alpApp) { alpApp.finishTurn(); alpApp.enablePromptInput(); alpApp.appendSystemLog('[Alp] Execution stopped.'); }")
            return

        active_provider = self._cfg.get_active_provider()
        if not self._cfg.is_provider_enabled(active_provider):
            enabled_list = self._cfg.get_enabled_providers()
            if enabled_list:
                active_provider = enabled_list[0][0]
                self._cfg.set_active_provider(active_provider)
            else:
                self._eval_js("if (window.alpApp) { alpApp.finishTurn(); alpApp.enablePromptInput(); alpApp.appendErrorLog('[Alp] No LLM connections are currently enabled! Please enable at least one in Settings.'); }")
                self._is_running = False
                self._push_state()
                return

        # Size-aware Colab prompt selection:
        # Small Colab models (<=4B, e.g. Chat-bit-1.7B-Quant) use compact prompt + /no_think for reliable tool calling;
        # Larger Colab models (7B+, e.g. ChatBit-7B-Quant / 14B / 16B) get the full rich prompt automatically.
        is_small_colab = False
        if active_provider == "colab":
            c_cfg = self._cfg.get_provider("colab")
            c_model_str = f"{c_cfg.get('current_model','')} {c_cfg.get('hf_repo','')}".lower()
            if re.search(r'(?:^|[-_/\s:])(?:0\.5|1|1\.5|1\.7|2|3|4)b(?:$|[-_/\s:.])', c_model_str):
                is_small_colab = True

        is_compact = active_provider in ("local", "groq", "openrouter") or is_small_colab
        latest_user_prompt = ""
        for turn in reversed(self._agent.conversation):
            if turn.get("role") == "user":
                latest_user_prompt = str(turn.get("text") or turn.get("content") or "")
                break
        system_prompt = self._agent.compile_system_prompt(compact=is_compact, task_context=latest_user_prompt)

        # Sanitize conversation history
        sanitized_history = []
        for turn in self._agent.conversation:
            t_role = turn.get("role", "")
            t_text = turn.get("text", "")
            if t_role in ("model", "assistant") and ("Get-MctpTool" in t_text or "Invoke-ActionWithRetry" in t_text or any(k in t_text for k in self._mcp_mgr.tools_catalog)):
                t_text = sanitize_message_text(t_text, self._mcp_mgr.tools_catalog)
            sanitized_history.append({"role": t_role, "text": t_text})

        # Inject attached document text into the latest user turn for all providers
        max_doc_chars = 3500 if active_provider in ("local", "groq") else 12000
        if sanitized_history and self._active_turn_attachments:
            user_turn_idx = None
            for u_i in range(len(sanitized_history) - 1, -1, -1):
                if sanitized_history[u_i].get("role") == "user":
                    user_turn_idx = u_i
                    break
            if user_turn_idx is not None:
                doc_injections = []
                for f in self._active_turn_attachments:
                    if f.get("type") == "file":
                        f_path = Path(f["path"])
                        extracted_text = extract_document_text(f_path, max_chars=max_doc_chars)
                        doc_injections.append(f"\n\n[Attached File: {f['name']} | Local Path: {f['path']}]\n{extracted_text}")
                if doc_injections:
                    full_injected = "".join(doc_injections)
                    sanitized_history[user_turn_idx]["text"] += full_injected
                    if user_turn_idx < len(self._agent.conversation):
                        self._agent.conversation[user_turn_idx]["text"] += full_injected

        try:
            req_start = time.time()
            response_text = ""

            if active_provider == "gemini":
                gemini_contents = []
                last_turn_idx = len(sanitized_history) - 1
                for idx, turn in enumerate(sanitized_history):
                    role = "user" if turn["role"] in ("user", "tool", "cmd") else "model"
                    parts = []
                    if idx == last_turn_idx and self._active_turn_attachments:
                        for f in self._active_turn_attachments:
                            if f.get("type") == "image":
                                try:
                                    fpath = Path(f["path"])
                                    with open(fpath, "rb") as imf:
                                        b64_img = base64.b64encode(imf.read()).decode("utf-8")
                                    ext = fpath.suffix.lower()
                                    mime_type = "image/png" if ext == ".png" else ("image/webp" if ext == ".webp" else "image/jpeg")
                                    parts.append({
                                        "inlineData": {"mimeType": mime_type, "data": b64_img}
                                    })
                                except Exception as err:
                                    print(f"[Image Attachment Error] {err}")
                    parts.append({"text": turn["text"]})
                    gemini_contents.append({"role": role, "parts": parts})

                gemini_contents = sanitize_gemini_turns(gemini_contents)

                def on_failover_cb(prev_m, new_m, reason, err):
                    msg = f"[Alp] Gemini congested or timed out ({reason}). Switching to: {new_m}..."
                    self._eval_js(f"if (window.alpApp) alpApp.appendSystemLog({json.dumps(msg)});")

                response_text, used_model = self._llm_mgr.gemini_client.generate_content(
                    gemini_contents,
                    system_prompt,
                    on_failover=on_failover_cb,
                    on_resp=lambda r: setattr(self, "_active_http_resp", r)
                )

            elif active_provider == "local":
                raw_local_model = self._llm_mgr.local_client.current_model or "alp-brain:latest"
                clean_model = clean_local_model_name(raw_local_model) or "alp-brain:latest"
                self._eval_js(f"if (window.alpApp) alpApp.appendSystemLog('[Local Brain ({clean_model}) is thinking...]');")

                compact_system_prompt = system_prompt

                # Sliding window: keep the last 6 messages
                local_history = sanitized_history[-6:]
                messages = []
                num_turns = len(local_history)
                for idx, turn in enumerate(local_history):
                    t_content = str(turn.get("text", ""))
                    # Strip old <think>...</think> blocks so reasoning monologues don't consume context
                    t_content = re.sub(r'<think>.*?</think>', '', t_content, flags=re.DOTALL | re.IGNORECASE).strip()

                    is_tool_turn = turn.get("role") in ("tool", "cmd") or "Tool Executed:" in t_content or t_content.strip().startswith("{")
                    is_latest_turn = (idx >= num_turns - 2)

                    if is_tool_turn:
                        if is_latest_turn:
                            # Allow latest tool output up to 4500 chars (pre-compressed Markdown)
                            if len(t_content) > 4500:
                                t_content = t_content[:4500] + "\n...[truncated for local context limit]"
                        else:
                            # Truncate older historical tool outputs from 2+ steps ago to 800 chars
                            if len(t_content) > 800:
                                t_content = t_content[:800] + "\n...[truncated historical tool output]"

                    messages.append({
                        "role": "user" if turn.get("role") in ("user", "tool", "cmd") else "assistant",
                        "content": t_content
                    })

                # Dynamic /think vs. /no_think Control for Local Models (Qwen3 / Chat-bit / Alp-Brain)
                has_active_tools = bool(self._mcp_mgr and self._mcp_mgr.tools_catalog)
                is_turn_1_user = bool(local_history and local_history[-1].get("role") == "user" and has_active_tools)
                is_deep_analysis = any(w in latest_user_prompt.lower() for w in (
                    "analyze", "strategy", "compare", "position", "advice", "score", "why", "evaluate", "forecast"
                ))

                # Check if the previous turn was an action/tool error or empty result
                prev_turn_text = str(local_history[-1].get("text", "") or local_history[-1].get("content", "")).lower() if local_history else ""
                prev_was_tool_error = bool(
                    local_history and local_history[-1].get("role") in ("tool", "cmd") and
                    any(ind in prev_turn_text for ind in ("error", "failed", "empty", "none", "{}", "[]", "exception", "timed out", "not found"))
                )

                # Force /no_think on Turn 1 user turns, OR on error recovery turns (even if deep analysis was requested)
                # to prevent circular 60s reasoning monologues when a tool needs parameter correction.
                force_no_think = is_turn_1_user or prev_was_tool_error or (not is_deep_analysis)

                if force_no_think:
                    compact_system_prompt += "\n\n/no_think"
                    if messages and messages[-1]["role"] == "user":
                        messages[-1]["content"] += " /no_think"

                in_think = False
                think_buf = ""

                def token_cb(token):
                    nonlocal in_think, think_buf
                    if not token:
                        return
                    if "<think>" in token or in_think:
                        if "<think>" in token:
                            in_think = True
                            parts = token.split("<think>", 1)
                            before = parts[0]
                            think_buf = parts[1]
                            if before:
                                self._eval_js(f"if (window.alpApp) alpApp.appendStreamToken({json.dumps(before)});")
                            self._eval_js("if (window.alpApp) alpApp.appendThoughtIndicator();")
                        else:
                            think_buf += token

                        if "</think>" in think_buf:
                            in_think = False
                            after = think_buf.split("</think>", 1)[1].lstrip("\r\n")
                            think_buf = ""
                            if after:
                                self._eval_js(f"if (window.alpApp) alpApp.appendStreamToken({json.dumps(after)});")
                        return
                    self._eval_js(f"if (window.alpApp) alpApp.appendStreamToken({json.dumps(token)});")

                response_text = self._llm_mgr.local_client.generate_content(
                    messages,
                    compact_system_prompt,
                    on_token=token_cb,
                    on_resp=lambda r: setattr(self, "_active_http_resp", r),
                    tools=None
                )

            else:
                # OpenAI-compatible: groq, openrouter, custom, colab
                client = self._llm_mgr.get_client(active_provider)
                in_think = False
                think_buf = ""

                def token_cb(token):
                    nonlocal in_think, think_buf
                    if not token or self._stop_requested:
                        return
                    if "<think>" in token or in_think:
                        if "<think>" in token:
                            in_think = True
                            parts = token.split("<think>", 1)
                            before = parts[0]
                            think_buf = parts[1]
                            if before:
                                self._eval_js(f"if (window.alpApp) alpApp.appendStreamToken({json.dumps(before)});")
                            self._eval_js("if (window.alpApp) alpApp.appendThoughtIndicator();")
                        else:
                            think_buf += token

                        if "</think>" in think_buf:
                            in_think = False
                            after = think_buf.split("</think>", 1)[1].lstrip("\r\n")
                            think_buf = ""
                            if after:
                                self._eval_js(f"if (window.alpApp) alpApp.appendStreamToken({json.dumps(after)});")
                        return
                    self._eval_js(f"if (window.alpApp) alpApp.appendStreamToken({json.dumps(token)});")

                def on_failover_cb(prev_m, new_m, reason, err):
                    msg = f"[Alp] {client.provider_name} model `{prev_m}` rate-limited ({reason}). Auto-rotating to: `{new_m}`..."
                    self._eval_js(f"if (window.alpApp) alpApp.appendSystemLog({json.dumps(msg)});")

                send_history = sanitized_history[-6:] if is_small_colab else sanitized_history
                send_sys = system_prompt
                send_max_tokens = 2048 if is_small_colab else 16384
                if is_small_colab:
                    is_deep = any(w in latest_user_prompt.lower() for w in (
                        "analyze", "strategy", "compare", "position", "advice", "score", "why", "evaluate", "forecast"
                    ))
                    if not is_deep:
                        send_sys += "\n\n/no_think"

                try:
                    response_text, used_model = client.generate_content(
                        send_history,
                        send_sys,
                        on_token=token_cb,
                        on_failover=on_failover_cb,
                        on_resp=lambda r: setattr(self, "_active_http_resp", r),
                        max_tokens=send_max_tokens,
                        should_stop=lambda: self._stop_requested,
                    )
                except Exception as colab_err:
                    # Self-heal stale Colab URL: scan open Colab tab once and retry seamlessly!
                    if active_provider == "colab" and not self._stop_requested and self._sync_colab_from_browser_tab():
                        response_text, used_model = client.generate_content(
                            send_history,
                            send_sys,
                            on_token=token_cb,
                            on_failover=on_failover_cb,
                            on_resp=lambda r: setattr(self, "_active_http_resp", r),
                            max_tokens=send_max_tokens,
                            should_stop=lambda: self._stop_requested,
                        )
                    else:
                        raise colab_err

            self._active_turn_attachments.clear()

            req_duration = time.time() - req_start
            client = self._llm_mgr.get_client(active_provider)
            stats = getattr(client, "last_stats", {})
            p_tok = stats.get("prompt_tokens", 0)
            e_tok = stats.get("eval_tokens", 0)
            if not e_tok and response_text:
                e_tok = max(1, len(response_text.split()) * 4 // 3)
            tot_tok = stats.get("total_tokens", p_tok + e_tok)
            speed_str = f" @ {e_tok / req_duration:.1f} tok/s" if req_duration > 0 and e_tok > 0 else ""

            metrics_dict = {
                "duration": f"{req_duration:.2f}",
                "total_tokens": tot_tok,
                "gen_tokens": e_tok,
                "speed": speed_str
            }

            if response_text and response_text.strip():
                self._conv_mgr.add_message("model", response_text, metrics=metrics_dict)
                self._agent.conversation = list(self._conv_mgr.get_active()["messages"])
                self._eval_js(f"if (window.alpApp) alpApp.renderMessages({json.dumps(self._conv_mgr.get_active()['messages'], ensure_ascii=False)});")

            # Check for actionable tags
            action = self._parse_action(response_text)
            if action:
                if action.get("type") == "mcp_tool":
                    cur_t_name = action.get("tool_name")
                    cur_args = action.get("arguments", {})
                    cur_args_str = json.dumps(cur_args, sort_keys=True) if isinstance(cur_args, dict) else str(cur_args)

                    if self._last_tool_call_state and self._last_tool_call_state.get("failed"):
                        prev_tool = self._last_tool_call_state.get("tool")
                        prev_args = self._last_tool_call_state.get("args")
                        if prev_tool == cur_t_name and prev_args == cur_args_str:
                            # Block duplicate retry loop
                            self._last_tool_call_state = None
                            hint = f"[System: You already called {cur_t_name} with those exact arguments and it failed. Do NOT repeat the same call; summarize the result or try a different tool.]"
                            self._conv_mgr.add_message("tool", hint)
                            self._agent.conversation = list(self._conv_mgr.get_active()["messages"])
                            self._eval_js(f"if (window.alpApp) alpApp.renderMessages({json.dumps(self._conv_mgr.get_active()['messages'], ensure_ascii=False)});")
                            self._worker_run_agent_turn()
                            return
                if action.get("auto_routed"):
                    inter = action.get("intercepted_cli")
                    self._eval_js(f"if (window.alpApp) alpApp.appendSystemLog('[Alp] Auto-routed to native MCP Tool: {action['tool_name']}');")

                mode = self._cfg.get("execution_mode", "ask_first")
                if mode == "full_run" or (mode == "turbo" and action["type"] == "mcp_tool"):
                    self._worker_execute_authorized_action(action)
                else:
                    # Ask First mode: request authorization in UI
                    self._pending_action = action
                    self._is_running = False
                    self._push_state()
            else:
                # Turn finished cleanly
                self._is_running = False
                self._push_state()
                self._eval_js("if (window.alpApp) { alpApp.finishTurn(); alpApp.enablePromptInput(); }")

        except ProviderQuotaExhaustedError as pqe:
            p_name = pqe.provider_name or active_provider.title()
            msg = f"[Limit Reached] Quota on {p_name} is exhausted: {pqe.detail}."
            self._eval_js(f"if (window.alpApp) alpApp.appendErrorLog({json.dumps(msg)});")
            chat_err_msg = (
                f"**[Rate Limit / Quota Reached on {p_name}]**\n"
                f"{pqe.detail}\n\n"
                f"Please wait 30–60 seconds or switch to another enabled AI brain in the bottom selector menu to continue."
            )
            self._conv_mgr.add_message("model", chat_err_msg)
            self._agent.conversation = list(self._conv_mgr.get_active()["messages"])
            self._eval_js(f"if (window.alpApp) alpApp.renderMessages({json.dumps(self._conv_mgr.get_active()['messages'], ensure_ascii=False)});")
            self._is_running = False
            self._push_state()
            self._eval_js("if (window.alpApp) { alpApp.finishTurn(); alpApp.enablePromptInput(); }")

        except Exception as e:
            print(f"DEBUG EXCEPTION IN _worker_run_agent_turn: {type(e)} {e}")
            import traceback
            traceback.print_exc()
            if self._stop_requested:
                self._eval_js("if (window.alpApp) alpApp.appendSystemLog('[Alp] Execution stopped by user.');")
            else:
                self._eval_js(f"if (window.alpApp) alpApp.appendErrorLog('[Execution Error] {e}');")
            self._is_running = False
            self._push_state()
            self._eval_js("if (window.alpApp) { alpApp.finishTurn(); alpApp.enablePromptInput(); }")

    def _worker_execute_authorized_action(self, action: dict):
        """Worker thread executing tool call or shell command."""
        if self._stop_requested:
            self._stop_requested = False
            self._is_running = False
            self._eval_js("if (window.alpApp) { alpApp.finishTurn(); alpApp.enablePromptInput(); alpApp.appendSystemLog('[Alp] Execution stopped.'); }")
            self._push_state()
            return

        action_type = action.get("type")

        if action_type == "cmd":
            cmd = action["command"]
            is_fake_mcp = (
                any(k in cmd for k in ("Get-MctpTool", "Get-McpTool", "Invoke-ActionWithRetry", "leaddirect-mcp", "mcp_tool"))
                or any(t in cmd for t in self._mcp_mgr.tools_catalog.keys())
            )
            if is_fake_mcp:
                mcp_h = parse_mcp_hallucination(cmd, self._mcp_mgr.tools_catalog)
                if mcp_h:
                    t_name, t_args = mcp_h
                    action = {"type": "mcp_tool", "tool_name": t_name, "arguments": t_args}
                    action_type = "mcp_tool"
                else:
                    self._conv_mgr.add_message("cmd", "[Speculative command skipped]")
                    self._agent.conversation = list(self._conv_mgr.get_active()["messages"])
                    self._worker_run_agent_turn()
                    return

        if action_type == "cmd":
            cmd = action["command"]
            exec_cwd = str(BASE_DIR)
            act_start = time.time()
            try:
                proc = subprocess.Popen(
                    cmd,
                    shell=True,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    text=True,
                    cwd=exec_cwd,
                    env=get_clean_subproc_env()
                )
                self._active_proc = proc
                stdout, stderr = proc.communicate(timeout=120)
                act_elapsed = time.time() - act_start
                output = stdout + (("\n[STDERR]:\n" + stderr) if stderr else "")
                if not output.strip():
                    output = "[Command exited with code 0]"
                tokens_est = max(1, len(output.split()) * 4 // 3)
                result_text = f"[Command Result (Exit {proc.returncode}, {act_elapsed:.2f}s • ~{tokens_est} tokens)]:\n{output}"
                cmd_meta = {
                    "tool_name": f"cmd: {cmd[:40]}",
                    "arg_summary": f"exit {proc.returncode}",
                    "elapsed": f"{act_elapsed:.2f}",
                    "raw_output": output
                }
                self._conv_mgr.add_message("cmd", result_text, tool_meta=cmd_meta)
            except subprocess.TimeoutExpired:
                if self._active_proc:
                    try:
                        self._active_proc.kill()
                    except Exception:
                        pass
                act_elapsed = time.time() - act_start
                result_text = f"[Command timed out after 120s ({act_elapsed:.2f}s)]"
                self._conv_mgr.add_message("cmd", result_text)
            except Exception as e:
                act_elapsed = time.time() - act_start
                result_text = f"[Command Failed ({act_elapsed:.2f}s)]: {e}"
                self._conv_mgr.add_message("cmd", result_text)
            finally:
                self._active_proc = None

        elif action_type == "mcp_tool":
            tool_name = action["tool_name"]
            arguments = action["arguments"]
            arg_summary = ""
            if isinstance(arguments, dict):
                for pk in ("ticker", "tickers", "symbol", "series_id", "sector", "industry", "domain", "query"):
                    if pk in arguments and arguments[pk] is not None:
                        arg_summary = str(arguments[pk])[:40]
                        break
                if not arg_summary and arguments:
                    arg_summary = str(list(arguments.values())[0])[:40]
            if not arg_summary:
                arg_summary = "default params"

            act_start = time.time()
            is_failed = False
            try:
                output = self._mcp_mgr.call_tool(tool_name, arguments)
                compressed_output = compress_mcp_tool_output(tool_name, output)
                act_elapsed = time.time() - act_start
                tokens_est = max(1, len(compressed_output.split()) * 4 // 3)
                result_text = f"[MCP Tool '{tool_name}' Result ({act_elapsed:.2f}s • ~{tokens_est} tokens)]:\n{compressed_output}"
                tool_meta = {
                    "tool_name": tool_name,
                    "arg_summary": arg_summary,
                    "elapsed": f"{act_elapsed:.2f}",
                    "raw_output": output
                }
                if isinstance(output, str):
                    out_lower = output.lower()
                    if '"error":' in out_lower or 'search error:' in out_lower or 'could not extract' in out_lower or 'failed to' in out_lower or 'unexpectedtoolerror' in out_lower:
                        is_failed = True
                        result_text += f"\n[System Guidance: Tool '{tool_name}' returned an error. Review the error details above, verify parameter names/casing, or call an alternative tool. Do NOT assume tools are missing from the system.]"
                self._conv_mgr.add_message("tool", result_text, tool_meta=tool_meta)
            except Exception as e:
                is_failed = True
                act_elapsed = time.time() - act_start
                result_text = f"[MCP Tool '{tool_name}' Failed ({act_elapsed:.2f}s)]: {e}\n[System Guidance: Tool '{tool_name}' encountered an error. Check parameter values or call an alternative tool. Do NOT assume tools are missing from the system.]"
                self._conv_mgr.add_message("tool", result_text)

            args_str = json.dumps(arguments, sort_keys=True) if isinstance(arguments, dict) else str(arguments)
            self._last_tool_call_state = {"tool": tool_name, "args": args_str, "failed": is_failed}

        if self._stop_requested:
            self._stop_requested = False
            self._is_running = False
            self._eval_js("if (window.alpApp) { alpApp.finishTurn(); alpApp.enablePromptInput(); alpApp.appendSystemLog('[Alp] Execution stopped by user.'); }")
            self._push_state()
            return

        self._agent.conversation = list(self._conv_mgr.get_active()["messages"])
        self._eval_js(f"if (window.alpApp) alpApp.renderMessages({json.dumps(self._conv_mgr.get_active()['messages'], ensure_ascii=False)});")

        # Recursive Turn Continuation
        self._worker_run_agent_turn()

    def _parse_action(self, text: str):
        """Parses <cmd>, <mcp_tool>, or <tool_call> with smart auto-routing."""
        if not text:
            return None

        # Strip <think>...</think>
        clean_text = re.sub(r'<think>.*?</think>', '', text, flags=re.DOTALL | re.IGNORECASE).strip()
        clean_text = re.sub(r'<think>.*', '', clean_text, flags=re.DOTALL | re.IGNORECASE).strip()

        def _resolve_tool_name(raw_name: str) -> str:
            if not raw_name:
                return raw_name
            catalog = self._mcp_mgr.tools_catalog if hasattr(self, "_mcp_mgr") and self._mcp_mgr else {}
            if not catalog or raw_name in catalog or raw_name == "search_mcp_tools":
                return raw_name

            raw_lower = raw_name.lower().strip()
            # 1. Exact case-insensitive match
            for t_k in catalog:
                if t_k.lower() == raw_lower:
                    return t_k

            raw_tokens = set(re.findall(r'[a-zA-Z0-9]+', raw_lower))
            if not raw_tokens:
                return raw_name

            # 2. Token overlap & substring match
            best_tool = None
            best_score = 0
            for t_k in catalog:
                t_k_lower = t_k.lower()
                t_tokens = set(re.findall(r'[a-zA-Z0-9]+', t_k_lower))
                overlap = raw_tokens & t_tokens
                score = len(overlap) * 10
                if raw_lower in t_k_lower or t_k_lower in raw_lower:
                    score += 15
                for tok in raw_tokens:
                    if len(tok) >= 4 and any(tok in t_tok or t_tok in tok for t_tok in t_tokens):
                        score += 5

                if score > best_score:
                    best_score = score
                    best_tool = t_k

            if best_tool and best_score >= 10:
                print(f"[Tool Recovery] Fuzzy-matched '{raw_name}' -> '{best_tool}' (score={best_score})")
                return best_tool
            return raw_name

        # 1. <mcp_tool>
        for tm in re.finditer(r'<mcp_tool\s+name=["\'](.*?)["\']>(.*?)</?mcp_tool>', clean_text, re.DOTALL | re.IGNORECASE):
            t_name = _resolve_tool_name(tm.group(1).strip())
            args = extract_json_args(tm.group(2).strip())
            if "query" in args and is_fake_placeholder(args["query"]):
                continue
            if "domain" in args and is_fake_placeholder(args["domain"]):
                continue
            return {"type": "mcp_tool", "tool_name": t_name, "arguments": args}

        # 1b. Unclosed <mcp_tool> fallback (e.g. model truncated or omitted closing tag)
        for utm in re.finditer(r'<mcp_tool\s+name=["\'](.*?)["\']\s*>(.*)', clean_text, re.DOTALL | re.IGNORECASE):
            raw_t_name = utm.group(1).strip()
            t_name = _resolve_tool_name(raw_t_name)
            args = extract_json_args(utm.group(2).strip())
            if args or (hasattr(self, "_mcp_mgr") and t_name in self._mcp_mgr.tools_catalog):
                if not ("query" in args and is_fake_placeholder(args.get("query"))) and not ("domain" in args and is_fake_placeholder(args.get("domain"))):
                    return {"type": "mcp_tool", "tool_name": t_name, "arguments": args}
            break

        # 2. Universal Local Model <tool_call>
        for tc in re.finditer(r'<tool_call>(.*?)</tool_call>', clean_text, re.DOTALL | re.IGNORECASE):
            tc_obj = extract_json_args(tc.group(1).strip())
            if tc_obj and isinstance(tc_obj, dict):
                fn_name = _resolve_tool_name(tc_obj.get("name", ""))
                fn_args = tc_obj.get("arguments", {})
                if fn_name and (fn_name in self._mcp_mgr.tools_catalog or fn_name == "search_mcp_tools"):
                    return {"type": "mcp_tool", "tool_name": fn_name, "arguments": fn_args}

        # 2b. Markdown code fenced tool calls e.g. ```tool_call ... ``` or ```json ... ```
        for tc_block in re.finditer(r'```(?:tool_call|json)?\s*(\{.*?"name"\s*:\s*".*?"\s*,\s*"arguments"\s*:.*?\})\s*```', clean_text, re.DOTALL | re.IGNORECASE):
            tc_obj = extract_json_args(tc_block.group(1))
            if tc_obj and isinstance(tc_obj, dict):
                fn_name = _resolve_tool_name(tc_obj.get("name", ""))
                fn_args = tc_obj.get("arguments", {})
                if fn_name and (fn_name in self._mcp_mgr.tools_catalog or fn_name == "search_mcp_tools"):
                    return {"type": "mcp_tool", "tool_name": fn_name, "arguments": fn_args}

        # 3. <cmd>
        for cm in re.finditer(r'<cmd>(.*?)</cmd>', clean_text, re.DOTALL | re.IGNORECASE):
            raw_cmd = cm.group(1).strip()
            if not raw_cmd:
                continue

            # Smart Auto-Routing: check if command wraps native FastMCP tool
            t_match = parse_mcp_hallucination(raw_cmd, self._mcp_mgr.tools_catalog)
            if t_match:
                t_name, t_args = t_match
                return {
                    "type": "mcp_tool",
                    "tool_name": t_name,
                    "arguments": t_args,
                    "auto_routed": True,
                    "intercepted_cli": raw_cmd
                }

            return {"type": "cmd", "command": raw_cmd}

        return None


# Dual alias for compatibility
AlpBridge = AlpJsApi


def main():
    """Launches ALP with pywebview desktop GUI (or Textual TUI via --tui / headless)."""
    if "--tui" in sys.argv or webview is None or (
        sys.platform.startswith("linux")
        and not os.environ.get("DISPLAY")
        and not os.environ.get("WAYLAND_DISPLAY")
    ):
        try:
            import alp_tui
            alp_tui.main()
            return
        except ImportError as exc:
            if webview is None:
                print(f"[ALP] Neither pywebview nor alp_tui/textual is installed: {exc}", file=sys.stderr)
                sys.exit(1)

    if sys.platform == "win32":
        try:
            import ctypes
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("netizen4bit2.alp.terminal")
        except Exception:
            pass
    bridge = AlpJsApi()
    ico_path = ASSETS_DIR / "alp.ico"
    generate_alp_bow_icon(ico_path)

    win = webview.create_window(
        "ALP — Lightweight Agentic Terminal",
        html=HTML_UI,
        js_api=bridge,
        width=1460,
        height=860,
        min_size=(960, 620),
        background_color="#F9F9F9"
    )
    bridge.set_window(win)

    def on_loaded():
        time.sleep(0.35)
        bridge._attach_browser_pane(start_open=True)
        time.sleep(0.25)
        bridge._push_state()

    def on_closing():
        try:
            bridge._mcp_mgr.stop_all()
        except Exception:
            pass
        try:
            cur_local = bridge._last_loaded_local_model or bridge._llm_mgr.local_client.current_model
            if cur_local:
                bridge._llm_mgr.local_client.unload_model(cur_local, async_mode=False)
        except Exception:
            pass

    win.events.loaded += on_loaded
    win.events.closing += on_closing
    webview.start(debug=False, icon=str(ico_path) if ico_path.exists() else None)


if __name__ == "__main__":
    main()
