# BTU Projesi - Sunum Öncesi Soru ve Cevaplar

Güncel kaynaklara göre hazırlanmış çalışma notu. Genel veri kümesi sonuçları, hazne uyarlaması ve fiziksel akış kanıtları birbirinden ayrılmıştır.

## 1. Projeniz nedir, ne yapıyor?
Projemiz, yapay zekâ ve IoT destekli otomatik atık ayrıştırma prototipidir. Hazneye bırakılan tek bir atığı algılar, fotoğrafını çekerek kağıt, plastik, cam, metal veya diğer olarak sınıflandırır. Hedef kutu dolu değilse kanalı o kutuya yönlendirir, kapağı açarak atığı bırakır ve tekrar kapatır. İşlem sonuçları ve sensör ölçümleri MSSQL'e kaydedilir, web ekranından takip edilir.

## 2. Hangi problemi çözmek istediniz?
Atıkların yanlış kutulara atılması ve dolu kutuların geç fark edilmesi sorunlarına çözüm geliştirmek istedik. Amacımız ayrıştırmayı otomatikleştirmek, dolu kutuya yeni atık gönderilmesini önlemek ve işlemleri kayıt altına almaktır. Sistem bir prototiptir; her nesneyi hatasız tanıdığı veya çevresel etkisinin sayısal olarak ölçüldüğü iddiasında bulunmuyoruz.

## 3. Sistem hangi sırayla çalışıyor?
1) Altıncı ultrasonik sensör girişteki nesneyi algılar. 2) ESP32-CAM fotoğraf çeker. 3) Bilgisayar boş hazne kontrolünden sonra atığın sınıfını belirler. 4) Hedef kutunun doluluğu kontrol edilir. 5) Kutu uygunsa kanal hedefe döner; kapak açılır, 3 saniye bekler ve kapanır. 6) İşlem ve ölçümler MSSQL'e aktarılır. Kutu doluysa veya engelleyici bir durum varsa ayırma durdurulur.

## 4. Kamera, hazneye nesne geldiğini nasıl biliyor?
Geliş anını kamera belirlemiyor. Altıncı HC-SR04 sensörü giriş mesafesini ölçüyor. Güncel ayarda 23 cm ve altındaki ölçüm otomatik akışı tetikliyor; ardından görüntü isteniyor. Görüntü tarafında ayrıca boş hazne referansıyla kontrol yapılıyor.

## 5. Neden iki ESP32 kullandınız?
Görevleri ayırmak için: ESP32-CAM fotoğraf çekip bilgisayara gönderiyor. Kontrol ESP32'si altı sensörü okuyor ve iki servoyu yönetiyor. Bilgisayar sınıflandırmayı, işlem sırasını, web servislerini ve veritabanı bağlantısını yürütüyor.

## 6. Hangi donanımları kullandınız?
İki ESP32 kartı, altı HC-SR04, SG90 kanal servosu, MG995 kapak servosu ve harici 5 V güç kaynağı kullandık. Beş sensör kutuları, altıncısı girişi izliyor. ECHO hatlarında ESP32 girişlerini korumak için 1 kΩ ve 2 kΩ dirençlerle gerilim bölücü var. Beslemelerin GND bağlantıları ortak.

## 7. Motorların görevleri ve güncel ayarları nedir?
SG90 kanalı döndürüyor; sinyal pini GPIO25. Hedefler: Kutu 1 kağıt 25°, Kutu 2 plastik 50°, Kutu 3 cam 80°, Kutu 4 metal 120°, Kutu 5 diğer 150°. MG995 kapağı yönetiyor; GPIO26. Kapalı hedef 60°, açık hedef 110°, açık bekleme 3 saniye. Bunlar montaja göre kalibre edilmiş komutlardır; gerçek mekanik açıyı harici enkoderle ölçmüyoruz.

## 8. Doluluk yüzdesini nasıl hesaplıyorsunuz?
Sensörün atık yüzeyine kalan mesafesini boş kutu referansıyla karşılaştırıyoruz. Boş referans 24 cm ise yaklaşık doluluk = (1 - mesafe / 24) × 100. Mesafe 8 cm olduğunda yaklaşık %66,7 elde edilir. Güncel sistemde 8 cm ve altında üç ardışık geçerli ölçüm dolu uyarısını etkinleştiriyor. Bu gerçek hacim değil, yaklaşık yükseklik oranıdır; düzensiz yüzey sonucu etkiler.

## 9. Hangi dili ve aracı nerede kullandınız?
C++/Arduino: ESP32 kamera, sensör ve servo yazılımı. PlatformIO: derleme ve yükleme. Python: görüntü işleme, sınıflandırma ve akış servisleri. TensorFlow/Keras/TFLite: temel model eğitimi ve çıkarımı. scikit-learn: hazneye özel lojistik regresyon. HTML/CSS/JavaScript: web ekranları. FastAPI/Uvicorn: kayıt ve takip API'si. pyodbc: MSSQL bağlantısı. T-SQL/MSSQL: veri saklama ve sorgulama. SSMS: veritabanı yönetimi. Dart/Flutter: ayrı izleme arayüzü. Git/GitHub: sürüm takibi. Kamera ve motor panellerinin tamamı FastAPI değildir; ayrı Python HTTP servisleri de vardır.

## 10. Eğitim verilerini nereden aldınız?
Temel v5 modelinde TrashNet, RealWaste, Garbage Dataset ve WaRP-C açık veri kümelerinden yararlandık. Etiketleri beş sınıfa eşledik. Sonradan gerçek hazneye uyarlama için kendi ESP32-CAM fotoğraflarımızı kullandık. Gerçek fotoğraflara döndürme, ışık ve renk değişimi gibi veri artırma işlemleri uyguladık.

## 11. Veriyi nasıl böldünüz?
V5 deneyinde toplam 19.148 görüntü vardı: 12.955 eğitim, 3.089 doğrulama, 3.104 test. Eğitim öğrenme, doğrulama ayar/model seçimi, test ayrılmış veride son değerlendirme içindir. Bu sayılar sonraki hazne uyarlamasının bağımsız test büyüklüğü değildir.

## 12. Veri sızıntısını nasıl kontrol ettiniz?
Eğitim ve testte birebir aynı görüntüleri dosya adları yerine açılmış RGB içerikleri üzerinden kontrol ettik. Yakın benzerlikleri ve sahne gruplarını da ele aldık. Bu, aynı fiziksel nesnenin farklı fotoğraflarının her durumda kesin ayrıldığını garanti etmez. Güçlü saha değerlendirmesi için eğitimde görülmemiş fiziksel nesnelerle ayrı test gerekir.

## 13. Modeli nasıl eğittiniz?
ImageNet ön eğitimli MobileNetV1 kullandık. Giriş 192 × 192 RGB, çıkış beş atık sınıfı. Önce sınıflandırma başlığını eğittik, temel v5 deneyinde üst katmanlara ince ayar uyguladık. Veri artırma, dropout, sınıf ağırlıkları ve doğrulama kaybı takibi kullandık. TFLite'a dönüştürüp INT8 sürümünü ayrıca değerlendirdik. Buna transfer öğrenme deniyor; yeni bir sinir ağı mimarisi icat etmedik.

## 14. Neden MobileNetV1 seçtiniz?
Düşük hesaplama maliyeti ve görece küçük model boyutu nedeniyle seçtik. Tek nesneyi beş sınıftan birine atamak için uygun bir başlangıç oldu. ResNet, EfficientNet veya YOLO ile kapsamlı karşılaştırma yapmadığımız için hepsinden daha başarılı olduğunu söylemiyoruz.

## 15. Nesne tespiti mi, görüntü sınıflandırması mı?
Temel görev görüntü sınıflandırmasıdır. Bir çevrimde tek nesne varsayıp malzeme sınıfını belirliyoruz. ROI işlemi arka plan farkıyla ilgili bölgeye odaklanıyor. Bu, YOLO gibi öğrenilmiş bir nesne tespit modeli kullandığımız anlamına gelmiyor.

## 16. Güncel hazneye özel hibrit sistem nedir?
Genel model haznenin ışığına, açısına ve arka planına her zaman iyi uyum sağlayamadı. Boş hazne referansıyla karşılaştırma, ROI ile nesneye odaklanma ve renk düzeltme ekledik. MobileNet özelliklerini, hazne fotoğraflarıyla öğrenilen lojistik regresyon ve benzerlik tabanlı prototip yaklaşımıyla birleştiriyoruz. Sürüm adı btu-hopper-hybrid-v7.

## 17. “15 saniyede eğitim” ne demek?
Bütün MobileNet ağını sıfırdan eğitmiyoruz. Önceden öğrenilmiş görüntü özellikleri üzerinde, hazneye uyum sağlayan küçük bir sınıflandırıcı eğitiyoruz. Süre bilgisayara ve örnek sayısına bağlıdır; 15 saniye hızlı uyarlama işleminin hedeflenen/denenen süresini anlatır.

## 18. Modelin doğruluğu ne kadar?
Temel v5 INT8 modelinin 3.104 ayrılmış test görüntüsündeki doğruluğu %90,01, makro F1 yaklaşık 0,889. 0,80 skor eşiğini geçenlerde doğruluk %97,42; ancak bunlar testin yalnız %76,13'ü. Genel doğruluk %97,42 değildir. Güncel hibrit hazne sistemi için aynı kapsamda bağımsız test doğruluğu raporlanmış değil. Canlı başarıyla genel test başarısını karıştırmıyoruz.

## 19. Hazne modelinin eğitim başarısı gerçek başarı sayılır mı?
Tek başına sayılmaz. Öğrenmede kullanılan fotoğraflardaki başarı bu örneklere uyumu gösterir. Genelleme için eğitimde görülmemiş nesneler, farklı pozlar ve aydınlatmayla ayrı test gerekir. Kodun hopper_fit_accuracy değeri bağımsız test doğruluğu değildir.

## 20. Model ESP32 üzerinde mi çalışıyor?
Hayır. ESP32-CAM görüntüyü bilgisayara gönderiyor; analiz ve sınıflandırma bilgisayarda çalışıyor. Bilgisayar ve servisler kapalıysa mevcut otomatik akış çalışmaz. TFLite kullanmak, modeli ESP32'de çalıştırdığımız anlamına gelmez.

## 21. Veritabanınız ve tablolarınız neler?
Microsoft SQL Server Express kullanıyoruz. dbo.BtuApiEvents ayırma, engelleme ve hata olaylarını; dbo.BtuApiTelemetry sensör mesafesi, doluluk ve ölçüm durumunu tutuyor. Ortak sütunlar id, device, received, payload ve seq. Değişken alanlar payload içindeki JSON'da saklanıyor. dbo.AtikAyirmaKayitlari ve dbo.KutuDolulukOlcumleri Türkçe raporlama görünümleridir; ayrı fiziksel tablo değildir.

## 22. Normalizasyon yaptınız mı?
Yapımız MSSQL üzerinde yarı yapılandırılmış olay/ölçüm kaydı yaklaşımıdır. Değişken alanlar JSON'da olduğu için tam 3NF normalizasyon iddia etmiyoruz. Daha ileri tasarımda cihaz, kategori, kutu, olay ve ölçüm tablolarını ayırıp yabancı anahtarlarla ilişkilendirebiliriz. VIEW, indeks veya ISJSON kullanmak tek başına normalizasyon değildir.

## 23. Veri bütünlüğünü nasıl sağlıyorsunuz?
Olay ve ölçümlerde UUID kullanıyoruz. Aynı kimlik/aynı içerik tekrar gelirse mükerrer kayıt oluşmuyor. Aynı kimlikle farklı içerik gelirse API 409 Conflict döndürüyor. Pydantic alan doğrulaması; MSSQL'de ISJSON ve birincil anahtar var. Başarıda commit, hatada rollback uygulanıyor. Aktif iki tabloda FOREIGN KEY tanımlı değil.

## 24. İki web sayfası neden var?
8899 otomatik akış ve kontrol ekranı: kamera, sensör, kanal ve kapak işlemlerini yönetiyor. 8870 kayıt ve sunum ekranı: MSSQL olaylarını, ölçümleri ve istatistikleri gösteriyor. Sunumda önce fiziksel akışı, ardından kayıt ve takip tarafını gösterebiliriz.

## 25. Çoklu platform olarak neler var?
Ana web ekranları masaüstü ve telefon tarayıcıları için hazırlanmış durumda. Flutter izleme arayüzünün kaynakları ve web derlemesi de var. Native iPhone uygulamasının derlenip telefona yüklendiğini söylemiyoruz. Mobil tarayıcı erişimiyle native uygulama farklı şeylerdir.

## 26. Wi-Fi ve internet olmadan çalışır mı?
Model bilgisayarda yerel çalıştığı için bulut servisi gerekmiyor. Kablosuz düzende kartlarla bilgisayar arasında yerel Wi-Fi gerekiyor. İnternetin kesilmesi ile yerel ağın kopması aynı durum değil. Yerel ağ veya bilgisayar servisleri kesilirse akış etkilenir.

## 27. Güvenliği nasıl sağladınız?
Kartlarda X-BTU-Key, kayıt API'sinde cihaz anahtarı doğrulaması var. Veriler şema kontrolünden geçiyor. Parolalar ve bağlantı bilgileri Git dışında tutuluyor. Anahtar doğrulaması TLS şifrelemesi değildir; yerel HTTP'ye uçtan uca şifreli demiyoruz. Kontrolde durdurma, dolu kutu engellemesi ve boş hazne kontrolü bulunuyor.

## 28. Yazılım yaşam döngüsünü nasıl uyguladınız?
Yinelemeli ve artımlı geliştirme kullandık. Analizde sınıfları ve gereksinimleri belirledik. Tasarımda kart görevleri, pinler, veri biçimleri ve mekanik akışı planladık. Geliştirmede modülleri yazdık. Önce parçaları, sonra USB ve Wi-Fi birleşik akışı test ettik. Dağıtım/bakımda başlatıcı, kalibrasyon, yedek ve Git kayıtları oluşturduk. Sorunda ilgili aşamaya döndük; resmî Scrum uyguladığımızı iddia etmiyoruz.

## 29. Yaşam döngüsünün somut kanıtları nerede?
Analiz/veri tasarımı: docs/VERI_SOZLESMESI.md. Mimari: docs/MIMARI_VE_DONANIM.md. Model: ml/train.py ve ml/hopper_engine.py. Veritabanı: database/api_schema.sql. Testler: tests/. Bütünleştirme: tarihli donanım ve Wi-Fi raporları. Dağıtım: SUNUM_BASLAT_KABLOSUZ.cmd. Takip: Git geçmişi ve proje günlüğü. Eski raporlardaki ayarlar sonraki kalibrasyonlarla değişmiş olabilir.

## 30. Sistemi nasıl test ettiniz?
Birim testleriyle API, kayıt bütünlüğü ve kontrol mantığını; parça testleriyle kamera, sensör ve servoları; bütünleşik testlerle USB/Wi-Fi akışını kontrol ettik. Kablosuz tam çevrimde ayırmanın tamamlanıp MSSQL sayaçlarının arttığı raporlandı. Bu, bütün nesnelerde hatasız veya uzun süre kesintisiz çalışmayı tek başına kanıtlamaz.

## 31. En önemli sınırlamalarınız neler?
Bir çevrimde tek nesne varsayılıyor. Şeffaf, ezilmiş veya benzer görünümlü malzemeler karışabiliyor. Işık ve açı sonucu etkiliyor. Doluluk yaklaşık yükseklik ölçümü. Kanal/kapak konumu harici sensörle doğrulanmıyor. Sistem bilgisayara, kablosuz kullanımda yerel ağa bağlı.

## 32. Sürdürülebilir Kalkınma Amaçlarıyla ilişkisi nedir?
En doğrudan bağlantı SKA 12: Sorumlu Üretim ve Tüketim; kaynağında ayrıştırma ve izlenebilirliği destekliyoruz. Dolulukla SKA 11, teknolojik prototiple SKA 9, geri dönüşüm hedefiyle SKA 13 ilişkisi var. Toplama maliyeti veya karbon salımı azalmasını doğrudan ölçmedik.

## 33. Projenizin özgün katkısı nedir?
Yeni bir sinir ağı mimarisi geliştirmekten çok; sınıflandırmayı gerçek hazneye uyarlamak ve sensör, mekanik yönlendirme, doluluk denetimi, kablosuz haberleşme ve MSSQL kaydını tek fiziksel sistemde birleştirmek.

## 34. Devam etseniz ne yapardınız?
Eğitimde kullanılmamış nesnelerle bağımsız saha testi yapar, sınıf bazında hataları ölçerdik. Daha çeşitli hazne fotoğrafları toplar, mekanik konum doğrulaması ekler ve veritabanını ayrıntılı ilişkisel yapıya dönüştürürdük. Uzun çalışma ve ağ/güç kesintisi sonrası toparlanma testlerini genişletirdik.

## Son tekrar: Karıştırılmaması gerekenler
%90,01 v5'in genel test sonucudur; hibrit v7'nin bağımsız saha doğruluğu değildir. 15 saniyelik uyarlama bütün ağı sıfırdan eğitmez. VIEW normalizasyon değildir. Model PC'de çalışır. Doluluk gerçek hacim değildir. Canlı denemelerin başarılı olması %100 başarı garantisi değildir.
