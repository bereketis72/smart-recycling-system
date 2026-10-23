# Beş sensör — devreyi yeniden kurma tablosu

Kaydedildi: 17 Ekim 2026. Kullanıcının kutu ve sensör üzerindeki 1–5 numaraları korunacak. Bu tablo 16 Ekim'de ortak devrede çalıştırılan `multi_sensor_test` pin planıdır. Kullanıcı kabloların gerilmesi nedeniyle devreyi tamamen sökme kararı bildirdi; sökümün tamamlandığı henüz doğrulanmadı.

## Sökmeden önce

USB ve adaptörü çıkar. Sensörlerin ve kutuların numaralarını koru. Dirençleri 1 kΩ ve 2 kΩ olarak ayrı tut. Kartları/kabloları sökmek ESP32'ye yüklenen yazılımı silmez; fiziksel devre tekrar kurulmadan mevcut ölçümler güncel kabul edilmez.

## Ortak besleme

| Kablo | Gideceği yer |
|---|---|
| ESP32 5V | Breadboard kırmızı + güç rayı |
| ESP32 GND | Breadboard mavi − güç rayı |
| Her sensörün VCC ucu | Aynı + güç rayı |
| Her sensörün GND ucu | Aynı − güç rayı |

Aynı kenardaki güç raylarını kullan. Ray ortadan kesikse iki + yarısını birbirine, iki − yarısını birbirine ayrı jumperlarla bağla. + ile − birbirine bağlanmaz. Bu beşli sensör testinde harici adaptör ve servolar bağlı olmayacak.

## Sensör, direnç ve ESP32 bağlantıları

Tablo breadboard'un a–e tarafı içindir: aynı numaralı a–e delikleri birbirine bağlıdır; f–j tarafı orta yarıkla ayrıdır.

| Sensör/kutu | Sensör ECHO → | 1 kΩ uçları | 2 kΩ uçları | ESP32 ECHO pini → delik | GND jumperı | Sensör TRIG → |
|---|---|---|---|---|---|---|
| 1 | a2 | b2–b4 | c4–c6 | P35 → d4 | d6 → − ray | P14 |
| 2 | a10 | b10–b12 | c12–c14 | SVP / VP / GPIO36 → d12 | d14 → − ray | P18 |
| 3 | a18 | b18–b20 | c20–c22 | SVN / VN / GPIO39 → d20 | d22 → − ray | P19 |
| 4 | a26 | b26–b28 | c28–c30 | P32 → d28 | d30 → − ray | P21 |
| 5 | a34 | b34–b36 | c36–c38 | P33 → d36 | d38 → − ray | P22 |

Her sensör ayrı 1 kΩ + 2 kΩ çift kullanır: toplam beşer adet. GND jumperı sıradan bağlantı kablosudur. ECHO doğrudan ESP32'ye bağlanmaz: ECHO → 1 kΩ → ESP32 girişinin olduğu ara nokta → 2 kΩ → GND. ECHO ara noktaları ve TRIG hatları sensörler arasında ortaklaştırılmaz. Kabloların renginden pin görevi varsayma; sensör üzerindeki VCC/TRIG/ECHO/GND yazılarını esas al.

GPIO13/34 giriş sensörüne ayrılmıştır; beş kutu tablosunda kullanılmaz. Atık türü–kutu numarası eşleştirmesi henüz kesinleştirilmedi.

## Korunan yazılım ve test sonucu

- ESP32'ye yüklenen test: `firmware/src/multi_sensor_test.cpp`; PlatformIO ortamı `multi_sensor_test`. Motor çalıştırmaz.
- PC ekranı: `SENSOR_EKRANI.cmd`, http://127.0.0.1:8891/ . Kutu başına ayrı izleme; 24 cm boş referans, üç ardışık geçerli <=4 cm okumada yerel uyarı, üç ardışık >4 cm okumada temizleme. Kayıp/eski veri bilinmiyor.
- Beş kanalda fiziksel numara eşleşmesi ve tek tek uyarı/temizleme kontrolü söküm öncesi doğrulandı: [ortak devre test raporu](COKLU_SENSOR_TESTI_2026_10_16.md). Söküm bu tarihsel sonucu silmez; yeniden kurulan devrenin bağlantısı ayrıca kontrol edilir.
- Kalıcı kablo uzunluğu ve elektronik muhafaza yeri henüz tamamlanmadı. Kullanıcı yatay tek sıra istiyor. Telefon, giriş ve motorlu tam sistem entegrasyonu açık.

Önceki ayrıntılı bağlantı kaydı: [16 Ekim planı](ORTAK_SENSOR_BAGLANTISI_2026_10_16.md). Bu yeniden kurulum tablosu güncel ve tek başına kullanılabilir kayıttır.
