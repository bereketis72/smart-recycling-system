# İki ESP32 Wi-Fi bağlantı testi — 8 Aralık 2026

## Yetki ve kapsam

Kullanıcı önce motorları değiştirmeden pasif hazırlık istedi. Ardından USB tam akış testinden önce yalnız Wi-Fi bağlantı testini açıkça istedi; ağ adı ve şifresini sağladı. Gerçek SSID/parola yalnız yerelde tutuldu. Motor hareketi, fotoğraf çekimi, sensör ölçümü veya tüm akış başlatılmadı.

## Yapılan değişiklik

- Ortak `firmware/shared/wifi_connectivity.h`: istasyon modunda bağlantı/yeniden bağlanma, yalnız anahtarlı `GET /health` ile cihaz rolü ve çalışma süresi. Anahtarsız 401, tanımsız uç 404. Ağ üzerinden hareket veya kamera görüntü aktarımı yok.
- Kamera USB kaynağı ve mevcut kontrol firmware kaynağına isteğe bağlı bağlantı desteği eklendi. Ayrı `camera_wifi_connectivity` ve `controller_wifi_connectivity` ortamları seçilmedikçe ağ kodu etkin değil. Mevcut USB protokol kimlikleri korunuyor.
- Kontrol STATUS yanıtına yalnız Wi-Fi test sürümünde IP/bağlantı alanları; kamera STATUS önüne Wi-Fi durum satırı eklendi. Şifre veya erişim anahtarı seri çıktıya yazılmıyor.
- `scripts.prepare_wifi_test` yerel JSON'dan Git dışındaki özel başlığı üretir; SSID/parola boyutu ve test anahtarını doğrular. Özel başlık, binary, flash yedeği ve yerel sonuçlar Git dışında.
- `scripts.check_wifi_health` yalnız özel LAN adreslerine, GET sağlık isteği gönderir; cihaz rolü ve anahtarsız erişim reddini doğrular. Seri port veya motor komutu içermez.

## Fiziksel/yerel doğrulama

1. Windows aygıt listesiyle kamera ve kontrol USB portları doğrulandı. Port sahipleri kontrol edildi; kamera ve servo sunucuları çalışmadığı için ikinci bağlantı açılmadı. 8899 paneli ayrı süreçte kaldı.
2. Yükleme öncesi iki kartın 4 MiB tam flash yedeği ve mevcut yerel servo ayar dosyası `data/firmware_backups/` içinde korundu; SHA256 manifesti yerelde tutuldu.
3. Kamera ve kontrol Wi-Fi test sürümleri başarıyla derlendi/yüklendi; esptool yükleme hash kontrolü geçti.
4. Kamera USB STATUS: `connected=1`, kamera `ready=1`, OV5640, PSRAM hazır. Kontrol USB STATUS: V4, `wifi_connected=true`, `pulse_us=0`, `lid_pulse_us=0`.
5. Bilgisayardan iki cihaza iPhone ağı üzerinden anahtarlı HTTP sağlık sorgusu başarılı; iki cihazın doğru rolü ve anahtarsız 401 yanıtı doğrulandı. Test sırasında IP adresleri yerel dosyada saklandı; DHCP değişebilir.
6. Wi-Fi yapılandırma/probe yardımcıları için 5 birim testi geçti. Normal USB kontrol ortamı `esp32_mg995` ayrıca başarıyla derlendi; yüklenmedi.

## Hatalar ve sınırlar

İlk kısıtlı derleme bağımlılık kurulumunda bekledi ve durduruldu. Kamera ortamında kullanılmayan bağımlılık kaldırıldı. Kontrol ilk derlemesinde iç içe başlıktaki Wi-Fi kütüphanesi bulunamadı; yalnız Wi-Fi ortamına `lib_ldf_mode=deep+` eklenince derlendi. İlk esptool modül çağrısı modül yok hatası verdi; kurulu PlatformIO aracı kullanıldı. Windows etkin SSID sorgusu konum izni nedeniyle reddedildi; izin değiştirilmedi, kullanıcıdan tam ağ adı alınarak iki kartta gerçek bağlantı doğrulandı.

USB kabloları test boyunca bağlı kaldı; yalnız kablosuz haberleşme kanıtlandı, kablosuz besleme veya bağımsız güç testi yapılmadı. Wi-Fi üzerinden tam kamera/servo akışı henüz uygulanmış veya kabul edilmiş değil. Mevcut bloklayan USB işlemleri sırasında sağlık yanıtı gecikebilir. Standart USB firmware'i tekrar yüklenirse Wi-Fi test desteği kalkar. Hareketli mekanizma kabulü yapılmadı.

## Sıradaki iş

Önce kullanıcı isteğine göre USB üzerinden 8899 tüm akış testi. Motor profilleri bu adımda değiştirilmedi; sonraki servo sunucusu bağlantısında disk üzerinde korunan ayarlar mevcut mekanizmayla ayrıca doğrulanmalıdır. Son aşamada kamera aktarımı ve kontrol komutları için Wi-Fi taşıması ve bağlantı kopması davranışı geliştirilip tam akış test edilir.
