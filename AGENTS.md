# BTU çalışma ve kayıt kuralları

## Kullanıcının kalıcı isteği

Kullanıcı her geliştirme ve fiziksel deneme adımının korunmasını, proje sonunda GitHub'a aktarımın kolay olmasını istedi. Sohbet belleğine güvenmek yerine proje dosyalarını güncel tut.

## Çalışmaya başlarken

1. `docs/PROJE_GUNLUGU.md` güncel özetini ve açık işleri oku.
2. Sensör/montaj işinde `docs/SENSORLER_DEVAM_NOTU.md` dosyasını oku. Kullanıcının fiziksel numaraları esastır; geçmiş test sıra numaralarını fiziksel etiketlerle kanıtsız eşleştirme.
3. İlgili tarihli test raporunu incele. Tarihsel raporların sonraki gelişmelerle geçersizleşmiş kısımlarını güncel başarı gibi sunma.

## Her anlamlı adımın sonunda

- Kod/donanım değişikliğini, nedenini, doğrulama yöntemini, gerçek sonucu ve sıradaki işi tarihli kayda yaz. Kullanıcıdan gelen ölçü/düzeltmeleri ayrıca belirt.
- `docs/PROJE_GUNLUGU.md` özetini ve ilgili devam notunu güncelle. Ayrıntıları ilgili raporda tut; ana günlüğe bağlantı ver.
- Fiziksel bağlantının değiştiği biliniyor ama nasıl değiştiği bilinmiyorsa bunu açıkça kaydet. Kullanıcı gözlemi, seri komut yanıtı, masa testi, derleme ve tam sistem kabulünü ayrı tut.
- Başarısız testleri silme veya geçmişe dönük başarılı sayma. Dosya adında eski/yanlış hedef varsa kaydı koru, gerçek ölçüyü raporda düzelt.
- Canlı ekran USB'yi tutuyorsa ikinci seri bağlantı açma. `docs/CANLI_SENSOR_EKRANI.md` ve yerel `/state` arayüzünü kullan.
- Ölçüm kaybını dolu/boş veya 0 cm sayma; eski ölçümü güncel gibi sunma. Kalibrasyon ve otomatik fiziksel hareketi doğrulama olmadan tamamlandı işaretleme.
- Aynı denemeyi yeni bir soru veya gerekçe olmadan tekrarlatma. Kullanıcı uzun tekrarlar yerine somut montaj adımları istiyor.

## GitHub hazırlığı

- `docs/GITHUB_HAZIRLIK.md` dosyasını takip et. Kişisel fotoğraflar, erişim anahtarları, gerçek Wi-Fi/veritabanı ayarları, çalışma günlükleri ve yerel araç kurulumlarını sürüme ekleme.
- Kaynak, bağımlılık tanımları, örnek ayarlar, güncel model kimliği/lisansları, testler ve anonimleştirilmiş raporlar korunmalı.
- Kullanıcı proje bittiğinde GitHub'a aktarmayı planlıyor. Bu talimat tek başına şimdi uzak depo oluşturma veya yayımlama isteği değildir. Yerel kayıtla yayımlanmış Git geçmişini birbirine karıştırma.
- Gelecekte Git deposu açıldığında önce `.gitignore` ve eklenecek dosyaları kontrol et; anahtar veya ham fotoğrafları geçmişe sokma.
