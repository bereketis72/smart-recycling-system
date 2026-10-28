# Donanımsız çalışma planı

İlk iki işin23Ekimilerlemesi: kayıtlı12hata karesi incelendi; bazıgerçeketiketlerin hedefle uyuşmadığı görüldü, yeniden eğitim yapılmadı. Seri hata ayrımı/yanıtbekleme/flaştemizleme/JPEGdoğrulama iyileştirildi;29donanımsıztest veJSkontrolü geçti. Donanımda etkinleştirme/kabul henüz yok. [Ayrıntı](KAMERA_BAGLANTI_INCELEME_2026_10_23.md).

## 23 Ekim 2026 kullanıcı durumu

Kullanıcı şehir dışında ve donanıma erişemiyor; bekleme süresini yazılım ve hazırlıkla değerlendirmek istiyor. Bu,21 Ekim fiziksel arasını kaldırıp donanım testi yapmak anlamına gelmez. USB, kamera çekimi, firmware yüklemesi, servo hareketi, canlı hizmet başlatma/durdurma veya veritabanına test olayı gönderme yapılmadı. Otomasyon kurulmadı; aşağıdaki işler sohbet içindeki çalışma planıdır.

## Öncelikli işler ve teslim ölçütleri

| Sıra | İş | Donanımsız yapılabilecek somut çıktı | Dönüşte doğrulanacak |
|---|---|---|---|
|1|Kamera hatalarının incelenmesi|Kayıtlı etiket/tahmin karşılaştırması; sürüm ve sahne koşullarına göre incelenecek hata listesi|Sabit ışıkta farklı gerçek nesnelerle bağımsız başarı kontrolü|
|2|Kamera bağlantısının dayanıklılığı|Port başka programda, aygıt yok, firmware protokolü farklı ve zaman aşımı için ayrık hata mesajları; otomatik firmware üzerine yazmadan açıklayıcı hata|GerçekUSB kopması ve başka programla port çakışması|
|3|Kontrol ve takip akışı|Mevcut simülasyon altyapısında belirsiz tahmin/dolu kutu/kayıp veya eski sensör verisi senaryolarını gerçek veriden ayrı geliştirmek|Gerçek sensör telemetrisi, motor hareketi ve telefonla bütünleşme|
|4|Montaj ve kabul hazırlığı|Mevcut yeniden kurulum tablosuyla tutarlı bağlantı listesi, ölçülmesi gereken mekanik noktalar, nesne kimlikli kabul kayıt düzeni|Gerçek boylar, LED voltajı, servo açıları ve güç altında davranış|

Simülatör/API/MSSQL/Flutter yazılım akışı daha önce çalıştırıldı; sıfırdan yeniden yapılacak gibi sunulmayacak. Yeniden eğitim, yeni bağımsız kamera verisi ve veri incelemesi olmadan rastgele başlatılmayacak. Mevcut model, eşikler ve aktif kamera ayarları bu hazırlık aşamasında değiştirilmedi. Kesin mekanik kesim ve kablo boyları masa başından uydurulmayacak. GitHub yayımlama önceki yetkilendirme kapsamında yok.

## Başlanan ilk iş ve gerçek sonuç

Salt okunurSQLite incelemesi için `scripts/review_camera_trials.py` eklendi. Yeni görüntü veya model çıkarımı kullanmadan, yalnız `source=usb_camera` kayıtlarında geçerli gerçek etiket/tahmin sayımlarını çıkarıyor. Etiketsiz veUSB dışı kayıtları ayırıyor, model skoru0,80 veya üzerindeki etiket uyuşmazlıklarını ayrı sayıyor. Ham fotoğraf veSQLite değiştirilmedi.

23 Ekim yerel mevcut kayıt sonucu:144USB denemesi;114 etiketsiz,30 etiketli. Etiketli kayıtlarda5 eşleşme/25 uyuşmazlık;9 yüksek skorlu uyuşmazlık: plastik→kağıt4,cam→metal1,cam→kağıt4. Sonuç `data/camera_review/summary_20261023.json` içinde. Tek nesnenin tekrarları, geçmiş model/kamera ayarları ve kullanıcı etiketleri karıştığı için bu sayımlar **genel doğruluk oranı değildir**. Sayımlardan modelin güncel başarı oranı çıkarılmadı. Görev, yeniden eğitim veya kalibrasyon başarısı sayılmaz.

Doğrulama: betik gerçek yerelSQLite'ımode=ro açıp hatasız çıktı verdi;144=114+30 ve30=5+25 muhasebesi tutarlı. Tüm mevcut kayıtlarUSB kaynaklı çıktı; USB dışı dışlama yolu bu gerçek çalışmada örneklenmedi. Kod yalnız standartPython kütüphanelerini kullanır. Mevcut tüm testler gerekçesiz tekrarlanmadı. Bundan sonraki somut iş bu sayımların dayandığı hata kayıtlarını model/sahne gruplarına ayırmak ve ardından bağlantı hatalarını anlaşılır hâle getirmektir.
# 28 Ekim devam kaydı

Üçüncü yazılım adımında PC/sensör başlatıcılarının sabit Python ve varsayılan COM5 bağımlılığı kaldırıldı; dosya/paket ön kontrolü ve açık hizmet kimliği denetimi eklendi. Mobil takip SQLite/demo varsayılanına geçti; MSSQL ayrıca seçilir.38 farklı test ve iki PowerShell ön kontrolü geçti. Donanım, gerçek veritabanı ve temiz başka bilgisayar kurulumu doğrulanmadı. [Ayrıntılı kayıt](BASLATICI_KURULUM_2026_10_28.md).
