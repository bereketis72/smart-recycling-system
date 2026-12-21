"""Build the BTU Smart Recycling Final Project Report (.docx, .html, .md) aligned with the course rubric."""
from __future__ import annotations

import argparse
from pathlib import Path
from xml.sax.saxutils import escape
import zipfile

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE_DOCX = ROOT / "output" / "raporlar" / "BTU_Proje_Gelisim_Raporu_01_2026_10_21.docx"
OUT_DIR = ROOT / "output" / "raporlar"


def build_report_sections() -> list[dict]:
    """Return structured report sections using verified project metrics and architecture."""
    return [
        {
            "heading": "1. Proje Tanımı ve Amacı",
            "paragraphs": [
                "Bu proje; geri dönüştürülebilir evsel ve kurumsal atıkların insan müdahalesine gerek kalmadan kaynağında "
                "tanınması, doğru atık kutusuna fiziksel olarak yönlendirilmesi, kutu doluluk oranlarının anlık izlenmesi ve "
                "tüm operasyonel verilerin ilişkisel veri tabanında kayıt altına alınması amacıyla geliştirilmiş yapay zekâ ve "
                "IoT (Nesnelerin İnterneti) tabanlı otonom bir akıllı geri dönüşüm sistemidir.",
                "Geleneksel geri dönüşüm kutularında kullanıcıların atıkları yanlış bölmeye atması geri dönüşüm verimini "
                "düşürmekte, dolu kutuların zamanında tespit edilememesi ise taşma ve toplama maliyeti sorunlarına yol açmaktadır. "
                "Geliştirilen sistemde kullanıcı atığı tek bir giriş haznesine bırakır; sistem nesneyi ultrasonik olarak algılar, "
                "ESP32-CAM ile flaş destekli görüntüsünü yakalar, derin öğrenme modeli (MobileNetV1 v5) ile atığı 5 sınıftan "
                "birine (Kağıt, Plastik, Cam, Metal, Diğer) ayırır, hedef kutunun doluluk durumunu kontrol eder ve uygun olması "
                "halinde motorlu yönlendirme kanalı ile tahliye kapağını sürerek atığı ilgili kutuya bırakır.",
            ],
        },
        {
            "heading": "2. Projenin Amaçları",
            "bullets": [
                "Bilgisayar görüsü ve derin öğrenme (TensorFlow Lite INT8 MobileNetV1) kullanarak atıkları Kağıt, Plastik, Cam, Metal ve Diğer olmak üzere 5 sınıfta yüksek doğrulukla sınıflandırmak.",
                "Giriş haznesindeki 6. ultrasonik sensör (HC-SR04, ≤ 35 cm eşik) aracılığıyla el değmeden otonom algılama ve otomatik ayırma döngüsü başlatmak.",
                "SG90 yönlendirme kanalı servosu (20°, 55°, 85°, 115°, 145°) ve MG995 tahliye kapağı servosu (60° → 110°, 3,0 sn açık kalma) ile fiziksel ayrıştırmayı sarsıntısız ve güvenilir biçimde gerçekleştirmek.",
                "5 atık kutusu üzerindeki bağımsız HC-SR04 ultrasonik sensörlerle anlık doluluk yüzdesi hesaplamak ve dolu kutulara (≤ 4,0 cm kalan boşluk) yeni atık yönlendirilmesini otonom olarak engellemek.",
                "FastAPI tabanlı REST web servisleri ve Microsoft SQL Server (MSSQL) veri tabanı ile tüm ayırma olaylarını, hata/engelleme durumlarını ve sensör telemetrisini kalıcı olarak yönetmek.",
                "Masaüstü web tarayıcısı, mobil web tarayıcısı (iOS Safari / Android Chrome) ve Flutter tabanlı mobil izleme uygulaması üzerinden çoklu platform takibi sağlamak.",
            ],
        },
        {
            "heading": "3. Kullanılan Teknolojiler, Donanım ve Kütüphaneler",
            "paragraphs": [
                "Sistem; Gömülü Donanım Katmanı, Yapay Zekâ ve Orkestrasyon Katmanı, Web Servisleri / Veri Tabanı Katmanı ve "
                "Çoklu Platform İstemci Katmanı olmak üzere dört ana bileşenden oluşmaktadır:",
            ],
            "table": {
                "headers": ["Katman", "Teknoloji / Donanım", "Görev ve Kullanım Amacı"],
                "widths_cm": [3.4, 5.2, 8.2],
                "rows": [
                    (
                        "Görüntü İşleme ve Yapay Zekâ",
                        "Python 3.12, TensorFlow / TFLite INT8, MobileNetV1 (192×192, v5), Pillow, NumPy",
                        "Kamera karelerinin ön işlenmesi, 5 sınıflı derin öğrenme çıkarımı ve sınıf olasılık skorlarının hesaplanması.",
                    ),
                    (
                        "Gömülü Yazılım ve IoT",
                        "ESP32-CAM, 38-Pin ESP32 Kontrol Kartı, C++ (Arduino / PlatformIO), HTTP + X-BTU-Key",
                        "Kablosuz (Wi-Fi) flaşlı VGA JPEG görüntü yakalama, 6× HC-SR04 sensör okuma ve çift servo PWM kontrolü.",
                    ),
                    (
                        "Sensör ve Aktüatörler",
                        "6× HC-SR04, SG90 Kanal Servosu (GPIO25), MG995 Kapak Servosu (GPIO26), 1 kΩ/2 kΩ Bölücü",
                        "Giriş nesne algılama, 5 kutu doluluk ölçümü (5V→3.3V gerilim korumalı) ve mekanik yönlendirme/tahliye.",
                    ),
                    (
                        "Web Servisleri ve Veri Tabanı",
                        "FastAPI, Uvicorn, pyodbc, Microsoft SQL Server (SQLEXPRESS / MSSQL)",
                        "RESTful API (/api/v1/events, /telemetry, /status, /summary), tekilleştirme ve kalıcı ilişkisel veri saklama.",
                    ),
                    (
                        "Çoklu Platform Arayüz",
                        "HTML5 / CSS3 / JS Responsive Web Panelleri (8899 & 8870) ve Flutter (Dart) Mobil Uygulama",
                        "Masaüstü ve mobil cihazlardan canlı kamera/sınıflandırma kontrolü, doluluk izleme ve istatistik raporlama.",
                    ),
                ],
            },
        },
        {
            "heading": "4. Zorunlu Gereksinimlerin Karşılanması",
            "paragraphs": [
                "Ders değerlendirme rubriğinde yer alan dört zorunlu gereksinim (toplam 60 puan) proje kapsamında eksiksiz "
                "olarak gerçeklenmiş ve doğrulanmıştır:",
            ],
            "table": {
                "headers": ["Zorunlu Kriter", "Uygulanan Çözüm ve Teknik Kanıt", "Durum"],
                "widths_cm": [3.6, 10.6, 2.6],
                "rows": [
                    (
                        "4.1 Çoklu Platform Kullanımı",
                        "Sistem hem masaüstü tarayıcıda (127.0.0.1:8899 ve :8870), hem yerel ağdaki akıllı telefonlarda "
                        "(0.0.0.0 LAN yayını ile iOS Safari / Android Chrome responsive arayüz), hem de mobile/ dizinindeki "
                        "Flutter (Dart) çoklu platform izleme uygulamasında çalışmaktadır.",
                        "Tam Karşılandı (Web + Masaüstü + Mobil)",
                    ),
                    (
                        "4.2 Veri Tabanı Kullanımı (MSSQL)",
                        "Microsoft SQL Server (SQLEXPRESS) üzerinde BTU_Preparation_20261005 veri tabanı kullanılmıştır. "
                        "dbo.BtuApiEvents ve dbo.BtuApiTelemetry tabloları birincil anahtar, ISJSON doğrulaması, birleşik indeksler "
                        "(device, received DESC) ve MARS eşzamanlı sorgu desteğiyle optimize edilmiş; 106 gerçek olay kaydedilmiştir.",
                        "Tam Karşılandı (MSSQL Aktif)",
                    ),
                    (
                        "4.3 Yazılım Yaşam Döngüsü (SDLC)",
                        "Analiz ve veri sözleşmesi (VERI_SOZLESMESI.md), mimari tasarım (MIMARI_VE_DONANIM.md), Git/GitHub sürüm "
                        "kontrolü, 42 adet otomatik Python birim testi (tests/) + tarihli donanım test raporları ve tek tıkla "
                        "dağıtım betiği (SUNUM_BASLAT_KABLOSUZ.cmd) eksiksiz uygulanmıştır.",
                        "Tam Karşılandı (42/42 Test Başarılı)",
                    ),
                    (
                        "4.4 BM Sürdürülebilir Kalkınma Amaçları (SKA)",
                        "SKA 12 (Sorumlu Üretim ve Tüketim), SKA 11 (Sürdürülebilir Şehirler ve Topluluklar), SKA 13 (İklim Eylemi) "
                        "ve SKA 9 (Sanayi, Yenilikçilik ve Altyapı) ile doğrudan ilişkilidir. Ayrıştırılan atık adedi, sınıf "
                        "dağılımı ve doluluk oranları MSSQL üzerinden sayısal ve ölçülebilir olarak raporlanmaktadır.",
                        "Tam Karşılandı (Ölçülebilir Etki)",
                    ),
                ],
            },
        },
        {
            "heading": "5. Seçmeli Konuların Uygulanması",
            "paragraphs": [
                "Değerlendirme rubriğindeki seçmeli konular listesinden proje kapsamında birbirini tamamlayan üç ana alan "
                "(Yapay Zekâ ve Bilgisayar Görüsü, IoT Kullanımı ve Web Servisleri, Gömülü Yazılım ve Otonom Sistemler) "
                "uçtan uca gerçeklenmiştir:",
            ],
            "subheadings": [
                {
                    "title": "5.1 Yapay Zekâ ve Bilgisayar Görüsü (MobileNetV1 v5)",
                    "paragraphs": [
                        "Atık sınıflandırması için 192×192×3 RGB girişli MobileNetV1 (alpha=1.0, 256 ReLU6 başlık katmanı, "
                        "etiket yumuşatma 0,05 ve CosineDecay öğrenme takvimi) modeli eğitilmiş ve INT8 nicemlenmiş TensorFlow Lite "
                        "formatına (btu-mixed-mnv1-192-retrained-v5, ~3,78 MB) dönüştürülmüştür. Veri kümesi 12.955 eğitim, "
                        "3.089 doğrulama ve 3.104 ayrılmış test görüntüsünden oluşmakta olup eğitim ve test kümeleri arasında "
                        "veri sızıntısı bulunmadığı doğrulanmıştır.",
                    ],
                    "table": {
                        "headers": ["Atık Sınıfı", "Hedef Kutu ve Açı", "Test Precision", "Test Recall", "Test F1 Skoru"],
                        "widths_cm": [3.2, 4.2, 3.1, 3.1, 3.2],
                        "rows": [
                            ("Kağıt (paper)", "Kutu 1 — 20°", "0,900", "0,903", "0,901"),
                            ("Plastik (plastic)", "Kutu 2 — 55°", "0,920", "0,918", "0,919"),
                            ("Cam (glass)", "Kutu 3 — 85°", "0,856", "0,845", "0,850"),
                            ("Metal (metal)", "Kutu 4 — 115°", "0,850", "0,883", "0,866"),
                            ("Diğer (other)", "Kutu 5 — 145°", "0,917", "0,902", "0,910"),
                            ("Genel Test Özeti", "3.104 Test Görüntüsü", "Doğruluk: %90,01", "Makro F1: 0,889", "≥0,80 Eşik Doğ.: %97,42"),
                        ],
                    },
                },
                {
                    "title": "5.2 IoT Kullanımı ve Web Servisleri",
                    "paragraphs": [
                        "Sistemdeki ESP32-CAM ve Kontrol ESP32 düğümleri bilgisayara USB kablosu gerektirmeden yerel Wi-Fi ağı "
                        "üzerinden bağlanmaktadır. Başlatıcı betik (scripts/start_wireless_system.py) yerel alt ağdaki kartları "
                        "X-BTU-Key güvenlik başlığıyla otomatik keşfeder (/health) ve tüm mikro servisleri ayağa kaldırır. "
                        "FastAPI tabanlı arka uç servisi (port 8870) cihazlardan gelen POST /api/v1/events ve POST /api/v1/telemetry "
                        "isteklerini şema doğrulamasından geçirerek MSSQL'e yazar; GET /status, /summary ve /events uç noktalarıyla "
                        "canlı izleme panellerini besler.",
                    ],
                },
                {
                    "title": "5.3 Gömülü Yazılım ve Otonom Sistemler",
                    "paragraphs": [
                        "Kontrol ESP32 kartı üzerinde çalışan C++ yazılımı aynı anda hem Wi-Fi HTTP sunucusunu hem de yedek USB seri "
                        "komut protokolünü destekler. Servo darbeleri 50 Hz 16-bit LEDC donanım PWM kanallarıyla üretilir ve mekanik "
                        "sarsıntıyı önlemek için 5 ms/derece yumuşak açı rampası uygulanır. Altı adet HC-SR04 sensörün her ölçümünde "
                        "3 ardışık örnek alınarak medyan filtreleme yapılır; böylece anlık akustik yansıma hataları elenir.",
                    ],
                },
            ],
        },
        {
            "heading": "6. Kontrol Mekanizması, Pin Eşlemesi ve Otonom Veri Akışı",
            "paragraphs": [
                "Atığın hazneye bırakılmasından ilgili kutuya düşmesine kadar geçen otonom kontrol algoritması 6 adımda çalışır:",
            ],
            "bullets": [
                "1. Algılama: 8899 orkestrasyon servisi her 5 saniyede bir 6. giriş sensörünü (TRIG P13 / ECHO P34) okur. Mesafe ≤ 35,0 cm altına düştüğünde haznede nesne olduğu tespit edilir.",
                "2. Görüntü Yakalama: ESP32-CAM düğümüne şifreli HTTP isteği gönderilir; dahili flaş aydınlatmasıyla 640×480 VGA JPEG kare yakalanır ve ~1,4–4,1 ms model çıkarım süresiyle sınıflandırılır.",
                "3. Doluluk Kontrolü: Tahmin edilen sınıfa karşılık gelen hedef kutunun ultrasonik sensörü kontrol edilir. Kutu yüksekliği 24,0 cm referansına göre ardışık 3 geçerli okumada ≤ 4,0 cm (≥ %83,3 doluluk) uyarı durumundaysa sistem motorları hareket ettirmez ve olayı 'blocked / bin_full' olarak kaydeder.",
                "4. Kanal Yönlendirme: Hedef kutu müsaitse Kontrol ESP32'ye BIN <1..5> komutu gönderilir; SG90 kanal servosu (GPIO25) ilgili kutunun kalibre edilmiş açısına (20°, 55°, 85°, 115° veya 145°) hizalanır.",
                "5. Kapak Tahliyesi: Kanal hizalandıktan sonra LID1CYCLE komutu ile MG995 kapak servosu (GPIO26) 60° kapalı konumdan 110° açık konuma iner, atığın düşmesi için 3,0 saniye bekler ve tekrar 60° konumuna kapanarak torku korur (hold_close=true).",
                "6. Veri Tabanı ve Telemetri Senkronu: Tamamlanan ayırma olayı ve 5 kutunun yeni doluluk ölçümleri eşzamanlı olarak 8870 REST API üzerinden MSSQL veri tabanına kaydedilir.",
            ],
            "table": {
                "headers": ["Bileşen / Kutu", "Kategori / Görev", "ESP32 Pinleri", "Kalibre Parametre / Eşik"],
                "widths_cm": [3.5, 3.5, 4.3, 5.5],
                "rows": [
                    ("6. Sensör (Giriş)", "Hazne Nesne Algılama", "TRIG: P13 | ECHO: P34 (1k/2k)", "Otomatik tetik eşiği: ≤ 35,0 cm (5 sn periyot)"),
                    ("Kutu 1 Sensör + Kanal", "Kağıt (paper)", "TRIG: P14 | ECHO: P35 (1k/2k)", "Kanal açısı: 20° | Boş: 24 cm, Dolu: ≤ 4 cm"),
                    ("Kutu 2 Sensör + Kanal", "Plastik (plastic)", "TRIG: P18 | ECHO: P36/SVP (1k/2k)", "Kanal açısı: 55° | Boş: 24 cm, Dolu: ≤ 4 cm"),
                    ("Kutu 3 Sensör + Kanal", "Cam (glass)", "TRIG: P19 | ECHO: P39/SVN (1k/2k)", "Kanal açısı: 85° | Boş: 24 cm, Dolu: ≤ 4 cm"),
                    ("Kutu 4 Sensör + Kanal", "Metal (metal)", "TRIG: P21 | ECHO: P32 (1k/2k)", "Kanal açısı: 115° | Boş: 24 cm, Dolu: ≤ 4 cm"),
                    ("Kutu 5 Sensör + Kanal", "Diğer (other)", "TRIG: P22 | ECHO: P33 (1k/2k)", "Kanal açısı: 145° | Boş: 24 cm, Dolu: ≤ 4 cm"),
                    ("SG90 Küçük Servo", "Döner Yönlendirme Kanalı", "PWM Sinyal: GPIO 25 (Harici 5V)", "5 kutu konumu, 5 ms/derece yumuşak geçiş"),
                    ("MG995 Büyük Servo", "Hazne Tahliye Kapağı", "PWM Sinyal: GPIO 26 (Harici 5V)", "Kapalı: 60° → Açık: 110°, 3,0 sn bekleme, sürekli tutma"),
                ],
            },
        },
        {
            "heading": "7. Veri Tabanı Mimarisi ve Kayıt Yönetimi (MSSQL)",
            "paragraphs": [
                "Sistemde kalıcı veri katmanı olarak Microsoft SQL Server Express (localhost\\SQLEXPRESS) kullanılmaktadır. "
                "Veri erişim katmanı (backend/store.py) bağlantı dizesinde MARS_Connection=yes (Multiple Active Result Sets) "
                "ve deterministik imleç kapatma (contextlib.closing) kullanarak eşzamanlı telemetri yazma ve durum okuma "
                "isteklerinde kilitlenmeyi önler.",
            ],
            "bullets": [
                "dbo.BtuApiEvents Tablosu: id (VARCHAR(36) PRIMARY KEY, UUID), device (VARCHAR(64)), received (VARCHAR(40) UTC zaman damgası), payload (NVARCHAR(MAX) CHECK (ISJSON(payload)=1)) ve seq (BIGINT IDENTITY) sütunlarından oluşur. IX_BtuApiEvents_Device indeksi ile cihaz bazlı son olaylar hızla sorgulanır.",
                "dbo.BtuApiTelemetry Tablosu: 5 kutudan gelen mesafe (distance_cm), doluluk yüzdesi (fill_pct) ve sensör sağlık (sensor_ok) kayıtlarını aynı indeksli ve JSON doğrulamalı yapıda saklar.",
                "Tekilleştirme (Idempotency) ve Veri Bütünlüğü: Aynı event_id veya measurement_id tekrar gönderildiğinde mükerrer kayıt oluşturulmaz; aynı kimlikle farklı içerik gönderilirse API HTTP 409 Conflict döndürerek veri bütünlüğünü korur.",
            ],
        },
        {
            "heading": "8. Sistem Mimarisi ve Teknik Çalışma Prensibi",
            "paragraphs": [
                "Uçtan uca sistem mimarisi, donanım birimlerinin mikro servislerle ayrıştırıldığı modüler bir topolojiye sahiptir:",
                "[6. Giriş Sensörü (HC-SR04)] → [Kontrol ESP32 (Wi-Fi HTTP)] → [8899 Otomatik Ayırma Orkestratörü (Python)] → "
                "[ESP32-CAM (/capture Flaşlı JPEG) + 8890 TFLite MobileNetV1 v5] → [Kutu 1..5 Doluluk Denetimi] → "
                "[SG90 Kanal (GPIO25) + MG995 Kapak (GPIO26)] → [8870 FastAPI REST Servisi] → [Microsoft SQL Server (MSSQL)] → "
                "[Masaüstü Web / Mobil Safari-Chrome / Flutter Mobil İzleme].",
                "Bu mimari sayesinde kamera, motor kontrolcüsü ve veri tabanı katmanları birbirinden bağımsız olarak test "
                "edilebilmekte; herhangi bir ağ gecikmesinde veya sensör yankı kaybında sistem çökmeden güvenli duruma geçmektedir.",
            ],
        },
        {
            "heading": "9. Test Sonuçları, Risk Analizi ve Uygulanan Çözümler",
            "paragraphs": [
                "Geliştirme sürecinde hem otomatik yazılım testleri hem de fiziksel donanım doğrulamaları yürütülmüştür. "
                "Python test paketindeki (tests/) 42 birim testinin tamamı (kamera protokolü, Wi-Fi hazırlık, otomatik ayırma "
                "durum makinesi, dolu kutu engelleme, REST API ve MSSQL/SQLite veri katmanı) başarıyla geçmektedir. Canlı "
                "sistemde MSSQL üzerinde kayıtlı 106 olayda (93 tamamlanan fiziksel/otomatik ayırma) kablosuz tam çevrim "
                "hatasız doğrulanmıştır.",
                "Proje süresince karşılaşılan başlıca teknik riskler ve uygulanan mühendislik çözümleri aşağıda özetlenmiştir:",
            ],
            "table": {
                "headers": ["Karşılaşılan Risk / Sorun", "Kök Neden", "Uygulanan Mühendislik Çözümü"],
                "widths_cm": [4.2, 4.8, 7.8],
                "rows": [
                    (
                        "Hazne içi düşük ışık ve renk sapması",
                        "Kapalı giriş haznesinde ortam ışığının yetersiz kalması",
                        "Çekim anında otomatik ESP32-CAM LED flaş tetiklemesi, beyaz dengesi (WB) ve lens düzeltme (LENC) etkinleştirildi.",
                    ),
                    (
                        "HC-SR04 5V ECHO sinyalinin ESP32'ye zarar verme riski",
                        "HC-SR04'ün 5V mantık çıkışı üretmesi, ESP32 GPIO'larının 3,3V toleranslı olması",
                        "6 sensörün her ECHO hattına bağımsız 1 kΩ / 2 kΩ gerilim bölücü direnç devresi kurularak sinyal ~3,3V seviyesine indirildi.",
                    ),
                    (
                        "Boş haznede yankı dağılması ve anlık gürültü",
                        "Eğimli hazne duvarlarının boşken ultrasonik sesi yansıtmaması",
                        "3 örnekli medyan filtre uygulandı; boş hazne 'Önü Açık / Bekliyor' olarak ele alındı ve dolu kutu alarmı için ardışık 3 geçerli okuma şartı getirildi.",
                    ),
                    (
                        "Servo yüklenmesinde ani akım çekimi ve USB kopması",
                        "MG995 kapak servosunun kalkışta yüksek akım çekmesi",
                        "Servolar ve Kontrol ESP32 harici 5V adaptör/klemens hattından ortak GND ile beslendi; kablosuz Wi-Fi haberleşmeye geçildi.",
                    ),
                    (
                        "Eşzamanlı telemetri sırasında MSSQL imleç çakışması",
                        "FastAPI iş parçacıklarının aynı bağlantıda aynı anda sorgu çalıştırması",
                        "pyodbc bağlantısında MARS_Connection=yes etkinleştirildi ve tüm imleçler contextlib.closing ile güvenceye alındı.",
                    ),
                    (
                        "Taşma / dolu kutuya atık gönderme riski",
                        "Hedef kutu doluyken kapağın açılması",
                        "Ayırma öncesi hedef kutu mesafesi ≤ 4,0 cm ise motor hareketi bloke edilerek 'bin_full' uyarısı üretildi.",
                    ),
                ],
            },
        },
        {
            "heading": "10. Genel Değerlendirme ve Sonuç",
            "paragraphs": [
                "Bu çalışma sonucunda; görüntü tabanlı yapay zekâ sınıflandırması, 6 kanallı ultrasonik IoT algılama, çift servo "
                "motorlu mekanik yönlendirme, kablosuz ESP32 haberleşmesi ve Microsoft SQL Server veri tabanını tek bir otonom "
                "akışta birleştiren akıllı geri dönüşüm prototipi başarıyla tamamlanmıştır. Sistem, tek tıkla başlatma altyapısı "
                "ve çoklu platform (masaüstü/mobil) arayüzleriyle gerçek zamanlı sunum ve saha kullanımına hazır durumdadır.",
            ],
        },
    ]


def _cm_to_dxa(cm: float) -> int:
    return int(round(cm * 567.0))


def _w_p(text: str, style: str | None = None, bold: bool = False, align: str | None = None, size_pt: int | None = None) -> str:
    ppr_parts = []
    if style:
        ppr_parts.append(f'<w:pStyle w:val="{escape(style)}"/>')
    if align:
        ppr_parts.append(f'<w:jc w:val="{escape(align)}"/>')
    ppr = f"<w:pPr>{''.join(ppr_parts)}</w:pPr>" if ppr_parts else ""

    rpr_parts = []
    if bold:
        rpr_parts.append("<w:b/>")
    if size_pt:
        rpr_parts.append(f'<w:sz w:val="{size_pt * 2}"/>')
    rpr = f"<w:rPr>{''.join(rpr_parts)}</w:rPr>" if rpr_parts else ""
    return f'<w:p>{ppr}<w:r>{rpr}<w:t xml:space="preserve">{escape(text)}</w:t></w:r></w:p>'


def _w_table(headers: list[str], rows: list[tuple[str, ...]], widths_cm: list[float]) -> str:
    widths_dxa = [_cm_to_dxa(w) for w in widths_cm]
    grid = "".join(f'<w:gridCol w:w="{w}"/>' for w in widths_dxa)

    def build_row(cells: tuple[str, ...] | list[str], is_header: bool) -> str:
        tr_pr = "<w:trPr><w:cantSplit/>" + ("<w:tblHeader/>" if is_header else "") + "</w:trPr>"
        fill = "E8EDF2" if is_header else "FFFFFF"
        rpr = "<w:rPr><w:b/><w:sz w:val=\"20\"/></w:rPr>" if is_header else "<w:rPr><w:sz w:val=\"20\"/></w:rPr>"
        tcs = []
        for idx, text in enumerate(cells):
            w = widths_dxa[idx]
            tc = (
                f"<w:tc><w:tcPr>"
                f'<w:tcW w:type="dxa" w:w="{w}"/>'
                f'<w:vAlign w:val="center"/>'
                f'<w:shd w:fill="{fill}"/>'
                f"<w:tcBorders>"
                f'<w:top w:val="single" w:sz="4" w:color="CBD5E1"/>'
                f'<w:left w:val="single" w:sz="4" w:color="CBD5E1"/>'
                f'<w:bottom w:val="single" w:sz="4" w:color="CBD5E1"/>'
                f'<w:right w:val="single" w:sz="4" w:color="CBD5E1"/>'
                f"</w:tcBorders>"
                f"<w:tcMar>"
                f'<w:top w:w="95" w:type="dxa"/><w:left w:w="105" w:type="dxa"/>'
                f'<w:bottom w:w="95" w:type="dxa"/><w:right w:w="105" w:type="dxa"/>'
                f"</w:tcMar></w:tcPr>"
                f'<w:p><w:pPr><w:spacing w:after="40" w:line="247" w:lineRule="auto"/></w:pPr>'
                f'<w:r>{rpr}<w:t xml:space="preserve">{escape(text)}</w:t></w:r></w:p></w:tc>'
            )
            tcs.append(tc)
        return f"<w:tr>{tr_pr}{''.join(tcs)}</w:tr>"

    all_rows = [build_row(headers, True)] + [build_row(r, False) for r in rows]
    return (
        "<w:tbl><w:tblPr>"
        '<w:tblW w:type="auto" w:w="0"/><w:jc w:val="center"/><w:tblLayout w:type="fixed"/>'
        '<w:tblLook w:firstColumn="1" w:firstRow="1" w:lastColumn="0" w:lastRow="0" w:noHBand="0" w:noVBand="1" w:val="04A0"/>'
        f"</w:tblPr><w:tblGrid>{grid}</w:tblGrid>{''.join(all_rows)}</w:tbl>"
        "<w:p/>"
    )


def _tr_upper(s: str) -> str:
    return s.replace("i", "İ").replace("ı", "I").upper()


def generate_docx(dest: Path, meta: dict[str, str], sections: list[dict]) -> None:
    if not TEMPLATE_DOCX.is_file():
        raise FileNotFoundError(f"Template DOCX missing: {TEMPLATE_DOCX}")

    body_parts: list[str] = []
    # Cover / Header block
    body_parts.append(_w_p(_tr_upper(meta["university"]), bold=True, align="center", size_pt=14))
    body_parts.append(_w_p(f"{_tr_upper(meta['faculty'])} — {_tr_upper(meta['department'])} BÖLÜMÜ", bold=True, align="center", size_pt=11))
    body_parts.append(_w_p(f"Ders: {meta['course']}", align="center", size_pt=11))
    body_parts.append(_w_p(""))
    body_parts.append(_w_p("Yapay Zekâ ve IoT Destekli Otonom Akıllı Geri Dönüşüm ve Atık Ayrıştırma Sistemi", style="Title", align="center"))
    body_parts.append(_w_p("Proje Final Raporu", style="Subtitle", align="center"))
    body_parts.append(
        _w_table(
            ["Proje Bilgisi", "Detay"],
            [
                ("Öğrenci Adı Soyadı", meta["student_name"]),
                ("Öğrenci Numarası", meta["student_id"]),
                ("Bölüm / Ders", f"{meta['department']} — {meta['course']}"),
                ("Danışman Öğretim Üyesi", meta["advisor"]),
                ("Teslim Tarihi", meta["date"]),
            ],
            [5.4, 11.4],
        )
    )

    for sec in sections:
        body_parts.append(_w_p(sec["heading"], style="Heading1"))
        for para in sec.get("paragraphs", []):
            body_parts.append(_w_p(para))
        for bul in sec.get("bullets", []):
            body_parts.append(_w_p(f"•  {bul}"))
        if "table" in sec:
            tb = sec["table"]
            body_parts.append(_w_table(tb["headers"], tb["rows"], tb["widths_cm"]))
        for sub in sec.get("subheadings", []):
            body_parts.append(_w_p(sub["title"], style="Heading2"))
            for para in sub.get("paragraphs", []):
                body_parts.append(_w_p(para))
            if "table" in sub:
                tb = sub["table"]
                body_parts.append(_w_table(tb["headers"], tb["rows"], tb["widths_cm"]))

    sect_pr = (
        '<w:sectPr><w:footerReference w:type="default" r:id="rId9"/>'
        '<w:pgSz w:w="11906" w:h="16838"/>'
        '<w:pgMar w:top="1077" w:right="1191" w:bottom="1020" w:left="1191" w:header="720" w:footer="720" w:gutter="0"/>'
        '<w:cols w:space="720"/><w:docGrid w:linePitch="360"/></w:sectPr>'
    )
    doc_xml = (
        "<?xml version='1.0' encoding='UTF-8' standalone='yes'?>"
        '<w:document xmlns:wpc="http://schemas.microsoft.com/office/word/2010/wordprocessingCanvas" '
        'xmlns:mo="http://schemas.microsoft.com/office/mac/office/2008/main" '
        'xmlns:mc="http://schemas.openxmlformats.org/markup-compatibility/2006" '
        'xmlns:mv="urn:schemas-microsoft-com:mac:vml" '
        'xmlns:o="urn:schemas.microsoft.com:office:office" '
        'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
        'xmlns:m="http://schemas.openxmlformats.org/officeDocument/2006/math" '
        'xmlns:v="urn:schemas-microsoft-com:vml" '
        'xmlns:wp14="http://schemas.microsoft.com/office/word/2010/wordprocessingDrawing" '
        'xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing" '
        'xmlns:w10="urn:schemas-microsoft-com:office:word" '
        'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" '
        'xmlns:w14="http://schemas.microsoft.com/office/word/2010/wordml" '
        'xmlns:wpg="http://schemas.microsoft.com/office/word/2010/wordprocessingGroup" '
        'xmlns:wpi="http://schemas.microsoft.com/office/word/2010/wordprocessingInk" '
        'xmlns:wne="http://schemas.microsoft.com/office/word/2006/wordml" '
        'xmlns:wps="http://schemas.microsoft.com/office/word/2010/wordprocessingShape" '
        f'mc:Ignorable="w14 wp14"><w:body>{"".join(body_parts)}{sect_pr}</w:body></w:document>'
    )
    footer_xml = (
        "<?xml version='1.0' encoding='UTF-8' standalone='yes'?>"
        '<w:ftr xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
        'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
        '<w:p><w:pPr><w:pStyle w:val="Footer"/><w:jc w:val="right"/></w:pPr>'
        '<w:r><w:rPr><w:sz w:val="18"/></w:rPr>'
        '<w:t xml:space="preserve">Kayseri Üniversitesi — Akıllı Geri Dönüşüm Sistemi Proje Final Raporu   |   Sayfa </w:t></w:r>'
        '<w:fldSimple w:instr="PAGE"/></w:p></w:ftr>'
    )

    dest.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(TEMPLATE_DOCX, "r") as zin, zipfile.ZipFile(dest, "w", zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            if item.filename == "word/document.xml":
                zout.writestr(item, doc_xml.encode("utf-8"))
            elif item.filename == "word/footer1.xml":
                zout.writestr(item, footer_xml.encode("utf-8"))
            else:
                zout.writestr(item, zin.read(item.filename))


def generate_markdown(meta: dict[str, str] | None, sections: list[dict]) -> str:
    lines = ["# Yapay Zekâ ve IoT Destekli Otonom Akıllı Geri Dönüşüm ve Atık Ayrıştırma Sistemi", ""]
    if meta:
        lines.extend([
            f"**{meta['university']} — {meta['faculty']}**  ",
            f"- **Bölüm:** {meta['department']}  ",
            f"- **Ders:** {meta['course']}  ",
            f"- **Hazırlayan:** {meta['student_name']} ({meta['student_id']})  ",
            f"- **Danışman:** {meta['advisor']}  ",
            f"- **Tarih:** {meta['date']}",
            "",
            "---",
            "",
        ])
    for sec in sections:
        lines.append(f"## {sec['heading']}")
        lines.append("")
        for para in sec.get("paragraphs", []):
            lines.append(para)
            lines.append("")
        for bul in sec.get("bullets", []):
            lines.append(f"- {bul}")
        if sec.get("bullets"):
            lines.append("")
        if "table" in sec:
            tb = sec["table"]
            lines.append("| " + " | ".join(tb["headers"]) + " |")
            lines.append("|" + "|".join(["---"] * len(tb["headers"])) + "|")
            for row in tb["rows"]:
                lines.append("| " + " | ".join(row) + " |")
            lines.append("")
        for sub in sec.get("subheadings", []):
            lines.append(f"### {sub['title']}")
            lines.append("")
            for para in sub.get("paragraphs", []):
                lines.append(para)
                lines.append("")
            if "table" in sub:
                tb = sub["table"]
                lines.append("| " + " | ".join(tb["headers"]) + " |")
                lines.append("|" + "|".join(["---"] * len(tb["headers"])) + "|")
                for row in tb["rows"]:
                    lines.append("| " + " | ".join(row) + " |")
                lines.append("")
    return "\n".join(lines).strip() + "\n"


def generate_html(meta: dict[str, str], sections: list[dict]) -> str:
    parts = [
        "<!DOCTYPE html><html lang='tr'><head><meta charset='UTF-8'>",
        "<title>Kayseri Üniversitesi — Akıllı Geri Dönüşüm Sistemi Proje Final Raporu</title>",
        "<style>",
        "@page { size: A4; margin: 18mm 18mm 18mm 18mm; }",
        "body { font-family: 'Calibri', 'Segoe UI', Arial, sans-serif; color: #0f172a; line-height: 1.48; font-size: 11pt; max-width: 210mm; margin: 0 auto; padding: 12px; }",
        ".cover-box { text-align: center; border-bottom: 2px solid #1e3a8a; padding-bottom: 14px; margin-bottom: 18px; }",
        ".uni { font-size: 13pt; font-weight: 700; letter-spacing: 0.4px; color: #1e3a8a; }",
        ".fac { font-size: 10.5pt; font-weight: 600; color: #334155; margin-top: 3px; }",
        "h1 { font-size: 19pt; color: #0f172a; margin: 14px 0 4px 0; }",
        ".sub { font-size: 12pt; color: #475569; font-weight: 600; margin-bottom: 12px; }",
        "h2 { font-size: 13.5pt; color: #1e3a8a; border-bottom: 1px solid #cbd5e1; padding-bottom: 3px; margin-top: 18px; margin-bottom: 8px; page-break-after: avoid; }",
        "h3 { font-size: 11.5pt; color: #0f172a; margin-top: 13px; margin-bottom: 6px; page-break-after: avoid; }",
        "p { margin: 0 0 8px 0; text-align: justify; }",
        "ul { margin: 4px 0 10px 20px; padding: 0; }",
        "li { margin-bottom: 5px; text-align: justify; }",
        "table { width: 100%; border-collapse: collapse; margin: 10px 0 14px 0; font-size: 9.8pt; page-break-inside: avoid; }",
        "th, td { border: 1px solid #cbd5e1; padding: 6px 8px; vertical-align: middle; text-align: left; }",
        "th { background: #e8edf2; font-weight: 700; color: #0f172a; }",
        "tr:nth-child(even) td { background: #f8fafc; }",
        "</style></head><body>",
        "<div class='cover-box'>",
        f"<div class='uni'>{escape(_tr_upper(meta['university']))}</div>",
        f"<div class='fac'>{escape(_tr_upper(meta['faculty']))} — {escape(_tr_upper(meta['department']))} BÖLÜMÜ</div>",
        "<h1>Yapay Zekâ ve IoT Destekli Otonom Akıllı Geri Dönüşüm ve Atık Ayrıştırma Sistemi</h1>",
        f"<div class='sub'>{escape(meta['course'])} — Proje Final Raporu</div>",
        "<table><tbody>",
        f"<tr><th style='width:32%'>Öğrenci Adı Soyadı</th><td>{escape(meta['student_name'])}</td></tr>",
        f"<tr><th>Öğrenci Numarası</th><td>{escape(meta['student_id'])}</td></tr>",
        f"<tr><th>Bölüm / Ders</th><td>{escape(meta['department'])} — {escape(meta['course'])}</td></tr>",
        f"<tr><th>Danışman Öğretim Üyesi</th><td>{escape(meta['advisor'])}</td></tr>",
        f"<tr><th>Teslim Tarihi</th><td>{escape(meta['date'])}</td></tr>",
        "</tbody></table></div>",
    ]
    for sec in sections:
        parts.append(f"<h2>{escape(sec['heading'])}</h2>")
        for para in sec.get("paragraphs", []):
            parts.append(f"<p>{escape(para)}</p>")
        if sec.get("bullets"):
            parts.append("<ul>" + "".join(f"<li>{escape(b)}</li>" for b in sec["bullets"]) + "</ul>")
        if "table" in sec:
            tb = sec["table"]
            parts.append("<table><thead><tr>" + "".join(f"<th>{escape(h)}</th>" for h in tb["headers"]) + "</tr></thead><tbody>")
            for row in tb["rows"]:
                parts.append("<tr>" + "".join(f"<td>{escape(c)}</td>" for c in row) + "</tr>")
            parts.append("</tbody></table>")
        for sub in sec.get("subheadings", []):
            parts.append(f"<h3>{escape(sub['title'])}</h3>")
            for para in sub.get("paragraphs", []):
                parts.append(f"<p>{escape(para)}</p>")
            if "table" in sub:
                tb = sub["table"]
                parts.append("<table><thead><tr>" + "".join(f"<th>{escape(h)}</th>" for h in tb["headers"]) + "</tr></thead><tbody>")
                for row in tb["rows"]:
                    parts.append("<tr>" + "".join(f"<td>{escape(c)}</td>" for c in row) + "</tr>")
                parts.append("</tbody></table>")
    parts.append("</body></html>")
    return "\n".join(parts)


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate BTU Final Project Report")
    parser.add_argument("--university", default="T.C. Kayseri Üniversitesi")
    parser.add_argument("--faculty", default="Mühendislik, Mimarlık ve Tasarım Fakültesi")
    parser.add_argument("--student-name", default="Öğrenci Adı Soyadı")
    parser.add_argument("--student-id", default="Öğrenci No")
    parser.add_argument("--department", default="Bilgisayar Mühendisliği")
    parser.add_argument("--course", default="Bilgisayar Tasarım ve Uygulamaları")
    parser.add_argument("--advisor", default="Danışman Öğretim Üyesi")
    parser.add_argument("--date", default="Aralık 2026")
    parser.add_argument("--write-public-md", action="store_true", help="Also write anonymized docs/FINAL_PROJE_RAPORU.md")
    args = parser.parse_args()

    meta = {
        "university": args.university,
        "faculty": args.faculty,
        "student_name": args.student_name,
        "student_id": args.student_id,
        "department": args.department,
        "course": args.course,
        "advisor": args.advisor,
        "date": args.date,
    }
    sections = build_report_sections()
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    docx_path = OUT_DIR / "BTU_Akilli_Geri_Donusum_Final_Raporu.docx"
    html_path = OUT_DIR / "BTU_Akilli_Geri_Donusum_Final_Raporu.html"
    md_path = OUT_DIR / "BTU_Akilli_Geri_Donusum_Final_Raporu.md"

    generate_docx(docx_path, meta, sections)
    html_path.write_text(generate_html(meta, sections), encoding="utf-8")
    md_path.write_text(generate_markdown(meta, sections), encoding="utf-8")

    if args.write_public_md:
        pub_md = ROOT / "docs" / "FINAL_PROJE_RAPORU.md"
        pub_md.write_text(generate_markdown(None, sections), encoding="utf-8")

    print(f"DOCX: {docx_path}")
    print(f"HTML: {html_path}")
    print(f"MD  : {md_path}")


if __name__ == "__main__":
    main()
