# Üçüncü kutu — 16 Ekim 2026

Kullanıcı üçüncü kutunun montajı sonrası kabloların hazır olduğunu bildirip kontrol istedi. İkinci sensörün dört kablosunun üçüncüye pin yazılarına göre taşınması tarif edilmişti; mevcut test TRIG13/ECHO34 ve 1 kΩ/2 kΩ bölücüyü kullanıyor. Yeni fotoğraf yok; fiziksel kimlik kullanıcı bildirimiyle 3 olarak izleniyor.

Boş kutu kontrolü, COM8'i zaten tutan canlı ekranın `/state` arayüzünden yapıldı. Altı saniyede toplam yanıt sayımı 709'dan 722'ye çıktı: 13 yeni geçerli örnek, 24,8–25,3 cm, ortanca 24,8 cm. Zaman aşımı toplamı 14'te kaldı; bu yeni pencerede kayıp yok. Geçersiz yanıt sayımı sıfır. Son örnek yaşı 0,02 saniye. Önceki toplam kayıplar üçüncü kutunun yeni testi gibi yorumlanmadı.

Ham dosya: `data/sensor_trials/live_20261016_160328_660216.jsonl`. Ekranda kalan 10 cm referansı üçüncü kutuya ait cetvel ölçüsü değil; ofset hesabında kullanılmadı. Kod yüklenmedi veya motor komutu gönderilmedi.

Sonraki adım: üçüncü kutunun sensör ön yüzü–taban cetvel mesafesini kullanıcıdan almak, sonra düz sert hedefle kısa kontrol yapmak. Boş kutuda ölçüm alınması nihai doluluk kalibrasyonu veya yakın mesafe kabulü değildir.

## Cetvel referansı

Kullanıcı sensör ön yüzü–taban mesafesini **24,5 cm** bildirdi. Önceki sensör ortancası 24,8 cm ile fark +0,3 cm; bu tek karşılaştırmadan kalıcı ofset çıkarılmadı, ham ölçüm değiştirilmedi. Bu bildirim sırasında yeni elektronik ölçüm alınmadı. Sıradaki kontrol: metal gözlerin ön yüzünden cetvelle 12 cm uzakta, gözlere paralel düz sert karton veya kitap kapağı; kullanıcı hazır dediğinde kısa canlı API okuması. Nihai doluluk eşiği hâlâ açık.

## Cetvelle 12 cm hedef

Kullanıcı “hazır 12 cm ölçtüm” dedi. Canlı `/state` altı saniyelik kontrolünde sayım 1282'den 1294'e çıktı. Yeni 12 yanıtın tamamı geçerli: 11 örnek 11,6 cm, bir örnek 12,0 cm; aralık 11,6–12,0 cm, ortanca 11,6 cm. Bu pencerede sıfır yeni zaman aşımı ve sıfır geçersiz yanıt; son örnek yaşı 0,39 saniye. Ham kayıt aynı JSONL dosyasında. Ekrandaki eski 10 cm referansı kullanılmadı; gerçek kullanıcı referansı 12 cm. Ham veriye ofset uygulanmadı.

Üçüncü kutunun boş ve 12 cm hedef temel kontrolleri kaydedildi. Bu sonuç nihai doluluk eşiği veya yakın mesafe kabulü değildir. Sonraki fiziksel adım USB/adaptör çıkarılıp dördüncü kutunun sensörünü üst orta konumda gözleri tabana bakacak şekilde yerleştirmektir.
