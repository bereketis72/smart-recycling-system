# BTU kısa sunum: anlatım ve olası sorular

Yaklaşık 7–9 dakika

Önce slayttaki ana fikri anlat. Altındaki soru-cevapları sunum öncesinde çalış; hepsini sunum sırasında okumak gerekmez.

Sunum: https://chatgpt.com/space/page_d5657332ee4c8191b1457b5715b3ecdb

## 1. Akıllı Geri Dönüşüm ve Otomatik Atık Ayırma

### Slayttaki içerik

BTU Projesi
Görüntü sınıflandırma, ESP32 kontrolü ve MSSQL kayıt sistemi

### Anlatım ve soru cevaplar

Açılış: Bu projede atığı tek girişten alıp görüntüsüne göre beş kutudan birine yönlendiren bir prototip geliştirdik. Kamera, sensörler, motorlar ve MSSQL aynı akışta çalışıyor. Amaç kaynağında ayırmayı kolaylaştırmak ve işlemleri izlenebilir kılmak.

Soru: Projenin özgün katkısı ne? Cevap: Yeni bir sinir ağı mimarisi icat etmekten çok, hazır bir mimariyi kendi veri hazırlığımız ve eğitimimizle uyarlayıp gerçek mekanik sistem, doluluk denetimi ve kalıcı kayıtla bütünleştirmek.

Kaynak: docs/PROJE_GUNLUGU.md, docs/WIFI_TAM_AKIS_VE_MSSQL_2026_12_19.md.

## 2. Amaç ve sistemin çalışma sırası

### Slayttaki içerik

1 — Giriş sensörü nesneyi algılar — Altıncı HC-SR04 hazneyi izler

2 — Kamera görüntüsü sınıflandırılır — Kağıt, plastik, cam, metal veya diğer

3 — Hedef kutunun doluluğu kontrol edilir — Dolu uyarısı varsa ayırma engellenir

4 — Kanal hizalanır, kapak açılıp kapanır — Kapak açık konumda 3 saniye bekler

5 — Sonuç ve ölçümler kaydedilir — MSSQL ve canlı web ekranı

### Anlatım ve soru cevaplar

Anlatım: Hazneye geliş anını kamera sürekli izleyerek bulmuyoruz. Giriş sensörü tetikliyor, ardından fotoğraf çekiyoruz. Bilgisayar görüntüyü sınıflandırıp hedefi seçiyor. Kanal hazır olduğunda kapak açılıyor.

Soru: Neden iki ESP32 var? Kamera kartı görüntü yakalar. Kontrol kartı altı sensörü ve iki servoyu yönetir. PC ise sınıflandırmayı ve akış sırasını yürütür.

Soru: Doluluk gerçek hacim mi? Hayır, ultrasonik mesafeden hesaplanan yaklaşık yükseklik oranıdır. Düzensiz atık yüzeyi sonucu etkileyebilir.

Soru: Ayarlar? Giriş eşiği 35 cm, yaklaşık 5 saniyelik sorgu. Kanal 20/55/85/115/145 derece. Kapak kapalı 60, açık 110 derece, açık bekleme 3 saniye. Bunlar yazılım hedefleridir, enkoderle ölçülen açı değildir.

Kaynak: integrations/auto_sort/otomatik_ayirma_sitesi.py, integrations/kapak_panel/kapak_ayarlari.json, integrations/kanal_panel/kanal_ayarlari.json.

## 3. Hangi dili ve aracı nerede kullandık?

### Slayttaki içerik

Dil / teknoloji / Projedeki görev

C++ / Arduino / PlatformIO — ESP32 kamera, sensör okuma ve servo PWM

Python / TensorFlow–Keras / TFLite — Model eğitimi, görüntü hazırlama ve PC çıkarımı

Python / FastAPI / Uvicorn / pyodbc — Akış servisleri, API ve MSSQL bağlantısı

HTML / CSS / JavaScript — 8899 kontrol ekranı ve 8870 takip paneli

T-SQL / SQL Server / SSMS — Kalıcı kayıtlar, sorgular ve Türkçe görünümler

Git / GitHub — Kaynak kodu ve teknik raporların sürüm takibi

### Anlatım ve soru cevaplar

Anlatım: Donanım tarafında C++, bilgisayar tarafında Python kullandık. FastAPI kayıt ve takip API'sini sunuyor. Kamera ve motor panellerinin tümünü FastAPI diye adlandırmamak gerekir; ayrı Python servisleri de var. SSMS veritabanını sorguladığımız yönetim aracıdır, veritabanı motoru SQL Server'dır.

Soru: Model kartın üzerinde mi? Hayır. ESP32-CAM JPEG gönderir, TFLite modeli bilgisayarda çalışır. PC kapatıldığında mevcut mimaride otomatik sınıflandırma çalışmaz.

Soru: Mobil uygulama? Dart/Flutter izleme kaynakları ve web derlemesi ayrıca mevcut. Ana sunum responsive web üzerinden yapılabilir. Native iOS paketi üretildiğini söylemiyoruz.

Soru: IDE ile dil farkı? PlatformIO derleme/yükleme aracıdır. TensorFlow bir öğrenme kütüphanesidir. Python ve C++ programlama dilleridir.

Kaynak: backend/app.py, backend/store.py, requirements-desktop.txt, firmware/platformio.ini, mobile/README.md.

## 4. Yazılım yaşam döngüsü

### Slayttaki içerik

1 — Gereksinim analizi — Beş sınıf, doluluk takibi, otomatik ayırma ve kayıt

2 — Tasarım — Kart görevleri, veri sözleşmesi ve mekanik yerleşim

3 — Geliştirme — Model, kart yazılımı, web servisleri ve veritabanı

4 — Test ve bütünleştirme — Birim testleri, parça testleri, USB ve Wi-Fi çevrimi

5 — Dağıtım ve bakım — Tek tık başlatıcı, kalibrasyon, Git ve hata kayıtları

### Anlatım ve soru cevaplar

Anlatım: Analiz, tasarım, geliştirme, test ve bakım aşamalarını izledik. Bunları tek seferlik düz bir çizgi şeklinde yürütmedik. Sensör, kamera veya mekanik testinde sorun çıkınca ilgili aşamaya dönüp yeniden geliştirdik. Bu yüzden çalışma biçimimiz yinelemeli ve artımlıdır.

Soru: Scrum mı kullandınız? Resmi sprint, rol ve tören kaydı olmadığı için Scrum uyguladık demiyoruz. Yinelemeli prototipleme ve artımlı bütünleştirme demek daha doğru.

Soru: Somut kanıtlar? docs/VERI_SOZLESMESI.md analiz/tasarım, ml/train.py geliştirme, tests/ test, tarihli donanım raporları bütünleştirme ve SUNUM_BASLAT_KABLOSUZ.cmd dağıtım kanıtlarıdır.

Soru: Sürüm kontrolü neden? Değişiklikleri izlemek, çalışır sürümü korumak ve hatalı değişiklikleri karşılaştırmak için.

Kaynak: docs/VERI_SOZLESMESI.md, docs/TEST_PLANI.md, docs/PROJE_GUNLUGU.md, tests/, SUNUM_BASLAT_KABLOSUZ.cmd.

## 5. Eğitim verisinin kaynağı ve hazırlanması

### Slayttaki içerik

TrashNet, RealWaste, Garbage Dataset ve WaRP-C

12.955 — Eğitim

3.089 — Doğrulama

3.104 — Test

Etiketleri beş ortak sınıfta birleştirdik.
Tekrar görüntüleri ve sahne gruplarını kontrol ettik.
Görüntü artırmayı yalnız eğitim kümesine uyguladık.

### Anlatım ve soru cevaplar

Anlatım: Eğitim verisini internetten rastgele görsel aramasıyla toplamadık. Açık veri kümelerini indirip kaynak ve lisans bilgilerini koruduk. Kağıt/karton gibi alt etiketleri ortak beş sınıfa eşledik. Kullanılan dört kaynak ml/retraining_audit.json içinde görülüyor.

Soru: Hepsi kendi çekiminiz mi? Hayır. Eğitim açık veri kümelerinden geldi. Proje kamerasıyla çekilen deneme kareleri bu eğitim raporunda eğitim verisine katılmadı.

Soru: Neden üç ayrı küme? Eğitim ağırlıkları öğrenir. Doğrulama ayarları ve sürümü seçmeye yardım eder. Test en sonda ayrılmış değerlendirmedir.

Soru: Veri sızıntısı yok mu? Kontrolde eğitim ve test arasında birebir aynı decoded RGB bulunmadı. Yakın benzerlik ve sahne grupları da ele alındı. Bu, her fiziksel nesnenin tüm kopyalarının kesin ayrıldığını garanti etmez.

Soru: 12 sınıflı Kaggle kaynağı? Toplanan araştırma havuzunda var ama bu v5 eğitiminde kullanılan dört kaynağın arasında değil. TACO'yu da kullandık diye sunmuyoruz.

Kaynak: ml/retraining_audit.json, ml/prepare_retraining.py, docs/EK_VERI_KAYNAKLARI.md, ml/artifacts/DATA_ATTRIBUTIONS.txt, ml/artifacts/LICENSE_TrashNet.txt.

## 6. Modeli nasıl eğittik?

### Slayttaki içerik

1 — ImageNet ön eğitimli MobileNetV1 — 192 × 192 RGB giriş, beş sınıflı çıkış

2 — Transfer öğrenme — Önce sınıflandırma başlığını eğittik

3 — İnce ayar ve düzenlileştirme — Son 65 katmana kadar ince ayar, dropout ve sınıf ağırlıkları

4 — Doğrulama ile sürüm seçimi — Erken durdurma ve doğrulama kaybı takibi

5 — INT8 TensorFlow Lite dönüşümü — Yaklaşık 3,78 MB model, bilgisayarda çıkarım

### Anlatım ve soru cevaplar

Anlatım: Sıfırdan bir CNN yazmak yerine ImageNet üzerinde öğrenilmiş MobileNetV1 özelliklerini kullandık. Son sınıflandırıcıyı beş atık sınıfına uyarladık. Ardından üst katmanlarda ince ayar yaptık.

Soru: Neden MobileNet? Daha az hesaplama ve model boyutu ile sınıflandırma yapabilen hafif bir CNN ailesi. Projemizde PC üzerinde çalışıyor.

Soru: Kullanılan eğitim yöntemleri? Adam optimizasyonu, categorical cross-entropy, 0,05 label smoothing, CosineDecay, dropout ve sınıf ağırlıkları var. BatchNorm katmanları ince ayarda sabit tutuldu.

Soru: Ezberlemeyi nasıl azalttınız? Ayrı doğrulama/test, yalnız eğitimde çevirme/döndürme/ölçek/ışık/renk artırma, dropout ve erken durdurma.

Soru: INT8 nedir? Ağırlık/aktivasyonları kalibre edilmiş 8 bit sayılarla temsil ederek dosyayı ve hesaplamayı hafifletir. Dönüşümden sonra test metriklerini tekrar değerlendirdik.

Soru: Bu nesne tespiti mi? Görüntü sınıflandırmasıdır. Tek nesne varsayımıyla tüm kareye sınıf verir; nesne kutusu veya çoklu nesne segmentasyonu üretmez.

Kaynak: ml/train.py, docs/YENIDEN_EGITIM_2026_12_02.md, ml/artifacts/MODEL_KARTI.md.

## 7. Modelin ölçülen başarısı

### Slayttaki içerik

%90,01 — Test doğruluğu

0,889 — Makro F1

3.104 — Test görüntüsü

INT8 modelin ayrılmış veri kümesi sonucu

0,80 skor eşiğinde: %76,13 kapsam ve %97,42 doğruluk
Bu oran yalnız eşiği geçen test görüntüleri içindir.

### Anlatım ve soru cevaplar

Anlatım: Ana sonuç 3.104 ayrılmış test görüntüsünde yüzde 90,01 doğruluktur. Makro F1 0,889, sınıfların her birine eşit ağırlık veren ortalamadır.

Soru: Yüzde 97,42 mi, yüzde 90,01 mi? Genel test doğruluğu yüzde 90,01. 0,80 skor eşiğini geçen yüzde 76,13'lük alt kümede yüzde 97,42. Geri kalan görüntüler bu yüksek doğruluk hesabına dahil değildir. Bu eşik deneyi canlı sistemin mutlaka bu eşiği uyguladığı anlamına gelmez.

Soru: Precision, recall, F1? Precision bir sınıf diye seçtiklerimin ne kadarı doğru. Recall o sınıftaki gerçek örneklerin ne kadarını buldum. F1 ikisinin harmonik ortalaması.

Soru: Gerçek atıkta da yüzde 90 kesin mi? Hayır. Bu ayrılmış veri testi sonucudur. Hazne ışığı, kamera açısı ve atık türü gerçek kullanım sonucunu değiştirebilir. Fiziksel akışın çalışması ayrı kanıttır.

Soru: Her nesneye kesin karar mı? Skor kesinlik garantisi veya kalibre olasılık değildir. Düşük güven ve farklı ortamlar ayrıca değerlendirilmeli.

Kaynak: ml/artifacts/MODEL_KARTI.md ve docs/YENIDEN_EGITIM_2026_12_02.md.

## 8. MSSQL tabloları ve kayıt bütünlüğü

### Slayttaki içerik

Gerçek tablo / görünüm / Sakladığı veya gösterdiği bilgi

dbo.BtuApiEvents — Ayırma sonucu, kategori, skor, hedef ve model sürümü

dbo.BtuApiTelemetry — Kutu mesafesi, yaklaşık doluluk ve sensör durumu

Ortak kolonlar — id (PK), device, received, payload (JSON), seq

dbo.AtikAyirmaKayitlari — Olay JSON'unu Türkçe sütunlarla açan VIEW

dbo.KutuDolulukOlcumleri — Ölçüm JSON'unu Türkçe sütunlarla açan VIEW

UUID birincil anahtar, ISJSON kontrolü, cihaz/zaman indeksi ve tekrar kayıt denetimi

### Anlatım ve soru cevaplar

Anlatım: Aktif API iki fiziksel tabloya yazıyor. Events olay bazlı sonuç, Telemetry düzenli sensör ölçümüdür. İkisinde ortak zarf kolonları var, değişken alanlar payload içindeki JSON'dadır. Türkçe isimli iki yapı tablo değil görünüm, yani kayıtların okunabilir sorgusudur.

Soru: Birincil ve yabancı anahtarlar? id birincil anahtardır, olay ve ölçüm kimlikleri UUID'dir. seq BIGINT IDENTITY sıralama kolonudur. Bu iki aktif tabloda FOREIGN KEY tanımlı değildir.

Soru: Aynı olay iki kere gelirse? Aynı UUID ve aynı içerikte yeniden eklenmez. Aynı UUID farklı içerikle gelirse API 409 Conflict döndürür. Buna idempotent kayıt denir.

Soru: İndeks ne işe yarar? (device, received DESC) belirli cihazın son kayıtlarını bulmayı destekler. İndeks sorguları hızlandırabilir ama yazma ve depolama maliyeti getirir.

Soru: Hatalı veri? Pydantic alanları ve sayı aralıklarını doğrular. SQL ISJSON ile sözdizimini kontrol eder. İşlem hatasında rollback, başarıda commit yapılır. ISJSON tek başına içerikte kategori doğru mu diye bakmaz.

Soru: İlişki nerede? device ve JSON'daki kategori üzerinden uygulama mantığıyla grupluyoruz; FK ile zorlanan ayrı cihaz/kutu boyut tabloları henüz yok. database/schema.sql geniş tarihsel taslaktır, çalışan tablo listesi database/api_schema.sql'dir.

Kaynak: database/api_schema.sql, database/presentation_views_tr.sql, backend/models.py, backend/store.py.

## 9. Normalizasyon ve tasarım tercihi

### Slayttaki içerik

Mevcut yapı: SQL tabloları içinde JSON olay ve ölçüm kayıtları

Neden bu yapı?:
API kaydını bütün olarak korumak
Yeni ölçüm alanlarına uyum sağlamak
Prototipte sade kayıt yönetimi

Sınırı ve geliştirme yolu:
Tam 3NF tasarımı iddia etmiyoruz
Cihaz, kutu ve kategori için ayrı tablolar
Olay ve ölçümlerde FK ilişkileri

VIEW oluşturmak veya UUID kullanmak tek başına normalizasyon değildir.

### Anlatım ve soru cevaplar

Anlatım: Normalizasyon tekrarları ve ekleme, güncelleme, silme anomalilerini azaltmak için veriyi bağımlılıklarına göre tablolara ayırmaktır. Mevcut uygulama ilişkisel bir motor üzerinde yarı yapılandırılmış olay kaydı tutuyor. Tüm iş alanlarını ayrı ilişkisel sütun ve tablolara ayırmadığımız için tam normalize edilmiş 3NF şeması demek doğru olmaz.

Soru: 1NF? Alanların seçilen veri alanı bakımından atomik olması ve tekrarlayan grupların bulunmaması. JSON'un tek sütunda saklanması, iç iş alanlarının normalize edildiğini göstermez.

Soru: 2NF? 1NF'e ek olarak anahtar olmayan özniteliklerin birleşik aday anahtarın yalnız bir kısmına bağımlı olmaması. Tek UUID olması tüm normalizasyon koşullarını otomatik çözmez.

Soru: 3NF? Anahtar olmayan alanlar arasında geçişli bağımlılıkları önlemektir. Örneğin kutu kaydında kategori adını sürekli çoğaltmak yerine kategori tablosuna bağlamak.

Soru: Nasıl geliştirirsin? Devices, Categories, Bins, SortEvents ve Measurements ayrı tablolar olur. Bins cihaz ve kategoriye FK ile bağlanır, olaylar/ölçümler bin_id üzerinden ilişkilendirilir. Ham JSON denetim amacıyla ayrıca korunabilir. Bu öneridir, mevcut veritabanında uygulanmış diye sunulmaz.

Soru: View normalizasyon mu? Hayır. Aynı saklanan veriyi okunabilir sütunlarla gösterir, fiziksel veri modelini ayrıştırmaz.

Kaynak: database/api_schema.sql ve database/presentation_views_tr.sql üzerinden mevcut tasarım değerlendirmesi.

## 10. Doğrulama, sınırlar ve sonuç

### Slayttaki içerik

Doğrulanan sistem:
Kamera, altı sensör ve iki servo birleşik akışı
USB sonrasında Wi-Fi ile tam çevrim
Gerçek olay ve ölçümlerin MSSQL'e aktarımı
Web üzerinden canlı takip ve kayıt sorgulama

Bilinen sınırlar:
Görüntü sınıflandırması bilgisayara bağlı
Bir çevrimde tek nesne varsayımı
Doluluk ölçümü yaklaşık yükseklik oranı
Uzun dönem saha başarısı ayrıca ölçülmeli

SKA 12: Atıkların kaynağında ayrıştırılması ve izlenebilir toplama

### Anlatım ve soru cevaplar

Kapanış: Model, gömülü kontrol ve veritabanı tek bir fiziksel akışta birleşti. Kullanıcı proje montajını tamamladığını bildirdi. Kayıtlı canlı doğrulama raporu USB ve Wi-Fi çevrimini ve MSSQL sayaç artışını içeriyor. Bu sunum hazırlanırken motor hareketi veya yeni saha testi yapılmadı.

Soru: Nasıl test ettiniz? Python birim testleriyle API, kayıt bütünlüğü ve akış mantığını; ayrı donanım denemeleriyle sensör ve servoları; en son USB ve Wi-Fi uçtan uca çevrimi kontrol ettik. Birim testi gerçek atığın düştüğünü kanıtlamaz.

Soru: Ağ güvenliği? HTTP isteklerinde X-BTU-Key doğrulaması var. Anahtar doğrulaması TLS şifrelemesi değildir. Mevcut yerel HTTP trafiğine uçtan uca şifreli demiyoruz. Parola ve anahtarlar Git dışında tutuluyor.

Soru: İnternet kesilirse? Model yerelde çalışır, bulut çıkarımı gerekmez. Ancak kartlar ile PC arasında yerel ağ ve PC servisleri gerekir. Hotspot veya ağ koparsa haberleşme etkilenir.

Soru: Dolu kutu ve sensör hatası aynı mı? Hayır. Eksik ölçüm bilinmiyor olarak ele alınmalı. Dolu kutu engellemesi mevcut. Güncel otomatik kodda engelleme warning alanına bakıyor; her sensör/veri tazeliği hatasında motorların kesin engellendiğini kanıtsız iddia etmiyoruz. Bu ayrıntılı sağlamlaştırma alanıdır.

Soru: Çevresel etki? SKA 12 ile atığı kaynağında ayırma hedefiyle ilişkilidir. Ölçülmüş karbon azaltımı veya geri dönüşüm verimi yüzdesi iddia etmiyoruz.

Kaynak: docs/WIFI_TAM_AKIS_VE_MSSQL_2026_12_19.md, integrations/auto_sort/otomatik_ayirma_sitesi.py, backend/models.py, tests/.
