# GitHub'a aktarım hazırlığı

## Her geliştirmeden sonra gönderim — 26 Kasım 2026

Kullanıcı bütün gerekli değişikliklerin her anlamlı geliştirme sonunda GitHub'a gönderilmesini kalıcı olarak istedi. Mevcut private `bereketis72/btu-projesi` deposunda ilgili kaynak, test, bağımlılık, örnek ayar ve gerekli anonim teknik belgeler kontrol edilip commit/push edilir. Kullanıcının yeniden hatırlatması beklenmez.

Gönderim öncesinde durum ve açık dosya listesi denetlenir; ilgili kaynakların atlanmadığı kontrol edilir. Kişisel fotoğraflar, anahtarlar, gerçek ayarlar, ham veri/çalışma günlükleri ve yerel kurulum/derleme çıktıları gönderilmez. İlgisiz kullanıcı değişiklikleri topluca eklenmez. Gereken teknik sonuçlar anonim kullanım veya rapor belgesinde korunur.

Başarılı push sonrasında uzak dalın SHA'sı yerel commit ile karşılaştırılır. Yerel commit veya dosya kaydı tek başına GitHub gönderimi değildir. Başarısız gönderim açıkça bildirilip çözülür; başarı gibi sunulmaz. Bu talep repo görünürlüğünü değiştirme veya geçmişi yeniden yazma yetkisi değildir; aşağıdaki public hazırlığı korunur.

## Public geçişinden önce zorunlu sadeleştirme

**26 Ekim 2026 kalıcı kullanıcı isteği:** Proje public yapılmadan önce gereksiz dosyalar ve geliştirme kalıntıları ayıklanacak. Private geliştirme deposunun mevcut içeriği doğrudan görünürlük değiştirilerek yayımlanmayacak. Bu istek bugün dosya silme veya public yapma talimatı değildir.

- Tekrarlı veya geçersizleşmiş notlar, geçici deneme betikleri, eski model raporları ve makineye özgü ayrıntılar incelenip gerekli olanlar güncel belgelerde birleştirilecek. Kullanılmayan içerik özel arşivde korunabilir; başarısız deneyler geçmişe dönük başarılı gösterilmeyecek.
- Çalışan kaynaklar, kurulum ve kullanım belgeleri, gerekli testler, yeniden üretim için gereken eğitim kodu/ayarları, model kaynağı/lisansları ve gerçek sınırlamalar korunacak. Test veya eğitim klasörleri sırf adları nedeniyle topluca silinmeyecek.
- Yalnız son dosya ağacı değil Git geçmişi de kontrol edilecek. Yeni commit ile silinen dosyalar eski commitlerden erişilebilir kalır; sırf güncel dalın sadeleşmesi eski içeriği gizlemez.
- İnceleme sonucuna göre özel geliştirme geçmişini koruyup ayrı temiz bir public dağıtım veya geçmiş düzenleme seçenekleri değerlendirilecek. Geçmişi yeniden yazma/force push işlemi kendiliğinden yapılmayacak.
- Kullanıcıya yayımlanacak somut dosya kapsamı gösterilecek; sadeleştirme ve gizli bilgi/lisans kontrolü tamamlanınca public geçişi ele alınacak. Şimdiki görünürlük private kalır.

**24 Ekim2026 güncel durum:** Kullanıcı artıkprivate depo açılmasını istedi. `https://github.com/bereketis72/btu-projesi` oluşturuldu; yerelmain dalındaki285dosyalık ilkcommit `dcfea6c` başarıyla gönderildi. Aşağıdaki16Ekim “henüzdepo/yüklemeyok” kayıtları tarihsel kaldı. Kaynaklar ve tarihliteknikraporlar sürümde; data/,tmp/,output/,references/,yerelayarlar ve eğitimaraçıktıları hariç. [İlk aktarım ve denetim](GITHUB_BASLANGIC_2026_10_24.md). DepoPrivate;Publicgeçiş yapılmadı.

Son kontrol: 16 Ekim 2026. Kullanıcının hedefi proje tamamlandığında GitHub'a aktarmak. Henüz uzak depo oluşturulmadı veya dosya yüklenmedi. Çalışma klasörü kontrol sırasında Git deposu değildi; `.gitignore` olması tek başına sürüm geçmişi veya yedek oluşturmaz.

## Sürümde korunacak içerik

- Kontrol/kamera/sensör/servo kaynakları, PlatformIO tanımı, model hazırlama kodu ve örnek `secrets.example.h`.
- Python backend, simülatör, betikler, web arayüzleri, Flutter kaynakları ve veritabanı şeması.
- Bağımlılık tanımları ve tekrar kurulum komutları.28 Ekim PC/sensör başlatıcılarında sabit kullanıcı/Python yolu kaldırıldı; [kurulum rehberi](KURULUM.md) eklendi. Başka bilgisayarda temiz kurulum henüz doğrulanmadı; tarihsel araç betiklerinin tamamı taşınabilir sayılmaz.
- Test kaynakları; çalıştırıldığı tarih, ortam ve gerçek sonucu gösteren raporlar.
- Aktif modelin sürümü, boyutu/checksum'ları, sınıf sırası, veri kaynağı/lisansları, değerlendirme raporu ve sınırlamaları. Aktif INT8 dosyası mevcut; eğitim verisi ve eğitim ağırlıkları için dağıtım seçimi ayrıca yapılacak.
- Nihai pin/bağlantı ve güç tablosu, fiziksel sensör etiketi–kutu eşlemesi, doğrulanmış kalibrasyon tablosu, mekanik yerleşim ve kişisel bilgi içermeyen montaj görselleri.
- `docs/PROJE_GUNLUGU.md`, tarihli test notları ve açık işler. Geçmişte başarısız olan denemeler de korunmalı.

## Yerelde kalacak içerik

-19 Ekim renk çalışmasının gerçek nötr referansları, aktif/deneysel kamera profilleri ve ekran görüntüleri`data/camera_calibration/`/`data/color_research/` altında kalır. `ml/spatial_color.py`, ilgili testler ve anonim sonuç raporu kaynak kapsamında korunur. Kırpılmış/çevrimdışı renk başarısı tam sistem kabulü gibi sunulmayacak.

- `data/`: ham kamera fotoğrafları, seri port günlükleri, yerel veritabanları, telefon erişim anahtarı, gerçek MSSQL ayarları, sürücü/paket kurulumları.
- Gerçek Wi-Fi/parola/erişim anahtarları; `.env` ve gerçek `secrets.h` dosyaları. Örnek ayarlar gerçek değer içermemeli.
- `.pio`, Flutter/Python önbellekleri, yerel derleme klasörleri, süreç kimlikleri ve geçici dosyalar.
- Eğitim ağırlıkları (`.keras`, `.h5`) ve yeniden üretilebilen büyük model C başlıkları varsayılan olarak hariç. Bunlar silinmez; gerekirse daha sonra ayrı model dağıtımı ve lisans incelemesiyle paylaşılır.
- Kullanıcının yüklediği özel fotoğraflar, kart/kişisel bilgi içerebilen kareler ve üçüncü taraf varlıklar otomatik olarak depoya alınmaz. Paylaşılacak teknik fotoğraflar seçilip kişisel kısımlar çıkarılmalı.

`data/` hariç tutulduğu için ham deney kanıtları GitHub'da kendiliğinden bulunmayacak. Tarihli raporlar sürüme alınır; gerekli ham kanıtlar paylaşım öncesinde seçilip anonimleştirilerek ayrı bir kanıt klasörüne kopyalanır. Yerel kayıtların yedeği ayrıca korunmalıdır.

## Şimdiden yapılan kontroller

- Kaynak ve tarihli raporlar dosyalarda mevcut; merkezi devam kaydı oluşturuldu.
- Ana README'nin eski model metni tarihsel olarak etiketlendi; güncel v4 model ve fiziksel durum bağlantıları eklendi.
- `.gitignore` güncellendi. Henüz dosyalar Git'e eklenmediği için kapsamın `git status`/`git check-ignore` ile son doğrulaması yapılmış değildir.
- Kök `.gitignore` kuralları ayrı geçici bir Git deposunda 15 dosya yolu senaryosuyla doğrulandı: yerel anahtar/ayar, günlük, önbellek ve ağırlıklar hariç; örnek ayar, aktif INT8 model ve kaynak/not dosyaları dahil. Bu, çalışma klasöründe Git deposu oluşturmadı ve iç içe klasör kurallarının nihai staging denetiminin yerini tutmaz. Güncellenen Markdown belgelerinde 23 yerel bağlantı kontrol edildi; bozuk bağlantı yok.
- Kaynak ağacında `data`, geçici dosyalar ve bilinen araç/derleme önbellekleri hariç yapılan dosya boyutu taramasında 40 MiB üzeri dosya görülmedi. Bu tarama depo içeriğinin tamamının yayıma hazır olduğu veya lisans/anahtar denetiminin tamamlandığı anlamına gelmez.

## Aktarım günündeki sıra

1. Güncel README'yi final davranışa göre düzenle; simülasyon, PC çıkarımı ve gerçek cihaz işlevlerini açıkça belirt. Tarihsel ilk hazırlık metnini gerekirse arşive taşı.
2. Nihai bağlantı çizimi, güç dağıtımı, kullanıcı etiketlerine göre sensör/kutu tablosu, ölçülmüş eşikler ve servo açılarını tamamla. `CALIBRATION_CONFIRMED` durumunu gerçek son doğrulamayla eşleştir.
3. Başka bilgisayarda kurulum için bağımlılık ve model hazırlama adımlarını doğrula. Makineye özgü Python/COM/IP varsayımlarını belgeleyip gerektiğinde yapılandırılabilir yap.
4. Uygun testleri ve fiziksel uçtan uca kabulü çalıştır; tarihli sonuçları yaz. Ölçülmemiş başarı oranlarını veya planlanmış işleri tamamlandı sunma.
5. Veri/model/varlık lisanslarını ve projenin kendi lisansını kesinleştir. Kullanıcı adına yeni bir lisans tercihi varsayma.
6. Yerel Git deposunu oluştur; eklenecek dosyaları ve `.gitignore` kapsamını gözden geçir. Özellikle `git status --short --untracked-files=all`, `git diff --cached --stat` ve gizli bilgi/büyük dosya incelemesiyle ilk sürümü doğrula.
7. Kullanıcının belirlediği hesap, depo adı ve görünürlükle GitHub deposunu oluştur/bağla; onaylanmış kapsamı gönder. Bu aşamadaki yayımlama isteğini gelecekteki iş planından ayrı değerlendir.

## Açık işler

- Kalan sensörlerin montajı ve gerçek kalibrasyonu.
- Servo mekanizması, ortak kablolama ve yük altında çalışma.
- Kamera renk/tanıma güvenilirliği ve cihaz içinde model doğrulaması.
- Gerçek nesneyle tam ayırma çevrimi ve telemetri.
- Taşınabilir kurulum, dağıtılacak model dosyaları ve lisans kararı.
- Git başlangıcı, seçilmiş dosyaların kontrolü ve uzak depoya aktarım.
