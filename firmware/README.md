# Gömülü yazılım hazırlığı

**28 Kasım 2026 sıfırlama:** Servo sürücüleri, pin/açı sabitleri ve deneme ortamları kaldırıldı. `controller_dry` ve `controller_hardware` fiziksel motor sürmez; otomatik ayırma kapalıdır. `idle_reset` yalnız pasif kimlik bildirir. [Güncel sıfırlama durumu](../docs/MOTOR_SIFIRLAMA_2026_11_28.md). Aşağıdaki durum makinesi satırları projenin mantıksal tasarımıdır; fiziksel hareket uygulaması değildir.

Kontrol ve kamera uygulama kaynakları artık `src/` altında; PlatformIO ortamları `platformio.ini` içinde hazır. Derleme doğrulamasının güncel durumu `docs/HAZIRLIK_DURUMU.md` içinde takip edilir. İlk INT8 model ve C++ model byte dizisi `ml/artifacts` altında hazır; bilgisayarda çıkarım doğrulandı. Malzeme seçimi önceki Btu sohbetinde tamamlandı: kontrol ESP-WROOM-32, kamera ESP32-CAM, servolar MG995 ve SG90. Fiziksel pin karşılaştırması, açı kalibrasyonu ve modelin cihaz uyumluluğu teslimde doğrulanacak. Simülatördeki karar kuralları C++ durum makinesinin referansıdır.

## Kontrol kartı durum makinesi

`IDLE → DETECT → REQUEST_CLASSIFICATION → VALIDATE → POSITION → RELEASE → CLOSE → HOME → WAIT_CLEAR → IDLE`

Hatalı sonuç: `VALIDATE → HOLD_GATE_CLOSED → WAIT_CLEAR`. Kamera zaman aşımı, sensör geçersizliği ve dolu hedefte servo bırakma hareketi yok.

Uygulama kuralları:

- Fiziksel motor çıkışı kaldırıldı; açılışta hareket komutu üretilmez.
- `millis()` temelli durum süreleri; uzun bloklayan beklemeler yerine her durumun süre sınırı.
- Ultrasonik okumalarda sınırlı yankı bekleme süresi, ardışık tetikleme ve geçerli okumaların filtrelenmesi.
- Giriş algısı için ardışık kararlı ölçüm, girişin boşalması için ayrı eşik/histerezis; fiziksel değerler ölçülecek.
- Sınıflandırma isteğinde olay kimliği; eşleşmeyen/eski yanıt yok sayılır. Aynı olay en fazla bir fiziksel bırakma üretir.
- Hedef bölmenin güncel ölçümü geçersiz veya doluysa kapak kapalı tutulur.
- Servo hareketinin tamamlanması başlangıçta kalibre süre varsayımıdır; pozisyon sensörü olmadığı sürece geri beslemeli konum doğrulaması gibi sunulmaz.
- Telemetri gönderimi başarısız olunca sınırlı kuyruk ve yeniden deneme; hareket döngüsünü kilitlemez.

## Kamera kartı modülleri

Kamera init / capture / ön işleme / model inference / skor-kategori eşlemesi / olay kimliğiyle JSON yanıt. Her modülün hata sonucu bulunacak. Kamera init hatası başarı sınıfı döndürmeyecek.

## Parçalar gelmeden geliştirme

Kod hazırlığı fiziksel kalibrasyonu beklemeyecek. Pinler, açı ve süreler yapılandırmada tutulacak; sürücüler ve durum makinesi ayrı geliştirilecek. Kart derlemesi ve bilgisayarda test yapılacak, gerçek hareket doğrulaması teslimde tamamlanacak.

`firmware/protocol.py` iki kart arasındaki satır sonlu JSON iletişiminin çalıştırılabilir referansıdır. 512 bayt tampon sınırı, UUID olay eşleme, skor doğrulama, kamera hatası, zaman aşımı ve tek yanıt tüketimi testlidir. Bu dosya ESP32 firmware'i değildir; C++ uygulaması için davranış sözleşmesidir. Başlangıç zaman aşımı 5 saniye taslak değerdir.

İş sırası ve tamamlanma ölçütleri `docs/PARCA_ONCESI_IS_PLANI.md` içinde takip edilir.

## Uygulanan modüller

- `shared/control_core.h`: zaman sınırları, olay eşleştirme, kapak öncesi doluluk/tazelik kontrolü, tek bırakma ve giriş boşalma kilidi.
- `src/controller.cpp`: altı sensörü sırayla okuma, girişte üç kararlı ölçüm, bounded UART, olay ve telemetri üretimi. Açılışta girişin boşalması beklenir.
- `shared/telemetry.h`: ayrı FreeRTOS görevinde Wi-Fi/HTTP, sınırlı RAM kuyrukları ve aynı kimlikle yeniden gönderim.
- `src/camera.cpp`: AI Thinker kamera profili, JPEG capture, RGB dönüşümü/resize/INT8, model operatörleri, aynı istekte önbellekli yanıt ve hata yanıtları.
- `shared/settings.h`: pin ve kalibrasyon taslakları; ölçülmüş değerler değildir.
- `tests/`: donanımdan bağımsız gerçek C++ çekirdek ve resize kontrolü.

PlatformIO espressif32 6.12.0 ve Arduino-ESP32 2.x sabitlenmiştir. Kitaplık ve model sürümleri sabitlenmiştir. Model arena 2 MiB deneme bütçesidir; ölçülmüş minimum değildir.

## Derleme doğrulaması — 5 Ekim 2026

Dört ortam (`controller_dry`, `controller_hardware`, `camera_capture`, `camera_tinyml`) başarıyla derlendi. Yükleme dosyaları `releases/` altında, checksum ve model bilgileri `releases/manifest.json` içinde hazır. Ayrıntılar `docs/ESP32_DERLEME_RAPORU.md` içinde. Yerel C++ kontrol güvenliği testleri yeniden geçti. Fiziksel kartta çalışma, PSRAM/arena, çıkarım süresi ve sensör/servo kalibrasyonu henüz doğrulanmadı.
