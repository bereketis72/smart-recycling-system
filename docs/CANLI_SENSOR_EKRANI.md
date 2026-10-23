# Canlı sensör ekranı

Son güncelleme: COM8'e `multi_sensor_test` yüklendi; `BIN 1..5` satırları ekranda beş bağımsız karta dönüşür. `/state` `bins` listesi her sensörün güncel durumu, mesafesi, yüzdesi ve uyarısını içerir. Eski tekli satırlar için uyumluluk korunur. [Çoklu test raporu](COKLU_SENSOR_TESTI_2026_10_16.md).

16 Ekim güncellemesi: ekran artık 24 cm boş referansla yüzde ve art arda üç geçerli <=4 cm ölçümde “Kutu dolmak üzere” uyarısı gösterir. Üç >4 cm okumada uyarı temizlenir. Geçersiz/kayıp/eski veride doluluk bilinmiyor; telefon bildirimi bağlı değildir. Güncelleme sonrası sayfayı yenile. [Kural, test ve kapsam](DOLULUK_KURALI_2026_10_16.md).

Başlatmak için proje klasöründeki `SENSOR_EKRANI.cmd` dosyasını aç. Ekran adresi: http://127.0.0.1:8891 . Yalnız bu bilgisayardan erişilir.

ESP32'nin `sensor_test` yazılımı değişmedi. Ekran CP2102 cihazını otomatik bulur; seri bağlantıyı 115200 baud ile, DTR/RTS pasif olarak açar ve eski tamponu boşaltır. USB çıkarılırsa yeniden bağlantı bekler. Servo komutu veya yazılım yükleme işlemi göndermez.

Cetvelle ölçülen mesafeyi girip **Bu denemeyi başlat** düğmesine bas. Bu işlem sadece referansı ve deneme sayımlarını değiştirir; sensörün ham ölçümüne düzeltme uygulamaz. Son 20 geçerli mesafe için ortanca/aralık, deneme boyunca toplam yanıt ve yankı kaybı sayısı gösterilir. Hata anında veya son yanıt 3 saniyeden eskiyse canlı mesafe gösterilmez. Önceki geçerli okumaların istatistikleri ayrı kutularda son 20 geçerli okuma olarak etiketlidir.

Ham örnekler, deneme başlangıcı, UTC zamanı ve cetvel referansı `data/sensor_trials/live_*.jsonl` dosyasına otomatik kaydedilir. Başlatıcı süreç kimliği ve sunucu günlükleri `data/service_logs/sensor_panel.*` dosyalarındadır.

## Sonraki kontrolleri yapacak asistan için

Ekran çalışırken USB portunu başka bir betikle açma. `GET http://127.0.0.1:8891/state` mevcut durumu, son 40 yanıtı, yaşlarını ve JSONL kayıt dosyasının yolunu verir. Güncel örneklerden analiz yap; son 20 geçerli istatistiğin daha eski başarılı okumalar içerebileceğini unutma. Başka seri araca geçmeden önce yalnız bu servisin sürecini doğrulayıp kapat.

## 16 Ekim 2026 doğrulaması

- Python sözdizimi ve yerel sayfanın HTTP 200 yanıtı doğrulandı.
- Donanımdan bağımsız geçici klasörlü kontrollerde geçerli ölçüm gösterimi, zaman aşımında mesafenin temizlenmesi, eski ölçümün gizlenmesi ve yeni denemede sayımların temizlenmesi doğrulandı. Bu kontroller canlı kayda örnek eklemedi.
- Geçersiz 0 cm referansı HTTP 400 ile reddedildi.
- Gerçek cihaz COM8'e bağlandı. İlk durum kontrolünde 59 yanıtta sıfır zaman aşımı; son 20 geçerli okuma 10,9–11,3 cm, ortanca 10,9 cm görüldü. O andaki gerçek hedef mesafesi kullanıcı tarafından yeniden doğrulanmadığından bu değerler 10 cm kalibrasyon başarısı olarak işaretlenmedi. Canlı kayıt: `data/sensor_trials/live_20261016_000919_771546.jsonl`.
- Önceki 5/8/10 cm başarısız denemelerinin nedeninin çözüldüğü veya tüm malzemelerle güvenilir doluluk algılandığı sonucu çıkarılmadı.

## Kullanıcının cetvel düzeltmesi — 16 Ekim

Kullanıcı ilk kontrolden sonra gerçek cetvel mesafesini **12 cm** olarak doğruladı. Önceki 12,3 cm ortancanın bu gerçek referansla farkı +0,3 cm'dir; eski 10 cm girişine göre +2,3 cm fark sabit sensör hatası değildir. `/trial` üzerinden referans 12 cm yapılıp yeni deneme başlatıldı. Sonraki 6 saniyede 12 geçerli yanıt, sıfır yankı kaybı; aralık 14,5–15,0 cm, ortanca 14,9 cm görüldü. Bu yeni okuma dizisi önceki fiziksel konumla eşleştirilmedi; hedefin yeni konumu bilinmiyor. Kullanıcı sonraki denemelerde hedefi sabitleyip güncel cetvel mesafesini girerek kontrol istemeli. Ham ölçüme düzeltme uygulanmadı.

## İlk kullanıcı denemesinin kontrolü — 16 Ekim, yaklaşık 00:11

Kullanıcının “şimdi kontrol et” isteği üzerine `/state` ve JSONL'deki son deneme okundu. Deneme referansı 10,0 cm; başlangıç UTC 2026-10-15 21:10:43 (İstanbul 16 Ekim 00:10:43). Kontrol anında 92 yanıtta sıfır zaman aşımı veya geçersiz ölçüm vardı. Son 20 yanıtın tamamı geçerli, aralık 12,3–12,7 cm, ortanca 12,3 cm; son yanıt yaşı 0,49 saniye. Girilen 10 cm referansına göre ortanca farkı +2,3 cm. Gerçek fiziksel cetvel mesafesi ayrıca doğrulanmadığından sabit sensör hatası veya başarılı 10 cm kalibrasyonu sonucu çıkarılmadı; ham ölçüm düzeltilmedi.
