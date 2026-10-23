# Beş kutu için ortak bağlantı planı

**17 Ekim güncellemesi:** Kullanıcı komple söküm planladı. Eski test/USB aşamaları aşağıda tarihsel olarak korunur; çoklu firmware daha sonra başarıyla yüklendi ve beş kanal test edildi. Söküm sonrası kullanmak için güncel [yeniden kurulum tablosu](DEVREYI_YENIDEN_KURMA_TABLOSU.md) esas alınmalı.

## USB bağlantı isteği sonrası durum

Kullanıcı USB'yi bağlayacağını bildirdi. Mevcut `/state` üzerinden yapılan kontrolde `connected=false`, `status=disconnected`, hata “ESP32 USB bağlantısı bekleniyor.” idi. Eski port alanındaki COM8 canlı bağlantı kanıtı sayılmadı. Yeni ortak devre fotoğrafı gelmedi; kablolama doğrulanmış değil. Firmware yüklenmedi ve ikinci seri okuyucu açılmadı. Sonraki adım USB cihazı görününce yalnız motorları kapalı çoklu sensör testine geçmek; mevcut tek sensör ekranını beşli okuma gibi sunmamak.

16 Ekim: Kullanıcı doğrudan sensör/breadboard/ESP32 tablosu istedi. Aşağıdaki yeni yerleşim tarif edildi; uygulanması veya güç kesilmesi henüz doğrulanmadı. Eski a10/b10/b15/c15/c20 tek sensör yerleşimi bu planla değiştirilir; eski dirençler/kablolar kaldırılmadan üstüne eklenmez. Her modüle ayrı 1 kΩ/2 kΩ çift gerekir; envanter kullanıcıca henüz bildirilmedi.

USB ve adaptör çıkarılmışken yalnız sensör test kabloları/dirençleri sökülerek yeni düzen kurulacak. ESP32 yerinde kalabilir. Bu plan breadboard'un a–e tarafını kullanır, satırdaki a–e delikleri ortak, karşı f–j tarafı ayrıdır.

| Fiziksel sensör | ECHO | 1 kΩ uçları | 2 kΩ uçları | ESP32 ECHO bağlantısı | GND köprüsü | TRIG doğrudan |
|---|---|---|---|---|---|---|
| Kutu 1 | a2 | b2–b4 | c4–c6 | P35 → d4 | d6 → eksi ray | P14 |
| Kutu 2 | a10 | b10–b12 | c12–c14 | VP/P36 → d12 | d14 → eksi ray | P18 |
| Kutu 3 | a18 | b18–b20 | c20–c22 | VN/P39 → d20 | d22 → eksi ray | P19 |
| Kutu 4 | a26 | b26–b28 | c28–c30 | P32 → d28 | d30 → eksi ray | P21 |
| Kutu 5 | a34 | b34–b36 | c36–c38 | P33 → d36 | d38 → eksi ray | P22 |

Tüm sensör VCC uçları ortak kırmızı + raya; GND uçları ortak mavi − raya. ESP32 5V → + ray, GND → − ray. Yalnız aynı kenardaki ray çifti kullanılacak; güç rayları ortadan kesik olabileceği için aynı işaretli iki yarı ayrı jumperla köprülenecek (+ üst/alt, − üst/alt). + ve − birbirine bağlanmaz. Kutu TRIG hatları tabloda yazılı ESP32 pinine ayrı gider; ECHO hatları veya bölücü orta noktaları birleştirilmez. Harici adaptör/servolar bu aşamada bağlı olmayacak; ESP USB 5V ve harici 5V birleştirilmeyecek.

Pin planı mevcut `firmware/shared/settings.h` dizisindeki giriş indeksini korur: giriş sensörü TRIG13/ECHO34 için ayrılmıştır. Fiziksel kutular sırayla firmware sensor=1..5 pinlerine gider; bu sıra kategori/gerçek atık etiketi eşlemesini henüz kanıtlamaz. Giriş sensörü bu tabloda bağlanmaz. Mevcut yüklü `sensor_test` yalnız TRIG13/ECHO34 okur; yeni beşli planı okuyamaz. Kablolar tamamlanınca USB takılmadan bağlantı kontrolü ve motorları çalıştırmayan çoklu sensör test yazılımına geçiş gerekecek. Çoklu devre tamamlandı/firmware yüklendi diye kaydedilmedi.
