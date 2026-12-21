# Yapay Zekâ ve IoT Destekli Otonom Akıllı Geri Dönüşüm ve Atık Ayrıştırma Sistemi

## 1. Proje Tanımı ve Amacı

Bu proje; geri dönüştürülebilir evsel ve kurumsal atıkların insan müdahalesine gerek kalmadan kaynağında tanınması, doğru atık kutusuna fiziksel olarak yönlendirilmesi, kutu doluluk oranlarının anlık izlenmesi ve tüm operasyonel verilerin ilişkisel veri tabanında kayıt altına alınması amacıyla geliştirilmiş yapay zekâ ve IoT (Nesnelerin İnterneti) tabanlı otonom bir akıllı geri dönüşüm sistemidir.

Geleneksel geri dönüşüm kutularında kullanıcıların atıkları yanlış bölmeye atması geri dönüşüm verimini düşürmekte, dolu kutuların zamanında tespit edilememesi ise taşma ve toplama maliyeti sorunlarına yol açmaktadır. Geliştirilen sistemde kullanıcı atığı tek bir giriş haznesine bırakır; sistem nesneyi ultrasonik olarak algılar, ESP32-CAM ile flaş destekli görüntüsünü yakalar, derin öğrenme modeli (MobileNetV1 v5) ile atığı 5 sınıftan birine (Kağıt, Plastik, Cam, Metal, Diğer) ayırır, hedef kutunun doluluk durumunu kontrol eder ve uygun olması halinde motorlu yönlendirme kanalı ile tahliye kapağını sürerek atığı ilgili kutuya bırakır.

## 2. Projenin Amaçları

- Bilgisayar görüsü ve derin öğrenme (TensorFlow Lite INT8 MobileNetV1) kullanarak atıkları Kağıt, Plastik, Cam, Metal ve Diğer olmak üzere 5 sınıfta yüksek doğrulukla sınıflandırmak.
- Giriş haznesindeki 6. ultrasonik sensör (HC-SR04, ≤ 35 cm eşik) aracılığıyla el değmeden otonom algılama ve otomatik ayırma döngüsü başlatmak.
- SG90 yönlendirme kanalı servosu (20°, 55°, 85°, 115°, 145°) ve MG995 tahliye kapağı servosu (60° → 110°, 3,0 sn açık kalma) ile fiziksel ayrıştırmayı sarsıntısız ve güvenilir biçimde gerçekleştirmek.
- 5 atık kutusu üzerindeki bağımsız HC-SR04 ultrasonik sensörlerle anlık doluluk yüzdesi hesaplamak ve dolu kutulara (≤ 4,0 cm kalan boşluk) yeni atık yönlendirilmesini otonom olarak engellemek.
- FastAPI tabanlı REST web servisleri ve Microsoft SQL Server (MSSQL) veri tabanı ile tüm ayırma olaylarını, hata/engelleme durumlarını ve sensör telemetrisini kalıcı olarak yönetmek.
- Masaüstü web tarayıcısı, mobil web tarayıcısı (iOS Safari / Android Chrome) ve Flutter tabanlı mobil izleme uygulaması üzerinden çoklu platform takibi sağlamak.

## 3. Kullanılan Teknolojiler, Donanım ve Kütüphaneler

Sistem; Gömülü Donanım Katmanı, Yapay Zekâ ve Orkestrasyon Katmanı, Web Servisleri / Veri Tabanı Katmanı ve Çoklu Platform İstemci Katmanı olmak üzere dört ana bileşenden oluşmaktadır:

| Katman | Teknoloji / Donanım | Görev ve Kullanım Amacı |
|---|---|---|
| Görüntü İşleme ve Yapay Zekâ | Python 3.12, TensorFlow / TFLite INT8, MobileNetV1 (192×192, v5), Pillow, NumPy | Kamera karelerinin ön işlenmesi, 5 sınıflı derin öğrenme çıkarımı ve sınıf olasılık skorlarının hesaplanması. |
| Gömülü Yazılım ve IoT | ESP32-CAM, 38-Pin ESP32 Kontrol Kartı, C++ (Arduino / PlatformIO), HTTP + X-BTU-Key | Kablosuz (Wi-Fi) flaşlı VGA JPEG görüntü yakalama, 6× HC-SR04 sensör okuma ve çift servo PWM kontrolü. |
| Sensör ve Aktüatörler | 6× HC-SR04, SG90 Kanal Servosu (GPIO25), MG995 Kapak Servosu (GPIO26), 1 kΩ/2 kΩ Bölücü | Giriş nesne algılama, 5 kutu doluluk ölçümü (5V→3.3V gerilim korumalı) ve mekanik yönlendirme/tahliye. |
| Web Servisleri ve Veri Tabanı | FastAPI, Uvicorn, pyodbc, Microsoft SQL Server (SQLEXPRESS / MSSQL) | RESTful API (/api/v1/events, /telemetry, /status, /summary), tekilleştirme ve kalıcı ilişkisel veri saklama. |
| Çoklu Platform Arayüz | HTML5 / CSS3 / JS Responsive Web Panelleri (8899 & 8870) ve Flutter (Dart) Mobil Uygulama | Masaüstü ve mobil cihazlardan canlı kamera/sınıflandırma kontrolü, doluluk izleme ve istatistik raporlama. |

## 4. Zorunlu Gereksinimlerin Karşılanması

Ders değerlendirme rubriğinde yer alan dört zorunlu gereksinim (toplam 60 puan) proje kapsamında eksiksiz olarak gerçeklenmiş ve doğrulanmıştır:

| Zorunlu Kriter | Uygulanan Çözüm ve Teknik Kanıt | Durum |
|---|---|---|
| 4.1 Çoklu Platform Kullanımı | Sistem hem masaüstü tarayıcıda (127.0.0.1:8899 ve :8870), hem yerel ağdaki akıllı telefonlarda (0.0.0.0 LAN yayını ile iOS Safari / Android Chrome responsive arayüz), hem de mobile/ dizinindeki Flutter (Dart) çoklu platform izleme uygulamasında çalışmaktadır. | Tam Karşılandı (Web + Masaüstü + Mobil) |
| 4.2 Veri Tabanı Kullanımı (MSSQL) | Microsoft SQL Server (SQLEXPRESS) üzerinde BTU_Preparation_20261005 veri tabanı kullanılmıştır. dbo.BtuApiEvents ve dbo.BtuApiTelemetry tabloları birincil anahtar, ISJSON doğrulaması, birleşik indeksler (device, received DESC) ve MARS eşzamanlı sorgu desteğiyle optimize edilmiş; 106 gerçek olay kaydedilmiştir. | Tam Karşılandı (MSSQL Aktif) |
| 4.3 Yazılım Yaşam Döngüsü (SDLC) | Analiz ve veri sözleşmesi (VERI_SOZLESMESI.md), mimari tasarım (MIMARI_VE_DONANIM.md), Git/GitHub sürüm kontrolü, 42 adet otomatik Python birim testi (tests/) + tarihli donanım test raporları ve tek tıkla dağıtım betiği (SUNUM_BASLAT_KABLOSUZ.cmd) eksiksiz uygulanmıştır. | Tam Karşılandı (42/42 Test Başarılı) |
| 4.4 BM Sürdürülebilir Kalkınma Amaçları (SKA) | SKA 12 (Sorumlu Üretim ve Tüketim), SKA 11 (Sürdürülebilir Şehirler ve Topluluklar), SKA 13 (İklim Eylemi) ve SKA 9 (Sanayi, Yenilikçilik ve Altyapı) ile doğrudan ilişkilidir. Ayrıştırılan atık adedi, sınıf dağılımı ve doluluk oranları MSSQL üzerinden sayısal ve ölçülebilir olarak raporlanmaktadır. | Tam Karşılandı (Ölçülebilir Etki) |

## 5. Seçmeli Konuların Uygulanması

Değerlendirme rubriğindeki seçmeli konular listesinden proje kapsamında birbirini tamamlayan üç ana alan (Yapay Zekâ ve Bilgisayar Görüsü, IoT Kullanımı ve Web Servisleri, Gömülü Yazılım ve Otonom Sistemler) uçtan uca gerçeklenmiştir:

### 5.1 Yapay Zekâ ve Bilgisayar Görüsü (MobileNetV1 v5)

Atık sınıflandırması için 192×192×3 RGB girişli MobileNetV1 (alpha=1.0, 256 ReLU6 başlık katmanı, etiket yumuşatma 0,05 ve CosineDecay öğrenme takvimi) modeli eğitilmiş ve INT8 nicemlenmiş TensorFlow Lite formatına (btu-mixed-mnv1-192-retrained-v5, ~3,78 MB) dönüştürülmüştür. Veri kümesi 12.955 eğitim, 3.089 doğrulama ve 3.104 ayrılmış test görüntüsünden oluşmakta olup eğitim ve test kümeleri arasında veri sızıntısı bulunmadığı doğrulanmıştır.

| Atık Sınıfı | Hedef Kutu ve Açı | Test Precision | Test Recall | Test F1 Skoru |
|---|---|---|---|---|
| Kağıt (paper) | Kutu 1 — 20° | 0,900 | 0,903 | 0,901 |
| Plastik (plastic) | Kutu 2 — 55° | 0,920 | 0,918 | 0,919 |
| Cam (glass) | Kutu 3 — 85° | 0,856 | 0,845 | 0,850 |
| Metal (metal) | Kutu 4 — 115° | 0,850 | 0,883 | 0,866 |
| Diğer (other) | Kutu 5 — 145° | 0,917 | 0,902 | 0,910 |
| Genel Test Özeti | 3.104 Test Görüntüsü | Doğruluk: %90,01 | Makro F1: 0,889 | ≥0,80 Eşik Doğ.: %97,42 |

### 5.2 IoT Kullanımı ve Web Servisleri

Sistemdeki ESP32-CAM ve Kontrol ESP32 düğümleri bilgisayara USB kablosu gerektirmeden yerel Wi-Fi ağı üzerinden bağlanmaktadır. Başlatıcı betik (scripts/start_wireless_system.py) yerel alt ağdaki kartları X-BTU-Key güvenlik başlığıyla otomatik keşfeder (/health) ve tüm mikro servisleri ayağa kaldırır. FastAPI tabanlı arka uç servisi (port 8870) cihazlardan gelen POST /api/v1/events ve POST /api/v1/telemetry isteklerini şema doğrulamasından geçirerek MSSQL'e yazar; GET /status, /summary ve /events uç noktalarıyla canlı izleme panellerini besler.

### 5.3 Gömülü Yazılım ve Otonom Sistemler

Kontrol ESP32 kartı üzerinde çalışan C++ yazılımı aynı anda hem Wi-Fi HTTP sunucusunu hem de yedek USB seri komut protokolünü destekler. Servo darbeleri 50 Hz 16-bit LEDC donanım PWM kanallarıyla üretilir ve mekanik sarsıntıyı önlemek için 5 ms/derece yumuşak açı rampası uygulanır. Altı adet HC-SR04 sensörün her ölçümünde 3 ardışık örnek alınarak medyan filtreleme yapılır; böylece anlık akustik yansıma hataları elenir.

## 6. Kontrol Mekanizması, Pin Eşlemesi ve Otonom Veri Akışı

Atığın hazneye bırakılmasından ilgili kutuya düşmesine kadar geçen otonom kontrol algoritması 6 adımda çalışır:

- 1. Algılama: 8899 orkestrasyon servisi her 5 saniyede bir 6. giriş sensörünü (TRIG P13 / ECHO P34) okur. Mesafe ≤ 35,0 cm altına düştüğünde haznede nesne olduğu tespit edilir.
- 2. Görüntü Yakalama: ESP32-CAM düğümüne şifreli HTTP isteği gönderilir; dahili flaş aydınlatmasıyla 640×480 VGA JPEG kare yakalanır ve ~1,4–4,1 ms model çıkarım süresiyle sınıflandırılır.
- 3. Doluluk Kontrolü: Tahmin edilen sınıfa karşılık gelen hedef kutunun ultrasonik sensörü kontrol edilir. Kutu yüksekliği 24,0 cm referansına göre ardışık 3 geçerli okumada ≤ 4,0 cm (≥ %83,3 doluluk) uyarı durumundaysa sistem motorları hareket ettirmez ve olayı 'blocked / bin_full' olarak kaydeder.
- 4. Kanal Yönlendirme: Hedef kutu müsaitse Kontrol ESP32'ye BIN <1..5> komutu gönderilir; SG90 kanal servosu (GPIO25) ilgili kutunun kalibre edilmiş açısına (20°, 55°, 85°, 115° veya 145°) hizalanır.
- 5. Kapak Tahliyesi: Kanal hizalandıktan sonra LID1CYCLE komutu ile MG995 kapak servosu (GPIO26) 60° kapalı konumdan 110° açık konuma iner, atığın düşmesi için 3,0 saniye bekler ve tekrar 60° konumuna kapanarak torku korur (hold_close=true).
- 6. Veri Tabanı ve Telemetri Senkronu: Tamamlanan ayırma olayı ve 5 kutunun yeni doluluk ölçümleri eşzamanlı olarak 8870 REST API üzerinden MSSQL veri tabanına kaydedilir.

| Bileşen / Kutu | Kategori / Görev | ESP32 Pinleri | Kalibre Parametre / Eşik |
|---|---|---|---|
| 6. Sensör (Giriş) | Hazne Nesne Algılama | TRIG: P13 | ECHO: P34 (1k/2k) | Otomatik tetik eşiği: ≤ 35,0 cm (5 sn periyot) |
| Kutu 1 Sensör + Kanal | Kağıt (paper) | TRIG: P14 | ECHO: P35 (1k/2k) | Kanal açısı: 20° | Boş: 24 cm, Dolu: ≤ 4 cm |
| Kutu 2 Sensör + Kanal | Plastik (plastic) | TRIG: P18 | ECHO: P36/SVP (1k/2k) | Kanal açısı: 55° | Boş: 24 cm, Dolu: ≤ 4 cm |
| Kutu 3 Sensör + Kanal | Cam (glass) | TRIG: P19 | ECHO: P39/SVN (1k/2k) | Kanal açısı: 85° | Boş: 24 cm, Dolu: ≤ 4 cm |
| Kutu 4 Sensör + Kanal | Metal (metal) | TRIG: P21 | ECHO: P32 (1k/2k) | Kanal açısı: 115° | Boş: 24 cm, Dolu: ≤ 4 cm |
| Kutu 5 Sensör + Kanal | Diğer (other) | TRIG: P22 | ECHO: P33 (1k/2k) | Kanal açısı: 145° | Boş: 24 cm, Dolu: ≤ 4 cm |
| SG90 Küçük Servo | Döner Yönlendirme Kanalı | PWM Sinyal: GPIO 25 (Harici 5V) | 5 kutu konumu, 5 ms/derece yumuşak geçiş |
| MG995 Büyük Servo | Hazne Tahliye Kapağı | PWM Sinyal: GPIO 26 (Harici 5V) | Kapalı: 60° → Açık: 110°, 3,0 sn bekleme, sürekli tutma |

## 7. Veri Tabanı Mimarisi ve Kayıt Yönetimi (MSSQL)

Sistemde kalıcı veri katmanı olarak Microsoft SQL Server Express (localhost\SQLEXPRESS) kullanılmaktadır. Veri erişim katmanı (backend/store.py) bağlantı dizesinde MARS_Connection=yes (Multiple Active Result Sets) ve deterministik imleç kapatma (contextlib.closing) kullanarak eşzamanlı telemetri yazma ve durum okuma isteklerinde kilitlenmeyi önler.

- dbo.BtuApiEvents Tablosu: id (VARCHAR(36) PRIMARY KEY, UUID), device (VARCHAR(64)), received (VARCHAR(40) UTC zaman damgası), payload (NVARCHAR(MAX) CHECK (ISJSON(payload)=1)) ve seq (BIGINT IDENTITY) sütunlarından oluşur. IX_BtuApiEvents_Device indeksi ile cihaz bazlı son olaylar hızla sorgulanır.
- dbo.BtuApiTelemetry Tablosu: 5 kutudan gelen mesafe (distance_cm), doluluk yüzdesi (fill_pct) ve sensör sağlık (sensor_ok) kayıtlarını aynı indeksli ve JSON doğrulamalı yapıda saklar.
- Tekilleştirme (Idempotency) ve Veri Bütünlüğü: Aynı event_id veya measurement_id tekrar gönderildiğinde mükerrer kayıt oluşturulmaz; aynı kimlikle farklı içerik gönderilirse API HTTP 409 Conflict döndürerek veri bütünlüğünü korur.

## 8. Sistem Mimarisi ve Teknik Çalışma Prensibi

Uçtan uca sistem mimarisi, donanım birimlerinin mikro servislerle ayrıştırıldığı modüler bir topolojiye sahiptir:

[6. Giriş Sensörü (HC-SR04)] → [Kontrol ESP32 (Wi-Fi HTTP)] → [8899 Otomatik Ayırma Orkestratörü (Python)] → [ESP32-CAM (/capture Flaşlı JPEG) + 8890 TFLite MobileNetV1 v5] → [Kutu 1..5 Doluluk Denetimi] → [SG90 Kanal (GPIO25) + MG995 Kapak (GPIO26)] → [8870 FastAPI REST Servisi] → [Microsoft SQL Server (MSSQL)] → [Masaüstü Web / Mobil Safari-Chrome / Flutter Mobil İzleme].

Bu mimari sayesinde kamera, motor kontrolcüsü ve veri tabanı katmanları birbirinden bağımsız olarak test edilebilmekte; herhangi bir ağ gecikmesinde veya sensör yankı kaybında sistem çökmeden güvenli duruma geçmektedir.

## 9. Test Sonuçları, Risk Analizi ve Uygulanan Çözümler

Geliştirme sürecinde hem otomatik yazılım testleri hem de fiziksel donanım doğrulamaları yürütülmüştür. Python test paketindeki (tests/) 42 birim testinin tamamı (kamera protokolü, Wi-Fi hazırlık, otomatik ayırma durum makinesi, dolu kutu engelleme, REST API ve MSSQL/SQLite veri katmanı) başarıyla geçmektedir. Canlı sistemde MSSQL üzerinde kayıtlı 106 olayda (93 tamamlanan fiziksel/otomatik ayırma) kablosuz tam çevrim hatasız doğrulanmıştır.

Proje süresince karşılaşılan başlıca teknik riskler ve uygulanan mühendislik çözümleri aşağıda özetlenmiştir:

| Karşılaşılan Risk / Sorun | Kök Neden | Uygulanan Mühendislik Çözümü |
|---|---|---|
| Hazne içi düşük ışık ve renk sapması | Kapalı giriş haznesinde ortam ışığının yetersiz kalması | Çekim anında otomatik ESP32-CAM LED flaş tetiklemesi, beyaz dengesi (WB) ve lens düzeltme (LENC) etkinleştirildi. |
| HC-SR04 5V ECHO sinyalinin ESP32'ye zarar verme riski | HC-SR04'ün 5V mantık çıkışı üretmesi, ESP32 GPIO'larının 3,3V toleranslı olması | 6 sensörün her ECHO hattına bağımsız 1 kΩ / 2 kΩ gerilim bölücü direnç devresi kurularak sinyal ~3,3V seviyesine indirildi. |
| Boş haznede yankı dağılması ve anlık gürültü | Eğimli hazne duvarlarının boşken ultrasonik sesi yansıtmaması | 3 örnekli medyan filtre uygulandı; boş hazne 'Önü Açık / Bekliyor' olarak ele alındı ve dolu kutu alarmı için ardışık 3 geçerli okuma şartı getirildi. |
| Servo yüklenmesinde ani akım çekimi ve USB kopması | MG995 kapak servosunun kalkışta yüksek akım çekmesi | Servolar ve Kontrol ESP32 harici 5V adaptör/klemens hattından ortak GND ile beslendi; kablosuz Wi-Fi haberleşmeye geçildi. |
| Eşzamanlı telemetri sırasında MSSQL imleç çakışması | FastAPI iş parçacıklarının aynı bağlantıda aynı anda sorgu çalıştırması | pyodbc bağlantısında MARS_Connection=yes etkinleştirildi ve tüm imleçler contextlib.closing ile güvenceye alındı. |
| Taşma / dolu kutuya atık gönderme riski | Hedef kutu doluyken kapağın açılması | Ayırma öncesi hedef kutu mesafesi ≤ 4,0 cm ise motor hareketi bloke edilerek 'bin_full' uyarısı üretildi. |

## 10. Genel Değerlendirme ve Sonuç

Bu çalışma sonucunda; görüntü tabanlı yapay zekâ sınıflandırması, 6 kanallı ultrasonik IoT algılama, çift servo motorlu mekanik yönlendirme, kablosuz ESP32 haberleşmesi ve Microsoft SQL Server veri tabanını tek bir otonom akışta birleştiren akıllı geri dönüşüm prototipi başarıyla tamamlanmıştır. Sistem, tek tıkla başlatma altyapısı ve çoklu platform (masaüstü/mobil) arayüzleriyle gerçek zamanlı sunum ve saha kullanımına hazır durumdadır.
