# Beşinci kutu — 16 Ekim 2026

## Uyarının temizlenmesi — kullanıcı bildirimi

Karton kaldırma isteğinden sonra kullanıcı **“kalktı”** diyerek uyarının temizlendiğini doğruladı. Bu aşamada yeni ekran görüntüsü veya API ölçüm penceresi alınmadı; kesin dönüş mesafesi/%0 ayrıca doğrulanmış sayılmadı. Önceki uyarı ekranıyla birlikte beşinci sensörün yerel alarm çıkışı görsel, temizlenmesi kullanıcı bildirimi düzeyinde kayıtlı. Aynı fiziksel test tekrar istenmeyecek.

Sıradaki somut adım USB ve adaptörü çıkarıp mevcut ESP32, breadboard, direnç ve kablo yerleşimini fotoğrafla belirlemek; ardından ortak çoklu sensör bağlantısını planlamak. Mevcut tek sensör firmware'i TRIG13/ECHO34 kullanıyor; son çoklu pin planı/firmware geçişi yapılmadan başka pinlerde okuma var sayılmayacak. Ortak çalışma ve telefon bildirimi açık.

## Gerçek yakın hedef uyarısı — kullanıcı ekranı

Yaklaşık 3,5 cm hedef isteğinin ardından kullanıcı ekran görüntüsü gönderdi: güncel mesafe **2,8 cm**, **%88,3 doluluk · Kutu dolmak üzere** uyarısı; son geçerli pencere ortancası 3,3 cm, aralığı 2,8–4,7 cm. Bu sensörde yerel uyarı çıkışı görsel olarak doğrulandı. Hedefin tam cetvel mesafesi yeni bildirimle doğrulanmadığı için bu görüntü 3,5 cm hassasiyet kalibrasyonu değildir. Toplam 1636 yanıt/83 yankı kaybı birikimli sayaçtır, bu hedef penceresinin kayıp sayısı olarak yorumlanmadı. Ham fotoğraf sürüme eklenmedi. Şimdi karton kaldırılıp boş durumda uyarının temizlendiği kontrol edilecek; ortak beşli kablolama henüz yok.

Kullanıcı beşinci sensörü kutunun üst ortasına, gözleri tabana bakacak şekilde yerleştirme ve dördüncü sensörün dört kablosunu pin yazılarına göre taşıma isteğine “hazır” dedi. Yeni fotoğraf yok; fiziksel numara ve bağlantı değişimi kullanıcı bildirimiyle takip ediliyor. Mevcut TRIG13/ECHO34 test devresi ve gerilim bölücü korunması tarif edildi; ortak beşli devre henüz kurulmuş sayılmıyor.

Boş kutu `/state` kontrolünde altı saniyede sayım 967'den 979'a çıktı: 12 yeni geçerli örnek, 24,1–25,0 cm, ortanca 24,5 cm. Bu pencerede yeni zaman aşımı/geçersiz yanıt sıfır; son yanıt yaşı 0,39 saniye. Ortak 24 cm referansla canlı yüzde 0, uyarı false. Ham kayıt: `data/sensor_trials/live_20261016_181518_859040.jsonl`. Başka seri okuyucu açılmadı, firmware yüklenmedi.

Bu sonuç beşinci kutunun boş temel okumasını doğrular; bu sensörde yakın hedef uyarısı henüz doğrulanmadı. Sonraki tek kısa adım düz sert hedefi metal gözlerin ön yüzünden yaklaşık 3,5 cm uzağa yerleştirip mevcut ortak alarm kuralının bu sensörde de çalıştığını kontrol etmek. Yeniden ayrı cetvel kalibrasyonu veya kod yazımı gerekmiyor. Ardından ortak kablolama/çoklu sensör ve telefon/firmware bütünleşmesi açık.
