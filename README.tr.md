# ALP Terminal

[English](README.md) | **Türkçe**

Windows, macOS, Ubuntu Linux ve WSL için bağımsız, açık kaynaklı yerel ajan masaüstü uygulaması ve FastMCP istemcisi. Yerel Ollama modellerini, isteğe bağlı Google Colab GPU (Hugging Face GGUF) veya kendi API anahtarlarınızı sıfır telemetri ile çalıştırın.

Web Sitesi: [netizen4-bit2.github.io/alpai](https://netizen4-bit2.github.io/alpai/) · Güncel Sürüm: [v2.5](https://github.com/netizen4-bit2/alpai/releases/tag/v2.5) · Lisans: [Apache 2.0](LICENSE)

---

## ALP Neden Var

Ajan tabanlı uygulamaların tekil programların ve giderek işletim sistemlerinin yerini aldığı bir döneme giriyoruz. Günlük iş akışlarının tamamı tek bir çalışma alanında birleşiyor.

Asıl sorun bu çalışma alanını kimin kontrol ettiği. Bugün yaygın kullanılan ajan uygulamaları büyük teknoloji şirketleri tarafından, onların kuralları ve gözetimi altında sunuluyor; kullanıcıya bağımsızlık ve gizlilik için alan bırakmıyor. Mevcut üçüncü parti alternatiflerin çoğu ise kurulumu zor veya günlük kullanım için yeterince güvenli değil.

**ALP (Agentic Local Processing), gizlilik ve kullanıcı özgürlüğünü merkeze alan tamamen bağımsız, açık kaynaklı bir ajan masaüstü uygulamasıdır.** Kendi bilgisayarınızda yerel olarak çalışır; yerel veya kendi API anahtarınızla bağladığınız modellerle araçlarınızı, dosyalarınızı ve iş akışlarınızı yalnızca sizin kontrolünüzde tutar.

---

## Temel Yetenekler (v2.5)

- **Sıfır Telemetri:** Sohbetler, API anahtarları ve araç şemaları yerel diskinizde (`~/.alp_terminal`) saklanır. Hesap, analiz veya uzak kayıt yoktur.
- **Dahili Chromium Tarayıcı ve Sekme Bazlı AI Shield:** Terminalin yanında çok sekmeli Chromium penceresi bulunur. Sekme bazlı `AI Shield` hassas sekmeleri (e-posta, bankacılık, oturumlar) ajandan gizler; izin verdiğiniz sekmelerde Playwright ve Crawl4AI otomasyonu çalışır.
- **Yerel Modeller, Colab GPU ve BYOK API:** Ollama (yerel veya WSL) ile çevrimdışı çalışın, herkese açık Hugging Face GGUF modellerini anahtar korumalı tünel üzerinden Google Colab T4/L4 GPU ile çalıştırın veya Google Gemini, DeepSeek, GroqCloud ve OpenRouter için kendi anahtarlarınızı bağlayın.
- **Dahili FastMCP İstemcisi:** Elle JSON düzenlemeden GitHub depo adresi, `uvx` veya `npx` ile MCP sunucuları ekleyin.
- **İhtiyaç Anında Çalışan MCP Havuzu:** Araç şemaları yerelde önbelleğe alınır (`mcp_schema_cache.json`). Arka plan süreçleri yalnızca çağrıldığında başlar ve LRU yönetimiyle en fazla 5 aktif sunucuyla sınırlandırılır.
- **Dinamik Araç ve Beceri Filtreleme:** Bağlam şişmesini önlemek için yalnızca mevcut görevle ilgili `SKILL.md` dosyalarını ve MCP araçlarını yükler.
- **Yerel Belge Okuma:** `.pdf`, `.docx`, `.csv`, `.txt` ve `.md` dosyalarını harici servislere göndermeden yerel bellekte işler.
- **Masaüstü GUI ve Başsız CLI:** Windows, macOS, Ubuntu/Debian Masaüstü (`alp-gui`) ve WSL/Linux sunucuları (`alp`) için hazır kurulum paketleri.

---

## Karşılaştırma

| Ölçüt | Kapalı Bulut Ajanları | ALP Terminal v2.5 |
| :--- | :--- | :--- |
| Gizlilik ve telemetri | Sağlayıcı kayıtları ve platform kuralları | Sıfır telemetri; yerel JSON depolama |
| Model bağımsızlığı | Tek sağlayıcıya veya aboneliğe bağlı | Yerel Ollama + Colab GPU + BYOK API |
| Tarayıcı otomasyonu | Harici eklentiler veya bulut tarayıcılar | Dahili Chromium + AI Shield + Playwright |
| MCP yapılandırması | Elle JSON düzenleme ve yeniden başlatma | Dahili kurucu (GitHub, `uvx`, `npx`) |
| Boşta kaynak kullanımı | Sürekli çalışan arka plan süreçleri | İhtiyaç anında havuz (maks. 5 aktif sunucu) |
| Platformlar | Genellikle tek masaüstü veya web ile sınırlı | Windows, macOS, Ubuntu GUI (`.deb`), WSL CLI (`.deb`) |

---

## Kurulum

### Hazır Paketler (v2.5)

- **Windows (64-bit):** [`ALP_Setup_Win64.exe`](https://github.com/netizen4-bit2/alpai/releases/download/v2.5/ALP_Setup_Win64.exe) dosyasını indirip kurulum sihirbazını çalıştırın.
- **macOS:** [`ALP_Mac_Installer.dmg`](https://github.com/netizen4-bit2/alpai/releases/download/v2.5/ALP_Mac_Installer.dmg) dosyasını indirip `ALP_Terminal_Mac.app` uygulamasını `/Applications` klasörüne sürükleyin. İlk açılışta sağ tıklayıp **Aç** seçin veya şu komutu çalıştırın:
  ```bash
  xattr -cr /Applications/ALP_Terminal_Mac.app
  ```
- **Ubuntu / Debian Masaüstü GUI (`.deb`):**
  ```bash
  wget https://github.com/netizen4-bit2/alpai/releases/download/v2.5/ALP_Terminal_Ubuntu_GUI.deb
  sudo apt install ./ALP_Terminal_Ubuntu_GUI.deb
  alp-gui
  ```
- **WSL / Linux Sunucu CLI (`.deb`):**
  ```bash
  wget https://github.com/netizen4-bit2/alpai/releases/download/v2.5/ALP_Terminal_WSL_CLI.deb
  sudo apt install ./ALP_Terminal_WSL_CLI.deb
  alp
  ```

### Kaynak Kodundan Çalıştırma (Windows, macOS, Linux)

```bash
git clone https://github.com/netizen4-bit2/alpai.git
cd alpai
pip install -r requirements.txt
python alp.py
```

---

## Desteklenen Modeller

| Sağlayıcı | Mod | Anahtar Portalı |
| :--- | :--- | :--- |
| **Ollama** | Çevrimdışı yerel (`localhost:11434` / WSL) | [ollama.com](https://ollama.com/) (anahtar gerekmez) |
| **Google Colab GPU** | Uzak T4 / L4 GPU (herkese açık Hugging Face GGUF) | Dahili `colab/ALP_Colab_Brain.ipynb` |
| **Google Gemini** | Bulut API / anahtar rotasyonu | [aistudio.google.com/app/apikey](https://aistudio.google.com/app/apikey) |
| **DeepSeek** | OpenAI uyumlu API | [platform.deepseek.com](https://platform.deepseek.com/) |
| **GroqCloud** | OpenAI uyumlu API | [console.groq.com/keys](https://console.groq.com/keys) |
| **OpenRouter** | Çoklu model OpenAI uyumlu API | [openrouter.ai/keys](https://openrouter.ai/keys) |

---

## Uyumlu MCP Araçları

ALP Terminal içinde **Ayarlar > Aktif MCP Sunucuları** bölümünü açıp aşağıdaki depo adreslerinden veya komutlardan birini yapıştırın:

| Alan | Kaynak | Amaç |
| :--- | :--- | :--- |
| B2B ve OSINT | `https://github.com/netizen4-bit2/leaddirect-mcp` | Yerel distribütör keşfi, alan adı MX kontrolü ve SMTP doğrulama. |
| Akademik Araştırma | `https://github.com/netizen4-bit2/scholardirect-mcp` | Hakemli literatür taraması (OpenAlex, Crossref, DergiPark, TR Dizin) ve APA-7 formatlama. |
| Kariyer ve ATS | `https://github.com/netizen4-bit2/jobsdirect-mcp` | Doğrudan ATS iş araması, 4 aşamalı uyum puanlaması ve dürüst `.docx` CV uyarlama. |
| Web Çekme | `uvx mcp-server-fetch` | Web sayfalarını HTML'den Markdown'a dönüştürme. |
| Saat | `uvx mcp-server-time` | IANA saat dilimi ve sistem saati araçları. |

---

## Destek ve Lisans

ALP Terminal, [Apache Lisansı 2.0](LICENSE) ile dağıtılmakta ve bağımsız olarak sürdürülmektedir.

- Open Collective: [opencollective.com/alpai](https://opencollective.com/alpai)
- Patreon: [patreon.com/netizen4_bit](https://www.patreon.com/netizen4_bit)
- Sponsorluk Detayları: [netizen4-bit2.github.io/alpai/sponsor.html](https://netizen4-bit2.github.io/alpai/sponsor.html)
- İletişim: [LinkedIn](https://www.linkedin.com/in/nihatkasim)
