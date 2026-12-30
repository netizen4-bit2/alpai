# ALP Terminal

**English** | [Türkçe](README.tr.md)

An independent, open-source agentic desktop application and FastMCP client for Windows, macOS, Ubuntu Linux, and WSL. Run local Ollama models, optional Google Colab GPU (Hugging Face GGUF), or bring-your-own-key APIs with zero telemetry.

Website: [netizen4-bit2.github.io/alpai](https://netizen4-bit2.github.io/alpai/) · Latest Release: [v2.5](https://github.com/netizen4-bit2/alpai/releases/tag/v2.5) · License: [Apache 2.0](LICENSE)

---

## Why ALP Exists

We are entering an era where agentic applications are replacing standalone apps—and increasingly, parts of the operating system itself. Daily work is converging into a single agentic workspace.

The problem is who controls that workspace. Today's mainstream agentic platforms are built by large technology companies, operating under their rules and observation, leaving little room for independence or privacy. At the same time, most third-party alternatives are difficult to set up or not secure enough for real work.

**ALP (Agentic Local Processing) is an independent, open-source agentic desktop application built around privacy and user liberty.** It runs locally on your machine, connects to local or bring-your-own-key models, and keeps your tools, files, and workflows under your own control.

---

## Core Capabilities (v2.5)

- **Zero Telemetry:** Conversations, API keys, and tool schemas stay on your local disk (`~/.alp_terminal`). No accounts, no analytics, no remote logging.
- **Built-in Chromium Browser and Per-Tab AI Shield:** Multi-tab Chromium pane alongside the terminal. Per-tab `AI Shield` locks sensitive tabs (email, banking, logins) from agent access while allowing Playwright and Crawl4AI automation on permitted tabs.
- **Local Models, Colab GPU, and BYOK APIs:** Run offline with Ollama (native or WSL), connect public Hugging Face GGUF models on Google Colab T4/L4 GPU via a token-protected tunnel, or use your own keys for Google Gemini, DeepSeek, GroqCloud, and OpenRouter.
- **Built-in FastMCP Client:** Add MCP servers from a GitHub repository URL, `uvx`, or `npx` without manual JSON editing.
- **Lazy-Start MCP Pool:** Tool schemas are cached locally (`mcp_schema_cache.json`). Background processes start only when invoked and are capped at 5 active servers via LRU eviction.
- **Dynamic Tool and Skill Filtering:** Matches `SKILL.md` playbooks and MCP tools to the current task to reduce context bloat.
- **Local Document Parsing:** Extracts text from `.pdf`, `.docx`, `.csv`, `.txt`, and `.md` files in local memory.
- **Native Desktop GUI and Headless CLI:** Pre-built packages for Windows, macOS, Ubuntu/Debian Desktop (`alp-gui`), and headless WSL/Linux servers (`alp`).

---

## Comparison

| Aspect | Proprietary Cloud Agents | ALP Terminal v2.5 |
| :--- | :--- | :--- |
| Privacy and telemetry | Vendor logging and platform rules | Zero telemetry; local JSON storage |
| Model independence | Tied to one provider or subscription | Local Ollama + Colab GPU + BYOK APIs |
| Browser automation | External extensions or cloud browsers | Built-in Chromium + Per-Tab AI Shield + Playwright |
| MCP configuration | Manual JSON editing and restarts | Built-in installer (GitHub, `uvx`, `npx`) |
| Idle resource usage | Persistent background processes | Lazy-start pool (max 5 active servers) |
| Platforms | Often restricted to desktop or web | Windows, macOS, Ubuntu GUI (`.deb`), WSL CLI (`.deb`) |

---

## Installation

### Pre-Built Packages (v2.5)

- **Windows (64-bit):** Download [`ALP_Setup_Win64.exe`](https://github.com/netizen4-bit2/alpai/releases/download/v2.5/ALP_Setup_Win64.exe) and run the setup wizard.
- **macOS:** Download [`ALP_Mac_Installer.dmg`](https://github.com/netizen4-bit2/alpai/releases/download/v2.5/ALP_Mac_Installer.dmg) and drag `ALP_Terminal_Mac.app` to `/Applications`. On first launch, right-click and choose **Open**, or run:
  ```bash
  xattr -cr /Applications/ALP_Terminal_Mac.app
  ```
- **Ubuntu / Debian Desktop GUI (`.deb`):**
  ```bash
  wget https://github.com/netizen4-bit2/alpai/releases/download/v2.5/ALP_Terminal_Ubuntu_GUI.deb
  sudo apt install ./ALP_Terminal_Ubuntu_GUI.deb
  alp-gui
  ```
- **WSL / Linux Server CLI (`.deb`):**
  ```bash
  wget https://github.com/netizen4-bit2/alpai/releases/download/v2.5/ALP_Terminal_WSL_CLI.deb
  sudo apt install ./ALP_Terminal_WSL_CLI.deb
  alp
  ```

### Run From Source (Windows, macOS, Linux)

```bash
git clone https://github.com/netizen4-bit2/alpai.git
cd alpai
pip install -r requirements.txt
python alp.py
```

---

## Supported Models

| Provider | Mode | Key Portal |
| :--- | :--- | :--- |
| **Ollama** | Offline local (`localhost:11434` / WSL) | [ollama.com](https://ollama.com/) (no key required) |
| **Google Colab GPU** | Remote T4 / L4 GPU (any public Hugging Face GGUF) | Built-in `colab/ALP_Colab_Brain.ipynb` |
| **Google Gemini** | Cloud API / key rotation | [aistudio.google.com/app/apikey](https://aistudio.google.com/app/apikey) |
| **DeepSeek** | OpenAI-compatible API | [platform.deepseek.com](https://platform.deepseek.com/) |
| **GroqCloud** | OpenAI-compatible API | [console.groq.com/keys](https://console.groq.com/keys) |
| **OpenRouter** | Multi-model OpenAI-compatible API | [openrouter.ai/keys](https://openrouter.ai/keys) |

---

## Compatible MCP Tools

Open **Settings > Active MCP Servers** in ALP Terminal and paste any repository URL or package command:

| Domain | Source | Purpose |
| :--- | :--- | :--- |
| B2B & OSINT | `https://github.com/netizen4-bit2/leaddirect-mcp` | Local distributor discovery, domain MX checks, and SMTP verification. |
| Academic Research | `https://github.com/netizen4-bit2/scholardirect-mcp` | Peer-reviewed search (OpenAlex, Crossref, DergiPark, TR Dizin) and APA-7 formatting. |
| Career & ATS | `https://github.com/netizen4-bit2/jobsdirect-mcp` | Direct-ATS job search, 4-tier fit scoring, and truthful `.docx` resume tailoring. |
| Web Fetch | `uvx mcp-server-fetch` | HTML-to-Markdown web page extraction. |
| Time | `uvx mcp-server-time` | IANA timezone and system time utilities. |

---

## Support and License

ALP Terminal is licensed under the [Apache License 2.0](LICENSE) and maintained independently.

- Open Collective: [opencollective.com/alpai](https://opencollective.com/alpai)
- Patreon: [patreon.com/netizen4_bit](https://www.patreon.com/netizen4_bit)
- Sponsorship Details: [netizen4-bit2.github.io/alpai/sponsor.html](https://netizen4-bit2.github.io/alpai/sponsor.html)
- Contact: [LinkedIn](https://www.linkedin.com/in/nihatkasim)
