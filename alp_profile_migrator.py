"""
ALP Browser Pilot — Safe Browser Profile Migrator & Encrypted Local Vault
=========================================================================
- 1-click Read-Only Bookmarks & Browsing History import from Chrome, Edge, Brave, Firefox.
- Safe 2-step Password CSV import (user exports from Chrome/Edge/Firefox Settings -> imports
  into ALP's DPAPI/AES-encrypted local vault, with optional secure deletion of the CSV).
- Credentials are NEVER exposed to LLM prompts or MCP tool logs; autofill runs strictly
  in-browser upon explicit user click.
"""

from __future__ import annotations

import base64
import csv
import ctypes
import ctypes.wintypes as wintypes
import json
import os
import shutil
import sqlite3
import tempfile
import time
import urllib.parse
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

try:
    from cryptography.fernet import Fernet
except Exception:
    Fernet = None


# ---------------------------------------------------------------------------
# DPAPI Encryption Helper (Windows Per-User CryptProtectData)
# ---------------------------------------------------------------------------

class _DATA_BLOB(ctypes.Structure):
    _fields_ = [
        ("cbData", wintypes.DWORD),
        ("pbData", ctypes.POINTER(ctypes.c_char)),
    ]


def _dpapi_protect(raw_bytes: bytes) -> bytes:
    if os.name != "nt":
        return raw_bytes
    crypt32 = ctypes.windll.crypt32
    kernel32 = ctypes.windll.kernel32
    buf = ctypes.create_string_buffer(raw_bytes, len(raw_bytes))
    blob_in = _DATA_BLOB(len(raw_bytes), buf)
    blob_out = _DATA_BLOB()
    if not crypt32.CryptProtectData(
        ctypes.byref(blob_in), "ALP_VAULT", None, None, None, 0, ctypes.byref(blob_out)
    ):
        raise OSError("DPAPI CryptProtectData failed")
    try:
        return ctypes.string_at(blob_out.pbData, blob_out.cbData)
    finally:
        kernel32.LocalFree(blob_out.pbData)


def _dpapi_unprotect(enc_bytes: bytes) -> bytes:
    if os.name != "nt":
        return enc_bytes
    crypt32 = ctypes.windll.crypt32
    kernel32 = ctypes.windll.kernel32
    buf = ctypes.create_string_buffer(enc_bytes, len(enc_bytes))
    blob_in = _DATA_BLOB(len(enc_bytes), buf)
    blob_out = _DATA_BLOB()
    if not crypt32.CryptUnprotectData(
        ctypes.byref(blob_in), None, None, None, None, 0, ctypes.byref(blob_out)
    ):
        raise OSError("DPAPI CryptUnprotectData failed")
    try:
        return ctypes.string_at(blob_out.pbData, blob_out.cbData)
    finally:
        kernel32.LocalFree(blob_out.pbData)


# ---------------------------------------------------------------------------
# Profile Auto-Detection (Chrome, Edge, Brave, Firefox)
# ---------------------------------------------------------------------------

def detect_browser_profiles() -> list[dict[str, Any]]:
    """Detects installed Chrome, Edge, Brave, Chromium, and Firefox profiles across Windows, macOS, and Linux."""
    import sys as _sys
    found: list[dict[str, Any]] = []
    home = Path.home()

    if _sys.platform == "win32":
        local_app = Path(os.environ.get("LOCALAPPDATA", ""))
        roaming_app = Path(os.environ.get("APPDATA", ""))
        chromium_browsers = [
            ("chrome", "Google Chrome", local_app / "Google" / "Chrome" / "User Data"),
            ("edge", "Microsoft Edge", local_app / "Microsoft" / "Edge" / "User Data"),
            ("brave", "Brave Browser", local_app / "BraveSoftware" / "Brave-Browser" / "User Data"),
        ]
        ff_root = roaming_app / "Mozilla" / "Firefox" / "Profiles"
    elif _sys.platform == "darwin":
        app_sup = home / "Library" / "Application Support"
        chromium_browsers = [
            ("chrome", "Google Chrome", app_sup / "Google" / "Chrome"),
            ("edge", "Microsoft Edge", app_sup / "Microsoft Edge"),
            ("brave", "Brave Browser", app_sup / "BraveSoftware" / "Brave-Browser"),
            ("chromium", "Chromium", app_sup / "Chromium"),
        ]
        ff_root = app_sup / "Firefox" / "Profiles"
    else:
        cfg_dir = home / ".config"
        chromium_browsers = [
            ("chrome", "Google Chrome", cfg_dir / "google-chrome"),
            ("chromium", "Chromium", cfg_dir / "chromium"),
            ("edge", "Microsoft Edge", cfg_dir / "microsoft-edge"),
            ("brave", "Brave Browser", cfg_dir / "BraveSoftware" / "Brave-Browser"),
        ]
        ff_root = home / ".mozilla" / "firefox"

    for bid, bname, base_dir in chromium_browsers:
        if not base_dir.exists():
            continue
        candidates = []
        for sub in sorted(base_dir.iterdir()):
            if sub.is_dir() and (sub.name == "Default" or sub.name.startswith("Profile ")):
                has_bm = (sub / "Bookmarks").exists()
                has_hist = (sub / "History").exists()
                if has_bm or has_hist:
                    candidates.append((sub, has_bm, has_hist))
        for sub, has_bm, has_hist in candidates:
            found.append({
                "id": f"{bid}:{sub.name}",
                "browser": bid,
                "label": f"{bname} ({sub.name})",
                "path": str(sub),
                "has_bookmarks": has_bm,
                "has_history": has_hist,
            })

    if ff_root.exists():
        for sub in sorted(ff_root.iterdir()):
            if sub.is_dir() and (sub / "places.sqlite").exists():
                found.append({
                    "id": f"firefox:{sub.name}",
                    "browser": "firefox",
                    "label": f"Mozilla Firefox ({sub.name})",
                    "path": str(sub),
                    "has_bookmarks": True,
                    "has_history": True,
                })

    return found


# ---------------------------------------------------------------------------
# Bookmarks & History Readers (Safe Temporary Copy)
# ---------------------------------------------------------------------------

def _read_chromium_bookmarks(profile_dir: Path) -> list[dict[str, str]]:
    bm_path = profile_dir / "Bookmarks"
    if not bm_path.exists():
        return []
    try:
        data = json.loads(bm_path.read_text(encoding="utf-8", errors="replace"))
    except Exception:
        return []

    results: list[dict[str, str]] = []

    def walk(node: dict, folder: str = ""):
        ntype = node.get("type")
        if ntype == "url" and node.get("url"):
            results.append({
                "title": (node.get("name") or node["url"]).strip()[:120],
                "url": node["url"].strip(),
                "folder": folder,
            })
        elif "children" in node and isinstance(node["children"], list):
            fname = node.get("name") or folder
            for child in node["children"]:
                walk(child, fname)

    roots = data.get("roots", {})
    for rkey in ("bookmark_bar", "other", "synced"):
        if rkey in roots and isinstance(roots[rkey], dict):
            walk(roots[rkey], rkey)
    return results


def _read_chromium_history(profile_dir: Path, limit: int = 400) -> list[dict[str, Any]]:
    hist_path = profile_dir / "History"
    if not hist_path.exists():
        return []
    tmp = Path(tempfile.gettempdir()) / f"alp_hist_{int(time.time()*1000)}.sqlite"
    try:
        shutil.copy2(hist_path, tmp)
        conn = sqlite3.connect(str(tmp))
        cur = conn.cursor()
        cur.execute(
            "SELECT url, title, visit_count, last_visit_time FROM urls "
            "WHERE url LIKE 'http%' ORDER BY last_visit_time DESC LIMIT ?",
            (limit,),
        )
        rows = []
        for url, title, visits, webkit_ts in cur.fetchall():
            # Chrome WebKit timestamp: microseconds since 1601-01-01
            ts_unix = 0
            if webkit_ts and webkit_ts > 11644473600000000:
                ts_unix = int((webkit_ts - 11644473600000000) / 1_000_000)
            rows.append({
                "url": url,
                "title": (title or url).strip()[:140],
                "visits": int(visits or 1),
                "last_visit": ts_unix,
            })
        conn.close()
        return rows
    except Exception:
        return []
    finally:
        try:
            tmp.unlink(missing_ok=True)
        except Exception:
            pass


def _read_firefox_bookmarks_and_history(profile_dir: Path, hist_limit: int = 400) -> tuple[list[dict], list[dict]]:
    places = profile_dir / "places.sqlite"
    if not places.exists():
        return [], []
    tmp = Path(tempfile.gettempdir()) / f"alp_ff_{int(time.time()*1000)}.sqlite"
    bookmarks: list[dict] = []
    history: list[dict] = []
    try:
        shutil.copy2(places, tmp)
        conn = sqlite3.connect(str(tmp))
        cur = conn.cursor()
        try:
            cur.execute(
                "SELECT b.title, p.url FROM moz_bookmarks b "
                "JOIN moz_places p ON b.fk = p.id "
                "WHERE b.type = 1 AND p.url LIKE 'http%' ORDER BY b.dateAdded DESC LIMIT 500"
            )
            for title, url in cur.fetchall():
                bookmarks.append({
                    "title": (title or url).strip()[:120],
                    "url": url.strip(),
                    "folder": "Firefox",
                })
        except Exception:
            pass
        try:
            cur.execute(
                "SELECT url, title, visit_count, last_visit_date FROM moz_places "
                "WHERE url LIKE 'http%' AND visit_count > 0 "
                "ORDER BY last_visit_date DESC LIMIT ?",
                (hist_limit,),
            )
            for url, title, visits, ff_us in cur.fetchall():
                ts_unix = int(ff_us / 1_000_000) if ff_us else 0
                history.append({
                    "url": url,
                    "title": (title or url).strip()[:140],
                    "visits": int(visits or 1),
                    "last_visit": ts_unix,
                })
        except Exception:
            pass
        conn.close()
    except Exception:
        pass
    finally:
        try:
            tmp.unlink(missing_ok=True)
        except Exception:
            pass
    return bookmarks, history


# ---------------------------------------------------------------------------
# ALP Browser Data Store (Bookmarks, History, DPAPI-Encrypted Password Vault)
# ---------------------------------------------------------------------------

def _extract_host(url: str) -> str:
    try:
        if "://" not in url:
            url = "https://" + url
        host = (urllib.parse.urlparse(url).hostname or "").lower()
        return host[4:] if host.startswith("www.") else host
    except Exception:
        return ""


class AlpBrowserDataStore:
    """Manages persistent bookmarks, history, and DPAPI-encrypted password vault."""

    def __init__(self, profile_dir: Path):
        self.profile_dir = Path(profile_dir)
        self.profile_dir.mkdir(parents=True, exist_ok=True)
        self.bookmarks_path = self.profile_dir / "alp_bookmarks.json"
        self.history_path = self.profile_dir / "alp_history.json"
        self.vault_path = self.profile_dir / "alp_vault.enc"
        self.key_path = self.profile_dir / "alp_vault.key"
        self._bookmarks: list[dict] = self._load_json(self.bookmarks_path, [])
        self._history: list[dict] = self._load_json(self.history_path, [])

    @staticmethod
    def _load_json(path: Path, default: Any) -> Any:
        if path.exists():
            try:
                return json.loads(path.read_text(encoding="utf-8"))
            except Exception:
                pass
        return default

    def _save_json(self, path: Path, data: Any):
        path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

    # -- Bookmarks --
    def get_bookmarks(self) -> list[dict]:
        return list(self._bookmarks)

    def add_bookmark(self, title: str, url: str, folder: str = "Bar") -> bool:
        url = (url or "").strip()
        if not url:
            return False
        if any(b.get("url") == url for b in self._bookmarks):
            return False
        self._bookmarks.insert(0, {"title": (title or url)[:80], "url": url, "folder": folder})
        self._save_json(self.bookmarks_path, self._bookmarks)
        return True

    def remove_bookmark(self, url: str):
        self._bookmarks = [b for b in self._bookmarks if b.get("url") != url]
        self._save_json(self.bookmarks_path, self._bookmarks)

    # -- History --
    def get_history(self, limit: int = 100) -> list[dict]:
        return list(self._history[:limit])

    def record_visit(self, url: str, title: str = ""):
        if not url or not url.startswith(("http://", "https://")):
            return
        now = int(time.time())
        for item in self._history:
            if item.get("url") == url:
                item["visits"] = int(item.get("visits", 1)) + 1
                item["last_visit"] = now
                if title:
                    item["title"] = title[:140]
                self._history.sort(key=lambda x: x.get("last_visit", 0), reverse=True)
                self._save_json(self.history_path, self._history[:600])
                return
        self._history.insert(0, {"url": url, "title": (title or url)[:140], "visits": 1, "last_visit": now})
        self._history = self._history[:600]
        self._save_json(self.history_path, self._history)

    # -- Profile Importer --
    def import_from_profile(self, profile_id: str) -> dict[str, Any]:
        profiles = detect_browser_profiles()
        target = next((p for p in profiles if p["id"] == profile_id), None)
        if not target:
            return {"ok": False, "error": f"Browser profile not found: {profile_id}"}

        pdir = Path(target["path"])
        if target["browser"] == "firefox":
            new_bm, new_hist = _read_firefox_bookmarks_and_history(pdir)
        else:
            new_bm = _read_chromium_bookmarks(pdir)
            new_hist = _read_chromium_history(pdir)

        existing_bm_urls = {b.get("url") for b in self._bookmarks}
        added_bm = 0
        for b in new_bm:
            if b["url"] not in existing_bm_urls:
                self._bookmarks.append(b)
                existing_bm_urls.add(b["url"])
                added_bm += 1

        existing_hist_urls = {h.get("url") for h in self._history}
        added_hist = 0
        for h in new_hist:
            if h["url"] not in existing_hist_urls:
                self._history.append(h)
                existing_hist_urls.add(h["url"])
                added_hist += 1

        self._history.sort(key=lambda x: x.get("last_visit", 0), reverse=True)
        self._history = self._history[:800]
        self._save_json(self.bookmarks_path, self._bookmarks)
        self._save_json(self.history_path, self._history)

        return {
            "ok": True,
            "source": target["label"],
            "bookmarks_added": added_bm,
            "bookmarks_total": len(self._bookmarks),
            "history_added": added_hist,
            "history_total": len(self._history),
        }

    # -- DPAPI + Fernet Encrypted Local Password Vault --
    def _get_fernet(self):
        if Fernet is None:
            return None
        if self.key_path.exists():
            raw_key = _dpapi_unprotect(self.key_path.read_bytes())
        else:
            raw_key = Fernet.generate_key()
            self.key_path.write_bytes(_dpapi_protect(raw_key))
        return Fernet(raw_key)

    def _load_vault_entries(self) -> list[dict[str, str]]:
        if not self.vault_path.exists():
            return []
        try:
            raw = self.vault_path.read_bytes()
            f = self._get_fernet()
            if f is not None:
                plain = f.decrypt(raw)
            else:
                plain = _dpapi_unprotect(raw)
            data = json.loads(plain.decode("utf-8"))
            return data if isinstance(data, list) else []
        except Exception:
            return []

    def _save_vault_entries(self, entries: list[dict[str, str]]):
        plain = json.dumps(entries, ensure_ascii=False).encode("utf-8")
        f = self._get_fernet()
        enc = f.encrypt(plain) if f is not None else _dpapi_protect(plain)
        self.vault_path.write_bytes(enc)

    def list_vault_metadata(self) -> list[dict[str, str]]:
        """Returns ONLY non-sensitive metadata (domain, url, username) — NEVER passwords."""
        entries = self._load_vault_entries()
        return [
            {
                "id": e.get("id", ""),
                "name": e.get("name", ""),
                "domain": e.get("domain", ""),
                "url": e.get("url", ""),
                "username": e.get("username", ""),
            }
            for e in entries
        ]

    def get_credentials_for_url(self, url: str) -> list[dict[str, str]]:
        """Used ONLY by the native browser toolbar on explicit user click (never sent to LLM)."""
        host = _extract_host(url)
        if not host:
            return []
        matches = []
        for e in self._load_vault_entries():
            dom = e.get("domain", "")
            if dom and (host == dom or host.endswith("." + dom) or dom.endswith("." + host)):
                matches.append(e)
        return matches

    def save_credential(self, url: str, username: str, password: str, name: str = "") -> bool:
        if not url or not username or not password:
            return False
        dom = _extract_host(url)
        entries = self._load_vault_entries()
        cid = f"{dom}:{username}"
        entries = [e for e in entries if e.get("id") != cid]
        entries.append({
            "id": cid,
            "name": name or dom,
            "domain": dom,
            "url": url.strip(),
            "username": username.strip(),
            "password": password,
        })
        self._save_vault_entries(entries)
        return True

    def delete_credential(self, cred_id: str) -> bool:
        entries = self._load_vault_entries()
        new_entries = [e for e in entries if e.get("id") != cred_id]
        if len(new_entries) != len(entries):
            self._save_vault_entries(new_entries)
            return True
        return False

    def import_passwords_csv(self, csv_path: str, delete_source_after: bool = True) -> dict[str, Any]:
        """Imports standard Chrome/Edge/Firefox exported Passwords CSV into the encrypted vault."""
        src = Path(csv_path)
        if not src.exists():
            return {"ok": False, "error": "Selected CSV file does not exist."}

        entries = self._load_vault_entries()
        by_id = {e.get("id"): e for e in entries}
        imported = 0
        skipped = 0

        try:
            with src.open("r", encoding="utf-8-sig", errors="replace", newline="") as fh:
                reader = csv.DictReader(fh)
                for row in reader:
                    # Normalize headers across Chrome, Edge, Firefox, Brave, Bitwarden
                    norm = {(k or "").strip().lower(): (v or "").strip() for k, v in row.items()}
                    url = norm.get("url") or norm.get("login_uri") or norm.get("origin") or ""
                    username = norm.get("username") or norm.get("login_username") or norm.get("email") or ""
                    password = norm.get("password") or norm.get("login_password") or ""
                    name = norm.get("name") or norm.get("title") or _extract_host(url)
                    if not url or not password:
                        skipped += 1
                        continue
                    dom = _extract_host(url)
                    cid = f"{dom}:{username}"
                    by_id[cid] = {
                        "id": cid,
                        "name": name or dom,
                        "domain": dom,
                        "url": url,
                        "username": username,
                        "password": password,
                    }
                    imported += 1
        except Exception as exc:
            return {"ok": False, "error": f"Failed to parse CSV: {exc}"}

        self._save_vault_entries(list(by_id.values()))

        shredded = False
        if delete_source_after and imported > 0:
            try:
                size = src.stat().st_size
                src.write_bytes(b"\x00" * max(size, 64))
                src.unlink(missing_ok=True)
                shredded = True
            except Exception:
                shredded = False

        return {
            "ok": True,
            "imported": imported,
            "skipped": skipped,
            "vault_total": len(by_id),
            "source_shredded": shredded,
        }
