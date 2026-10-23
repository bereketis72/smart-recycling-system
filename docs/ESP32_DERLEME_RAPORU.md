# ESP32 derleme doğrulaması — 5 Ekim 2026

Dört PlatformIO ortamı güncel kaynaklarla başarıyla derlendi. Bu doğrulama kart üzerinde çalıştırma testi değildir.

| Ortam | Kart profili | Sonuç | Statik RAM | Program / flash sınırı |
|---|---|---|---:|---:|
| controller_dry | esp32dev | SUCCESS | 22.344 bayt | 286.329 / 1.310.720 bayt |
| controller_hardware | esp32dev | SUCCESS | 22.464 bayt | 292.849 / 1.310.720 bayt |
| camera_capture | AI Thinker ESP32-CAM | SUCCESS | 26.700 bayt | 359.757 / 3.145.728 bayt |
| camera_tinyml | AI Thinker ESP32-CAM | SUCCESS | 30.340 bayt | 755.309 / 3.145.728 bayt |

Statik RAM değerleri çalışma anındaki heap, kamera tamponları ve 2 MiB deneme tensor arena alanını içermez. PSRAM tahsisi, model operatörlerinin çalışma uyumu, renk dönüşümü ve çıkarım süresi fiziksel kartta doğrulanacak.

## Sabitlenmiş altyapı

- PlatformIO 6.1.18; espressif32 6.12.0.
- Arduino-ESP32 2.0.17; framework paketi 3.20017.241212+sha.dcc1105b.
- Xtensa GCC 8.4.0+2021r2-patch5; esptool 4.9.0.
- ArduinoJson 7.4.2.
- TensorFlowLite_ESP32 commit `8572c7217b16bdc912bc38f46ff152e4a4eb11ef`; resmi commit ZIP arşivi kullanılır.
- Model `btu-mixed-mnv1-96-prototype-v2`, INT8 307.376 bayt; model SHA256 `877e4609809ef32f1922ef4f13396fee78ef45437c8e0d9640c677e0e6d23a50`.

## Giderilen sorunlar

Arduino paketinin eksik kalan 712 dosyası, SHA256 doğrulanmış resmi arşivden tamamlandı. Ortak başlıklarda kullanılan WiFi/HTTPClient için PlatformIO bağımlılık taraması `deep+` yapıldı. Kamera UART nesnesi, sistem `link()` fonksiyonuyla çakışmayı önlemek için `controllerLink` olarak adlandırıldı. Kamera SCCB alanları güncel API adlarına taşındı.

İlk tam TinyML derlemesinde üçüncü taraf kitaplığın kullanılmayan ekran sürücülerinde ve FlatBuffers API'sinde uyarılar vardı; derlemeyi engellemedi. Son kaynak doğrulamasında yeni uyarı/hata yok. Bu, kitaplığın tamamının uyarısız olduğu anlamına gelmez.

## Çıktılar ve yeniden derleme

`firmware/releases/` içinde her ortam için `firmware.bin`, `bootloader.bin`, `partitions.bin`, `boot_app0.bin` ve hata ayıklama amaçlı `firmware.elf` bulunur. `manifest.json` boyutları, SHA256 değerlerini, model sürümünü ve yükleme adreslerini kaydeder. Son başarılı derleme günlüğü `firmware/releases/BUILD_LOG.txt` içinde, ilk tam derleme günlüğü `data/firmware_build_verified.log` içindedir.

Proje kökünde PowerShell:

```powershell
$env:PYTHONPATH = Join-Path (Get-Location) 'data/pio_tools'
$env:PLATFORMIO_CORE_DIR = Join-Path (Get-Location) 'data/platformio'
python -m platformio run --project-dir firmware -e controller_dry -e controller_hardware -e camera_capture -e camera_tinyml
```

Kontrol çekirdeğinin yerel C++ güvenlik senaryoları da yeniden çalıştırıldı ve geçti. Yükleme/ilk çalıştırma sırası `MONTAJ_VE_YUKLEME.md` içindedir.

Bu paketlerde Wi-Fi/API kimlik bilgileri yapılandırılmamış ve fiziksel kalibrasyon onaylanmamıştır. Donanım sürümünde kalibrasyon onayı verilene kadar atık bırakma engellenir. `camera_capture` model çalıştırmaz ve sınıflandırma isteklerine `not_ready` döndürür. Malzemeler geldiğinde kart/pin doğrulaması, yükleme, sensör/servo kalibrasyonu ve gerçek kamera çıkarımı yapılacak.
