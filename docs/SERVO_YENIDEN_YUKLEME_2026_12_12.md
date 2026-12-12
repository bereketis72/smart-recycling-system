# Kontrol ESP32 yeniden yükleme — 12 Aralık 2026

Kullanıcı adaptör takılıyken servo motorların tamamen sessiz ve hareketsiz olduğunu bildirdi. Mevcut ortak sunucudan yeni STATUS yanıtı alındı; yazılım yanıtı fiziksel PWM/servo hareketi kanıtı sayılmadı. Kullanıcı güç kaynağında 5 V ölçtüğünü söyledi; servo fişinde yük altında ölçüm doğrulanmadı.

Büyük servonun P26 yerine P27 denemesinde de ses/hareket olmadığı kullanıcıca bildirildi. Bunun üzerine kullanıcı ESP32 yazılımının yeniden yüklenmesini ve kanal P25 / kapak P26 düzenine dönülmesini istedi.

## İşlem

- Canlı durum ve disk ayarları Git dışındaki yerel yedek dosyalarına alındı. Önceki 8 Aralık tam flash yedekleri korundu.
- USB sahibi servo sunucusu kimliği doğrulanıp durduruldu; ikinci seri bağlantı açılmadı.
- Mevcut `controller_wifi_connectivity` ortamı kontrol kartına yeniden yüklendi. Kaynak/motor hareket algoritması değiştirilmedi. Wi-Fi sağlık test desteği korundu; NVS/fabrika ayarlarını topluca silme yapılmadı.
- PlatformIO yükleme başarılı, esptool hash doğrulaması geçti. Aynı ortak sunucu yeniden başlatıldı; bağlanma ve yeni STATUS sorgusu başarılı.
- Kart yanıtı: V4; kanal P25, kapak P26; kanal açıları 30/60/90/120/150; kanal adımı 15 ms; kapak kapalı 180, açık 160, bekleme 3000 ms, adım 50 ms, süresiz tutma kapalı. Mevcut disk ayarları aynen geri uygulandı; eski 180/135 profili bu adımda zorla yüklenmedi.
- İki motor PWM değeri 0. Hareket komutu gönderilmedi.
- Bu kontrolde Wi-Fi bağlı değil/IP yok yanıtı geldi; Wi-Fi bağlantı kabulü bu adımın konusu değil ve başarılı sayılmadı.

## Sonuç ve sonraki iş

Yazılım yeniden yükleme ve P25/P26 yapılandırması doğrulandı. Servo arızası giderildi veya motorlar fiziksel çalıştı denilemez. Kullanıcının büyük servo sinyalini P27'den P26'ya güç kesikken geri taşıması gerekiyor. Ardından tek fiziksel deneme; sonuç değişmezse servo fişinde besleme ve fiziksel PWM ölçümü/kısa kablo izolasyonu gerekir. Kamera kartına işlem yapılmadı.
