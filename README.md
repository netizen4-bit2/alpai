# ALP (Agentic Local Processing) Terminal

<p align="center">
  <strong>Open-Source Sovereign AI Agent Desktop App, Built-In Chromium Browser (Playwright + Crawl4AI), Free Google Colab GPU Brain &amp; FastMCP Client — Zero-Telemetry Local Ollama, Colab T4/L4 GPU, OpenAI-Compatible APIs &amp; Automation Terminal for Windows, macOS, Linux, and WSL.</strong>
</p>

<p align="center">
  <b>English 🇬🇧</b> • <a href="README.tr.md"><b>Türkçe 🇹🇷</b></a>
</p>

<p align="center">
  <a href="https://netizen4-bit2.github.io/alpai/"><img src="https://img.shields.io/badge/Website-Live_Site-16A34A?style=for-the-badge&logo=google-chrome&logoColor=white" alt="Website"></a>
  <a href="https://github.com/netizen4-bit2/alpai/releases"><img src="https://img.shields.io/badge/Release-v2.5-18181B.svg?style=for-the-badge" alt="Release"></a>
  <a href="https://github.com/netizen4-bit2/alpai/blob/main/LICENSE"><img src="https://img.shields.io/badge/License-Apache_2.0-blue.svg?style=for-the-badge" alt="License"></a>
  <a href="https://opencollective.com/alpai"><img src="https://img.shields.io/badge/Open_Collective-Support-3385FF?style=for-the-badge&logo=open-collective&logoColor=white" alt="Open Collective"></a>
  <a href="https://www.patreon.com/netizen4_bit"><img src="https://img.shields.io/badge/Patreon-Support-F96854?style=for-the-badge&logo=patreon&logoColor=white" alt="Patreon"></a>
  <a href="https://www.linkedin.com/in/nihatkasim"><img src="https://img.shields.io/badge/LinkedIn-Connect-0A66C2?style=for-the-badge&logo=linkedin&logoColor=white" alt="LinkedIn"></a>
</p>

<p align="center">
  <a href="#-why-alp-terminal-the-sovereignty-advantage">Why ALP?</a> •
  <a href="#-architecture-comparison">Comparison</a> •
  <a href="#-key-features">Key Features</a> •
  <a href="#-installation-guide">Installation</a> •
  <a href="#-supported-llms--byok-provider-setup-local--cloud-api-keys">Supported LLMs &amp; Setup</a> •
  <a href="#-connecting-mcp-servers">Connecting MCP Tools</a> •
  <a href="#-support-the-project">Support</a> •
  <a href="#-license">License</a>
</p>

---

## Download latest release

🔗 **[Download latest Windows, macOS, Ubuntu Linux GUI & WSL Terminal installers (v2.5)](https://github.com/netizen4-bit2/alpai/releases/tag/v2.5)**

---

## ⚡ Why ALP Terminal? (The Sovereignty Advantage)

Contemporary agentic platforms (such as Hermes or OpenClaw) force users into bloated Docker containers, mandatory telemetry tracking, cloud account lock-in, and remote file processing. For confidential enterprise operations, competitive intelligence, and OSINT reconnaissance, this compromises your security.

**ALP (Agentic Local Processing) Terminal** is an **open-source, self-hosted AI agent desktop app** and privacy-first **ChatGPT & Claude Desktop alternative** built on a simple philosophy: **Zero setup. Zero telemetry. Absolute local sovereignty.**

- **Cross-Platform Lightweight Desktop App (< 25 MB):** Native on **Windows, macOS, and Linux** — no Docker daemons, no Node.js runtime bloat, no background services.
- **Native Host Rendering:** Powered by `pywebview`, utilizing Microsoft Edge WebView2 on Windows and WebKit on macOS for hardware-accelerated, native rendering.
- **100% Offline Local Models & BYOK Cloud:** Run completely offline with **local Ollama models** (WSL or native localhost) or Bring Your Own Key (**BYOK**) across **OpenAI-compatible APIs**, Google Gemini, DeepSeek, Groq, and OpenRouter.
- **Universal FastMCP & AI Agent Automation:** 1-Click install and bind any Model Context Protocol (MCP) server directly from GitHub or package runners (`uvx`, `npx`) to power autonomous workflows.

---

## 📊 Architecture Comparison

### 🏆 The Open-Source Alternative to Claude Desktop, ChatGPT & Cloud Agents

* **Multi-Model & OpenAI-Compatible (Claude Desktop & ChatGPT Alternative):** Claude Desktop restricts you to Anthropic models and requires manual JSON file editing. ALP is an **open-source desktop app** that connects seamlessly to **local Ollama models** (100% offline) or **BYOK OpenAI-compatible & cloud providers** (**Google Gemini, DeepSeek, Groq, OpenRouter**) with an integrated **1-Click FastMCP Auto-Installer**.
* **Zero Telemetry, Self-Hosted & Air-Gapped Ready:** Unlike cloud-based AI agent platforms (Hermes, OpenClaw) that log telemetry, prompts, and tool calls, ALP is 100% sovereign. All API keys, conversations, and local knowledge stay on your disk.
* **Lightweight & Native (< 25 MB):** No Docker daemon, no bloated 500MB Electron containers, and zero container mount friction.

| Architectural Vector | Cloud Agents (Hermes, OpenClaw, etc.) | ALP Terminal |
| :--- | :--- | :--- |
| **Telemetry & Tracking** | ❌ Continuous prompt tracking & user telemetry | ✅ **Zero telemetry.** 100% private, air-gapped ready. |
| **Runtime Footprint** | ❌ Heavy Docker images / 500MB+ Electron containers | ✅ **Single lightweight installer (< 25 MB)** |
| **Deployment Model** | ❌ Complex docker-compose, port forwarding, config scripts | ✅ **Standard installers (`.exe`, `.dmg`, Ubuntu `.deb`, WSL `.deb`)** |
| **Tool Protocol** | ⚠️ Proprietary wrappers or restricted sandboxes | ✅ **Universal Model Context Protocol (FastMCP)** |
| **Local LLM Performance** | ⚠️ High CPU lag on multi-turn history | ✅ **Sliding context optimizer for Ollama / WSL** |
| **Host System Integration** | ❌ Filesystem mount friction inside containers | ✅ **Native document ingestion (.pdf, .docx, .csv, .txt)** |
| **Data Storage** | ❌ Cloud-synced databases | ✅ **Persistent local JSON in user home directory (`~/.alp_terminal`)** |

---

## 🧠 Scaled Execution Architecture: Lazy-Start & Dynamic Filtering

When scaling to dozens or hundreds of connected MCP servers (150–200+ tools), conventional agent frameworks crash or suffer extreme latency from resource exhaustion and prompt context overflow. ALP Terminal solves this through a three-tier execution pipeline:

```mermaid
flowchart TD
    UserQuery(["User Task / Query"]) --> DynamicFilter["Dynamic Task Filter (Zero Context Bloat)"]
    
    subgraph S1 ["1. Pre-Execution Filtering Layer"]
        DynamicFilter --> FilterSkills["filter_skills_for_task<br/>(Scans SKILL.md index)"]
        DynamicFilter --> FilterTools["filter_tools_for_task<br/>(Keyword Matching & Routing)"]
        FilterSkills --> ActiveSkills["Active Relevant Skills"]
        FilterTools --> ActiveSchema["Cached Tool Schemas<br/>(Offline mcp_schema_cache.json)"]
    end

    ActiveSkills --> PromptBuilder["Optimized Prompt & Context Assembly"]
    ActiveSchema --> PromptBuilder

    PromptBuilder --> LLMEngine{"LLM Execution Engine<br/>(Ollama / Gemini / Groq / OpenRouter)"}

    subgraph S2 ["2. Lazy-Start MCP Execution Engine"]
        LLMEngine -- "Tool Call Requested" --> LazyManager["Lazy-Start MCP Manager"]
        LazyManager -- "Check Process Pool" --> PoolDecision{"Is Server Process<br/>Already Running?"}
        PoolDecision -- "Yes" --> ExecTool["Execute Tool Call via stdio"]
        PoolDecision -- "No (Zero Idle Cost)" --> LRUCheck{"Active Servers == Max (5)?"}
        LRUCheck -- "Yes" --> EvictLRU["Evict & Terminate LRU Process"]
        LRUCheck -- "No" --> SpawnServer["Spawn Subprocess on-demand<br/>(uvx / npx / python)"]
        EvictLRU --> SpawnServer
        SpawnServer --> ExecTool
    end

    ExecTool --> ToolResult["Tool Result Streamed Back"]
    ToolResult --> LLMEngine
    LLMEngine -- "Final Response" --> UserResponse(["Streaming UI Response"])
```

### Architectural Highlights
1. **Lazy-Start & Offline Schema Cache (`mcp_schema_cache.json`)**:
   - **Zero Idle Overhead:** Tool definitions are cached locally during initial registration. Even with 150+ tools configured, ALP starts up in **< 0.05 seconds with 0 background processes running**.
   - **On-Demand Subprocess Spawning:** Background processes (`uvx`, `npx`, `python`) are only launched at the exact millisecond an LLM calls that specific tool.
   - **LRU Process Pool Management:** ALP caps concurrent active subprocesses at a maximum of 5. The least-recently-used server is automatically terminated when a new one is needed, preserving host RAM and CPU.
2. **Dynamic Tool Filtering (`filter_tools_for_task`)**:
   - Instead of injecting hundreds of tools into the LLM system prompt (which degrades attention and exhausts token limits), ALP dynamically matches and supplies only tools relevant to the active prompt.
3. **Dynamic Skill Filtering (`filter_skills_for_task`)**:
   - Ingests and indexes installed `SKILL.md` documents, routing only the relevant domain procedures (e.g. ATS screening, OSINT dorking, bibliometrics) into the execution context.

---

## 🚀 Key Features

### 1. Multi-Provider Fallback & Sliding Context Window
- **Hybrid Brain Architecture:** Switch freely between local hardware execution and frontier cloud models.
- **Local Ollama Speed Optimization:** Built-in sliding context window specifically tuned for 3B–8B local models (`alp-brain:latest`, `qwen2.5`, `llama3`). Automatically truncates multi-turn tool history to eliminate CPU prompt-evaluation freezing.
- **Automatic Quota Rotation:** Seamless failover across Gemini free-tier rotation, GroqCloud (200+ tok/s high-speed inference), and OpenRouter when rate limits occur.

### 2. 1-Click FastMCP Auto-Installer & Binder
- **Zero-Friction Tooling:** Paste any GitHub repository URL, raw script Gist, or package runner command directly into the settings pane.
- **Automated Windows Path Resolution:** Handles Windows `.CMD` / `.BAT` batch script boundaries for `npx`, and auto-bootstraps missing package managers (`uv`, `uvx`) on-the-fly via pip.
- **Scientific Cold-Start Tolerance:** Features an extended 45-second JSON-RPC handshake timeout engineered for servers importing heavy scientific C-extensions (`numpy`, `pandas`, `scipy`, `statsmodels`).

### 3. Domain-Agnostic Agent Skills Engine (`SKILL.md`)
- Automatically discovers, ingests, and mounts reusable **Agent Skills** (`SKILL.md`) found inside connected repositories or the local `skills/` folder.
- Enforces deterministic AI agent automation workflows on both local and cloud models (e.g., 4-Tier ATS filtering, OSINT recon, academic bibliometrics).

### 4. Built-In Resizable Chromium Browser + Playwright + Crawl4AI + Per-Tab AI Shield
- **Live Split-Pane Real Chromium Browser:** Open a resizable multi-tab Chromium browser directly on the right side of ALP Terminal (native Edge WebView2 split pane on Windows; persistent Chromium CDP sidecar on macOS & Linux). Log into Gmail, GitHub, LinkedIn, and real web portals with persistent cookies, sessions, and native Chromium password autosave stored locally in `~/.alp_terminal/browser_profile/`.
- **Per-Tab `AI Shield` Privacy Lock:** Sensitive tabs (Gmail, Google Sign-In, Google Drive, Colab, banking, PayPal, crypto, password managers) automatically lock to **`Shield ON`**, making them 100% invisible to any LLM until you explicitly click to unlock a tab.
- **Playwright + Crawl4AI Live CDP Bridge (`127.0.0.1:9222`):** Watch ALP navigate, click, fill forms, list tabs, and extract clean Crawl4AI-grade Markdown directly inside your live browser session—with `<untrusted_web_content>` prompt-injection isolation.
- **Safe Browser Profile Migration & DPAPI Encrypted Vault:** 1-click read-only **Bookmarks & Browsing History** import from Chrome, Edge, Brave, and Firefox, plus a safe 2-step **Passwords CSV** importer encrypted locally with Windows DPAPI + AES/Fernet (with automatic secure source-file shredding and toolbar autofill—passwords are never exposed to LLM prompts).

### 5. 1-Click Free Google Colab GPU Brain (Model-Agnostic Hugging Face GGUF) *(New in v2.5)*
- **Zero Local GPU Required:** Run fast **Tesla T4 (15 GB)** or **NVIDIA L4 (24 GB)** inference directly from **Settings → `LLM Connections (6)` → `Google Colab GPU`** — even on older laptops/CPUs with zero Ollama models installed locally.
- **100% Model-Agnostic Hugging Face Discovery:** Pre-configured out of the box with `netizen4-bit/Chat-bit-1.7B-Quant`, while letting any user auto-discover models from **any Hugging Face author** or paste **any public Hugging Face GGUF repo ID** (with automatic `.gguf` file sizes and T4 15 GB VRAM fit badges).
- **Zero-LLM Pure-Python Launcher & Self-Healing Auto-Sync:** Clicking **`▶ Launch & Connect Colab GPU`** opens [`colab/ALP_Colab_Brain.ipynb`](colab/ALP_Colab_Brain.ipynb) right inside ALP's built-in browser, pauses cleanly if Google asks for Sign-In or CAPTCHA, auto-starts Ollama CUDA + a **token-protected Gradio FRP HTTPS tunnel (`*.gradio.live`)** with GPU VRAM pre-warm, and auto-connects ALP. Supports **1-click Hot-Swap Model** without restarting Colab and automatic URL self-healing if you manually re-run Colab.
- **Size-Aware Prompt Engine:** Small models (`1B`–`4B`) automatically receive ALP's compact ~500-token tool prompt + `/no_think` + repetition-loop circuit breaker; larger models (`7B+`) automatically receive the full rich reasoning prompt.

### 6. Local Knowledge, Bulletproof MCP & DLL-Free Auto-Updater
- Native, in-memory text extraction for `.pdf`, `.docx`, `.txt`, `.csv`, and `.md` documents directly into your local AI workspace without external cloud parsers.
- **Self-Healing MCP Connections & Clean Reinstalls:** UTF-8 safe pipes, 240-second heavy scraping timeout, instant Red Stop stream abort, targeted single-server schema refresh, and clean read-only `.git` directory cleanup on remove/reinstall.
- **Industry-Standard Auto-Updater:** Download integrity & PE header verification, PyInstaller `_MEI` PATH scrubbing, PID exit wait loop, and clean environment relaunch with zero DLL conflicts.

---

## 📦 Installation Guide

ALP Terminal is distributed as pre-compiled standalone installers. No Python environment, Git installation, or setup scripts are needed.

### 🐍 Option 1: Run from Python Source (Developers & Linux/Mac/Win)

```bash
git clone https://github.com/netizen4-bit2/alpai.git
cd alpai
pip install -r requirements.txt
python alp.py        # Desktop GUI
python alp.py --tui  # Terminal UI (oterm-style TUI for WSL / SSH / Linux)
```

---

### 📦 Option 2: Pre-Compiled Industry-Standard Installers (v2.5)

### Windows (`.exe` Setup Wizard)
1. Download **[`ALP_Setup_Win64.exe`](https://github.com/netizen4-bit2/alpai/releases/download/v2.5/ALP_Setup_Win64.exe)** from **[Release v2.5](https://github.com/netizen4-bit2/alpai/releases/tag/v2.5)**.
2. Run the Inno Setup wizard to complete installation (Desktop and Start Menu shortcuts with the Turkuaz Runic `𐰀` icon are created automatically).
3. *(Optional for Local AI)* Ensure [Ollama](https://ollama.com/) is running either on Windows or inside WSL (`ollama serve`), or use **Settings → `LLM Connections (6)` → `Google Colab GPU`** for free cloud T4/L4 GPU inference with zero local setup.

### macOS (`.dmg` Drag-and-Drop)
1. Download **[`ALP_Mac_Installer.dmg`](https://github.com/netizen4-bit2/alpai/releases/download/v2.5/ALP_Mac_Installer.dmg)** from **[Release v2.5](https://github.com/netizen4-bit2/alpai/releases/tag/v2.5)**.
2. Open the disk image and drag **ALP Terminal** (`ALP_Terminal_Mac.app`) into your `/Applications` directory.
3. **First-Time Launch (Apple Gatekeeper Verification):**
   Because ALP Terminal is distributed directly without Apple's commercial developer fee certificate, macOS Gatekeeper may show a warning on first launch: *"ALP_Terminal_Mac can't be opened because Apple cannot check it for malicious software"*. You only need to approve it **once** using any of the following methods:
   - **Method 1 (Recommended - 2 Clicks):** Open your `/Applications` folder in Finder. **Right-click (or Control-click)** on `ALP_Terminal_Mac` and select **Open**. In the confirmation dialog, click **Open**.
   - **Method 2 (System Settings):** If you attempted to launch and saw the warning dialog, go to **Apple Menu  > System Settings > Privacy & Security**. Scroll down to the *Security* section where it notes *"ALP_Terminal_Mac was blocked"*, and click **Open Anyway**.
   - **Method 3 (Terminal One-Liner):** Remove the browser quarantine attribute directly via Terminal:
     ```bash
     xattr -cr /Applications/ALP_Terminal_Mac.app
     ```
   *After this initial approval, ALP Terminal opens normally on every subsequent launch.*

### Ubuntu / Debian Linux Desktop GUI (`.deb` Package — `alp-gui`)
Provides the **exact same desktop GUI interface** as Windows and macOS (native GTK/WebKit2GTK rendering, application launcher icon, plus the `alp` terminal TUI):
1. Download **[`ALP_Terminal_Ubuntu_GUI.deb`](https://github.com/netizen4-bit2/alpai/releases/download/v2.5/ALP_Terminal_Ubuntu_GUI.deb)** from **[Release v2.5](https://github.com/netizen4-bit2/alpai/releases/tag/v2.5)**.
2. Install with `apt` (automatically resolves GTK/WebKit2GTK libraries):
   ```bash
   sudo apt update
   sudo apt install ./ALP_Terminal_Ubuntu_GUI.deb
   ```
3. Launch **ALP Terminal** from your Ubuntu Applications menu, or from any terminal:
   ```bash
   alp-gui   # Launches full Desktop GUI
   alp       # Launches oterm-style Terminal UI
   ```

### WSL, Linux Virtual Machines & Headless Servers (`.deb` Package — `alp` TUI)
A lightweight, `oterm`-style interactive terminal interface (**no pywebview, no GTK, no X11/Wayland required**) with **100% of ALP's capabilities**: all 5 LLM brains (native WSL Ollama, Gemini, Groq, OpenRouter, Custom API), Lazy-Start FastMCP tools & 1-click installer, Domain Skills (`SKILL.md`), 4-Pillar Quant Engine, Safety Gate (`Ask First` / `Turbo` / `Full Run`), and local file attachments (`.pdf`, `.docx`, `.csv`).
1. Inside your **WSL (Ubuntu/Debian)** or Linux VM terminal, download and install **[`ALP_Terminal_WSL_CLI.deb`](https://github.com/netizen4-bit2/alpai/releases/download/v2.5/ALP_Terminal_WSL_CLI.deb)**:
   ```bash
   wget https://github.com/netizen4-bit2/alpai/releases/download/v2.5/ALP_Terminal_WSL_CLI.deb
   sudo apt install ./ALP_Terminal_WSL_CLI.deb
   ```
2. Launch ALP directly inside your WSL or SSH terminal:
   ```bash
   alp
   ```
3. **Quick TUI Shortcuts & Slash Commands:**
   - `Ctrl+M` / `/model` — Switch between local WSL Ollama models & cloud APIs
   - `Ctrl+G` / `/mode` — Change Safety Gate (`ask_first`, `turbo`, `full_run`)
   - `Ctrl+S` / `/settings` — Configure 5 LLM API keys, 1-Click FastMCP Installer & Skills Manager
   - `Ctrl+T` / `/tools` — Inspect & toggle registered MCP tools
   - `Ctrl+K` / `/skills` — Inspect & toggle `SKILL.md` playbooks
   - `Ctrl+A` / `/attach <path>` — Attach local PDF/DOCX/CSV/code files
   - `Ctrl+B` — Toggle Conversations sidebar • `Ctrl+N` — New chat • `Ctrl+X` — Stop generation • `Ctrl+Q` — Quit
   - All config, conversations, MCP servers, and skills are stored locally in `~/.alp_terminal/`.

---

## 🔑 Supported LLMs & BYOK Provider Setup (Local + Cloud API Keys)

ALP Terminal runs **local Ollama models** 100% offline and connects seamlessly to **OpenAI-compatible APIs** and frontier cloud LLMs using **BYOK (Bring Your Own Key)**:

| Provider | Mode / Protocol | API Key Portal | Format / Prefix |
| :--- | :--- | :--- | :--- |
| **Ollama (Local LLMs)** | 100% Offline (`localhost:11434` / WSL) | [ollama.com](https://ollama.com/) | No key required |
| **Google Colab GPU (Free T4 / L4)** | Model-Agnostic Hugging Face GGUF via Gradio FRP Tunnel | [ALP Colab Notebook](colab/ALP_Colab_Brain.ipynb) | Auto-generated 1-time secret token |
| **Google AI Studio (Gemini)** | Cloud API (Free-tier Auto Rotation) | [Google AI Studio API Keys](https://aistudio.google.com/app/apikey) | `AIzaSy...` |
| **DeepSeek** | OpenAI-Compatible API | [DeepSeek Platform](https://platform.deepseek.com/) | `sk-...` |
| **Groq (GroqCloud)** | OpenAI-Compatible (200+ tok/s) | [Groq Console Keys](https://console.groq.com/keys) | `gsk_...` |
| **OpenRouter** | OpenAI-Compatible (100+ Models: Claude, GPT, Llama) | [OpenRouter Keys](https://openrouter.ai/keys) | `sk-or-...` |

### Installing API Keys in ALP:
1. Open ALP Terminal and click the **Settings (Gear Icon ⚙️)** in the top header.
2. In the **🤖 LLM Connections** tab, enable the checkbox for your provider (**Google Gemini**, **GroqCloud**, or **OpenRouter**).
3. Paste your API key into the corresponding **API Key** input field.
4. Select your preferred model or keep the default **⚡ Auto Rotation**.
5. Click **Connect / Verify** to test the connection and save your configuration.

---

## 🔌 Connecting MCP Servers

Transform any Model Context Protocol repository into an active agent capability in under 10 seconds:

```mermaid
flowchart LR
    A["Paste GitHub Repo URL / Command"] --> B["ALP Auto-Installer & Path Resolver"]
    B --> C["JSON-RPC stdio Handshake (45s Timeout)"]
    C --> D["Active Tool Catalog Registration"]
```

1. Click the **Settings (Gear Icon)** in the top header.
2. Navigate to the **Active MCP Servers** tab.
3. In the **1-Click FastMCP Auto-Installer** box, paste any supported source:

### Verified MCP Tools Ready for ALP

| Domain | Repository / Command | Description |
| :--- | :--- | :--- |
| **Academic Research** | `https://github.com/netizen4-bit2/scholardirect-mcp` | Automated literature search, bibliometric gap analysis, and APA-7 formatting. |
| **B2B Lead Hunting** | `https://github.com/netizen4-bit2/leaddirect-mcp` | DuckDuckGo dorking, domain MX recon, and zero-bounce SMTP verification. |
| **Job Market Intelligence** | `https://github.com/netizen4-bit2/jobsdirect-mcp` | 4-Tier ATS job-fit evaluation, resume tailoring, and interview prep. |
| **Web Content Scraping** | `uvx mcp-server-fetch` | Official MCP HTML-to-Markdown web page content extractor. |
| **Time & Timezones** | `uvx mcp-server-time` | Official IANA timezone conversion and system time tools. |

---

## ☕ Support the Project

ALP Terminal is an independently developed, sovereign tool designed for users who value local control, privacy, and deterministic agentic execution. 

If ALP saves you time, accelerates your research, or powers your confidential business operations, consider supporting ongoing development:

<p align="center">
  <a href="https://opencollective.com/alpai">
    <img src="https://img.shields.io/badge/Open_Collective-Donate_on_Open_Collective-3385FF?style=for-the-badge&logo=open-collective&logoColor=white" alt="Support on Open Collective"/>
  </a>
  &nbsp;&nbsp;
  <a href="https://www.patreon.com/netizen4_bit">
    <img src="https://img.shields.io/badge/Patreon-Support_on_Patreon-F96854?style=for-the-badge&logo=patreon&logoColor=white" alt="Support on Patreon"/>
  </a>
</p>

* 🌐 **Back on Open Collective:** [opencollective.com/alpai](https://opencollective.com/alpai)
* 📄 **Sponsorship Page:** [netizen4-bit2.github.io/alpai/sponsor.html](https://netizen4-bit2.github.io/alpai/sponsor.html)
* 💖 **Support Open Development on Patreon:** [patreon.com/netizen4_bit](https://www.patreon.com/netizen4_bit)
* 💼 **Professional & Enterprise Inquiries:** [LinkedIn (Nihat Kasim)](https://www.linkedin.com/in/nihatkasim)

Your support helps fund continuous testing across Windows/macOS environments, model context optimization, and the expansion of the FastMCP ecosystem.

---

## 💬 Community, Contributing & Documentation

Contributions, bug reports, new MCP server integrations, and reusable `SKILL.md` Agent Skills are welcome!
* 🐛 **Issues & Feature Requests:** [Open an Issue](https://github.com/netizen4-bit2/alpai/issues)
* 🔀 **Pull Requests:** Fork the repo, test locally with `python alp.py`, and submit a PR.

---

## 📄 License

ALP Terminal is distributed under the **Apache License 2.0**. See the [LICENSE](https://github.com/netizen4-bit2/alpai/blob/main/LICENSE) file for details.

Copyright © 2026 [netizen4-bit2](https://github.com/netizen4-bit2). All rights reserved.
