# ALP (Agentic Local Processing) Terminal

<p align="center">
  <strong>Açık Kaynaklı Bağımsız Yapay Zeka Ajanı Masaüstü Uygulaması, Dahili Chromium Tarayıcı (Playwright + Crawl4AI), Ücretsiz Google Colab GPU Motoru ve FastMCP İstemcisi — Windows, macOS, Linux ve WSL İçin Sıfır Telemetrili Yerel Ollama, Colab T4/L4 GPU ve Otomasyon Terminali.</strong>
</p>

<p align="center">
  <a href="README.md"><b>English 🇬🇧</b></a> • <b>Türkçe 🇹🇷</b>
</p>

<p align="center">
  <a href="https://netizen4-bit2.github.io/alpai/"><img src="https://img.shields.io/badge/Web_Sitesi-Canl%C4%B1_Sayfa-16A34A?style=for-the-badge&logo=google-chrome&logoColor=white" alt="Web Sitesi"></a>
  <a href="https://github.com/netizen4-bit2/alpai/releases"><img src="https://img.shields.io/badge/S%C3%BCr%C3%BCm-v2.5-18181B.svg?style=for-the-badge" alt="Sürüm"></a>
  <a href="https://github.com/netizen4-bit2/alpai/blob/main/LICENSE"><img src="https://img.shields.io/badge/Lisans-Apache_2.0-blue.svg?style=for-the-badge" alt="Lisans"></a>
  <a href="https://opencollective.com/alpai"><img src="https://img.shields.io/badge/Open_Collective-Destekle-3385FF?style=for-the-badge&logo=open-collective&logoColor=white" alt="Open Collective"></a>
  <a href="https://www.patreon.com/netizen4_bit"><img src="https://img.shields.io/badge/Patreon-Destek-F96854?style=for-the-badge&logo=patreon&logoColor=white" alt="Patreon"></a>
  <a href="https://www.linkedin.com/in/nihatkasim"><img src="https://img.shields.io/badge/LinkedIn-Ba%C4%9Flant%C4%B1-0A66C2?style=for-the-badge&logo=linkedin&logoColor=white" alt="LinkedIn"></a>
</p>

<p align="center">
  <a href="#-neden-alp-terminal-yerel-kontrol-ve-gizlilik">Neden ALP?</a> •
  <a href="#-mimari-karşılaştırma">Karşılaştırma</a> •
  <a href="#-temel-özellikler">Temel Özellikler</a> •
  <a href="#-kurulum-rehberi">Kurulum</a> •
  <a href="#-desteklenen-modeller-ve-byok-sağlayıcı-kurulumu-yerel--bulut-api-anahtarları">Modeller ve Kurulum</a> •
  <a href="#-mcp-sunucularını-bağlama">MCP Araçlarını Bağlama</a> •
  <a href="#-projeye-destek-olun">Destek</a> •
  <a href="#-lisans">Lisans</a>
</p>

---

## Güncel Sürümü İndir

🔗 **[En son Windows, macOS, Ubuntu Linux GUI ve WSL Terminal kurulum dosyalarını indirin (v2.5)](https://github.com/netizen4-bit2/alpai/releases/tag/v2.5)**

---

## ⚡ Neden ALP Terminal? (Yerel Kontrol ve Gizlilik)

Mevcut otonom ajan platformlarının çoğu (Hermes, OpenClaw vb.) kullanıcıları ağır Docker konteynerlerine, zorunlu veri takibine (telemetri), bulut hesaplarına ve dosyaları harici sunucularda işlemeye yönlendirir. Gizlilik gerektiren iş süreçleri, şirket içi veriler ve OSINT araştırmaları için bu durum güvenlik riski oluşturur.

**ALP (Agentic Local Processing) Terminal**, **açık kaynaklı, kendi cihazınızda barındırılan (self-hosted) bir yapay zeka ajanı masaüstü uygulaması** ve gizlilik odaklı **ChatGPT & Claude Desktop alternatifi** olarak net bir yaklaşımla geliştirilmiştir: **Sıfır kurulum karmaşası. Sıfır telemetri. Tam yerel kontrol.**

- **Çapraz Platform Hafif Masaüstü Uygulaması (< 25 MB):** **Windows, macOS ve Linux** desteği — Docker servisine, Node.js bağımlılığına veya arka plan yüküne ihtiyaç duymaz.
- **İşletim Sistemine Uygun Yerel Arayüz:** `pywebview` altyapısı ile Windows üzerinde Microsoft Edge WebView2, macOS üzerinde WebKit kullanarak donanım hızlandırmalı sade bir arayüz sunar.
- **%100 Çevrimdışı Yerel Modeller & BYOK Bulut:** WSL veya yerel Ollama modelleriyle tamamen çevrimdışı çalışın; ya da **OpenAI uyumlu API**, Google Gemini, DeepSeek, Groq ve OpenRouter üzerinde kendi anahtarınızı (**BYOK**) kullanın.
- **Evrensel FastMCP & Yapay Zeka Otomasyonu:** Model Context Protocol (MCP) araçlarını GitHub bağlantısı veya paket çalıştırıcılar (`uvx`, `npx`) üzerinden tek tıkla bağlayarak otonom iş akışları çalıştırın.

---

## 📊 Mimari Karşılaştırma

### 🏆 Claude Desktop, ChatGPT ve Bulut Ajanlarına Karşı Açık Kaynak Alternatif

* **Çoklu Model ve OpenAI Uyumlu (Claude Desktop & ChatGPT Alternatifi):** Claude Desktop yalnızca Anthropic modelleri ile sınırlıdır ve elle karmaşık JSON yapılandırması gerektirir. ALP Terminal; **yerel Ollama modelleri** (%100 çevrimdışı) ve **BYOK / OpenAI uyumlu bulut sağlayıcılarını** (**Google Gemini, DeepSeek, Groq, OpenRouter**) destekleyen açık kaynaklı bir masaüstü uygulamasıdır ve arayüz içi **Tek Tıkla FastMCP Otomatik Yükleyici** sunar.
* **Sıfır Telemetri, Self-Hosted ve Tam Gizlilik:** İstemlerinizi ve komutlarınızı uzak sunucularda kaydeden bulut ajanlarının (Hermes, OpenClaw) aksine ALP tamamen bağımsızdır; anahtarlarınız, geçmişiniz ve yerel belgeleriniz yalnızca kendi bilgisayarınızda tutulur.
* **Hafif ve Yerel (< 25 MB):** Docker gerektirmez, 500 MB'lık hantal Electron uygulamalarının getirdiği gecikmeleri ortadan kaldırır.

| Kriter | Bulut Tabanlı Ajanlar (Hermes, OpenClaw vb.) | ALP Terminal |
| :--- | :--- | :--- |
| **Telemetri ve Takip** | ❌ İstemler (prompt) ve kullanıcı hareketleri kaydedilir | ✅ **Sıfır telemetri.** Tamamen gizli, izole ortama uygun. |
| **Sistem Yükü** | ❌ Ağır Docker imajları / 500 MB+ Electron uygulamaları | ✅ **Hafif kurulum dosyası (< 25 MB)** |
| **Kurulum Modeli** | ❌ docker-compose, port yönlendirme, karmaşık ayarlar | ✅ **Standart kurulum paketleri (`.exe`, `.dmg`, Ubuntu `.deb`, WSL `.deb`)** |
| **Araç Protokolü** | ⚠️ Özel kütüphaneler veya kısıtlı ortamlar | ✅ **Evrensel Model Context Protocol (FastMCP)** |
| **Yerel Model Performansı** | ⚠️ Uzun sohbet geçmişinde CPU kilitlenmesi | ✅ **Ollama / WSL için kayan bağlam penceresi optimizasyonu** |
| **Dosya Entegrasyonu** | ❌ Konteyner içine dosya bağlama (mount) zorluğu | ✅ **Doğrudan yerel belge işleme (.pdf, .docx, .csv, .txt)** |
| **Veri Depolama** | ❌ Bulut veritabanları | ✅ **Kullanıcı dizininde yerel JSON formatında depolama (`~/.alp_terminal`)** |

---

## 🧠 Ölçeklenebilir Yürütüm Mimarisi: Lazy-Start & Dinamik Filtreleme

Sisteme bağlanan MCP sunucusu ve araç sayısı onlarca veya yüzlerceye (150–200+ araç) ulaştığında, geleneksel yapay zeka ajanları aşırı bellek tüketimi ve bağlam penceresi şişmesi nedeniyle kilitlenir. ALP Terminal, bu sorunu üç aşamalı optimize bir yürütüm mimarisiyle çözer:

```mermaid
flowchart TD
    UserQuery(["Kullanıcı Görevi / İstemi"]) --> DynamicFilter["Dinamik Görev Filtresi (Sıfır Bağlam Şişmesi)"]
    
    subgraph S1 ["1. Yürütüm Öncesi Filtreleme Katmanı"]
        DynamicFilter --> FilterSkills["filter_skills_for_task<br/>(SKILL.md indeksini tarar)"]
        DynamicFilter --> FilterTools["filter_tools_for_task<br/>(Anahtar kelime eşleme ve rota)"]
        FilterSkills --> ActiveSkills["Aktif İlgili Yetenekler"]
        FilterTools --> ActiveSchema["Önbelleğe Alınmış Araç Şemaları<br/>(Çevrimdışı mcp_schema_cache.json)"]
    end

    ActiveSkills --> PromptBuilder["Optimize İstem & Bağlam Derleme"]
    ActiveSchema --> PromptBuilder

    PromptBuilder --> LLMEngine{"LLM Yürütüm Motoru<br/>(Ollama / Gemini / Groq / OpenRouter)"}

    subgraph S2 ["2. Lazy-Start (Tembel Başlatma) MCP Motoru"]
        LLMEngine -- "Araç Çağrısı Talep Edildi" --> LazyManager["Lazy-Start MCP Yöneticisi"]
        LazyManager -- "Süreç Havuzunu Kontrol Et" --> PoolDecision{"Sunucu Süreci<br/>Zaten Çalışıyor mu?"}
        PoolDecision -- "Evet" --> ExecTool["stdio ile Araç Çağrısını Yürüt"]
        PoolDecision -- "Hayır (Sıfır Boşta Yük)" --> LRUCheck{"Aktif Sunucu Sayısı == Maksimum (5)?"}
        LRUCheck -- "Evet" --> EvictLRU["En Az Kullanılan (LRU) Süreci Sonlandır"]
        LRUCheck -- "Hayır" --> SpawnServer["Alt Süreci İhtiyaç Anında Başlat<br/>(uvx / npx / python)"]
        EvictLRU --> SpawnServer
        SpawnServer --> ExecTool
    end

    ExecTool --> ToolResult["Araç Sonucu Geri Akıtılır"]
    ToolResult --> LLMEngine
    LLMEngine -- "Nihai Yanıt" --> UserResponse(["Akışkan Kullanıcı Arayüzü"])
```

### Öne Çıkan Mimari Yetenekler
1. **Lazy-Start (Tembel Başlatma) & Çevrimdışı Şema Önbelleği (`mcp_schema_cache.json`)**:
   - **Sıfır Boşta Kaynak Tüketimi:** Araç şemaları ilk kayıtta yerel JSON önbelleğine alınır. Sistemde 150+ araç tanımlı olsa bile ALP **0 arka plan süreciyle < 0.05 saniyede** anında açılır.
   - **İhtiyaç Anında Başlatma (On-Demand Spawning):** Arka plan araç süreçleri (`uvx`, `npx`, `python`), yalnızca LLM o aracı gerçekten çağırdığı milisaniyede ayağa kaldırılır.
   - **LRU Süreç Havuzu Yönetimi:** ALP, aynı anda bellekte tutulan aktif MCP sunucu sayısını en fazla 5 ile sınırlar. Yeni bir araç gerektiğinde en uzun süredir kullanılmayan sunucu otomatik kapatılır; bilgisayarınızın RAM ve CPU kaynakları asla tükenmez.
2. **Dinamik Araç Filtreleme (`filter_tools_for_task`)**:
   - Yüzlerce aracın şemasını doğrudan isteme yığarak modelin mantığını bulandırmak ve token kotasını doldurmak yerine, ALP kullanıcının görev istemiyle yalnızca örtüşen araçları dinamik olarak seçip modele sunar.
3. **Dinamik Yetenek Filtreleme (`filter_skills_for_task`)**:
   - Yüklü `SKILL.md` prosedürlerini indeksler; prompt ile eşleşen alan kurallarını (ATS analizi, OSINT dorking vb.) seçici olarak bağlama ekler.

---

## 🚀 Temel Özellikler

### 1. Çoklu Sağlayıcı ve Kayan Bağlam Penceresi
- **Hibrit Yapı:** Yerel donanımınızda çalışan modeller ile bulut modelleri arasında serbestçe geçiş yapın.
- **Yerel Ollama Hız Optimizasyonu:** 3B–8B parametreli yerel modeller (`alp-brain:latest`, `qwen2.5`, `llama3`) için özel kayan bağlam optimizasyonu. Çok turlu araç geçmişini otomatik kırparak işlemcinin (CPU) kilitlenmesini engeller.
- **Otomatik Kota Geçişi:** Hız sınırı (rate limit) aşıldığında Gemini ücretsiz kotası, GroqCloud (200+ tok/s hızlı çıkarım) ve OpenRouter arasında kesintisiz yedekli geçiş.

### 2. Tek Tıkla FastMCP Otomatik Kurucu
- **Kolay Araç Kurulumu:** Herhangi bir GitHub depo adresini, betik bağlantısını veya komutunu ayarlar panelindeki kutuya yapıştırmanız yeterlidir.
- **Windows Yol Çözümleme:** Windows üzerindeki `.CMD` / `.BAT` komut dosyalarını (`npx`) sorunsuz çalıştırır; sistemde bulunmayan paket yöneticilerini (`uv`, `uvx`) pip aracılığıyla otomatik kurar.
- **Bilimsel Kütüphaneler İçin 45 Saniyelik Zaman Aşımı:** Ağır C-uzantıları (`numpy`, `pandas`, `scipy`, `statsmodels`) kullanan MCP sunucularının ilk açılış gecikmelerini karşılamak için 45 saniyelik JSON-RPC el sıkışma süresi tanır.

### 3. Alana Özgü Ajan Yetenek Motoru — Agent Skills (`SKILL.md`)
- Bağlanan depolardaki veya yerel `skills/` klasöründeki yeniden kullanılabilir **Agent Skills (`SKILL.md`)** yönergelerini otomatik olarak tespit eder ve sisteme dahil eder.
- Hem yerel hem de bulut modellerde kararlı yapay zeka otomasyonu iş akışlarını (ATS işe alım filtreleme, OSINT istihbarat adımları, akademik literatür analizi) adım adım uygular.

### 4. Dahili Boyutlandırılabilir Chromium Tarayıcı + Playwright + Crawl4AI + Sekme Bazlı AI Shield
- **Canlı Bölünmüş Ekran Gerçek Chromium Tarayıcı:** ALP Terminal'in sağ tarafında boyutlandırılabilir çok sekmeli gerçek Chromium tarayıcı açın (Windows'ta yerleşik Edge WebView2 bölünmüş panel; macOS ve Linux'ta kalıcı Chromium CDP köprüsü). Gmail, GitHub, LinkedIn ve gerçek hesaplarınıza giriş yapın; oturumlar, çerezler ve kayıtlı şifreler yerel `~/.alp_terminal/browser_profile/` klasöründe kalıcı olarak saklanır.
- **Sekme Bazlı `AI Shield` Gizlilik Kilidi:** Hassas sekmeler (Gmail, Google Oturum Açma, Google Drive, Colab, bankacılık, PayPal, kripto, şifre yöneticileri) otomatik olarak **`Shield ON`** konumuna kilitlenir — siz özellikle açmadıkça hiçbir yapay zeka modeli bu sekmeleri göremez veya tıklayamaz.
- **Playwright + Crawl4AI Canlı CDP Köprüsü (`127.0.0.1:9222`):** ALP'nin doğrudan tarayıcı sekmenizde gezinmesini, tıklamasını, form doldurmasını ve Crawl4AI uyumlu temiz Markdown çıkarmasını canlı izleyin — `<untrusted_web_content>` istem-enjeksiyon korumasıyla.
- **Güvenli Tarayıcı Profil Aktarımı & DPAPI Şifreli Kasa:** Chrome, Edge, Brave ve Firefox'tan tek tıkla salt-okunur **Yer İmleri ve Tarama Geçmişi** aktarımı + güvenli 2 adımlı **Şifre CSV** içe aktarma (Windows DPAPI + AES/Fernet ile yerel şifreleme, kaynak CSV'yi otomatik güvenli silme ve araç çubuğundan otomatik doldurma — şifreler asla LLM istemlerine verilmez).

### 5. Tek Tıkla Ücretsiz Google Colab GPU Bağlantısı (Model-Bağımsız Hugging Face GGUF) *(v2.5 ile Yeni)*
- **Yerel GPU Gerektirmez:** Eski bir dizüstü bilgisayar veya GPU'suz PC üzerinde bile **Ayarlar → `LLM Connections (6)` → `Google Colab GPU`** kartından ücretsiz **Tesla T4 (15 GB)** veya **NVIDIA L4 (24 GB)** üzerinde yüksek hızda model çalıştırın.
- **%100 Model-Bağımsız Hugging Face Keşfi:** Varsayılan olarak `netizen4-bit/Chat-bit-1.7B-Quant` hazır gelir; ancak dilediğiniz **herhangi bir Hugging Face geliştiricisindeki modelleri** otomatik listeleyebilir veya **herhangi bir açık Hugging Face GGUF deposunu** elle yazabilirsiniz (otomatik `.gguf` boyutu ve T4 15 GB VRAM uyum göstergesiyle).
- **LLM Gerektirmeyen Saf Python Başlatıcı & Kendini Onaran Senkronizasyon:** **`▶ Launch & Connect Colab GPU`** butonuna tıkladığınızda [`colab/ALP_Colab_Brain.ipynb`](colab/ALP_Colab_Brain.ipynb) doğrudan ALP'nin sağ tarayıcı panelinde açılır, Google girişi veya CAPTCHA gerekirse temizce sizi bekler, Ollama CUDA + tek kullanımlık gizli anahtarlı **Gradio FRP HTTPS tünelini (`*.gradio.live`)** GPU VRAM ön-ısıtmayla başlatır ve ALP'ye otomatik bağlanır. Colab'ı yeniden başlatmadan **Tek Tıkla Model Değiştirme (Hot-Swap)** ve otomatik URL senkronizasyonu sunar.
- **Model Boyutuna Duyarlı İstem Motoru:** Küçük modeller (`1B`–`4B`) otomatik olarak kompakt ~500 token araç istemi + `/no_think` + tekrar döngüsü kesicisi alır; büyük modeller (`7B+`) ise tam kapsamlı akıl yürütme istemiyle çalışır.

### 6. Yerel Belge İşleme, Kendini Onaran MCP ve DLL Hatasız Otomatik Güncelleme
- `.pdf`, `.docx`, `.txt`, `.csv` ve `.md` eklerindeki metinleri harici bulut servislerine göndermeden, doğrudan yerel bellekte çıkararak yapay zeka çalışma alanına aktarır.
- **Kararlı MCP Bağlantısı ve Temiz Yeniden Kurulum:** UTF-8 güvenli borular, ağır kazıma araçları için 240 saniye zaman aşımı, anında Kırmızı Durdurma (Stop) iptali, tekil sunucu önbellek yenileme ve silme/yeniden kurulumda `.git` klasör temizliği.
- **Endüstri Standardı Otomatik Güncelleyici:** İndirme boyutu ve `MZ` yürütülebilir dosya doğrulaması, PyInstaller `_MEI` yol temizliği, PID çıkış bekleme döngüsü ve sıfır DLL çakışmasıyla temiz yeniden başlatma.

---

## 📦 Kurulum Rehberi

ALP Terminal derlenmiş standart kurulum dosyalarıyla dağıtılır. Python, Git veya ek bir geliştirme ortamı kurmanız gerekmez.

### 🐍 Seçenek 1: Python Kaynak Kodundan Çalıştırma (Geliştiriciler İçin)

```bash
git clone https://github.com/netizen4-bit2/alpai.git
cd alpai
pip install -r requirements.txt
python alp.py        # Masaüstü Arayüzü (GUI)
python alp.py --tui  # Terminal Arayüzü (WSL / SSH / Linux için oterm tarzı TUI)
```

---

### 📦 Seçenek 2: Derlenmiş Endüstri Standardı Kurulum Paketleri (v2.5)

### Windows (`.exe` Kurulum Sihirbazı)
1. **[Sürüm v2.5](https://github.com/netizen4-bit2/alpai/releases/tag/v2.5)** sayfasından **[`ALP_Setup_Win64.exe`](https://github.com/netizen4-bit2/alpai/releases/download/v2.5/ALP_Setup_Win64.exe)** dosyasını indirin.
2. Inno Setup kurulum sihirbazını çalıştırarak kurulumu tamamlayın (Turkuaz Göktürk `𐰀` simgeli Masaüstü ve Başlat Menüsü kısayolları otomatik oluşturulur).
3. *(İsteğe Bağlı)* Yerel modeller için [Ollama](https://ollama.com/) çalıştırın veya yerel kurulum olmadan **Ayarlar → `LLM Connections (6)` → `Google Colab GPU`** ile ücretsiz bulut T4/L4 GPU'ya bağlanın.

### macOS (`.dmg` Disk İmajı)
1. **[Sürüm v2.5](https://github.com/netizen4-bit2/alpai/releases/tag/v2.5)** sayfasından **[`ALP_Mac_Installer.dmg`](https://github.com/netizen4-bit2/alpai/releases/download/v2.5/ALP_Mac_Installer.dmg)** dosyasını indirin.
2. İndirilen `.dmg` dosyasını açın ve **ALP Terminal** (`ALP_Terminal_Mac.app`) simgesini **Applications (Uygulamalar)** klasörüne sürükleyin.
3. **İlk Çalıştırma ve Apple Gatekeeper Onayı:**
   ALP Terminal, Apple'ın yıllık ücretli ticari geliştirici sertifikasına tabi olmayan bağımsız bir açık kaynak projesi olarak derlendiği için macOS Gatekeeper ilk açılışta *"ALP_Terminal_Mac kötü amaçlı yazılımlara karşı kontrol edilemediği için açılamıyor"* uyarısı verebilir. Bu onay **yalnızca ilk çalıştırmada bir defaya mahsus** aşağıdaki pratik yöntemlerden biriyle verilir:
   - **Yöntem 1 (Önerilen - 2 Tık):** **Applications (Uygulamalar)** klasörünü Finder'da açın. `ALP_Terminal_Mac` uygulamasına **Sağ Tıklayın (veya Control tuşuna basılı tutarak tıklayın)** ve **Aç (Open)** seçeneğini seçin. Açılan onay penceresinde tekrar **Aç (Open)** butonuna tıklayın.
   - **Yöntem 2 (macOS Sistem Ayarları):** Uygulamayı açmayı deneyip uyarı penceresini gördüyseniz, **Apple Menüsü  > Sistem Ayarları > Gizlilik ve Güvenlik** bölümüne gidin. Ekranı aşağı kaydırarak *Güvenlik* başlığı altında yer alan *"ALP_Terminal_Mac uygulamasının engellendiği"* uyarısının yanındaki **Yine de Aç (Open Anyway)** butonuna tıklayın.
   - **Yöntem 3 (Terminal Tek Satır Komut):** Terminal uygulamasını açarak indirme karantinasını tek satırla kaldırabilirsiniz:
     ```bash
     xattr -cr /Applications/ALP_Terminal_Mac.app
     ```
   *İlk onayın ardından ALP Terminal sonraki tüm açılışlarda standart bir şekilde çift tıklanarak doğrudan çalışacaktır.*

### Ubuntu / Debian Linux Masaüstü Arayüzü (`.deb` Paketi — `alp-gui`)
Windows ve macOS sürümleriyle **birebir aynı masaüstü arayüzünü** sunar (yerel GTK/WebKit2GTK motoru, uygulama menüsü kısayolu ve dahili `alp` terminal arayüzü):
1. **[Sürüm v2.5](https://github.com/netizen4-bit2/alpai/releases/tag/v2.5)** sayfasından **[`ALP_Terminal_Ubuntu_GUI.deb`](https://github.com/netizen4-bit2/alpai/releases/download/v2.5/ALP_Terminal_Ubuntu_GUI.deb)** dosyasını indirin.
2. `apt` ile kurun (gerekli GTK/WebKit2GTK kütüphanelerini otomatik kurar):
   ```bash
   sudo apt update
   sudo apt install ./ALP_Terminal_Ubuntu_GUI.deb
   ```
3. Ubuntu Uygulamalar menüsünden **ALP Terminal**'i açın veya terminalden çalıştırın:
   ```bash
   alp-gui   # Tam Masaüstü Arayüzünü (GUI) açar
   alp       # oterm tarzı Terminal Arayüzünü (TUI) açar
   ```

### WSL, Linux Sanal Makineleri ve Sunucular (`.deb` Paketi — `alp` TUI)
`pywebview`, GTK veya X11/Wayland gerektirmeyen, **`oterm` tarzı hafif etkileşimli terminal sürümü**. ALP'nin **tüm yeteneklerine %100 sahiptir**: 5 yapay zeka sağlayıcısı (yerel WSL Ollama, Gemini, Groq, OpenRouter, Özel API), Lazy-Start FastMCP araçları ve tek tıkla kurucu, Ajan Yetenekleri (`SKILL.md`), 4 Sütunlu Kantitatif Analiz Motoru, Güvenlik Kapısı (`Ask First` / `Turbo` / `Full Run`) ve yerel belge ekleme (`.pdf`, `.docx`, `.csv`).
1. **WSL (Ubuntu/Debian)** veya Linux sanal makine terminalinde **[`ALP_Terminal_WSL_CLI.deb`](https://github.com/netizen4-bit2/alpai/releases/download/v2.5/ALP_Terminal_WSL_CLI.deb)** paketini indirip kurun:
   ```bash
   wget https://github.com/netizen4-bit2/alpai/releases/download/v2.5/ALP_Terminal_WSL_CLI.deb
   sudo apt install ./ALP_Terminal_WSL_CLI.deb
   ```
2. WSL veya SSH terminalinizden doğrudan başlatın:
   ```bash
   alp
   ```
3. **Hızlı TUI Kısayolları ve Slash Komutları:**
   - `Ctrl+M` / `/model` — Yerel WSL Ollama modelleri ve bulut API'leri arasında geçiş yapın
   - `Ctrl+G` / `/mode` — Güvenlik Kapısı modunu değiştirin (`ask_first`, `turbo`, `full_run`)
   - `Ctrl+S` / `/settings` — 5 LLM API anahtarı, Tek Tıkla FastMCP Kurucu ve Yetenek Yöneticisi
   - `Ctrl+T` / `/tools` — Kayıtlı MCP araçlarını inceleyin ve açıp kapatın
   - `Ctrl+K` / `/skills` — Yüklü `SKILL.md` yeteneklerini yönetin
   - `Ctrl+A` / `/attach <dosya_yolu>` — Yerel PDF/DOCX/CSV/kod dosyaları ekleyin
   - `Ctrl+B` — Sohbet kenar çubuğunu aç/kapat • `Ctrl+N` — Yeni sohbet • `Ctrl+X` — Durdur • `Ctrl+Q` — Çıkış
   - Tüm ayarlar, sohbetler, MCP sunucuları ve yetenekler yerel `~/.alp_terminal/` klasöründe güvenle saklanır.

---

## 🔑 Desteklenen Modeller ve BYOK Sağlayıcı Kurulumu (Yerel + Bulut API Anahtarları)

ALP Terminal, **yerel Ollama modellerini** %100 çevrimdışı çalıştırmanın yanı sıra **OpenAI uyumlu API'ler** ve bulut yapay zeka sağlayıcılarıyla **BYOK (Kendi Anahtarını Getir)** modeliyle bağlanır:

| Sağlayıcı | Mod / Protokol | API Anahtarı Portalı | Format / Ön Ek |
| :--- | :--- | :--- | :--- |
| **Ollama (Yerel Modeller)** | %100 Çevrimdışı (`localhost:11434` / WSL) | [ollama.com](https://ollama.com/) | Anahtar gerekmez |
| **Google Colab GPU (Ücretsiz T4 / L4)** | Model-Bağımsız Hugging Face GGUF (Gradio FRP Tüneli) | [ALP Colab Defteri](colab/ALP_Colab_Brain.ipynb) | Otomatik tek kullanımlık gizli anahtar |
| **Google AI Studio (Gemini)** | Bulut API (Ücretsiz Kota Rotasyonu) | [Google AI Studio API Keys](https://aistudio.google.com/app/apikey) | `AIzaSy...` |
| **DeepSeek** | OpenAI Uyumlu API | [DeepSeek Platform](https://platform.deepseek.com/) | `sk-...` |
| **Groq (GroqCloud)** | OpenAI Uyumlu (200+ tok/s) | [Groq Console Keys](https://console.groq.com/keys) | `gsk_...` |
| **OpenRouter** | OpenAI Uyumlu (100+ Model: Claude, GPT, Llama) | [OpenRouter Keys](https://openrouter.ai/keys) | `sk-or-...` |

### API Anahtarlarını ALP'ye Ekleme:
1. ALP Terminal'i açın ve üst menüdeki **Ayarlar (Çark Simgesi ⚙️)** butonuna tıklayın.
2. **🤖 LLM Connections (LLM Bağlantıları)** sekmesinde kullanmak istediğiniz sağlayıcının (**Google Gemini**, **GroqCloud** veya **OpenRouter**) onay kutusunu işaretleyerek aktif edin.
3. Kopyaladığınız anahtarı ilgili **API Key** alanına yapıştırın.
4. İstediğiniz bir modeli seçin veya otomatik yedekleme için varsayılan **⚡ Auto Rotation** seçeneğini bırakın.
5. Bağlantıyı doğrulamak ve ayarları kaydetmek için **Connect / Verify** butonuna tıklayın.

---

## 🔌 MCP Sunucularını Bağlama

Herhangi bir Model Context Protocol (MCP) deposunu saniyeler içinde aktif bir ajan yeteneğine dönüştürün:

```mermaid
flowchart LR
    A["GitHub Depo Adresini / Komutu Yapıştırın"] --> B["ALP Otomatik Kurucu ve Yol Çözümleyici"]
    B --> C["JSON-RPC stdio Bağlantısı (45s Zaman Aşımı)"]
    C --> D["Aktif Araç Kataloğuna Kayıt"]
```

1. Üst menüdeki **Ayarlar (Çark Simgesi)** butonuna tıklayın.
2. **Active MCP Servers (Aktif MCP Sunucuları)** sekmesine geçin.
3. **1-Click FastMCP Auto-Installer** kutusuna desteklenen bir depo adresi veya komut girin.

### ALP ile Test Edilmiş Örnek MCP Araçları

| Alan | Depo / Komut | Açıklama |
| :--- | :--- | :--- |
| **Akademik Araştırma** | `https://github.com/netizen4-bit2/scholardirect-mcp` | Otomatik literatür taraması, bibliyometrik eksiklik analizi ve APA-7 formatlama. |
| **B2B Müşteri Tespiti** | `https://github.com/netizen4-bit2/leaddirect-mcp` | DuckDuckGo dork aramaları, alan adı MX kayıtları ve e-posta SMTP doğrulama. |
| **İş ve Kariyer Analizi** | `https://github.com/netizen4-bit2/jobsdirect-mcp` | 4 aşamalı ATS uyum değerlendirmesi, CV uyarlama ve mülakat hazırlığı. |
| **Web İçerik Kazıma** | `uvx mcp-server-fetch` | Web sayfalarını HTML'den Markdown formatına dönüştüren resmi MCP aracı. |
| **Saat ve Zaman Dilimleri** | `uvx mcp-server-time` | IANA zaman dilimi dönüşümleri ve sistem saati sağlayan resmi araç. |

---

## ☕ Projeye Destek Olun

ALP Terminal; yerel kontrole, veri gizliliğine ve kararlı ajan yürütümüne önem veren kullanıcılar için bağımsız olarak geliştirilmektedir.

ALP işlerinizi hızlandırıyor, araştırmalarınıza katkı sağlıyor veya süreçlerinizi kolaylaştırıyorsa geliştirmeye destek olabilirsiniz:

<p align="center">
  <a href="https://opencollective.com/alpai">
    <img src="https://img.shields.io/badge/Open_Collective-Open_Collective'da_Destekle-3385FF?style=for-the-badge&logo=open-collective&logoColor=white" alt="Open Collective'da Destekle"/>
  </a>
  &nbsp;&nbsp;
  <a href="https://www.patreon.com/netizen4_bit">
    <img src="https://img.shields.io/badge/Patreon-Patreon'da_Destekle-F96854?style=for-the-badge&logo=patreon&logoColor=white" alt="Patreon'da Destekle"/>
  </a>
</p>

* 🌐 **Open Collective ile Destekleyin:** [opencollective.com/alpai](https://opencollective.com/alpai)
* 📄 **Sponsorluk Sayfası:** [netizen4-bit2.github.io/alpai/sponsor.html](https://netizen4-bit2.github.io/alpai/sponsor.html)
* 💖 **Patreon Üzerinden Bağımsız Geliştirmeyi Destekleyin:** [patreon.com/netizen4_bit](https://www.patreon.com/netizen4_bit)
* 💼 **Kurumsal ve Profesyonel İletişim:** [LinkedIn (Nihat Kasim)](https://www.linkedin.com/in/nihatkasim)

Desteğiniz; Windows ve macOS ortamlarında sürekli test yapılmasını, model bağlam optimizasyonlarını ve FastMCP ekosisteminin genişletilmesini finanse eder.

---

## 💬 Topluluk, Katkı ve Dokümantasyon

Katkılarınız, hata bildirimleriniz, yeni MCP sunucuları ve `SKILL.md` ajan yetenekleriniz memnuniyetle karşılanır!
* 🐛 **Hata ve Özellik Talepleri:** [Issue Açın](https://github.com/netizen4-bit2/alpai/issues)
* 🔀 **Pull Request:** Depoyu forklayın, `python alp.py` ile yerel olarak test edin ve PR gönderin.

---

## 📄 Lisans

ALP Terminal, **Apache Lisansı 2.0** kapsamında dağıtılmaktadır. Detaylar için [LICENSE](https://github.com/netizen4-bit2/alpai/blob/main/LICENSE) dosyasına göz atabilirsiniz.

Telif Hakkı © 2026 [netizen4-bit2](https://github.com/netizen4-bit2). Tüm hakları saklıdır.
