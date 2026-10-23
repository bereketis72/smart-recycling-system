# Sensörler — kaldığımız yer

**19 Ekim fiziksel durum düzeltmesi:** Kullanıcı “şu an her şey sökülü” dedi. Eski sensör ortak devre bağlantısı halen kurulu varsayılmayacak; geçmiş testler korunur. Şimdi yalnız ayrı ESP32-CAM/programlama kartı USB'de, Windows COM5 olarak görüyor. Kontrol ESP32'sine yeni yazılım veya bağlantı yapılmadı. [Kayıt](TAHTA_BEKLERKEN_PLAN_2026_10_19.md).

**19 Ekim:** Tahta beklerken ayrı kamera kartındaki açık sorunlar ve yazılım işleri önerildi. Mevcut sensör sonuçları korunuyor; sensör testini tekrarlatma, yeniden kablolama veya motor hareketi yapılmadı. [Plan](TAHTA_BEKLERKEN_PLAN_2026_10_19.md).

**Son görsel:** [Gerçekçi kavisli perspektif](images/kavisli_yerlesim_perspektif_2026_10_17.png) kullanıcı isteğiyle hazırlandı; beş sensör kendi kutularına aşağı bakar. Yeni fiziksel sensör montajı veya test yapılmadı; numaralar aynı kaldı. Görsel ölçülü montaj şablonu değildir.

**17 Ekim ön çizim:** Nominal20 ×20 cm kutular için65 cm yarıçaplı yay çizildi; fiziksel numaralar korunuyor. Gerçek ağız ve sensör tutucusu/ölçüm alanının kanal çıkışıyla çakışmaması henüz kontrol edilmedi. Sensörler yine kutu içine aşağı ölçer; yeni montaj veya tekrar test yapılmadı. [Ölçülü ön plan](KAVISLI_MEKANIK_ON_PLAN_2026_10_17.md).

**17 Ekim son yerleşim tercihi:** Kullanıcı hafif oval/kavisli sıra önerdi; önceki düz sıra şartı artık zorunlu değil. Mekanik plan ortak merkezli daire yayı olarak ele alınacak. Fiziksel kutu/sensör numaraları ve önceki testler korunuyor; yeni yerleşim/montaj henüz yapılmış sayılmıyor. [Güncel plan](TABAN_VE_ISKELE_PLANI_2026_10_17.md).

**17 Ekim mekanik düzeltmesi:** Kullanıcı taslaktaki metal taşıyıcıların alınmadığını ve uç kutu erişiminin belirsiz olduğunu belirtti. Önceki beş sensör ortak devre testi korunuyor. Bitişik düz sıra tercihi korunacak; kalıcı kutu yapıştırma/kablolama öncesi kanal erişimi ve taşıyıcı planı çözülmeli. Yeni fiziksel değişiklik/test yok. [Güncel inceleme](YERLESIM_GORSELI_2026_10_17.md).

Son kullanıcı bildirimi: 16 Ekim 2026. Kullanıcı sensörlere fiziksel numara verdi ve bugün üzerinde çalışılan sensörün **1 numara** olduğunu açıkça belirtti. Bundan sonra kullanıcının fiziksel etiketleri esas alınacak. Önceki masa denemelerindeki 1–6 sıra numaraları bu fiziksel etiketlerle kendiliğinden eşleştirilmiş sayılmaz; geçmişteki modül değişimlerinin fiziksel kimliği bağımsız doğrulanmadı.

## 1 numaralı sensör

- Mesafe okuyabildiği doğrulandı. Boş kutu denemelerinde ortanca yaklaşık 24,7–24,8 cm. Kullanıcının cetvelle sensör ön yüzü–taban ölçüsü 24 cm.
- Kullanıcının cetvelle 12 cm olarak doğruladığı hedefte önceki kısa pencere 12,3–12,7 cm, ortanca 12,3 cm; ilgili denemede 92 yanıtta yankı kaybı yoktu.
- 14 cm olarak doğrulanan hedef denemesi de 14,1–14,6 cm vermişti. Geçmiş tüm denemelerin fiziksel modül kimliği kesin eşleştirilmediğinden bunlar ayrıca tarihsel kurulum sonuçlarıdır.
- 5/8/10 cm yakın hedef denemelerinde yankı kaybı yaşandı. Sonraki fotoğrafta hedef olarak havlu görüldü; havlunun ultrasonu soğurması olası etken, kesin tek neden değil. Yakın mesafe doğrulaması tamamlanmadı.
- Birinci sensör için temel mesafe okuma aşamasından montaja geçildi. Kalıcı doluluk eşiği ve uzun süreli, gerçek atıklı güvenilir çalışma henüz doğrulanmadı.

## Kullanıcıyla netleşen plan

- Sensör üstten aşağı bakacak; yaklaşık doluluk atığın yüksekliğinden hesaplanacak. Genişlik veya gerçek toplam hacim ölçülmüyor.
- İlk uyarı için önerilen oran %80; henüz etkinleştirilmedi. Boş mesafe 24 cm alınır ve toplam yükseklik oranı kullanılırsa %80, yaklaşık 4,8 cm kalan boşluğa karşılık gelir. Bu mesafede güvenilir okuma doğrulanmadan eşik kesinleştirilmeyecek.
- Beş kutuya birer sensör, altıncı sensör girişe ayrılacak. Tek kontrol ESP32'si ve ortak büyük breadboard kullanılabilir; 5V/GND ortak, her sensörün TRIG/ECHO hattı ayrı ve her ECHO hattında ayrı 1 kΩ/2 kΩ bölücü olacak. Servoların harici beslemesi ayrı, ortak GND ile planlanacak.

## Güncel sonraki adım — 16 Ekim

**17 Ekim son kullanıcı planı:**150 ×120 cm tahta alınacak; önce1–5 kutu yerleri belirlenip sabitlenecek. Sonra iskele/motor konumu; kutu yerleri sabitlenince sensör son kablolaması hazırlanabilir. Mevcut sensör/motor testlerini tekrar başlatma; devrenin sökülme durumu kesin bildirilmedi. Önceki120 cm taban önerisi güncellendi. [Aktif taban planı](TABAN_VE_ISKELE_PLANI_2026_10_17.md).

**17 Ekim son yönlendirme:** Kullanıcı sensörlerin kalıcı düzenini sona bırakıp motor/mekanizmaya geçmek istedi. Beşli temel sensör kontrolleri tamam, fiziksel etiketler ve yeniden kurulum tablosu korunuyor; nihai montaj ve gerçek atık kabulü açık. Şu an sensörlerde yeni test/yerleşim isteme. [Aktif motor işi](MOTOR_MEKANIZMA_DEVAM_2026_10_17.md). Devrenin tamamen söküldüğü henüz kullanıcıca bildirilmedi.

**17 Ekim son durum — komple söküm planı:** Kullanıcı tüm devreyi sökeceğini belirtti; henüz söküldü doğrulaması yok. Önce USB/adaptör çıkarılacak, fiziksel kutu/sensör1–5 ve 1 kΩ/2 kΩ değerleri korunacak. [Yeniden kurulum tablosu](DEVREYI_YENIDEN_KURMA_TABLOSU.md) ayrı kaydedildi. Gelecek oturumda eski devre hâlâ kurulu varsayma; mevcut fiziksel durumu kullanıcıdan öğren. Yüklü çoklu test yazılımı ve geçmiş işlev kanıtları korunuyor; yeni bağlantı ayrıca kontrol gerektirir.

**17 Ekim son kullanıcı düzeltmesi:** Kutular yatay tek sıra olacak; kullanıcı kabloların gerildiğini belirtti. Yeniden devreyi çekme/bağlı kutuları zorlama veya gerili kabloları demetleme isteme. Güç kesilip yalnız gerilen sensör tarafındaki dört hat numaraları korunarak ayrılacak, breadboard uçları korunacak; ardından en uzak sensörden orta arka dış elektronik konumuna kenar güzergâhı ölçülecek. Kablo/ek türü henüz belirlenmedi. Yatay tercih kesin kullanıcı isteği; otomatik yönlendirme mekaniği uygunluğu ayrı doğrulanacak. [Devam](KABLO_DUZENLEME_2026_10_17.md).

**17 Ekim güncellemesi:** Kullanıcı numaralar korunarak adım adım kablo düzenlemeye devam istedi. USB/adaptör çıkarılmışken yalnız fiziksel1'in dört kablosu sensöre yakın bölümde bağlantılar sökülmeden gevşek demetlenecek,1 etiketi konacak. Henüz yapıldı bildirimi yok; kartlar taşınmayacak, yeniden sensör montajı/ölçüm tekrarı istenmeyecek. [Yeni tarihli kayıt](KABLO_DUZENLEME_2026_10_17.md).

**Montaj düzeltmesi:** Son genel fotoğrafta beş sensör zaten kutuların metal tutucularında ve ortak devreye bağlı. Kullanıcı sensör yerlerinin tamam olduğunu belirtti; yeniden takma/kablo uzatma adımını otomatik tekrar isteme. Mevcut bağlantılar korunacak. Bundan sonra fiziksel iş kalıcı elektronik yerini/kablo güzergâhını ve atık giriş-yönlendirme mekanizmasını netleştirmek; değişen muhafaza yerine göre yalnız gerekirse kablo boyu ele alınacak. Fotoğraf nihai mekanizma geometrisi veya tüm pin/delikler için onay değildir. [Kayıt](COKLU_SENSOR_TESTI_2026_10_16.md).

**Ortak beşli kısa işlev kontrolü tamamlandı:** Kullanıcı son hedefi kaldırınca beşi de %0/uyarısız ekranı gönderdi; canlı API de beş geçerli/güncel mesafe ve warning=false doğruladı. Böylece 1–5 eşleşmeleri ve yerel uyarı çıkış/temizleme döngüleri tamam. Aynı masa testini tekrar isteme. Birikimli kayıplar korunuyor; uzun süreli/gerçek atık kabulü değil. Sırada ortak bağlantı/etiketler korunarak nihai kutu yerleşimi için kablo boyunu hazırlamak var; bu değişiklikler güç kesikken yapılacak. Giriş sensörü, motorlu mekanizma ve telefon entegrasyonu açık. [Rapor](COKLU_SENSOR_TESTI_2026_10_16.md).

**Beşli numara eşleşmesi tamam:** Son kullanıcı ekranında 5, 3,2 cm/%86,7 uyarı, 1–4 %0/uyarısız; 4 temizlendi. Yeni API penceresi alınmadı. Şimdi yalnız karton tamamen kaldırılıp tüm kartların %0/uyarısız dönüşü kontrol edilecek; aynı numara testlerini tekrar isteme. Nihai yerleşim/kablo uzatma, giriş, kontrol firmware'i ve telefon entegrasyonu açık. [Kayıt](COKLU_SENSOR_TESTI_2026_10_16.md).

**Ortak devrede4 eşleşti,3 temizlendi:** Kullanıcı ekranında4 3,8 cm/%84,2 uyarı, diğer4 %0/uyarısız. Şimdi karton yalnız fiziksel5'e taşınacak; son kanal eşleşmesi ve4'ün temizlenmesi kontrol edilecek. Sonra hedef kaldırılıp5'in temizlenmesi görülecek. Ayrı API penceresi alınmadı. [Rapor](COKLU_SENSOR_TESTI_2026_10_16.md).

**Ortak devrede3 eşleşti,2 temizlendi:** Kullanıcı ekranında3 3,9 cm/%83,8 uyarı, diğer4 %0/uyarısız. Görsel kanıt, ayrı API penceresi yok. Şimdi hedef yalnız fiziksel4'e taşınarak4 eşleşmesi ve3'ün temizlenmesi kontrol edilecek; sonra5 kalıyor. [Kayıt](COKLU_SENSOR_TESTI_2026_10_16.md).

**Ortak devrede2 eşleşti,1 temizlendi:** Kullanıcı ekranında2 3,4 cm/%85,8 uyarı;1 24,7 cm/%0 ve uyarısız,3–5 %0/uyarısız. Ayrı canlı API penceresi yok; görsel doğrulama. Şimdi aynı hedef yalnız fiziksel3'e taşınacak,3 eşleşmesi ve2'nin temizlenmesi kontrol edilecek. Tekli kalibrasyon tekrarı değil. [Rapor](COKLU_SENSOR_TESTI_2026_10_16.md).

**Ortak devrede ilk kanal eşleşti:** Kullanıcı ekranı ve canlı API yalnız fiziksel1 hedefinde ekran1 3,8 cm/%84,2 uyarısını gösterdi; diğerleri %0/uyarısız. Her kanalda5 saniyede12–13 yeni yanıt, yeni kayıp yok. Şimdi karton1'den kaldırılıp yalnız2'nin önüne yaklaşık3,5 cm'de taşınacak; amaç yeni ortak devrede2 kanal eşleşmesi ve1 uyarısının temizlenmesini görmek. Uzun cetvel kalibrasyonu tekrarlanmayacak. [Kayıt](COKLU_SENSOR_TESTI_2026_10_16.md).

**Artık yüklü yazılım çoklu test:** TRIG14/18/19/21/22 ve ECHO35/36/39/32/33 üzerinden fiziksel1..5; eski tek13/34 testi değiştirildi. Giriş13/34 bu testte kullanılmıyor. Ekranda beş bağımsız 24/4 cm izleyici var. İlk gerçek kontrolde kanalların hepsinden 13–14 yanıt, sıfır kayıp, 24,2–25,3 cm, %0 geldi. Yeni bağlantı fotoğrafı yok. Şimdi sayfa yenilenecek; yalnız fiziksel1'in önüne 3,5 cm hedefle ekran1 uyarısı ve diğer kanalların etkilenmemesi kontrol edilecek. [Derleme/yükleme/gerçek okuma](COKLU_SENSOR_TESTI_2026_10_16.md).

**USB bekleniyor:** Kullanıcı bağlayacağını söyledi; yapılan `/state` kontrolünde kart henüz bağlı değildi. Ortak bağlantı fotoğrafı yok; firmware yüklenmedi. Bağlantı gelince portu tutan ekranla çakışmadan motorları kapalı çoklu sensör testine geçilecek; eski 13/34 testi yeni beşli bağlantıyı okuyamaz. [Kayıt](ORTAK_SENSOR_BAGLANTISI_2026_10_16.md).

**Kullanıcı doğrudan ortak bağlantı tablosu istedi:** [Yeni beşli breadboard/pin planı](ORTAK_SENSOR_BAGLANTISI_2026_10_16.md) verildi. Eski test bağlantısı bununla değiştirilir, üstüne eklenmez. Kutu1..5: TRIG14/18/19/21/22, ECHO35/36/39/32/33; giriş13/34 ayrıldı. Henüz uygulanmış sayma; direnç envanteri bilinmiyor. USB/adaptör çıkarılmış olacak; kablolama sonrası güç vermeden kontrol ve motorları kapalı çoklu test firmware'i gerekiyor. Mevcut sensor_test yeni pinlerde çalışmaz.

**Ortak devre fotoğrafı görüldü:** Tek sensör ve iki dirençli breadboard; USB kartta takılı. Şimdi USB/adaptör çıkarılacak, mevcut çift dışında dört 1 kΩ ve dört 2 kΩ direnç olup olmadığı sorulacak (beş kutu için). Giriş eklenince bir çift daha gerekir. Fotoğraftan tüm delik/pinler kesin doğrulanmadı; çoklu devre/firmware henüz yok. [Montaj notu](SENSOR_MONTAJ_TAKIBI_2026_10_16.md).

**Beşinci sensör temizleme kullanıcıca doğrulandı:** Karton kaldırma isteği sonrası “kalktı” yanıtı geldi; yeni görüntü/API yok. Aynı tekli testi tekrarlatma. Sırada USB/adaptör çıkarılıp mevcut ESP32/breadboard/dirençlerin fotoğrafıyla ortak bağlantının hazırlanması var. Mevcut firmware hâlâ tek sensör TRIG13/ECHO34; çoklu pin planı ve firmware geçişi yapılmış sayılmayacak. [Kayıt](BESINCI_KUTU_OLCUMU_2026_10_16.md).

**Beşinci sensör uyarı çıkışı görüldü:** Kullanıcı ekranında 2,8 cm / %88,3 / “Kutu dolmak üzere” var; kesin 3,5 cm hedef doğrulaması değil. Karton kaldırılıp boşta uyarının temizlenmesi kontrol edilecek. Sonrasında ortak kablolama var; yeni ayrı kalibrasyon tekrarı istenmeyecek. [Kayıt](BESINCI_KUTU_OLCUMU_2026_10_16.md).

**Beşinci sensör boşta okuyor:** Kullanıcı hazır dedi; altı saniyede 12 yeni geçerli yanıt 24,1–25,0 cm, ortanca 24,5 cm, yeni kayıp yok. Canlı yüzde 0, uyarı yok. Şimdi beşinci sensörde yaklaşık 3,5 cm düz sert hedefle tek kısa alarm kontrolü yapılacak; yeniden kalibrasyon/kod gerekmez. Sonra ortak çoklu bağlantı ve entegrasyon açık. [Kayıt](BESINCI_KUTU_OLCUMU_2026_10_16.md).

**Dördüncü sensör yerel alarm çevrimi tamam:** Kullanıcının ikinci ekranında karton kaldırılınca 24,6 cm, %0 ve uyarısız durum görüldü. Önceki 3,4 cm/%85,8 uyarı ekranıyla birlikte çıkış/temizleme görsel doğrulandı; aynı testi yeniden isteme. Sonraki fiziksel iş USB/adaptör çıkarılıp beşinci kutu sensörünün kısa kontrolüne geçmek. Beşli ortak bağlantı ve telefon/firmware entegrasyonu açık. [Kayıt](DOLULUK_KURALI_2026_10_16.md).

**Gerçek alarmın çıkışı görsel doğrulandı:** Kullanıcı ekranında 3,4 cm / %85,8 / “Kutu dolmak üzere” var. Şimdi yalnız karton kaldırılıp boş kutuda uyarının üç geçerli uzak okumayla temizlenmesi kontrol edilecek. Yeni cetvel kalibrasyonu gerekmiyor. [Kanıt özeti](DOLULUK_KURALI_2026_10_16.md).

**Kural uygulandı (PC canlı ekran):** Ortak 24 cm boş, <=4 cm üç ardışık geçerli okumada uyarı; üç >4 cm okumada temizlenir. Kayıp/eski veri bilinmiyor, ham ölçüm/ofset değiştirilmedi. Gerçek yeniden başlatma sonrası 24,1 cm / %0 / uyarı yok doğrulandı; 10 test ve sentetik bütünleşme kontrolü geçti. Kullanıcı sayfayı yenileyip ilk gerçek görsel alarm kabulünü yapacak (<=4 cm ham okuma için örneğin cetvelle 3,5 cm hedef); kablolar dördüncü sensörde aynı kalacak. Telefon/firmware ve beşli ortak sistem henüz entegre değil. [Kapsam ve rapor](DOLULUK_KURALI_2026_10_16.md).

**Boş kutuya dönüş alındı:** 12 yeni geçerli yanıt 24,7–25,2 cm, ortanca 24,7 cm; yeni kayıp yok. Dördüncü sensörde istenen 4 cm/boş kontrol çifti kayıtlı (4 cm hedef ham 4,1 cm). Ortak 24 cm referans ve <=4 cm uyarı yazılımı sıradaki iş; etkin alarm henüz uygulanmadı. Yüzde 0–100'e sınırlandırılmalı, kayıp dolu sayılmamalı, ofset/eşik sessizce değiştirilmemeli. Yeni fiziksel tekrar isteme. [Kayıt](DORDUNCU_KUTU_OLCUMU_2026_10_16.md).

**Son karar:** Kullanıcı dördüncü sensörde kalıp önce 4 cm sonra boş 24 cm kontrolünü istedi. Ortak 24 cm boş / <=4 cm uyarı kuralı kabul edildi; etkin kod henüz değişmedi. 4 cm hedefte altı saniyede 12 yeni yanıtın tamamı 4,1 cm, yeni kayıp/geçersiz yanıt yok. Ham ofset veya eşik genişletmesi uygulanmadı; kesin <=4 cm alarmı doğrulanmış değil. Şimdi karton tamamen kaldırılıp kablolama korunarak boş kutu için hazır bildirimi beklenecek. Beşinci kutuya geçiş ertelendi. [Kayıt](DORDUNCU_KUTU_OLCUMU_2026_10_16.md).

**Dördüncü kutu yakın hedef alındı:** Boş cetvel referansı kullanıcıca 24 cm. Kullanıcının 3,4 cm hedefinde 12 yeni geçerli yanıt: on kez 3,4, iki kez 4,3 cm, yeni kayıp yok. 2 cm okumama kullanıcı gözlemi; %90 eşiği doğrulanmadı. Ortak 24 cm referans konuşuldu, etkin ayarlar değiştirilmedi. Sırada güç kesilip beşinci sensör montajı ve temel kontrol var; aynı yakın testi gerekçesiz tekrarlatma. [Kayıt](DORDUNCU_KUTU_OLCUMU_2026_10_16.md).

**Dördüncü kutu:** Kullanıcı bağlantıyı tamamladığını bildirdi. Altı saniyede 12 yeni geçerli yanıt, 24,2–25,2 cm, ortanca 24,7 cm; yeni kayıp/geçersiz yanıt yok. Şimdi dördüncü kutunun sensör ön yüzü–taban cetvel mesafesi alınacak, ardından sert hedef kontrolü yapılacak. Nihai doluluk kalibrasyonu açık. [Kayıt](DORDUNCU_KUTU_OLCUMU_2026_10_16.md).

**Üçüncü kutu hedef kontrolü alındı:** Kullanıcı cetvelle 12 cm bildirdi. Altı saniyede 12 geçerli yanıt: 11,6–12,0 cm, ortanca 11,6 cm; yeni yankı kaybı/geçersiz yanıt yok. Boş cetvel referansı 24,5 cm. Temel iki kontrol kayıtlı; nihai doluluk kalibrasyonu açık. Şimdi USB/adaptör çıkarılıp dördüncü kutunun sensörü üst ortada gözleri tabana bakacak şekilde yerleştirilecek. [Kayıt](UCUNCU_KUTU_OLCUMU_2026_10_16.md).

**Üçüncü kutu cetvel referansı alındı:** Kullanıcı **24,5 cm** bildirdi. Önceki 24,8 cm ortancayla fark +0,3 cm; kalıcı ofset uygulanmadı. Şimdi sensör ön yüzünden 12 cm uzakta düz sert hedef hazırlanacak; hazır yanıtıyla kısa canlı API kontrolü yapılacak. Bu bildirim sırasında yeni elektronik ölçüm alınmadı.

**Üçüncü kutu:** Kullanıcı kabloları hazır bildirdi; canlı API'den altı saniyede 13 yeni geçerli örnek (24,8–25,3 cm, ortanca 24,8 cm), bu pencerede sıfır kayıp. Şimdi üçüncü kutunun cetvel boş mesafesi alınacak, ardından sert hedefle kısa kontrol yapılacak. Fotoğrafla yeni bağlantı doğrulaması ve nihai doluluk kalibrasyonu yok. [Kayıt](UCUNCU_KUTU_OLCUMU_2026_10_16.md).

**12 cm hedef kontrolü tamamlandı:** Hazır yanıtından sonra altı saniyede 12 yeni geçerli örnek, 11,4–12,7 cm, ortanca 11,75 cm; bu pencerede yankı kaybı yok. Önceki servis toplamındaki 13 kayıp ayrı tutuldu. İkinci kutuda boş ve orta hedef temel kontrolü kaydedildi; yakın doluluk eşiği/nihai kalibrasyon tamamlanmadı. Sırada güç bağlantıları çıkarılıp üçüncü kutunun sensör montajı var. [Ayrıntı](IKINCI_KUTU_OLCUMU_2026_10_16.md).

**Cetvel yanıtı alındı:** İkinci kutu için kullanıcı “24 civarı” dedi; yaklaşık 24 cm, kesin 24,0 cm değil. Önceki 24,3 cm ortancayla yakın. Sırada metal gözlerin ön yüzünden 12 cm uzakta düz sert hedef ve hazır bildirimi sonrası tek kısa `/state` kontrolü var. Bu bildirim sırasında yeni ölçüm alınmadı veya ofset uygulanmadı.

**Son güncelleme:** Kullanıcı ikinci kutunun da ölçülmesini istedi ve tarif edilen tek sensör bağlantısından sonra “hazır” dedi. Canlı `/state` kontrolünde 13 geçerli yanıt, sıfır kayıp; 23,9–24,7 cm, ortanca 24,3 cm alındı. Yeni fotoğraf yok. Şimdi ikinci kutunun sensör ön yüzü–taban cetvel mesafesi alınacak, ardından düz sert hedefle kısa kontrol yapılacak. Aşağıdaki üçüncü kutuya geçiş planı ertelendi. [Ayrıntı](IKINCI_KUTU_OLCUMU_2026_10_16.md).

Kullanıcı ikinci kutu için **“hazır”** bildirdi. Bu, 2 numaralı sensörün geçici yerleştirme adımına verilen kullanıcı yanıtıdır; yeni fotoğraf veya elektriksel ölçüm henüz yok. **Sırada 3 numaralı sensörü üçüncü kutunun üst kenarının ortasına, iki metal gözü tabana bakacak şekilde geçici yerleştirmek var.** Taşıma ve kablolama sırasında USB ve adaptör çıkarılmış olacak. Ortak kablolama henüz yapılmış sayılmıyor. Birinci sensörün aynı masa ölçümlerini gereksiz yere yeniden başlatma; kullanıcı testlerin uzamasından rahatsız oldu. Sonraki doğrulamalar amaç ve kabul noktası belli kısa denemeler olmalı. [Montaj tablosu](SENSOR_MONTAJ_TAKIBI_2026_10_16.md).

## Kodlar ve kayıtlar

- `firmware/src/sensor_test.cpp`: mevcut tek sensör testi, TRIG13 / ECHO34, 115200 baud.
- Canlı ekran: http://127.0.0.1:8891/ . Başlatıcı `SENSOR_EKRANI.cmd`; kullanım ve kontrol ayrıntıları `docs/CANLI_SENSOR_EKRANI.md`.
- Canlı ekran USB portunu tutuyorsa ikinci seri okuyucu açma; kontrol için `/state` ve dönen JSONL kayıt yolunu kullan.
- Ayrıntılı deneme günlüğü: `docs/KUTU_SENSOR_DENEMESI_2026_10_15.md`.
- Ham kayıtlar: `data/sensor_trials/`.
- İki servo daha önce kısa ve yüksüz hareket denemesiyle kullanıcı tarafından doğrulandı; motorlu mekanizma ve tam sistem çalışması henüz tamamlanmadı.

Kullanıcı çalışmaya devam etti; ikinci kutuyu hazır bildirdi. Otomatik hatırlatma veya arka planda yeni test istenmedi.
