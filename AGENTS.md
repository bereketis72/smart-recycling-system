# BTU çalışma ve kayıt kuralları

## Kullanıcının kalıcı isteği

Kullanıcı her geliştirme ve fiziksel deneme adımının korunmasını istedi. **26 Kasım 2026 son talimatı:** Her anlamlı geliştirmeden sonra ilgili değişiklikleri mevcut private GitHub deposuna commit edip gönder; kullanıcıya tekrar hatırlatmak zorunda bırakma. Sohbet belleğine güvenmek yerine proje dosyalarını güncel tut.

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

## Kota ve arka plan görev kuralı

- **3 Aralık 2026 talimatı:** Arka planda kota harcayacak otomatik zamanlayıcı açma; yerel web/seri sunucularını yalnızca gerektiğinde başlat ve adım bittiğinde kapat.
- Yanıtları kısa tut; aktif sohbet uzadığında (özellikle çok sayıda tur veya fotoğraf biriktiğinde ya da Pazar günü aktif çalışmada) kullanıcıya tek satırla `/compact` yapmasını veya yeni sohbet açmasını hatırlat.

## GitHub hazırlığı

- `docs/GITHUB_HAZIRLIK.md` dosyasını takip et. Kişisel fotoğraflar, erişim anahtarları, gerçek Wi-Fi/veritabanı ayarları, çalışma günlükleri ve yerel araç kurulumlarını sürüme ekleme.
- Kaynak, bağımlılık tanımları, örnek ayarlar, güncel model kimliği/lisansları, testler ve anonimleştirilmiş raporlar korunmalı.
- Mevcut depo `bereketis72/btu-projesi` private geliştirme deposudur. Kullanıcının sürekli talebi, ilgili kod/test/bağımlılık ve gerekli anonim teknik belgelerin kontrol sonrası commit ve push edilmesidir. Yalnız yerel kayıt almak veya commit oluşturmak gönderim sayılmaz; uzak dalın commit kimliğini doğrula. Gönderim başarısızsa açıkça bildir ve düzelt; gönderildi diye sunma.
- Her gönderim öncesi `git status`, `.gitignore` ve eklenecek dosyaları kontrol et; ilgili kaynak dosyası atlanmadığından emin ol. Dosyaları açık listeyle ekle; kullanıcının ilgisiz değişikliklerini veya yerel özel kayıtları topluca ekleme. Çalışma kayıtlarını yerelde koru, paylaşılacak teknik sonucu anonim kullanım/rapor belgesine aktar.
- Bu sürekli gönderim yetkisi yeni depo oluşturma, public yapma, geçmiş yeniden yazma veya force push izni değildir. Public geçişi öncesinde `docs/GITHUB_HAZIRLIK.md` içindeki sadeleştirme ve gizli veri kontrolü yapılır.
