#!/usr/bin/env bash
# Builds industry-standard Debian/Ubuntu .deb packages for ALP Terminal:
#   1. dist/ALP_Terminal_Ubuntu_GUI.deb  (Ubuntu Desktop pywebview GUI + alp-gui + alp TUI)
#   2. dist/ALP_Terminal_WSL_CLI.deb     (Headless WSL / Linux VM / SSH oterm-style TUI only)
set -euo pipefail

VERSION="${1:-2.5}"
VERSION="${VERSION#v}"
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
DIST_DIR="${ROOT_DIR}/dist"
WORK_DIR="$(mktemp -d)"
trap 'rm -rf "$WORK_DIR"' EXIT

mkdir -p "$DIST_DIR"

echo "=== Building ALP Terminal v${VERSION} Linux .deb packages ==="
echo "Root: ${ROOT_DIR}"

# Create temporary build venv for clean pure-Python vendoring
python3 -m venv "${WORK_DIR}/venv"
"${WORK_DIR}/venv/bin/pip" install --quiet --upgrade pip

# ---------------------------------------------------------------------------
# 1. Build ALP_Terminal_WSL_CLI.deb (Zero GTK / Zero pywebview — Headless WSL/VM)
# ---------------------------------------------------------------------------
echo "[1/2] Packaging ALP_Terminal_WSL_CLI.deb ..."
WSL_PKG="${WORK_DIR}/alp-terminal-wsl"
WSL_LIB="${WSL_PKG}/usr/lib/alp-terminal-wsl"
mkdir -p "${WSL_PKG}/DEBIAN" "${WSL_PKG}/usr/bin" "${WSL_LIB}/vendor" "${WSL_LIB}/assets"

"${WORK_DIR}/venv/bin/pip" install --quiet --target "${WSL_LIB}/vendor" --only-binary=:all: \
    "textual>=0.80.0" "pypdf>=4.0.0" 2>/dev/null || \
"${WORK_DIR}/venv/bin/pip" install --quiet --target "${WSL_LIB}/vendor" \
    "textual>=0.80.0" "pypdf>=4.0.0"

# Clean bytecode & dist-info bloat
find "${WSL_LIB}/vendor" -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true

cp "${ROOT_DIR}/alp.py" "${WSL_LIB}/alp.py"
cp "${ROOT_DIR}/alp_tui.py" "${WSL_LIB}/alp_tui.py"
cp "${ROOT_DIR}/alp_browser_pane.py" "${WSL_LIB}/alp_browser_pane.py"
cp "${ROOT_DIR}/alp_browser_engine.py" "${WSL_LIB}/alp_browser_engine.py"
cp "${ROOT_DIR}/alp_profile_migrator.py" "${WSL_LIB}/alp_profile_migrator.py"
cp "${ROOT_DIR}/alp_colab_bridge.py" "${WSL_LIB}/alp_colab_bridge.py"
cp "${ROOT_DIR}/LICENSE" "${WSL_LIB}/LICENSE"
if [ -f "${ROOT_DIR}/assets/alp.png" ]; then
    cp "${ROOT_DIR}/assets/alp.png" "${WSL_LIB}/assets/alp.png"
fi

cat > "${WSL_PKG}/usr/bin/alp" <<'EOF'
#!/usr/bin/env bash
export PYTHONPATH="/usr/lib/alp-terminal-wsl/vendor:/usr/lib/alp-terminal-wsl${PYTHONPATH:+:$PYTHONPATH}"
exec python3 /usr/lib/alp-terminal-wsl/alp_tui.py "$@"
EOF
chmod 755 "${WSL_PKG}/usr/bin/alp"

WSL_SIZE=$(du -sk "${WSL_PKG}/usr" | awk '{print $1}')
cat > "${WSL_PKG}/DEBIAN/control" <<EOF
Package: alp-terminal-wsl
Version: ${VERSION}
Section: utils
Priority: optional
Architecture: all
Installed-Size: ${WSL_SIZE}
Depends: python3 (>= 3.10)
Conflicts: alp-terminal
Replaces: alp-terminal
Maintainer: netizen4-bit2 <https://github.com/netizen4-bit2/alpai>
Homepage: https://netizen4-bit2.github.io/alpai/
Description: ALP Terminal (WSL & Linux CLI Edition) — Sovereign AI Agent, Browser Engine & FastMCP TUI
 Open-source, zero-telemetry oterm-style terminal AI agent for WSL, Ubuntu VMs,
 and headless Linux servers. Connects local Ollama and BYOK cloud LLMs
 (Gemini, Groq, OpenRouter, DeepSeek/Custom) with Playwright + Crawl4AI CDP
 browser tools, Lazy-Start FastMCP, Agent Skills (SKILL.md), Safety Gate,
 and 4-Pillar Quant Engine. No GTK or pywebview desktop dependencies required.
EOF

chmod 755 "${WSL_PKG}/DEBIAN"
dpkg-deb --build --root-owner-group "${WSL_PKG}" "${DIST_DIR}/ALP_Terminal_WSL_CLI.deb"

# ---------------------------------------------------------------------------
# 2. Build ALP_Terminal_Ubuntu_GUI.deb (Full Desktop GUI alp-gui + alp TUI)
# ---------------------------------------------------------------------------
echo "[2/2] Packaging ALP_Terminal_Ubuntu_GUI.deb ..."
GUI_PKG="${WORK_DIR}/alp-terminal-gui"
GUI_LIB="${GUI_PKG}/usr/lib/alp-terminal"
mkdir -p \
    "${GUI_PKG}/DEBIAN" \
    "${GUI_PKG}/usr/bin" \
    "${GUI_PKG}/usr/share/applications" \
    "${GUI_PKG}/usr/share/icons/hicolor/512x512/apps" \
    "${GUI_PKG}/usr/share/icons/hicolor/256x256/apps" \
    "${GUI_PKG}/usr/share/icons/hicolor/128x128/apps" \
    "${GUI_LIB}/vendor" \
    "${GUI_LIB}/assets"

"${WORK_DIR}/venv/bin/pip" install --quiet --target "${GUI_LIB}/vendor" \
    "pywebview>=5.0.0" "textual>=0.80.0" "pypdf>=4.0.0"
find "${GUI_LIB}/vendor" -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true

cp "${ROOT_DIR}/alp.py" "${GUI_LIB}/alp.py"
cp "${ROOT_DIR}/alp_tui.py" "${GUI_LIB}/alp_tui.py"
cp "${ROOT_DIR}/alp_browser_pane.py" "${GUI_LIB}/alp_browser_pane.py"
cp "${ROOT_DIR}/alp_browser_engine.py" "${GUI_LIB}/alp_browser_engine.py"
cp "${ROOT_DIR}/alp_profile_migrator.py" "${GUI_LIB}/alp_profile_migrator.py"
cp "${ROOT_DIR}/alp_colab_bridge.py" "${GUI_LIB}/alp_colab_bridge.py"
cp "${ROOT_DIR}/LICENSE" "${GUI_LIB}/LICENSE"
cp "${ROOT_DIR}/assets/"* "${GUI_LIB}/assets/" 2>/dev/null || true

# Install hicolor icons (Turkuaz Runic A)
if [ -f "${ROOT_DIR}/assets/alp.png" ]; then
    cp "${ROOT_DIR}/assets/alp.png" "${GUI_PKG}/usr/share/icons/hicolor/512x512/apps/alp-terminal.png"
    python3 - "${ROOT_DIR}/assets/alp.png" "${GUI_PKG}/usr/share/icons/hicolor" <<'PYEOF'
import sys
from pathlib import Path
try:
    from PIL import Image
    im = Image.open(sys.argv[1]).convert("RGBA")
    base = Path(sys.argv[2])
    for sz in (256, 128):
        im.resize((sz, sz), Image.Resampling.LANCZOS).save(base / f"{sz}x{sz}" / "apps" / "alp-terminal.png", "PNG")
except Exception:
    import shutil
    base = Path(sys.argv[2])
    for sz in (256, 128):
        shutil.copy2(sys.argv[1], base / f"{sz}x{sz}" / "apps" / "alp-terminal.png")
PYEOF
fi

cat > "${GUI_PKG}/usr/bin/alp-gui" <<'EOF'
#!/usr/bin/env bash
export PYTHONPATH="/usr/lib/alp-terminal/vendor:/usr/lib/alp-terminal${PYTHONPATH:+:$PYTHONPATH}"
exec python3 /usr/lib/alp-terminal/alp.py "$@"
EOF
chmod 755 "${GUI_PKG}/usr/bin/alp-gui"

cat > "${GUI_PKG}/usr/bin/alp" <<'EOF'
#!/usr/bin/env bash
export PYTHONPATH="/usr/lib/alp-terminal/vendor:/usr/lib/alp-terminal${PYTHONPATH:+:$PYTHONPATH}"
exec python3 /usr/lib/alp-terminal/alp_tui.py "$@"
EOF
chmod 755 "${GUI_PKG}/usr/bin/alp"

cat > "${GUI_PKG}/usr/share/applications/alp-terminal.desktop" <<EOF
[Desktop Entry]
Name=ALP Terminal
GenericName=Local AI Agent & FastMCP Terminal
Comment=Zero-telemetry local Ollama & BYOK AI Agent Desktop Terminal
Exec=/usr/bin/alp-gui
Icon=alp-terminal
Terminal=false
Type=Application
Categories=Development;Utility;
Keywords=AI;Ollama;MCP;FastMCP;Agent;Terminal;ALP;
StartupWMClass=alp
EOF

cat > "${GUI_PKG}/DEBIAN/postinst" <<'EOF'
#!/usr/bin/env bash
set -e
if command -v update-desktop-database >/dev/null 2>&1; then
    update-desktop-database -q /usr/share/applications || true
fi
if command -v gtk-update-icon-cache >/dev/null 2>&1; then
    gtk-update-icon-cache -q -t -f /usr/share/icons/hicolor || true
fi
EOF
chmod 755 "${GUI_PKG}/DEBIAN/postinst"

GUI_SIZE=$(du -sk "${GUI_PKG}/usr" | awk '{print $1}')
cat > "${GUI_PKG}/DEBIAN/control" <<EOF
Package: alp-terminal
Version: ${VERSION}
Section: utils
Priority: optional
Architecture: all
Installed-Size: ${GUI_SIZE}
Depends: python3 (>= 3.10), python3-gi, python3-gi-cairo, gir1.2-gtk-3.0, gir1.2-webkit2-4.1 | gir1.2-webkit2-4.0
Recommends: python3-pil
Conflicts: alp-terminal-wsl
Replaces: alp-terminal-wsl
Maintainer: netizen4-bit2 <https://github.com/netizen4-bit2/alpai>
Homepage: https://netizen4-bit2.github.io/alpai/
Description: ALP Terminal (Ubuntu Desktop GUI + TUI) — Sovereign AI Agent, Browser Engine & FastMCP Client
 Open-source, zero-telemetry desktop AI agent terminal & FastMCP client for
 Ubuntu & Debian Linux. Includes both the full desktop GUI (alp-gui) and the
 oterm-style terminal UI (alp) sharing local Ollama, BYOK cloud LLMs,
 Chromium + Playwright + Crawl4AI CDP browser automation, Browser Profile
 Importer, Lazy-Start FastMCP, Agent Skills, Safety Gate, and 4-Pillar Quant Engine.
EOF

chmod 755 "${GUI_PKG}/DEBIAN"
dpkg-deb --build --root-owner-group "${GUI_PKG}" "${DIST_DIR}/ALP_Terminal_Ubuntu_GUI.deb"

echo "=== Build Complete ==="
ls -lh "${DIST_DIR}/ALP_Terminal_WSL_CLI.deb" "${DIST_DIR}/ALP_Terminal_Ubuntu_GUI.deb"
