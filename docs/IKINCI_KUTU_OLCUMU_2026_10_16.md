# İkinci kutu sensörü — 16 Ekim 2026

- Kullanıcı ikinci kutunun ölçümünün de alınmasını istedi. Sıra, üçüncü kutu montajından önce ikinci kutunun ölçümüne çevrildi.
- Tek sensör test bağlantısı tarif edildi: TRIG13, ECHO34; ECHO a10, 1 kΩ b10–b15, 2 kΩ c15–c20, P34 d15, sensör GND a20, ESP32 GND d20; VCC 5V. Kullanıcı bağlantı sonrası “hazır” dedi. Yeni bağlantı fotoğrafı yok; fiziksel sensör kimliği kullanıcı bildirimiyle 2 olarak takip ediliyor.
- Yerel ekran kapalıydı; mevcut başlatıcıyla yeniden açıldı. COM8'e ikinci seri bağlantı açılmadan `/state` kullanıldı. Yazılım yüklenmedi, motor komutu gönderilmedi.
- İlk kontrol penceresi: 13 geçerli yanıt, sıfır zaman aşımı ve sıfır geçersiz yanıt. Aralık 23,9–24,7 cm, ortanca 24,3 cm; son okuma 23,9 cm, yaşı 0,17 saniye. Ham kayıt: `data/sensor_trials/live_20261016_160328_660216.jsonl`.
- Ekranın başlangıç referansı 10 cm idi; bu ikinci kutunun cetvel ölçüsü değildir, hata/ofset hesabında kullanılmadı. Boş kutu varsayımıyla okuma alındı; kullanıcıdan ikinci kutunun sensör ön yüzü–taban cetvel ölçüsü istenecek.
- Sonraki adım: ikinci kutunun gerçek boş mesafesini kullanıcıdan almak, ardından düz sert hedefle tek kısa kontrol. Doluluk eşiği ve nihai kalibrasyon tamamlanmadı.

## Kullanıcının cetvel bildirimi

Kullanıcı ikinci kutunun boş mesafesini **“24 civarı”** olarak bildirdi. Bu yaklaşık 24 cm referanstır; hassas 24,0 cm ölçümü değildir. Önceki 24,3 cm sensör ortancasıyla yaklaşık uyumludur; kesin +0,3 cm ofset çıkarılmadı ve ham ölçüme düzeltme uygulanmadı. Yeni seri okuma bu bildirim sırasında alınmadı. Sonraki tek kontrol: sensörün metal gözlerinin ön yüzünden cetvelle 12 cm uzakta, gözlere paralel düz sert karton/kitap kapağı tutmak; hazır bildirimi sonrası canlı API'den okumak. Nihai yakın mesafe/doluluk eşiği hâlâ açık.

## 12 cm hedef kontrolü

Kullanıcı düz sert hedefi 12 cm uzaklığa yerleştirme isteğine “hazır” dedi. `/state` başlangıç sayımı 509, altı saniye sonraki sayım 521: bu yeni 12 örneğin tamamı geçerli, aralık 11,4–12,7 cm, ortanca 11,75 cm (yaklaşık 11,8 cm). Son örnek yaşı 0,36 saniye. Hedef konumu fotoğrafla ayrıca doğrulanmadı. Aynı JSONL dosyasında kayıt sürüyor.

Servis başlangıcından beri toplam 13 zaman aşımı vardı; bu kayıplar yeni altı saniyelik pencereye ait değildi ve silinmedi. Ekranın referans alanı hâlâ başlangıç değeri 10 cm; değerlendirme kullanıcıya tarif edilen 12 cm hedefe göre yapıldı, ham ölçüm değiştirilmedi. Bu kısa test yaklaşık 12 cm hedefin algılandığını gösteriyor; %80 doluluk için yakın mesafe kabulü veya nihai kalibrasyon değildir. Sıradaki fiziksel adım USB ve adaptörü çıkarıp üçüncü kutunun sensör montajına geçmek.
