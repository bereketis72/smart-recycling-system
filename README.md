# Akıllı Otonom Geri Dönüşüm Ayrıştırma Sistemi

Yapay zekâ, bilgisayar görüsü, IoT ve gömülü sistemleri bir araya getiren **otonom akıllı geri dönüşüm ayrıştırma sistemi**. Hazneye bırakılan atıkları kablosuz **ESP32-CAM** kamerası ve **MobileNetV1 INT8** tabanlı derin öğrenme modeliyle **5 sınıfa** (*Kağıt, Plastik, Cam, Metal, Diğer*) ayırır; yönlendirme kanalı ve hazne kapağını otomatik sürerek doğru bölmeye aktarır, 5 kutunun doluluk oranlarını canlı izler ve tüm verileri **FastAPI + Microsoft SQL Server (MSSQL)** altyapısında saklar.

---

## Temel Özellikler

- **Tam Otonom Ayrıştırma Akışı:** 6. giriş ultrasonik sensörü (`HC-SR04`, `≤ 23 cm`) hazneye atık bırakıldığını algıladığında çekim, yapay zekâ analizi, kanal yönlendirme ve kapak çevrimini otomatik başlatır.
- **Hazne-Özel Bilgisayar Görüsü Motoru (`ml/hopper_engine.py`):**
  - **Boş Hazne Kilidi:** Referans boş hazne görüntüsüyle arka plan karşılaştırması yaparak hazne boşken yanlış ayrıştırmayı engeller.
  - **Nesneye Odaklanma (ROI) & Beyaz Dengesi:** Sabit hazne duvarlarını ve renk sapmasını filtreleyip doğrudan nesneye odaklanır.
  - **15 Saniyelik Canlı Uyarlama:** Yeni ortam/ışık koşullarında gerçek hazne fotoğraflarıyla ~15 saniyede yeniden eğitilebilir.
- **Akıllı Doluluk Takibi & Taşma Kilidi:** 5 atık kutusu ayrı `HC-SR04` sensörlerle ölçülür. Hedef kutu `≤ 8,0 cm` (`≥ %66,7` doluluk, 3 ardışık geçerli okuma) seviyesine ulaştığında **kanal ve kapak motorları otomatik kilitlenir** ve uyarı üretilir.
- **Tam Kablosuz (Wi-Fi) Çift ESP32 Mimarisi:** `ESP32-CAM` ve `Kontrolcü ESP32` (2 servo + 6 sensör) yerel Wi-Fi ağı üzerinden `X-BTU-Key` kimlik doğrulamasıyla haberleşir.
- **Çoklu Platform İzleme:** Masaüstü ve mobil tarayıcı uyumlu web panelleri (`8899`, `8870`, `8890`, `8897`, `8898`) + **Flutter** mobil uygulaması (`mobile/`).
- **İlişkisel Veritabanı & REST API:** Python **FastAPI** (`8870`) + **Microsoft SQL Server (`SQLEXPRESS`)** kalıcı olay/telemetri kaydı, CSV dışa aktarım ve Türkçe raporlama görünümleri (`VIEW`).

---

## Sistem Mimarisi ve Servisler

```text
[6. Giriş Sensörü (HC-SR04)]
            │ (≤ 23 cm tetik)
            ▼
[ESP32-CAM (Wi-Fi)] ──► [Kamera & AI Servisi (8890)] ──► [Boş Hazne + ROI + MobileNetV1]
                                                                    │
                                                                    ▼
                                                [Otomatik Ayırma Orkestratörü (8899)]
                                                  ├── Kutu Dolu Kilidi (≤ 8.0 cm)
                                                  ├──► [Kontrol ESP32 (8897 / 8898)]
                                                  │      • SG90 Kanal (25°/60°/85°/120°/150°)
                                                  │      • MG995 Kapak (60° → 110°, 3 sn)
                                                  │      • 6× HC-SR04 Canlı Ölçüm
                                                  └──► [FastAPI + MSSQL Sunum API (8870)]
```

| Port | Servis | Görev |
| :---: | --- | --- |
| `8899` | `integrations/auto_sort/otomatik_ayirma_sitesi.py` | Ana otomatik tanıma, yönlendirme, doluluk ve hazne eğitim paneli |
| `8870` | `backend/app.py` (`scripts/start_presentation.py`) | FastAPI REST API, MSSQL entegrasyonu ve canlı arşiv paneli |
| `8890` | `scripts/start_camera_panel.py` | ESP32-CAM görüntü yakalama ve yapay zekâ çıkarım servisi |
| `8897` | `integrations/kapak_panel/kapak_ekrani.py` | Kontrolcü ESP32 bağlantısı ve MG995 kapak servo kontrolü |
| `8898` | `integrations/kanal_panel/kanal_ekrani.py` | SG90 kanal servo açı kalibrasyon ve yönlendirme paneli |

---

## Yapay Zekâ Modeli ve Test Sonuçları

- **Mimari:** Transfer Öğrenme tabanlı **MobileNetV1** (`alpha=1.0`, `192×192 RGB`), **INT8 TFLite** (`3,78 MB`, `3.492.549` parametre, PC çıkarım süresi `~3–10 ms`).
- **Veri Setleri (Tamamı Gerçek Görüntü — Sentetik Veri Yok):** TrashNet, RealWaste, Garbage Dataset, WaRP-C + kendi ESP32-CAM hazne fotoğrafları.
- **Veri Bölünmesi (`v5` Ana Model — 19.148 Görüntü):** `12.955` Eğitim (%67,7) · `3.089` Doğrulama (%16,1) · `3.104` Test (%16,2).

| Değerlendirme Metriği | Sonuç |
| --- | :---: |
| Doğrulama Doğruluğu (INT8) | **%91,58** (`Macro F1: 0,903`) |
| Genel Test Doğruluğu (INT8, 3.104 görüntü) | **%90,01** (`Macro F1: 0,889`) |
| 0,80 Güven Eşiğinde Kabul Doğruluğu | **%97,42** (`%76,13` kapsam) |
| Float32 – INT8 Uyum Oranı | **%95,68** |

| Sınıf | Kutu / Kanal Açısı | Test Precision | Test Recall | Test F1 |
| --- | :---: | :---: | :---: | :---: |
| **Kağıt** | Kutu 1 (`25°`) | 0,900 | 0,903 | **0,901** |
| **Plastik** | Kutu 2 (`60°`) | 0,920 | 0,918 | **0,919** |
| **Cam** | Kutu 3 (`85°`) | 0,856 | 0,845 | **0,850** |
| **Metal** | Kutu 4 (`120°`) | 0,850 | 0,883 | **0,866** |
| **Diğer** | Kutu 5 (`150°`) | 0,917 | 0,902 | **0,910** |

---

## Donanım ve Pin Haritası

- **Kamera Kartı:** `ESP32-CAM` (`firmware/`) — Wi-Fi fotoğraf aktarımı ve flaş kontrolü.
- **Kontrol Kartı:** `ESP32` (`integrations/kanal_panel/firmware/src/main.cpp`):
  - **SG90 Kanal Servosu:** `GPIO 25` (`[25°, 60°, 85°, 120°, 150°]`)
  - **MG995 Kapak Servosu:** `GPIO 26` (`60° → 110°`, `3000 ms` bekleme)
  - **6× HC-SR04 Ultrasonik Sensör:**
    - Giriş (6. Sensör): `TRIG 13 / ECHO 34`
    - Kutu 1 (Kağıt): `TRIG 14 / ECHO 35`
    - Kutu 2 (Plastik): `TRIG 18 / ECHO 36 (VP)`
    - Kutu 3 (Cam): `TRIG 19 / ECHO 39 (VN)`
    - Kutu 4 (Metal): `TRIG 21 / ECHO 32`
    - Kutu 5 (Diğer): `TRIG 22 / ECHO 33`

---

## Veritabanı (MSSQL) ve Güvenlik

- **Tablolar (`database/api_schema.sql`):**
  - `dbo.BtuApiEvents` (`id`, `device`, `received`, `payload [ISJSON=1]`, `seq`)
  - `dbo.BtuApiTelemetry` (`id`, `device`, `received`, `payload [ISJSON=1]`, `seq`)
- **Türkçe Raporlama Görünümleri (`database/presentation_views_tr.sql`):**
  - `dbo.AtikAyirmaKayitlari` ve `dbo.KutuDolulukOlcumleri`
- **Güvenlik:** API yazma uçları `X-Device-Key`, kablosuz ESP32 uçları `X-BTU-Key` ile korunur (anahtarsız istekler `HTTP 401` döner). Yerel Wi-Fi şifreleri, SQL bağlantı bilgileri ve ham kamera kayıtları `.gitignore` ile sürüm kontrolü dışında tutulur.

---

## Proje Klasör Yapısı

```text
├── SUNUM_BASLAT_KABLOSUZ.cmd   # Tek tık kablosuz sistem başlatıcı
├── backend/                    # FastAPI REST API ve MSSQL/SQLite adaptörü (8870)
├── database/                   # SQL Server şema ve Türkçe VIEW betikleri
├── firmware/                   # ESP32-CAM PlatformIO/C++ gömülü yazılımı
├── integrations/               # 8899, 8897, 8898 web panelleri ve Kontrolcü ESP32 kodu
├── ml/                         # MobileNetV1 eğitimi, predict.py, hopper_engine.py, INT8 model
├── mobile/                     # Flutter mobil izleme uygulaması
├── scripts/                    # Servis başlatıcılar, doluluk hesabı ve doğrulama araçları
├── simulator/                  # Donanımsız test ve API demo yardımcıları
├── tests/                      # Python birim testleri (unittest)
├── web/                        # 8870 sunum paneli ve 8890 kamera arayüzü
└── docs/                       # Proje günlüğü, mimari dokümanlar ve test raporları
```

---

## Kurulum ve Çalıştırma

### 1. Bağımlılıkları Kurma
```powershell
pip install -r requirements-desktop.txt
pip install -r backend/requirements.txt
```

### 2. Tüm Kablosuz Sistemi Başlatma
Aynı yerel ağdaki `ESP32-CAM` ve `Kontrolcü ESP32` kartlarını otomatik keşfedip tüm panelleri (`8870`, `8890`, `8897`, `8898`, `8899`) başlatmak için:
```powershell
.\SUNUM_BASLAT_KABLOSUZ.cmd
```

### 3. Birim Testlerini Çalıştırma
```powershell
python -m unittest tests.test_auto_sort tests.test_bin_level tests.test_presentation tests.test_backend tests.test_wifi_preparation
```

---

## BM Sürdürülebilir Kalkınma Amaçları (SKA) Katkısı

- **SKA 12 — Sorumlu Üretim ve Tüketim:** Kaynakta doğru ayrıştırma ile geri dönüşüm kalitesini artırır.
- **SKA 11 — Sürdürülebilir Şehirler ve Topluluklar:** Gerçek zamanlı doluluk takibi ile taşmaları ve verimsiz toplama turlarını azaltır.
- **SKA 13 — İklim Eylemi:** Geri kazanım oranını yükselterek hammadde/enerji tüketimini ve karbon salımını düşürür.
