# Montaj ve yazılım yükleme paketi

Malzeme seçimi tamamlandı. Aşağıdaki GPIO tablosu sipariş edilen ESP-WROOM-32 ve AI Thinker ESP32-CAM profili için hazırlanan **bağlantı taslağıdır**; teslim edilen kart üzerindeki etiketlerle karşılaştırılmadan kablo bağlanmaz. Firmware hazırlığı bu karşılaştırmayı beklemez.

## Kontrol kartı pin tablosu

| Görev | Trig / çıkış | Echo / giriş |
|---|---:|---:|
| Giriş HC-SR04 | GPIO13 | GPIO34 |
| Cam doluluk | GPIO14 | GPIO35 |
| Metal doluluk | GPIO18 | GPIO36 / VP |
| Plastik doluluk | GPIO19 | GPIO39 / VN |
| Kağıt doluluk | GPIO21 | GPIO32 |
| Diğer doluluk | GPIO22 | GPIO33 |
| MG995 sinyal | GPIO25 | — |
| SG90 sinyal | GPIO26 | — |
| Kamera UART | TX GPIO17 | RX GPIO16 |

GPIO34–39 giriş olarak kullanılır; sensör tetikleme veya servo çıkışı değildir. Kontrol kartında flash GPIO6–11 ve açılış seçeneklerini etkileyen GPIO0/2/5/12/15 bu atamalara dahil edilmedi.

Kamera UART RX GPIO14, TX GPIO15; microSD kullanılmaz. GPIO15 açılış işlevi taşıdığından iki kart birlikte açılırken UART kablolaması ayrıca sınanır. Kamera profili AI Thinker değilse yalnız kamera pin yapılandırması uyarlanır; malzeme alışverişi yeniden açılmaz.

```text
Kontrol TX17  ───────────── Kamera RX14
Kontrol RX16  ───────────── Kamera TX15
Kontrol GND   ───────────── Kamera GND

Her HC-SR04 Echo ── 1 kΩ ──┬── ilgili kontrol GPIO
                           └── 2 kΩ ── GND

5 V adaptör ── kalıcı anahtar ── güç dağıtımı
                                    ├── kartların uygun 5 V girişleri
                                    ├── altı HC-SR04 VCC
                                    ├── MG995 güç
                                    └── SG90 güç
Tüm GND hatları ortak güç dağıtımına bağlanır.
```

Servolar kartın 3,3 V hattından veya GPIO üzerinden beslenmez. Servo yük akımı breadboard yollarından taşınmaz. Adaptörün şebeke tarafı bu düşük voltaj taslağının kapsamı değildir; anahtar düşük voltaj besleme tarafında kullanılır. Echo bölücüsünün çıkışı ve yük altında 5 V hattı ölçülür.

## Derleme ve yükleme

Proje içi PlatformIO paketleri hazır olduğunda PowerShell:

```powershell
$env:PYTHONPATH = Join-Path (Get-Location) 'data/pio_tools'
$env:PLATFORMIO_CORE_DIR = Join-Path (Get-Location) 'data/platformio'
python firmware/prepare_model.py
python -m platformio run --project-dir firmware -e controller_dry
python -m platformio run --project-dir firmware -e controller_hardware
python -m platformio run --project-dir firmware -e camera_capture
python -m platformio run --project-dir firmware -e camera_tinyml
```

USB kart bağlandıktan sonra uygun ortama `--target upload --upload-port COMx` eklenir; COMx gerçek porttur. ESP32-CAM programlama arabiriminin boot düğmesi / otomatik reset davranışı teslimde kontrol edilir. Yükleme sırasında servo güç hattını ayır; açılışta kapalı/başlangıç açı komutları gönderilir.

- `controller_dry`: servo PWM kapalı, sensör/UART ve karar akışı kullanılabilir.
- `controller_hardware`: sensör, servo ve UART sürücüleri açık. `CALIBRATION_CONFIRMED=false` olduğu sürece bırakma engellenir.
- `camera_capture`: kamera başlangıç kontrolü; model çalıştırmaz, isteklerde `not_ready` döndürür. Yanlış başarılı sınıf üretmez.
- `camera_tinyml`: aktif INT8 model ve TFLite Micro ile yerel çıkarım adayı. Derlenmesi modelin cihazda çalıştığını kanıtlamaz.

Wi-Fi ve API için `firmware/secrets.example.h` dosyasını `firmware/include/secrets.h` olarak kopyala. Gerçek anahtar/şifre depoya eklenmez. Telemetri yapılandırılmazsa çevrim kodu çalışır, olaylar seri çıkıştan izlenir.

## İlk çalıştırma sırası

1. Servolar ayrıyken güç, ortak GND ve Echo bölücü çıkışlarını ölç.
2. Kontrol kartında `controller_dry` ile giriş ve her doluluk sensörünü tek tek sınayıp kalibrasyon mesafelerini kaydet.
3. UART üzerinden kamera başlangıç/hata yanıtlarını doğrula. Tek nesne için aynı olay kimliği kullanılmalı.
4. Kamerada görüntü al, renk sırasını kırmızı/mavi referanslarla kontrol et. TinyML arena tahsisi ve operatör hatalarını seri logdan kaydet.
5. Servo bağlantılarını mekanik yük olmadan, sonra sınırlı yükle dene. Kapalı/açık ve beş hedef açısını `shared/settings.h` içine gir. Konum geri bildirimi yok; süreler kalibre edilmiş bekleme varsayımıdır.
6. Tüm ayarlar ölçüldükten sonra `CALIBRATION_CONFIRMED=true` yapıp yeniden derle. Önce hafif tek nesneyle çevrim dene.
7. Dolu bölme, yankı kaybı, UART kopması, belirsiz tahmin, girişin temizlenmemesi ve Wi-Fi kesintisi senaryolarını dene. Kamera/kontrol hatasında bırakma olmamalı; Wi-Fi kesintisi çevrimi kilitlememeli.
8. Gerçek nesnelerle model başarısını ölç. İnternet verisi değerlendirmesi saha yeterliliği yerine geçmez.

## Kalan fiziksel doğrulamalar

Servo açı/süreleri ve yük yeterliliği, sensör kalibrasyonu/yankı etkileşimi, 5 V güç kararlılığı, kamera RGB/JPEG uyumu, model tensor arena gereksinimi, cihaz çıkarım süresi ve mekanik ayrıştırma parçalar geldikten sonra ölçülür.

Telemetri RAM kuyrukları sınırlıdır: 8 olay + 12 ölçüm. Kesintide yeniden gönderim aynı kimlikle yapılır; kuyruk dolarsa düşen kayıt seri loga yazılır. Yeniden başlatmada RAM kayıtları kaybolur; kalıcı offline kayıt özelliği bu sürümde yoktur.
