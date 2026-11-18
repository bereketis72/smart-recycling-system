# BTU — proje günlüğü ve güncel durum

**Son kayıt: 28 Ekim 2026, Europe/Istanbul.** Bu belge mevcut kodu, tarihli raporları ve kullanıcı tarafından doğrulanan fiziksel adımları birleştiren başlangıç noktasıdır. Ayrıntılı ham kayıtlar ve eski raporlar korunur. Geçmişin her sohbet adımı için eksiksiz bir Git geçmişi olduğu iddia edilmez.

## Şimdi kaldığımız yer

- **18 Kasım USB kamera paneli yeniden açıldı:** Kullanıcı USB'yi taktığını bildirdi. Windows CH340 aygıtınıCOM5'te gösterdi;8890 dinleyicisi yoktu. Gerçek kamera paneliCOM5 ile başlatıldı, `/health` yanıtında `btu-camera`, `test_mode=false`,WB1/LENC0 doğrulandı. Fotoğraf çekimi/model sonucu ve kart firmware durumu bu adımda henüz sınanmadı. Kullanıcı8890 sayfasını yenileyip nesneyle çekim yapacak.

- **2 Kasım 2026 — tahta alındı, montaj sınav haftası sonrasına bırakıldı:** Kullanıcı tahtayı aldıklarını bildirdi. Satın alınan ürünün gerçek ölçüsü, malzemesi ve kalınlığı ayrıca bildirilmedi; önceki teklif adayları satın alınmış ürünle eşleştirilmedi. Yeni montaj/bağlantı/test yapılmadı. Dönüşte önce eldeki taban üzerinde kutuları yapıştırmadan kavisli yerleştirip kanal erişimini kontrol edeceğiz. Otomatik hatırlatma istenmedi. [Taban devam notu](TABAN_VE_ISKELE_PLANI_2026_10_17.md).

- **30 Ekim son taban bütçe/ölçü düzeltmesi:** Kullanıcı120 ×150cm,10mm kalınlık ve1000TL üst sınır istedi. Büyük pazar yerleri/levha satıcılarında üç koşulu birlikte sağlayan doğrulanmış ilan bulunamadı; Amazon erişimi sınırlı.937,50TL gösteren15mm marin farklı kalınlıkta ve birim/fiyat/kesim/teslim teyidi gerektiren adaydır. Sipariş yok. [Güncel araştırma](TABAN_TEDARIK_2026_10_30.md).

- **30 Ekim taban tedarik araştırması:** Kullanıcı150 ×120cm taban için Kayseri/internet satıcısı istedi. Firma sitelerinden üç Kayseri adayı ve bir çevrimiçi özel ölçü seçeneği bulundu; tek adet kesim/teslim/fiyat teyidi yok.18mm kontrplak yalnız teklif adayıdır; sipariş, ödeme, malzeme onayı veya fiziksel işlem yapılmadı. [Araştırma](TABAN_TEDARIK_2026_10_30.md).

- **28 Ekim kurulum ve başlatma üçüncü adımı:** Sabit Python yolu/COM5 varsayımı kaldırıldı; ortak Python seçimi, donanımsız `-Check`, proje/hizmet/gerçek-test kip kimliği ve sınırlı başlatma beklemesi eklendi. Takip varsayılanı SQLite/demo; MSSQL açıkça seçilir.38 farklı Python testi ve iki Windows PowerShell ön kontrolü geçti. İlk sandbox HTTP engeli ayrıca kaydedildi. Gerçek USB/MSSQL veya başka bilgisayarda temiz kurulum yok; mekanik ve fiziksel kabul açık. [Rapor](BASLATICI_KURULUM_2026_10_28.md), [kurulum rehberi](KURULUM.md).

- **28 Ekim takip ve veri akışı ikinci adımı:** Gecikmiş ölçümün kendi zamanı, eksik/hatalı/eski ayrımı, istemcide ölçüm ömrü, geçmiş açıkken devam eden durum sorgusu ve hata sonrası temizleme/toparlanma eklendi.34 Python+10 Flutter+5 web testi geçti; Flutter analiz ve web derlemesi doğrulandı. Bellek SQLite/sahte HTTP ve geçici simülasyon önizlemesi kullanıldı; gerçek USB/MSSQL/telefon testi yok. Timestamp'siz cihaz verisinde kuyruk yaşı hâlâ bilinmez. [Rapor ve sınırlar](TAKIP_VERI_AKISI_2026_10_28.md).

- **28 Ekim donanımsız kontrol adımı tamam:** Kullanıcı birinci yazılım adımını istedi. Yüksek skorlu ama belirsiz/filtre uyuşmaz tahminin karar köprüsünde kabul edilmesi açığı düzeltildi; `uncertain_prediction` ret ve giriş boşalma kilidi eklendi. Dolu/sensör hatası/düşük skor/tekrar nesne kuralları kontrol edildi.21Python/izoleHTTP testi ve PC C++ çekirdek senaryoları geçti. C++ üretim çekirdeği değişmedi; USB, firmware yükleme, motor veya MSSQL yok. Gerçek kabul ve mekanik montaj açık. [Çalışma raporu](KONTROL_AKISI_2026_10_28.md).

- **28 Ekim 30cm kanal önerisi geri çekildi:** Kullanıcı150 ×120cm taban ve görseldeki kavisli beş kutuya erişen kanal planını tekrar doğruladı.30cm modül/parça önerisi uygulanmayacak; çizildi/kesildi kabul edilmedi. Kavisli ön plandaki65cm yatay erişim ve30cm düşüm yaklaşık71,6cm eğimli kanal verir; bu nihai kesim onayı değildir. Sonraki çalışma mevcut kavisli planı esas alacak, keyfi kısa kanal bölümüne dönülmeyecek. [Düzeltme](MOTOR_MEKANIZMA_DEVAM_2026_10_17.md).

- **28 Ekim tahta beklemeden kanal hazırlığı:** Kullanıcı somut üretime geçmek istedi. İlk düz bölüm için30 ×12cm taban+iki30 ×5cm yan duvar önerildi; nominal30 ×22cm yerleşim eski31 ×50cm rezervle uyumlu. Bu30cm son kanal boyu değil; gerçek erişim, ek/destek ve akış doğrulaması açık. Henüz kesildi/yapıştırıldı veya servo bağlantısı yapıldı sayılmadı. [Öneri ve sınırlar](MOTOR_MEKANIZMA_DEVAM_2026_10_17.md).

- **28 Ekim kanal malzemesi kaydı düzeltildi:** Kullanıcı envanterin önceki sipariş/gelen parça kayıtlarından bilinmesini istedi. Kayıtlı kanal/kapak prototipi malzemesi kutulardan kalan fotoblok; hazır kanal siparişi kayıtta yok. MG995/SG90 ve kolları doğrulanmıştı. Ayrı döner yatak/mil/rulman/iskele satın alınmış varsayılmayacak; tam sipariş envanteri yeniden kullanıcıya sorulmayacak. Sonraki hazırlık uzun fotoblok artıklarını ayırmak; nihai boy/yeterlilik ve yeni montaj henüz yok. [Malzeme düzeltmesi](MOTOR_MEKANIZMA_DEVAM_2026_10_17.md).

- **28 Ekim kanal ve servo mekanizmasına öncelik:** Kullanıcı kanalı ve servoları ayrı mekanizma olarak hazırlayıp sonra ana tabana monte etmek istiyor. SG90 bırakma kapağı/MG995 yönlendirme görevleri korunuyor; ayrı döner destek hâlâ gerekli ve elde olduğu doğrulanmadı. Sırada kanal malzemesi ile mil/yatak/döner destek envanterini netleştirmek var. Kesin kanal boyu, yeni montaj veya motor hareketi henüz yok. [Motor devam notu](MOTOR_MEKANIZMA_DEVAM_2026_10_17.md).

- **26 Ekim kalıcı public hazırlık isteği:** Kullanıcı public geçişinde gereksiz geliştirme kalıntılarının ayıklanmasını özellikle hatırlatmamızı istedi. Görünürlük değiştirilmeden önce dosya ağacı ve Git geçmişi incelenecek; gerekli kaynak/test/eğitim yeniden üretim bilgisi korunurken tekrarlı/geçici içerik sadeleştirilecek. Bugün silme, geçmiş yeniden yazma veya public geçişi yapılmadı. [Zorunlu public hazırlığı](GITHUB_HAZIRLIK.md#public-geçişinden-önce-zorunlu-sadeleştirme).

- **24 Ekim ilkprivate sürüm GitHub'da:**285denetlenmiş dosya `dcfea6c` ilkcommit'iyle `bereketis72/btu-projesi` main dalına gönderildi. Yerelözelveri/anahtar/araçıktı hariç, aktifINT8model ve lisanslar dahil. RepoPrivate; commit e-postası noreply, globalayarlar değişmedi. Eskiçalışmalara geriye dönük sahteGitgeçmişi üretilmedi. [Gönderim ve kapsam](GITHUB_BASLANGIC_2026_10_24.md).

- **24 Ekim privateGitHub yetkisi ve depo açılışı:** Kullanıcı artık değişiklikleri GitHub'da saklamayı istedi. `bereketis72/btu-projesi` private oluşturuldu; parola alınmadı. YerelGit/main başlatıldı, ilk dosya ve gizli bilgi denetimi sürüyor. İlkcommit/push henüz doğrulanmadı. Gelecektepublicniyeti bugünpublicyapma yetkisi sayılmadı. [Başlangıç kaydı](GITHUB_BASLANGIC_2026_10_24.md).

- **23 Ekim kamera hata ve bağlantı çalışması tamamlandı donanımsız kapsamda:**12eski hata karesi incelendi; bazıcametiketli çekimlerde hedef yerine el/çevre var. Modelv4/etiket kapsamı ve flaşbilgisi eksikleri ayrıldı, etiket/model/eşik değiştirilmedi. Portkilidi/aygıtyok/USBkopması/uyumsuzprotokol için ayrık hata kodu ve metin, boundedyanıtbekleme, ilkhatanın korunması, gerçekJPEGdoğrulama ve fileHTMLyönlendirmesi eklendi.29test+JSsözdizimi geçti. USB/kart/hizmetyenidenbaşlatma yok; canlıfiziksel kabul dönüşte yapılacak. [İnceleme ve doğrulama](KAMERA_BAGLANTI_INCELEME_2026_10_23.md).

- **23 Ekim şehir dışındayken yazılım hazırlığı başladı:** Donanıma erişim yok; USB/yükleme/motor/çekim yapılmadı. Donanımsız plan çıkarıldı; kayıtlı kamera denemeleri salt okunur analiz edildi.144 denemenin30'u etiketli:5 eşleşme/25 uyuşmazlık,9 yüksek skorlu uyuşmazlık. Tekrarlı nesne ve değişen ayarlar nedeniyle doğruluk oranı değildir. Yeni tekrar kullanılabilir `scripts/review_camera_trials.py` ve yerelJSON çıktı var; model/ayar/eşik değişmedi. [Plan, öncelikler ve inceleme](DONANIMSIZ_CALISMA_PLANI_2026_10_23.md).

- **21 Ekim PDF teslimi:** Kullanıcının isteğiyle rapor01'in sonWord sürümünden üretilmiş, üç sayfası görsel kontrol edilmişPDF'si teslim klasörüne kaydedildi. İçerik veya donanım değişikliği yok. [Rapor kaydı](HAFTALIK_RAPOR_DUZENI.md).

- **21 Ekim rapor01 hazır:** Kullanıcı hocaya haftalık ilerleme raporu istedi; devam raporları yalnız kendisi istediğinde hazırlanacak, otomatik zamanlama yok.4–21 Ekim birikimli çalışmalar üç sayfalıkWord raporuna aktarıldı; başarı/açık işler ayrıldı, tüm sayfalar render ile görsel kontrol edildi. Fiziksel ara korunuyor, yeni donanım testi yapılmadı. [Rapor düzeni ve kaynaklar](HAFTALIK_RAPOR_DUZENI.md); [rapor metni](RAPOR_01_2026_10_21.md).

- **21 Ekim 2026 — kullanıcı isteğiyle4–5 gün ara:** Kamera/model kontrolü, taban/mekanizma ve son montaj sonraya bırakıldı. Yeni çekim, firmware, motor hareketi veya donanım değişikliği yapılmadı. Son doğrulanmış çekim ve otomatik flaş19 Ekim kaydıdır; bugünkü canlı donanım durumu ayrıca kontrol edilmedi. Cam–metal ayrımı, renk sorunu ve tam sistem kabulü açık. Tahtanın geldiği henüz bildirilmedi. Dönüşte önce eldeki fiziksel kurulum ve tahta durumu sorulup uygun adımdan devam edilecek; eskiPID/COM bilgileri güncel varsayılmayacak. Hatırlatma veya otomatik takip istenmedi/kurulmadı. [Ara ve dönüş notu](ARA_VE_DONUS_2026_10_21.md).

- **8890 çekim arızası onarıldı:** Ayrı8895 kamera programıPID8624 COM9'u yeniden tutuyordu; durduruldu. Ardından gerçek seri yanıtı firmware flaş protokolünün de değiştiğini gösterdi. BTU usb_flash_20261019 yeniden yüklendi23,489sn/hash başarılı; panelPID19776. Gerçek otomatik flaşlı `33067b4e...` fotoğraf+model HTTP200/11,6sn verdi; model belirsiz, tanıma başarısı değil. Diğer kamera hizmeti kapalı bırakıldı/dosyaları değişmedi; kullanıcı8890'ı yenileyecek. [Arıza ve kanıt](KAMERA_FLASH_2026_10_19.md).

- **Otomatik çekim flaşı çalışıyor:** Kullanıcının isteğiyle panelde varsayılan işaretli otomatik flaş seçeneği eklendi; fotoğraf aktarımı sonunda PC analizinden önce kapatma, hata yolunda da finally kapatma var.20 test veJS kontrolü geçti. PanelPID9864; gerçek `6c1f913c...` çekimi capture_flash=true, ardından fiziksel kartSTATUS flash=0 doğrulandı. Yeni firmware yüklemesi gerekmedi; sürekli açık modu eklenmedi. Görüntü/renk veya model doğruluğu çözülmüş sayılmaz. [Akış ve sınırlar](KAMERA_FLASH_2026_10_19.md).

- **Flaş firmware yüklendi, gerçek API aç/kapat onayı var:** KullanıcıUSB bağladı;CH340COM9 OK doğrulandı. Yükleme23,758sn/hash başarılı;gerçekSTATUS fw=usb_flash_20261019/ready1/OV5640. PanelPID8832 yeniden açıldı; `/flash` gerçekmodda aç/kapat HTTP200, test sonunda kapalı. Kullanıcının LED gözlemi/otomatik kapanma süresi henüz doğrulanmadı; renk sorunu çözülmüş sayılmaz. Sıradaki adım sayfayı yenileyip flaş aç düğmesini kullanmak. [Yükleme kaydı](KAMERA_FLASH_2026_10_19.md).

- **Flaş kontrolü hazır, USB/yükleme bekleniyor:** Kullanıcı “ekle sonraUSB takacağım” dedi. GPIO4 FLASH0/1, otomatik süre, panel aç/kapat düğmeleri ve ortak seri kilidi eklendi. Flaş bilgisi profil ayarına katılıyor. Derleme ve18 test+JS sözdizimi başarılı; fiziksel yükleme/LED gözlemi yok. Eski panelPID21148 yeniden başlatılmadı; yeni firmware yüklenmeden yeni kontrol çalışır sayılmayacak. [Kayıt ve sonraki adım](KAMERA_FLASH_2026_10_19.md).

- **Kâğıt kaldırılınca kararma gitti, VGA ayar karşılaştırması pusu çözmedi:** Ham `07f0201a...` oda/nesne gösteriyor; pembe sol alan sürüyor. WB0/LENC0 tüm sahneyi mora yaklaştırdı; WB0/LENC1 sağ alanı kararttı. Aynı sahne korunması kullanıcıya söylendi ama mutlak sabitlik ölçülmedi. WB1/LENC0'a seri error=0 onaylarıyla dönüldü; panelPID21148/8890 yeniden açıldı. Profil yok, model başarısı iddiası yok. Sırada kamera/hedef sabitken sol yan ışığı ayrı kartonla kesme karşılaştırması; beyaz kâğıt tekrarı değil. [Deneme](KAMERA_VGA_DUZELTME_2026_10_19.md).

- **Son beyaz referans neredeyse siyah:** Yeni “hazır” sonrası gerçekCOM9/WB1/LENC0 çekimi `e4cc8d56-2960-4594-94ac-91945db08156` alındı; HTTP503/karanlık referans. Ham kare gözle neredeyse siyah, yalnız küçük yeşil aydınlık alanlar var. Lensin kapanması, hedefin konumu ve aydınlatma birbirinden henüz ayrılmadı; donanım arızası ilan edilmedi. Profil etkinleşmedi, ayar değiştirilmedi. Aynı A4 talimatını yinelemek yerine kamera ile kâğıdı birlikte gösteren yandan fiziksel fotoğraf istenecek. [Kayıt](KAMERA_VGA_DUZELTME_2026_10_19.md).

- **VGA beyaz referans denemesi reddedildi:** Kullanıcının “hazır” yanıtıyla `/color-profile/calibrate` çalıştırıldı; gerçek640 ×480 referans `73fd6c9f-135e-45c8-9472-3324d8c5e0d1` alındı. Görselde desen, büyük gölge ve sağda açık şerit var;48 hücrenin7'si karanlık/kanal kaybı sınırını geçemedi. Sağ üstte mavi medyanı0–1; kayıp renk bilgisi yazılımla güvenilir geri getirilemez. Profil etkinleştirilmedi, bağımsız kontrol aşamasına geçilmedi. Sonraki fiziksel adım desensiz opak beyaz yüzeyi gölgesiz yerleştirip sağ kenarı kapatmak; aynı koşulda tekrar çekim yapılmadı. [Ayrıntı](KAMERA_VGA_DUZELTME_2026_10_19.md).

- **VGA artık yüklü ve gerçek kare doğrulandı:** COM9 kilidinin ayrı8895 kamera programından geldiği bulundu; yalnız doğrulanmış süreç geçici kapatılıp firmware hash doğrulamasıyla yüklendi. BTU panelPID9808/COM9/WB1-LENC0; gerçek640 ×480/22048baytJPEG alındı. Pembe/yeşil pus sürüyor; renk çözümü tamamlanmadı. Ayrı kamera programı yeniden açılmadı. Kullanıcıdan nesneyi kaldırıp tüm kadrajı düz beyazA4 ile doldurması bekleniyor; yeni boyutta profil henüz yok. [Yükleme ve gerçek sonuç](KAMERA_VGA_DUZELTME_2026_10_19.md).

- **VGA kamera müdahalesi derlendi, yükleme henüz yok:** PSRAM varsa640 ×480;JPEG12/tek tampon/renk ayarları korunuyor, STATUS sürüm/ayna/boyut bilgisi eklendi. Derleme başarılı(RAM26068/program353021). Kamera hizmetiPID8304 kapatıldı;2yükleme COM9 erişim engeliyle flash yazmadan durdu. Kullanıcıdan yalnızUSB çıkar/tak bekleniyor;8890 yükleme için şu an kapalı. [Derleme ve yükleme kaydı](KAMERA_VGA_DUZELTME_2026_10_19.md).

- **Görüntü kötüleşmesi bildirimi incelendi:** Son ham320 ×240JPEG'de belirgin pembe/yeşil bozulma mevcut; hizmetWB1/LENC0, filtre kapalı ve geçerli profil yok. Son UI sözcük değişikliği pikselleri değiştirmedi. Webde büyütme piksellenmeyi artırabilir, renk pusunun kesin nedeni hâlâ ayrıştırılmadı. Model skoruna odaklanmanın asıl görüntü sorununu çözmediği kabul edildi; yeni kör ayar/çekim yapılmadı. [İnceleme](KAMERA_KONTROL_2026_10_19.md).

- **Cam→metal yüksek skorlu yanlış tahmin doğrulandı:** Kullanıcı cam olduğunu bildirdi; kayıt`c214e4a0...` zatenexpected=glass, modelmetal%97,65625. Önceki3cam etiketli tekrar da metal adayı; bağımsız nesne sayılmıyor. “Kabul eşiği” başarı çağrışımı arayüzde düzeltildi, bilinen etiketle uyuşmazlık açık yanlış tahmin gösterilecek. Model düzelmiş sayılmıyor; renk dışında gerçek kamera cam/metal ayrımı da açık. [Hata kaydı](CAM_METAL_YANLIS_TAHMIN_2026_10_19.md).

- **WB0/LENC1 gerçek denemesi tamamlandı, pus gitmedi:** Aynı sahneye yakın iki filtresiz kare alındı; aday daha aydınlık fakat pembe/yeşil fark sürüyor. EskiWB1/LENC0'a dönüldü, geçiciCOM9 erişim engeli kontrolü sonrası gerçek çekimle dönüş doğrulandı. GüncelPID8304/COM9; firmware/çözünürlük aynı. Sırada kamera/hedef sabitken yan ışığı lense dokunmadan kesme karşılaştırması var. [İki kare, geri dönüş ve hata kaydı](WB_LENC_DENEMESI_2026_10_19.md).

- **19 Ekim WB/LENC denemesi istendi:** Deneme başlatıldı amaCOM9 aygıtı kayıp olduğundan başlangıç fotoğrafı alınamadı; kullanıcıdan USB bağlantısı bekleniyor. Panelde WB/LENC seçilebilir başlatma parametreleri hazır, seri komut ve profil kimliği tutarlı;17 test geçti. Çalışan hizmet henüz yeniden başlatılmadı, yeni kamera ayarı/firmware uygulanmış değil. [Deneme kaydı](WB_LENC_DENEMESI_2026_10_19.md).

- **Üçüncü dış renk önerisi değerlendirildi:** Koyu kenarı yok sayıp profili tüm kareye yayma kabul edilmedi; doğrulama kaldırılmadı. WB0/LENC1 aday ayarlar, iç mekânda kesin çözüm değil. Siperliğin1cm boyu veVGA/ayna/çift tampon paketi doğrulanmadı; PC128'e küçültmesi USB/kalibrasyon uyumunu garanti etmez. Yeni kod/yükleme/çekim yok. [Teknik değerlendirme](KAMERA_TAVSIYE_DEGERLENDIRME_2026_10_19.md).

- **İkinci kamera tavsiyesi incelendi:** Adı geçen iki gerçek karede solda pus ve sağda renk farkı görüldü; yansıma/film/IR-cut nedenleri henüz hipotez. %93,6 yalnız sol kırpılmış nötr bölge metriği, tüm sorun/nesne doğruluğu değil. Doğru tam beyaz referans alınmadan WB/LENC/ayna/VGA değişikliği yapılmayacak; bu öncelik önceki VGA ilk deneme önerisini güncelliyor. Yeni donanım/çekim yok. [Ayrıntı](KAMERA_TAVSIYE_DEGERLENDIRME_2026_10_19.md).

- **19 Ekim dış kamera tavsiyesi değerlendirildi:** GerçekOV5640 ile tavsiyedekiOV2640 ayrıldı; JPEG12 zaten mevcut, çift tampon USB tek çekim için zorunlu değil. PanelWB1/LENC0 açılış ayarlarını üzerine yazar. Diğer ayarlar sabitken VGA ayrıntı denemesi olası sonraki adım; henüz uygulanmadı. Lens zorlanmayacak; renk/gerçek nesne başarısı açık. [Kod ve resmi kaynak karşılaştırması](KAMERA_TAVSIYE_DEGERLENDIRME_2026_10_19.md).

- **Arıza belirtisi netleşti:** Kullanıcı yanlış görüntü/tanıma sonucunu kastettiğini söyledi.USB/düğme çalışıyor; renk/model sorunu açık. Son karede sağda oda/eşyalar var. Aynı deneme tekrarı yerine kamera ile hedefin birlikte fiziksel fotoğrafı gerekli; kartlar ayrılmayacak. [Güncel ayrım](KAMERA_KONTROL_2026_10_19.md).

- **19 Ekim çek ve tanı arıza bildirimi kontrol edildi:** USB/hizmetCOM9 sağlıklı; gerçek yeni çekim3,3 saniyedeHTTP200 ve PC sonucu verdi. Açık tarayıcıda ayrı yeni kullanıcı çekimi/etkin düğme de görüldü. İşlev arızası yeniden üretilemedi; renk sapması sürüyor. Kullanıcıdan sayfa/düğme/yanlış sonuç belirtisi ayrımı bekleniyor; kod/firmware değişmedi. [Kontrol kaydı](KAMERA_KONTROL_2026_10_19.md).

- **19 Ekim bölgesel renk düzeltmesi yazıldı, tam kare hâlâ açık:** Nötr referans profili, bağımsız kontrol çekimi, ham/düzeltilmiş karşılaştırma ve hatalı referansı reddetme eklendi;16 test geçti. Gerçek iki yeni karede yalnız sol120 ×160 bölgenin ayrı kontrolünde kroma sapması%93,60 azaldı; tam-kare/nesne tanıma başarısı değil ve profil etkinleştirilmedi. Sağ bölüm koyu/desenli ve mavi sinyal çok düşük; güncel tüm kare referansı reddedildi. Kamera ekranıPID26744/COM9, renk profili yok. Sırada kamerayla kâğıdı birlikte gösteren fiziksel kurulum fotoğrafıyla görüş alanını ayırmak var; aynı kör tekrar yok. [Araştırma, kod ve sonuçlar](RENK_DUZELTME_2026_10_19.md).

- **19 Ekim bağlantı ve kamera firmware yanıtı geri geldi:** Yeniden montaj/USB sonrası CH340 COM9 OK; yalnız STATUS sorgusu `ready=1, psram=1, pid=0x5640` verdi. Yeni JPEG veya renk çözümü henüz doğrulanmadı; hasarsızlık garantisi değil. Sırada kartları ayırmadan beyaz zemin hazırlığı ve görüntü kontrolü. [Seri doğrulama](KAMERA_KONTROL_2026_10_19.md).

- **19 Ekim kamera yeniden takılı fotoğrafı:** Kart yönü tarifle uyumlu, USB fotoğrafta çıkarılmış; belirgin pin sırası kayması görünmüyor. Gizli kontak/sağlamlık doğrulanmadı. Sırada USB bağlanıp aygıt ve seri yanıt kontrolü var; yeni çekim/firmware yok. [Montaj kaydı](KAMERA_KONTROL_2026_10_19.md).

- **19 Ekim beş kart fotoğrafı incelendi:** MB soketlerinin ve kamera pinlerinin asimetrik konumuna göre USB ile kamera kartının ESP32-CAM yazısı/flaş ucu aynı yönde, SD yuvası karşı uçta olacak mekanik hizalama tarif edilecek. MB'de pin yazıları yok; elektriksel ölçüm/sağlamlık onayı değil. Kullanıcı taktıktan sonra USB bağlamadan iki sıra hizası görülecek. [Görsel gerekçe](KAMERA_KONTROL_2026_10_19.md).

- **19 Ekim ayrı kart fotoğrafı:** Kamera ve programlama kartı ayrı; USB kablosu fotoğrafta takılı. Programlama kartının pin etiketleri görünmediğinden montaj yönü onaylanmadı. USB çıkarılıp programlama kartının alt yüz yazıları görülecek; kamera geri takılmayacak. [Görsel inceleme](KAMERA_KONTROL_2026_10_19.md).

- **19 Ekim programlama kartı tek başına algılandı:** Kullanıcı kamera kartı ayrıyken USB'yi bağladı; CH340 COM9 OK, aygıt hata kodu0. Bu yalnız USB-seri algılama sonucu, kamera/besleme sağlamlık kanıtı değil. Önceki ters takma nedeniyle sırada USB çıkarılıp kartların etiket/pin yönünü fotoğrafla doğrulamak var; körlemesine tekrar enerji veya firmware yok. [Ayırıcı USB testi](KAMERA_KONTROL_2026_10_19.md).

- **19 Ekim USB bağlantısı kayıp:** Kullanıcı180° testini kamera kartını USB kartına ters takmak olarak uyguladığını söyledi; USB'yi kesip eski doğru yöne döndürme anlatıldı. “Tamam” sonrası PnP'de CH340/CP210 görünmüyor. Panelin COM9 sağlık yanıtı donanım bağlantı kanıtı değil. Yeni çekim/komut yok; USB kablosu bağlantısı doğrulanacak, kart hasarı bilinmiyor. [Olay ve kanıt sınırı](KAMERA_KONTROL_2026_10_19.md).

- **19 Ekim beyaz zemin çekildi:** Pembe/yeşilimsi alan beyaz kâğıtta da görünüyor; sağ uçta oda alanı olduğu için tam homojen referans değil. Geçmiş WB/LENC ve renk çubuğu denemeleri incelendi, tekrarlanmadı. Sıradaki ayırıcı test kâğıt/ışık sabitken kamera kartını180° üst-alt ters çevirip renk alanının konumunu karşılaştırmak; lens çevrilmeyecek. Kamera arızası/renk düzeltmesi henüz kesin değil. [Referans ve gerekçe](KAMERA_KONTROL_2026_10_19.md).

- **19 Ekim ikinci kamera karesi:** Kadraj değişikliği sonrası PC modeli plastik%98,83 adayı verdi. Şişe gövdesi daha ortada, ancak üst/alt hâlâ kesik; renk sapması görünümü sürüyor. Tek kare sonucu genel başarı veya renk düzeltmesi sayılmaz. Sırada aynı ışıkta kadrajı yalnız beyaz kâğıtla doldurarak nötr referans almak var; ayar/firmware değişikliği yok. [İkinci çekim](KAMERA_KONTROL_2026_10_19.md).

- **19 Ekim gerçek kamera çekimi alındı:** COM5 kaybolmuş, CH340 COM9 OK bulundu; kamera hizmeti COM9'a geçirildi. Yeni320 ×240 görüntüde nesne sol kenarda kesiliyor ve renk sapması görünümü var. PC modeli kağıt%93,36 dedi; kadraj/gerçek etiket doğrulanmadığından başarı kabulü yok. Sıradaki iş nesnenin tamamını beyaz zemin üzerinde kadrajın ortasına almak. Firmware/motor değişikliği yok. [Deneme ve başarısız ilk çekim kaydı](KAMERA_KONTROL_2026_10_19.md).

- **19 Ekim kamera USB bağlı:** Kullanıcı her şeyin sökülü olduğunu, ESP32-CAM'in kendi programlama kartında takılı olduğunu ve USB'yi bağladığını söyledi. Windows CH340 COM5 OK; kamera paneli başlatılıp `/health` gerçek mod/COM5 doğrulandı. Yeni görüntü, firmware yanıtı veya renk düzeltme başarısı henüz yok. Sırada beyaz zeminde renkli tek plastik nesneyle görüntü hazırlığı. [USB/hizmet kaydı](TAHTA_BEKLERKEN_PLAN_2026_10_19.md).

- **19 Ekim, tahta beklenirken:** Kullanıcı bağımsız ilerlenebilecek işleri sordu. İlk öneri ayrı ESP32-CAM ile açık kamera renk/model gerçek nesne sorununu ilerletmek; yeni TinyML cihaz doğrulaması da açık. Takip/bildirim yazılımı ve yerel GitHub hazırlığı da tahta beklemez. Yeni test, bağlantı veya yükleme yapılmadı. [Bekleme dönemi planı](TAHTA_BEKLERKEN_PLAN_2026_10_19.md).

- Kullanıcı önceki gerçekçi resmin tarzında kavisli örnek istedi. [Açıklamalı perspektif](images/kavisli_yerlesim_perspektif_2026_10_17.png) üretildi ve kaydedildi: numaralı beş kavisli kutu, aşağı sensörler, kamera/iki servo, öneri taşıyıcı ve ayrı güç dağıtımı.50 ×35 ×90 taşıyıcı ölçüsü hâlâ ön zarf; görsel erişim/yük veya üretim kanıtı değil. [Üretim kaydı ve sınırlar](KAVISLI_MEKANIK_ON_PLAN_2026_10_17.md). Fiziksel değişiklik yok.

- **Ölçülü kavisli ön çizim hazır:** Kullanıcının resim/taşıyıcı ölçüsü isteğine üstten+yandan deterministik çizim hazırlandı.150 ×120 taban, nominal20 ×20 ×25 kutular,65 cm yay yarıçapı ve50 en ×35 derinlik ×90 cm yüksek taşıyıcı dış zarfı önerildi. Nominal kutu ayak izlerinin sığması/çakışmaması hesaplandı; gerçek kutu, yük, kamera mesafesi veya yataklı pivot doğrulaması değil. Profil kesiti ve kesim listesi henüz yok; satın alma/kesim talimatı sayılmayacak. [Ön plan ve varsayımlar](KAVISLI_MEKANIK_ON_PLAN_2026_10_17.md). Fiziksel değişiklik/test yok.

- **Kullanıcı hafif kavisli kutu sırası önerdi:** Önceki düz sıra zorunluluğu kalktı. Döner kanal için ortak dönüş ekseni merkezli daire yayı tasarlanacak; hedef düşüş noktaları eşit yatay yarıçapta olacak. Kesin yarıçap/yerler henüz yok,150 ×120 tabana sığma ve ağız içi erişim kontrol edilecek. İlk adım yapıştırmadan yerleşim; fiziksel1–5 etiketleri korunur. Kullanıcı henüz kutuları yeniden dizdiğini bildirmedi. [Güncel yerleşim kararı](TABAN_VE_ISKELE_PLANI_2026_10_17.md).

- **Son düzeltme: görseldeki iskele ve uç kutu erişimi çözülmüş değil.** Kullanıcı metal parçaların sipariş edilmediğini ve1/5 kutularına kanal erişimini sordu. Gri taşıyıcı mevcut parça değil; rijit ahşap alternatif olabilir, ayrı yataklı destek gerekir. Sabit kanal çıkışı yay çizer; düz sırada beş ağzın içinde kalması hesaplanmalı. Sırada ölçülü mekanik plan ve eksik malzeme listesi var; önceki60 cm önerisi ve kalıcı yapıştırma bu incelemeden önce uygulanmayacak. Yeni fiziksel değişiklik/test yok. [İnceleme](YERLESIM_GORSELI_2026_10_17.md).

- Kullanıcının isteğiyle bütün parçaları tek görselde gösteren [150 ×120 taban yerleşim taslağı](images/btu_150x120_yerlesim_taslagi_2026_10_17.png) üretildi. Beş kutu önde, öneri iskele/kanal arkada ortada, tek ESP32/breadboard arka sağda; kablo demetleri kenarlarda. İskele, kanal/pivot, muhafaza ve uzun kablolar henüz elde/üretildi sayılmıyor; görsel kesim veya elektrik şeması değil. [Görselin kapsamı](YERLESIM_GORSELI_2026_10_17.md). Yeni fiziksel test veya değişiklik yapılmadı.

- **Kullanıcı taban ve çalışma sırasını belirledi:**150 ×120 cm tahta alacak; önce kutuların yerleri, sonra yapıştırma/sabit düzen üzerinden ölçüm, iskele ve motor yerleri. Sensör kablolaması kutular sabitlenince yapılabilir. Önceki120 cm taban ve masada60 cm motor yerleştirme ilk adımları bu planla güncellendi. Tahta henüz alındı/sabitleme yapıldı sayılmıyor. Tahta gelince1–5 bitişik sıra,150 cm yönünde ortalı, önde yaklaşık5 cm payla önce yapıştırmadan yerleştirilecek. [Güncel plan](TABAN_VE_ISKELE_PLANI_2026_10_17.md).

- **Sonraki somut iş enerjisiz yerleşim denemesi:** Kullanıcıya masada1–5 bitişik, arka kenarlar hizalı sıra ve3'ün arka dış kenarından60 cm geride orta hizaya MG995'i mil yukarı geçici koyma tarif edilecek. Henüz kesim/sabitleme veya yeni hareket yok; tahta elde varsayılmıyor. Nokta yalnız geçici pivot adayı; üstten fotoğrafla erişim/taşıyıcı tasarımı ilerleyecek. [Aktif mekanik adım](MOTOR_MEKANIZMA_DEVAM_2026_10_17.md).

- **Ortak ahşap alt taban isteği netleşti:** Kullanıcı bütün sistemi taban tahtasında birleştirmek istiyor. Boşluksuz toplam kutu boyu100 cm'den biraz fazla olduğundan iki yanda pay için taban uzunluğu120 cm planlandı. Ön–arka ölçü/kalınlık/malzeme henüz kesin değil; eski60 cm arka çalışma rezervi doğrudan kesim ölçüsü değil. Satın alma/kesim/montaj yapılmış sayılmıyor. [Mekanik kayıt](MOTOR_MEKANIZMA_DEVAM_2026_10_17.md).

- Kullanıcı mekanizma yerleşiminin asistan tarafından somut tarif edilmesini istedi. İlk geri alınabilir adım:1–5 bitişik yatay sıra korunup orta3'ün arka dış kenarından geriye60 cm boş çalışma alanı ayırmak. Bu yalnız başlangıç rezervi; kesin motor/kanal montajı veya erişim doğrulaması değil. Şimdilik kesim/sabitleme yok. [Mekanik devam](MOTOR_MEKANIZMA_DEVAM_2026_10_17.md).

- **Yatay beş kutu genişliği:** Kullanıcı boşluksuz toplamı “100 cm'den biraz fazla” bildirdi; kesin100 cm değil. Kutular henüz kalıcı yapıştırılmayacak. Sırada arkada mekanizmaya ayrılabilecek boş derinlik (cm) var; yaklaşık1 m sıraya tek döner kanal erişimi/taşıyıcı henüz doğrulanmadı. Boyut bilinmeden kesim veya motor yeri verilmeyecek. [Mekanik ölçü kaydı](MOTOR_MEKANIZMA_DEVAM_2026_10_17.md).

- **SG90 çift uçlu beyaz kol montajı kullanıcıca tamamlandı:** Sağdaki düz kol seçildi; kullanıcı “tamam” dedi, takılı hâl/yük ayrıca görülmedi. İki motorun kısa yüksüz hareketi ve kolları hazır. Sırada yatay beş kutunun toplam dış genişliğine göre üst kapak/yönlendirme taşıyıcı geometrisini belirlemek var. Eski yay konseptinin yatay sıraya uygunluğu varsayılmayacak; yeni kesim/hareket komutu verilmedi. [Motor kaydı](MOTOR_MEKANIZMA_DEVAM_2026_10_17.md).

- **SG90 son kullanıcı isteğiyle yapılan denemede hareket etti:** “Ol​du” kullanıcı yanıtı alındı; seri yönler→1500µs merkez referansı→STOP doğrulandı. Önceki başarısızlıklar korunur, fiziksel değişiklik/neden bilinmiyor. Sırada güçleri kesip küçük servonun düz iki uçlu beyaz kolunu kendi uygun merkez vidasıyla takmak var; henüz montaj/yük doğrulanmadı. [Motor kaydı](MOTOR_MEKANIZMA_DEVAM_2026_10_17.md).

- Yedek küçük servo yok. Aynı komutlar tekrarlanmayacak; güç kesikken küçük SG90 soketinin renkler ve jumper metal girişleri görünecek yakın fotoğrafı istenecek. Bu yeni kanıt pin hizası/teması için gerekli; kesin motor arızası veya satın alma kararı yok. [Motor devamı](MOTOR_MEKANIZMA_DEVAM_2026_10_17.md).

- **Aynı hatla büyük servo hareket etti:** Kullanıcının “ere” yanıtı bağlamda evet olarak yorumlanıp açıklandı. SG90 aynı hatta hareketsiz; SG90/soketi şüpheli, kesin iç arıza/voltaj ölçümü yok. Yeni motor komutu gönderilmeyecek; güçler kesilip yedek küçük servo varlığı öğrenilecek. Büyük servo disk montajı korunuyor, küçük kapak mekanizması açık. [Kanıt ve sınır](MOTOR_MEKANIZMA_DEVAM_2026_10_17.md).

- MG995 aynı hat karşılaştırması için kullanıcı güçleri takılı bildirdi; kısa1400/1600/1500µs ve STOP seri doğrulandı. Diskin fiziksel hareket sonucu bekleniyor. Bu sonuç olmadan SG90 arızası veya ortak hat sorunu kesinleştirilmez. [Motor devamı](MOTOR_MEKANIZMA_DEVAM_2026_10_17.md).

- Multimetre yok. Küçük servo yerine aynı üç jumperla MG995 takma karşılaştırması tarif edildi; kullanıcı hazır dedi. ESP32/klemens uçları değişmeden korunması istendi; henüz yeni güç/hareket doğrulaması yok. Şimdi USB+adaptör takılı bildirimi sonrası tek kısa karşılaştırma yapılacak. [Motor kaydı](MOTOR_MEKANIZMA_DEVAM_2026_10_17.md).

- **SG90 soket sonrası da hareket etmedi:** Kullanıcı “hayır” dedi; bu deneme fiziksel başarısız, seri STOP doğrulanmıştı. Yeni komut yok. Artık aynı test tekrarlanmayacak; güçler çıkarılıp multimetre varlığı öğrenilecek, motor soketinde besleme ayrımı yapılacak. Neden/voltaj/motor arızası henüz kesin değil. [Kayıt](MOTOR_MEKANIZMA_DEVAM_2026_10_17.md).

- Küçük servo soket müdahalesi sonrası güç takılı bildirimi alındı; tek kısa1400/1600/1500µs kontrolü ve STOP seri doğrulandı. Fiziksel hareket sonucu kullanıcıdan bekleniyor. Yine hareket yoksa yeni komut döngüsü değil, bağlantı/besleme kontrolü yapılacak. [Motor kaydı](MOTOR_MEKANIZMA_DEVAM_2026_10_17.md).

- Küçük SG90 soketini güç kesikken yeniden oturtma adımına kullanıcı “hazır” dedi. Yeni komut/elektriksel ölçüm yok. Şimdi USB ve harici adaptör yeniden takılı bildirimi bekleniyor; fiziksel soket müdahalesi sonrası tek kısa kontrol yapılacak. Henüz hareket veya merkez tamamlandı sayılmaz. [Motor devamı](MOTOR_MEKANIZMA_DEVAM_2026_10_17.md).

- **Küçük SG90 yön denemesinde de hareketsiz:** Kullanıcı “hayır” dedi; yeni komut yok, son PWM STOP. Sırada güçler çıkarılıp yalnız küçük motorun üçlü soketindeki jumperları renk hizasıyla yeniden tam oturtma var; merkez kırmızı+/kahverengi−/turuncu-sarıP26, ortak GND korunacak. Fiziksel nedeni henüz bilinmiyor; aynı komutlar değişiklik olmadan tekrarlanmayacak. [Motor devamı](MOTOR_MEKANIZMA_DEVAM_2026_10_17.md).

- Kullanıcı küçük servonun ilk merkez komutunda hareket etmediğini bildirdi. Ayrım için kısa1400/1600µs ve1500µs merkeze dönüş, ardından STOP seri doğrulandı; fiziksel sonuç bekleniyor. Yine hareket yoksa aynı deneme tekrarlanmayacak, bağlantı/besleme kontrol edilecek. [Motor raporu](MOTOR_MEKANIZMA_DEVAM_2026_10_17.md).

- Küçük servo için kullanıcı adaptörü takılı bildirdi; kısa1500µs orta referans ve ardından STOP gönderildi, seri armed1→0 doğrulandı. Fiziksel hareket/son konum henüz kullanıcı gözlemi bekliyor; beyaz kol montajı yapılmış sayılmaz. [Motor kaydı](MOTOR_MEKANIZMA_DEVAM_2026_10_17.md).

- **Küçük SG90 hazırlığı:** Kullanıcı fotoğrafsız doğrudan adım istedi; büyük servo yerine küçük servo aynı geçici P26/harici5V/ortakGND düzenine bağlanıp yalnızUSB takılması sonrası “hazır” dedi. COM8 STATUS armed=0/pulse=0 doğrulandı. Küçük motor hareket komutu yok; sırada adaptörün takılı olduğunun bildirimi ve montaj öncesi kısa orta referans var. Yeniden firmware yüklemek gerekmiyor. [Motor devamı](MOTOR_MEKANIZMA_DEVAM_2026_10_17.md).

- **Büyük servo disk vidası tamam (kullanıcı bildirimi):** Kullanıcı “tamam oldu” dedi; yeni görüntü/yük testi yok. Büyük motorun gövde/kanal taşıyıcısı henüz tamam değil. Şimdi güçler çıkarılmışken küçük mavi SG90 ve beyaz kol/vidaları fotoğrafla görülecek; kapak bağlantısı hazırlanacak, eski yüksüz test gerekçesiz tekrarlanmayacak. [Motor devamı](MOTOR_MEKANIZMA_DEVAM_2026_10_17.md).

- **MG995 diski mil üzerinde görsel doğrulandı:** Kullanıcı fotoğraf gönderdi; tam diş oturuşu/merkez açısı ve vida sıkılığı üstten kesinleşmiyor. Sırada güç kesikken uygun kısa merkez vidasıyla sabitleme var; sivri montaj vidası kullanılmayacak, zor giren vida sıkılmayacak. Henüz vida takıldı veya mekanik yük montajı tamamlandı sayılmaz. [Motor kaydı](MOTOR_MEKANIZMA_DEVAM_2026_10_17.md).

- **MG995 yön hareketi kullanıcıca doğrulandı:** “Şimdi oldu” yanıtı geldi. Sonra disk montajı için1500µs orta referansa dönüş komutu ve STOP seri doğrulandı; kesin fiziksel açı ölçülmedi. Şimdi adaptör/USB çıkarılıp mil çevrilmeden yuvarlak disk hafifçe oturtulacak, henüz vida takılmayacak; fotoğrafla oturuş bekleniyor. Kalıcı taşıyıcı/yönlendirme açık. [Motor devamı](MOTOR_MEKANIZMA_DEVAM_2026_10_17.md).

- Kullanıcı1500µs merkez komutunda hareket görmediğini bildirdi. Zaten merkezde olma ile güç/sinyal sorununu ayırmak için kısa1400/1600µs yön denemesi yapıldı; seri kabul ve STOP armed=0 doğrulandı, fiziksel sonuç bekleniyor. Aynı merkez testi gerekçesiz tekrarlanmadı; montaj/merkez henüz tamam sayılmaz. [Motor kaydı](MOTOR_MEKANIZMA_DEVAM_2026_10_17.md).

- **MG995'e kısa orta referans komutu gönderildi:** Kullanıcı adaptörü takılı bildirdi. STATUS doğrulamasından sonra1500µs ARM yaklaşık2 saniye, ardından STOP; seri armed1→0 yanıtları geldi. Fiziksel hareket/konum henüz kullanıcıca bildirilmedi; sırada bir konuma gelip durma mı sürekli dönme mi gözlemi var. Disk montajı henüz yapılmadı. [Motor raporu](MOTOR_MEKANIZMA_DEVAM_2026_10_17.md).

- **EN sonrası servo uygulaması yanıt verdi:** STATUS P26/armed=0/pulse_us=0 ve PWM disabled açılış mesajı alındı. Henüz hareket komutu yok. Şimdi USB bağlı, disk takılmadan harici5V adaptörün prize takıldığı kullanıcıca bildirilecek; ardından kısa orta referans komutu verilecek. [Kayıt](MOTOR_MEKANIZMA_DEVAM_2026_10_17.md).

- **Servo firmware'i BOOT yardımıyla yüklendi:** COM8 yükleme/hash başarılı; artık son yazılım `servo_test` (P26, açılışta PWM kapalı tasarım). Ancak sonraki STATUS kontrolünde yanıt gelmedi; çalışma/merkez komutu henüz doğrulanmadı. BOOT bırakılıp EN'e bir kez basılması istenecek, USB bağlı/adaptör kapalı. Önceki boot hatası tarihsel korunur. [Motor kaydı](MOTOR_MEKANIZMA_DEVAM_2026_10_17.md).

- **MG995 montaj öncesi merkez hazırlığı:** Kullanıcı motor bağlantılarını hazır bildirdi; COM8 göründü. Servo test derlemesi başarılı, fakat yükleme `Wrong boot mode (0x13)` ile bağlantı aşamasında başarısız; flash yazılmadı, motor komutu yok. Sırada USB bağlı/adaptör kapalı BOOT'a basılı tutup yüklemeyi yeniden başlatmak var. Servo firmware'i henüz yüklü/merkez tamamlandı sayılmayacak. [Ayrıntı](MOTOR_MEKANIZMA_DEVAM_2026_10_17.md).

- **Motor çizim/kesimi bırakıldı:** Kullanıcı MG995 ve gerçek kol/vida parçalarını fotoğrafladı. Yuvarlak delikli disk seçildi; takılmadan önce elektriksel orta referans hazırlanacak. Sırada güç kapalıyken harici5V +/- klemens, ortak GND ve geçici P26 sinyal bağlantısı var. Henüz motor firmware'i yüklenmedi/enerji verilmedi; mevcut çoklu sensör firmware'i motor sürmez. [Aktif adım](MOTOR_MEKANIZMA_DEVAM_2026_10_17.md).

- Motor gövde çiziminde mil engeli kullanıcıca bildirildi; motor kaldırılarak ortada3,9 ×1,9 cm gövde dikdörtgeni çizme alternatifi verildi. “Tamam sonra” yanıtının ardından yalnız yerleşim denemesi için gövde açıklığını küçükten açıp mil yukarı, kulaklar üstte kalacak biçimde vidasız oturuş kontrolü tarif edildi. Kesim/oturuş henüz doğrulanmadı; fotoblok nihai yük taşıyıcı kabulü değil, motor çalıştırılmayacak. [Motor devamı](MOTOR_MEKANIZMA_DEVAM_2026_10_17.md).

- Kullanıcının isteğiyle [servo–10 ×10 cm parça yerleşim örneği](images/servo_fotoblok_yerlesim_ornegi_2026_10_17.png) üretildi ve kaydedildi. Mevcut adım gerçek motoru ortalayıp dış sınırlarını kalemle işaretlemek; henüz çizim tamamlandı bildirimi, kesim veya montaj yok. Görsel kesim şablonu değil. [Motor notu](MOTOR_MEKANIZMA_DEVAM_2026_10_17.md).

- **Motor yerleşim çizimi için 10 × 10 cm parça hazır:** Kullanıcı elinde olduğunu bildirdi. Sonraki adım enerjisiz büyük servoyu mil yukarı ortalayarak gövde/kulak dış çizgilerini işaretlemek ve fotoğrafla göstermek; kesim/delme/yapıştırma yapılmayacak. Bu parça nihai rijit taşıyıcı olarak onaylanmadı. Gerçek servo ölçüleri A53/B39/C19 mm. [Motor kaydı](MOTOR_MEKANIZMA_DEVAM_2026_10_17.md).

- **Büyük servo ölçüleri kullanıcıdan alındı:** A5,3 cm=53 mm, B3,9 cm=39 mm, C1,9 cm=19 mm. Montaj kulakları toplam boyu gövde/delik aralığıyla karıştırılmayacak. Sırada uzunlamasına aynı hizalı karşılıklı montaj delikleri merkez aralığı var; henüz kesim veya taşıyıcı montajı yapılmadı. [Gerçek ölçüler](MOTOR_MEKANIZMA_DEVAM_2026_10_17.md).

- Motor hazırlığında kullanıcı fotoblok artık parçası olduğunu bildirdi. Büyük siyah servo için A kulaklar dahil toplam uzunluk, B gövde uzunluğu, C gövde genişliği mm ölçüleri bekleniyor. Örnek çizim üretildi ve [proje içine kaydedildi](images/servo_olcu_ornegi_2026_10_17.png); gerçek ölçü veya kesim şablonu değil. Henüz kesim/montaj yapılmadı. [Motor notu](MOTOR_MEKANIZMA_DEVAM_2026_10_17.md).

- **17 Ekim — motor/mekanizma işine geçiliyor:** Kullanıcı sensörlerin kalıcı yerleşim/kablolamasını sona bırakmayı istedi. Beşli kısa sensör testleri ve yeniden kurulum tablosu korunuyor; nihai montaj açık. Şimdi USB/adaptör çıkarılmışken büyük siyah servo, SG90 ve beraberindeki kol/vidalar masaya çıkarılıp fotoğraflanacak. Aynı yüksüz hareket testi tekrar edilmeyecek; mekanik bağlantı/taşıyıcı ve yatay kutu dizilimine uygun yönlendirme netleştirilecek. [Motor devam notu](MOTOR_MEKANIZMA_DEVAM_2026_10_17.md).

- **17 Ekim — kullanıcı komple söküm kararı verdi:** Kablo gerilmesi nedeniyle devreyi sökeceğini söyleyip tablonun kaydedilmesini istedi. Güncel, bağımsız [yeniden kurulum tablosu](DEVREYI_YENIDEN_KURMA_TABLOSU.md) kaydedildi; beş kutunun delik/direnç/pinleri, SVP/SVN adları ve ortak besleme dahil. Söküm henüz yapıldı sayılmıyor. Önce USB/adaptör çıkarılacak; fiziksel1–5 etiketleri ve direnç değerleri korunacak. Önceki başarılı ortak testler tarihsel kanıt olarak korunur, yeniden kurulan devre otomatik doğrulanmış sayılmaz.

- **17 Ekim yerleşim düzeltmesi:** Kullanıcı yatay tek sıra istiyor; kabloların kısa kaldığını/gerildiğini fotoğrafla bildirdi. Gerili düzen dışarı çekilmeyecek veya makaronla sabitlenmeyecek. Önce güç kesilip yalnız gerilen sensör uçları numaralı korunarak ayrılacak; sonra yatay yerleşimde orta arka dış elektronik konumuna en uzak kablo güzergâhı ölçülecek. Uygulama henüz doğrulanmadı. Yatay sıralamanın motorlu yönlendirme geometrisi ayrıca açık. [Güncel kayıt](KABLO_DUZENLEME_2026_10_17.md).

- **17 Ekim: kablo düzenlemeye geçiliyor.** Kullanıcı kutu/sensör numaralarının belli olduğunu belirtti. Bağlantılar ve numaralar korunarak, güç kesikken yalnız1 numaralı sensörün dört kablosunu sensöre yakın bölümde gevşek demetleyip1 etiketi koyma ilk adım olarak tarif edildi. Uygulanması henüz doğrulanmadı; aynı ölçüm testleri tekrar başlatılmadı. [Devam kaydı](KABLO_DUZENLEME_2026_10_17.md).

- **Genel fotoğrafla montaj durumu düzeltildi:** Beş sensör zaten kutu kenarlarındaki tutucularda, ortak breadboard/ESP32 bağlantıları mevcut ve kablolar bu yerleşime ulaşıyor. Yeniden sensör takma veya tüm hatları uzatma isteme. Açıkta merkezde duran elektronik/kabloların kalıcı düzeni ve giriş/yönlendirme mekanizması ayrı kalan işler; fotoğraftaki kutu dizilimi nihai mekanik tasarım olarak onaylanmadı. [Son fotoğrafın kanıt özeti](COKLU_SENSOR_TESTI_2026_10_16.md).

- **Beş sensörün ortak devrede kısa işlev kontrolü tamam:** Son kullanıcı ekranı ve güncel API beşinin de geçerli mesafe/%0/uyarısız durumunu gösterdi; kanal5 de temizlendi. 1–5 eşleşme, her kanalda uyarı çıkışı/temizleme tamamlandı; tekrar istenmeyecek. Birikimli yankı kayıpları var, uzun süreli kabul değil. Sırada numaralar/ortak devre korunarak kutulardaki nihai konum için kablo uzatma ve sabitleme var; giriş, motor ve telefon entegrasyonu açık. [Sonuç](COKLU_SENSOR_TESTI_2026_10_16.md).

- **Ortak devrede 1–5 numara eşleşmesi tamam:** Son kullanıcı ekranında yalnız 5, 3,2 cm/%86,7 uyarı verdi; 4 temizlendi, diğer dört kanal %0/uyarısız. Sırada kartonu 5'ten kaldırıp tüm kanalların uyarısız dönmesini kontrol etmek var. Bu kısa işlev kontrolü; nihai montaj/telefon/tam sistem kabulü açık. [Kanıt](COKLU_SENSOR_TESTI_2026_10_16.md).

- **Ortak devrede fiziksel4 → ekran4 doğrulandı:** Kullanıcı ekranında4 3,8 cm/%84,2 uyarı, diğer4 %0/uyarısız;3 temizlendi. Görsel kanıt, yeni API penceresi yok. Son eşleşme adımı hedefi yalnız fiziksel5'e taşımak. [Kayıt](COKLU_SENSOR_TESTI_2026_10_16.md).

- **Ortak devrede fiziksel3 → ekran3 doğrulandı:** Kullanıcı ekranında yalnız3 3,9 cm/%83,8 uyarı verdi;2 temizlendi, diğer4 %0/uyarısız. Ayrı API penceresi alınmadı. Sırada hedefi yalnız fiziksel4'e taşımak var. [Kayıt](COKLU_SENSOR_TESTI_2026_10_16.md).

- **Ortak devrede fiziksel2 → ekran2 doğrulandı:** Kullanıcı ekranında yalnız2 3,4 cm/%85,8 uyarı verdi;1 24,7 cm/%0'a dönüp uyarısı temizlendi,3–5 %0/uyarısız. Bu adım görsel kanıt, ayrı API/kayıp penceresi yok. Sırada kartonu yalnız fiziksel3'e taşıyarak ekran3 eşleşmesi var. [Kayıt](COKLU_SENSOR_TESTI_2026_10_16.md).

- **Ortak devrede fiziksel1 → ekran1 doğrulandı:** Kullanıcı görüntüsü ve beş saniyelik API kontrolünde yalnız1 3,8 cm/%84,2 uyarı verdi, diğer4 %0/uyarısız kaldı; her kanalda 12–13 yeni yanıt, yeni yankı kaybı yok. Beşli ekran görsel doğrulandı. Sırada aynı kartonu1'den kaldırıp2'ye taşıyarak yeni devrede kanal2 eşleşmesi var. [Kanıt](COKLU_SENSOR_TESTI_2026_10_16.md).

- **Beşli test yazılımı yüklendi ve ölçüm geliyor:** COM8'de motorsuz `multi_sensor_test` başarılı yükleme; güncel ekran beş bağımsız kanal gösteriyor. İlk kısa kontrolde her kanalda 13–14 yanıt, sıfır yankı kaybı; 24,2–25,3 cm, hepsi %0/uyarısız. Yeni devre fotoğrafla doğrulanmadı. Sırada sayfa yenilenip yalnız fiziksel 1 numaraya hedefle kanal eşleşmesi/çapraz etki kontrolü var. Telefon ve tam kontrol entegrasyonu açık. [Rapor](COKLU_SENSOR_TESTI_2026_10_16.md).

- Kullanıcı USB'yi bağlayacağını söyledi; ilk canlı API kontrolünde kart henüz görünmedi (`disconnected`, USB bekleniyor). Ortak devre fotoğrafla doğrulanmadı, çoklu test firmware'i henüz yüklenmedi. USB bağlantısı görününce motorları kapalı çoklu teste geçilecek. [Kayıt](ORTAK_SENSOR_BAGLANTISI_2026_10_16.md).

- **Beşli ortak bağlantı tablosu tarif edildi:** Kutu1 TRIG14/ECHO35, kutu2 18/36, kutu3 19/39, kutu4 21/32, kutu5 22/33; giriş 13/34 ayrıldı. Her ECHO ayrı bölücü, ortak 5V/GND. Uygulama/envanter henüz doğrulanmadı. Mevcut tek sensör firmware'i yeni pinleri okuyamaz; güç vermeden kontrol ve motorları kapalı çoklu test yazılımı gerekiyor. [Delik tablosu](ORTAK_SENSOR_BAGLANTISI_2026_10_16.md).

- **Ortak devre fotoğrafı geldi:** Tek HC-SR04, iki direnç, ESP32 ve büyük breadboard görülüyor; USB kartta takılı. Henüz çoklu kablo değişimi yok. Önce güç kesilip beş kutu için mevcut çift dışındaki dört 1 kΩ/dört 2 kΩ direnç envanteri netleştirilecek. Sonra delik tablosu hazırlanacak; giriş için ayrıca bir çift gerekiyor. [Montaj kaydı](SENSOR_MONTAJ_TAKIBI_2026_10_16.md).

- **Beşinci sensörün uyarısı kaldırılınca temizlendi:** Kullanıcı “kalktı” dedi; bu aşama kullanıcı bildirimi, yeni API/görüntü yok. Tekli kontrollerden ortak bağlantıya geçiliyor. Sırada güç kesilip mevcut ESP32/breadboard/direnç yerleşiminin fotoğrafla görülmesi var; çoklu pin/firmware geçişi ve telefon bildirimi açık. [Kayıt](BESINCI_KUTU_OLCUMU_2026_10_16.md).

- **Beşinci sensörde yerel uyarı görsel doğrulandı:** Kullanıcı ekranı 2,8 cm / %88,3 / “Kutu dolmak üzere” gösteriyor; hedefin kesin cetvel mesafesi ayrıca doğrulanmadı. Sırada karton kaldırılıp uyarının temizlenmesini görmek, ardından ortak bağlantıya geçmek var. [Kayıt](BESINCI_KUTU_OLCUMU_2026_10_16.md).

- **Beşinci kutu boş kontrolü alındı:** Kullanıcı montaj/kablo taşıma sonrası hazır bildirdi. Altı saniyede 12 yeni geçerli örnek 24,1–25,0 cm, ortanca 24,5 cm; yeni kayıp yok, ortak kuralla %0 ve uyarısız. Sırada beşinci sensörde tek kısa yakın hedef uyarı kontrolü var. [Kayıt](BESINCI_KUTU_OLCUMU_2026_10_16.md).

- **Dördüncü sensörde yerel alarm çıkışı ve temizlenme görsel doğrulandı:** İlk kullanıcı ekranı 3,4 cm / %85,8 / kırmızı uyarı; karton kaldırıldıktan sonraki ekran 24,6 cm / %0 / uyarı yok. Bu kısa fiziksel ekran kontrolü tamam; birikimli yankı kayıpları uzun süreli kabul sayılmıyor. Sırada beşinci sensörün kısa kutu kontrolü, ardından ortak kablolama ve bütünleşme var. [Kanıt ve sınırlar](DOLULUK_KURALI_2026_10_16.md).

- **Gerçek yerel uyarı ekranda doğrulandı:** Kullanıcı ekran görüntüsünde COM8 bağlı, 3,4 cm ve “%85,8 doluluk · Kutu dolmak üzere” görüldü. Sıradaki adım kartonu kaldırıp boşta uyarının temizlenmesini kontrol etmek. Toplam sayaçtaki kayıplar ayrı tutuluyor; telefon/bütünleşik sistem kabulü değil. [Kayıt](DOLULUK_KURALI_2026_10_16.md).

- **24/4 cm kuralı yerel canlı ekranda uygulandı:** 24 cm boş referans, art arda üç geçerli <=4 cm yanıtla görsel uyarı; kayıp/eski veri bilinmiyor, doluluk 0–100 sınırlı. 10 test ve sentetik monitör kontrolü geçti. Servis yeniden başlatıldı, gerçek COM8 son okuma 24,1 cm / %0 / uyarı yok. Firmware/telefon bildirimi henüz bütünleşmedi. Sıradaki adım sayfa yenilenip ilk gerçek alarm/temizleme kabulü. Önceki “henüz kodlanmadı” kayıtları tarihsel kaldı. [Uygulama ve kapsam](DOLULUK_KURALI_2026_10_16.md).

- **Dördüncü sensörde iki uç kontrolü kayıtlı:** 4 cm hedefte 12/12 ham 4,1 cm; karton kaldırılınca 12 yeni geçerli yanıt 24,7–25,2 cm, ortanca 24,7 cm, iki kontrol penceresinde kayıp yok. Kullanıcı ortak 24 cm boş referansı ve <=4 cm uyarı istiyor. Yeni fiziksel tekrar istenmedi; sıradaki iş kuralın yazılıma uygulanması. Etkin alarm/bildirim henüz yok; kesin <=4 cm sınırı ham 4,1 cm testinde tetiklenmedi. [Ayrıntı](DORDUNCU_KUTU_OLCUMU_2026_10_16.md).

- **Güncel iş dördüncü sensörde:** Kullanıcı ortak 24 cm boş / 4 cm veya altı uyarı kuralını kabul etti; beşinci kutuya geçmeden burada önce 4 cm, sonra boş kutu kontrolü istedi. 4 cm hedef hazır yanıtıyla 12 yeni okumanın tamamı 4,1 cm, yeni kayıp yok. Kesin 4,0 cm alarmı bu örneklerde tetiklenmez; alarm kodu/eşiği henüz değiştirilmedi. Sırada karton kaldırılarak boş kutu kontrolü var. [Kayıt](DORDUNCU_KUTU_OLCUMU_2026_10_16.md).

- **Dördüncü kutu yakın hedef:** Kullanıcı boş mesafeyi 24 cm, güncel sert hedefi 3,4 cm bildirdi. Altı saniyede 12 yeni geçerli yanıt: on kez 3,4 cm, iki kez 4,3 cm; yeni kayıp yok. 2 cm'de okumama ayrıca kullanıcı gözlemi olarak kaydedildi. Ortak 24 cm referans konuşuldu; alarm/kod değişmedi, %90 eşiği doğrulanmadı. Sırada beşinci sensör montajı var. [Ayrıntı](DORDUNCU_KUTU_OLCUMU_2026_10_16.md).

- **Dördüncü kutunun boş okuması alındı:** Kullanıcı kabloları bağladığını bildirdi. Altı saniyede 12 yeni geçerli yanıt; 24,2–25,2 cm, ortanca 24,7 cm, pencerede sıfır kayıp/geçersiz yanıt. Sırada dördüncü kutunun cetvel referansı ve sert hedef kontrolü var. [Kayıt](DORDUNCU_KUTU_OLCUMU_2026_10_16.md).

- **Üçüncü kutunun 12 cm kontrolü alındı:** Kullanıcı cetvelle 12 cm ölçtüğünü bildirdi. Altı saniyede 12 yeni geçerli yanıt; 11,6–12,0 cm, ortanca 11,6 cm, yeni kayıp/geçersiz yanıt yok. Boş referans 24,5 cm. Temel kontroller kayıtlı; nihai doluluk kalibrasyonu açık. Sırada güç kesilip dördüncü kutu sensör montajı var. [Kayıt](UCUNCU_KUTU_OLCUMU_2026_10_16.md).

- Üçüncü kutunun cetvel referansı kullanıcıca **24,5 cm** olarak bildirildi. Önceki 24,8 cm sensör ortancasıyla fark +0,3 cm; ham ölçüme düzeltme uygulanmadı. Sırada 12 cm düz sert hedef kontrolü var. [Üçüncü kutu kaydı](UCUNCU_KUTU_OLCUMU_2026_10_16.md).

- **Üçüncü kutuya geçildi:** Kullanıcı kabloların hazır olduğunu bildirdi. Canlı API'den altı saniyede 13 yeni geçerli örnek: 24,8–25,3 cm, ortanca 24,8 cm; bu pencerede kayıp yok. Üçüncü kutunun cetvel ölçüsü ve sert hedef kontrolü sırada. [Kayıt](UCUNCU_KUTU_OLCUMU_2026_10_16.md).

- **İkinci kutunun kısa hedef kontrolü alındı:** 12 cm sert hedef isteğine “hazır” yanıtı sonrası altı saniyede 12 geçerli örnek; 11,4–12,7 cm, ortanca yaklaşık 11,8 cm, bu pencerede kayıp yok. Boş referans kullanıcıca yaklaşık 24 cm. Nihai doluluk kalibrasyonu açık; sıradaki fiziksel adım güç kesilip üçüncü kutunun sensör montajına geçmek. [Sonuç](IKINCI_KUTU_OLCUMU_2026_10_16.md).

- İkinci kutunun cetvel mesafesi kullanıcı tarafından **“24 civarı”** diye bildirildi; yaklaşık referans önceki 24,3 cm ortancayla uyumlu. Hassas ofset veya nihai kalibrasyon sonucu çıkarılmadı. Sırada sensör ön yüzünden cetvelle 12 cm uzakta düz sert hedefle tek kısa kontrol var. [Kayıt](IKINCI_KUTU_OLCUMU_2026_10_16.md).

- **Güncelleme:** Kullanıcının isteğiyle üçüncü kutuya geçmeden ikinci kutunun ölçümü alındı. Bağlantı sonrası “hazır” bildirimi üzerine COM8 canlı ekranında 13 geçerli yanıt: 23,9–24,7 cm, ortanca 24,3 cm; yankı kaybı yok. İkinci kutunun cetvel referansı henüz alınmadı; sıradaki adım bu ölçüyü almak. Aşağıdaki önceki “3 numaraya geç” planı bu adım tamamlanana kadar ertelendi. [İkinci kutu kaydı](IKINCI_KUTU_OLCUMU_2026_10_16.md).

- Çalışmaya devam edildi. Kullanıcı **ikinci kutunun hazır olduğunu** bildirdi; bu, önceki 2 numaralı sensörün geçici yerleştirme adımına verilen kullanıcı yanıtıdır. Yeni fotoğraf veya elektriksel doğrulama henüz yok. Sonraki fiziksel adım: **3 numaralı sensörü üçüncü kutunun üst orta kenarına, metal gözleri tabana bakacak şekilde geçici yerleştirmek**. Ortak kablolama henüz yapılmış sayılmaz. [Güncel montaj takibi](SENSOR_MONTAJ_TAKIBI_2026_10_16.md).
- Birinci sensörün temel mesafe okuma aşamasından montaja geçildi. Doluluk alarmı, yakın mesafe güvenilirliği ve gerçek atıklarla son kabul tamamlanmadı.
- Canlı sensör ekranı `SENSOR_EKRANI.cmd` ile açılır: http://127.0.0.1:8891/ . Sonraki asistan seri port yerine `/state` ve JSONL kaydını kullanmalı.
- Altı sensör: beş kutu + bir giriş sensörü. Tek kontrol ESP32'si, ortak büyük breadboard, ortak 5V/GND, ayrı TRIG/ECHO hatları ve her ECHO için ayrı 1 kΩ/2 kΩ bölücü planı.
- %80 yüksekliğe dayalı ilk uyarı önerildi, etkinleştirilmedi. 24 cm boş referansta yaklaşık 4,8 cm kalan boşluk demektir. Yakın okuma doğrulanmadan sabit eşik kabul edilmez.

## Güncel bileşen durumu

| Bölüm | Doğrulanan | Açık kalan |
|---|---|---|
| Kutular | Kullanıcı beş fotoblok kutuyu fotoğraflarla gösterdi | Nihai mekanik yerleşim, rijitlik ve yönlendirme geometrisi |
| Kontrol kartı | NodeMCU ESP-32S, CP2102, COM8 üzerinde test yazılımı yüklendi | Son ortak kablolama ve gerçek kontrol çevrimi |
| Mesafe sensörleri | Altı modülde önceki kısa masa denemeleri; ilk kutu boşta yaklaşık 24,7 cm | Yeni fiziksel numara eşlemesi, her kutunun montaj sonrası kalibrasyonu, yakın hedef ve gerçek atık testi |
| Servolar | SG90 ve MG995'te kullanıcı kısa/yüksüz ses ve hareket doğruladı | Kalıcı montaj, yük, açı/süre kalibrasyonu ve iki motorun mekanizmayla çalışması |
| Besleme | Adaptör etiketinde 5V 5A; ayrı +/− bağlantı klemensleriyle geçici denemeler | Gerilim/akım ölçümü, kalıcı bağlantı ve yük altında doğrulama |
| Kamera | Gerçek OV5640, USB JPEG alımı | Renk kayması, açılış kararlılığı, kontrol kartı ve cihaz içi TinyML entegrasyonu |
| Görüntü modeli | PC'de v4 INT8 model ve ayrılmış veri değerlendirmesi | Gerçek nesnelerde güvenilir sınıflandırma; kamera üzerindeki RAM/hız doğrulaması |
| Uygulama/veri | Simülasyon, fotoğraf paneli, FastAPI/MSSQL/Flutter yazılım denemeleri; gerçek iPhone tarayıcı kontrolü | Gerçek ESP32 telemetrisi ve fiziksel ayrıştırma çevrimiyle bütünleşme |
| Tam sistem | Bileşen bazlı kanıtlar mevcut | Nesneyi tanıyıp doğru kutuya gönderen uçtan uca fiziksel kabul henüz yok |

## Tarihli çalışma özeti

### 4–6 Ekim: yazılım temeli ve telefon ekranı

Simülasyon, veri sözleşmeleri, model hazırlığı, kontrol/kamera kaynakları, gömülü derlemeler ve takip arayüzü geliştirildi. Model–simülasyon–HTTP–MSSQL–Flutter birlikte denendi; 6 Ekim'de gerçek iPhone/Safari erişimi ve bağlantı kesintisinden toparlanma kullanıcı ekranlarıyla doğrulandı. Bunlar gerçek fiziksel ayırma kabulü değildir.

Kanıtlar: [Hazırlık geçmişi](HAZIRLIK_DURUMU.md), [bütünleşik yazılım testi](BUTUNLESIK_TEST_RAPORU.md), [ESP32 derleme raporu](ESP32_DERLEME_RAPORU.md).

### 9–12 Ekim: kamera, yeniden eğitim ve PC yazılımı

Gerçek kamera OV5640 olarak belirlendi; renk ayarları ve USB görüntü alımı denendi. Aktif PC modeli `btu-mixed-mnv1-128-retrained-v4`, 128×128 RGB, INT8 985.312 bayt. Ayrılmış 3.104 görüntülük test doğruluğu %80,54; bu oran gerçek kamera nesneleri için doğrulanmış doğruluk değildir. Gerçek nesne denemelerinde yanlış sınıflandırmalar ve renk sorunu sürdü. Renk filtresi kesin çözüm sayılmadı. Yeni modele yönelik kamera derlemeleri, kayıtlı çekim paneli ve PC başlatıcısı hazırlandı; cihaz içinde TinyML çalışması doğrulanmadı.

Kanıtlar: [yeniden eğitim](YENIDEN_EGITIM_2026_10_10.md), [yazılım hazırlığı](YAZILIM_HAZIRLIK_2026_10_12.md), [aktif model kartı](../ml/artifacts/MODEL_KARTI.md).

### 15 Ekim: kontrol kartı, sensör ve servo masa denemeleri

CP2102 sürücüsü kurulup kontrol kartı COM8 üzerinden kullanıldı. Tek sensör testi ve elle komut verilen, zaman aşımında PWM'i durduran servo testi eklendi. Altı mesafe sensörü kısa masa denemelerinde 10/20 cm çevresinde karşılaştırıldı; SG90 ve MG995'te kısa yüksüz hareket kullanıcı tarafından doğrulandı. Beş kutu ve ilk sensörün metal tutuculu geçici montajı görüldü. Adaptör ve bağlantılar kontrol edildi; ölçülmemiş elektrik değerleri doğrulanmış sayılmadı.

Kanıtlar: [sensör masa testi](SENSOR_MASA_TESTI_2026_10_15.md), [servo masa testi](SERVO_MASA_TESTI_2026_10_15.md), [ilk kutu denemeleri](KUTU_SENSOR_DENEMESI_2026_10_15.md).

### 15–16 Ekim: ilk kutu, sorunlu hedefler ve canlı ekran

Kullanıcı boş mesafe ölçüsünü 22,5 cm'den **24 cm** olarak düzeltti. Boş kutu seri okumaları farklı kısa denemelerde ortanca 24,7–24,8 cm oldu. Kullanıcıca doğrulanan 14 cm hedefte 14,1–14,6 cm görüldü. Yakın hedeflerde yankı kaybı yaşandı; kutu/tutucu/modül değişimleri istendi ancak önceki her fiziksel değişim bağımsız doğrulanmadı. Son fotoğrafta karşı hedef havluydu; ultrason soğurması olası etken, tek kesin neden değil.

Kullanıcının kendi ölçümünü ayarlayıp kontrol istemesi için canlı ekran yapıldı. Ölçüm, son geçerli değer istatistikleri, güncel yanıt kaybı, cetvel referansı ve ham JSONL kayıtları eklendi. Yankı yokken veya veri eskimişken eski mesafe gösterilmiyor. İlk kullanıcı denemesinde 12,3–12,7 cm okundu; kullanıcı gerçek cetvel mesafesini **12 cm** olarak doğruladı, önceki 10 cm ekran girişi düzeltildi. Sonraki hedef hareketlerinde ölçümler değişti; bunlar sabit sensör ofseti olarak yorumlanmadı.

Kullanıcı bugünkü sensörün fiziksel etiketini **1** olarak bildirdi. Eski 1–6 masa sırası ile yeni fiziksel etiketler otomatik eşleştirilmedi. Sonraki adım 2 numaralı sensörün montajıdır.

Kanıtlar: [sensör devam notu](SENSORLER_DEVAM_NOTU.md), [canlı ekran ve kontrol kayıtları](CANLI_SENSOR_EKRANI.md), [ayrıntılı deneme raporu](KUTU_SENSOR_DENEMESI_2026_10_15.md). Ham günlükler `data/sensor_trials/` içinde yerelde tutulur.

### 16 Ekim: kayıt ve GitHub hazırlığı isteği

Kullanıcı bütün adımların korunmasını ve proje tamamlandığında GitHub'a aktarımın kolay olmasını istedi. Bu merkezi günlük, gelecekteki çalışma talimatları (`AGENTS.md`), GitHub hazırlık rehberi ve güncel README yönlendirmeleri eklendi. `.gitignore` yerel çalışma çıktıları için genişletildi. Kontrol sırasında klasör henüz Git deposu değildi; bu düzenleme uzak depo veya yayımlanmış Git geçmişi oluşturmaz.

Doğrulama: yeni/güncellenen belgelerde 23 yerel Markdown bağlantısı çözüldü; bozuk bağlantı bulunmadı. Kök `.gitignore` ayrı geçici depoda 15 dahil/hariç senaryosuyla geçti. Windows'taki ilk stdin tabanlı kontrol yönteminin uyuşmazlığı dosya adlarını doğrudan argüman olarak veren tekrar ile giderildi; kuralların kendisinde bu sebeple değişiklik yapılmadı. Uygulama kaynakları değiştirilmediğinden geniş uygulama testleri tekrarlanmadı.

## Bundan sonraki kayıt biçimi

Her anlamlı gelişme için şu bilgileri kaydet; çok sayıdaki ham örneği ilgili JSONL/log dosyasında tut:

```text
Tarih ve sensör/cihaz etiketi:
İstenen işlem / önceki sorun:
Yapılan gerçek değişiklik ve ilgili dosyalar:
Doğrulama yöntemi ve gerçek sonuç:
Kullanıcının gözlemi / cetvel referansı:
Başarısızlıklar, belirsizlikler ve tamamlanmayanlar:
Ham kayıt / rapor bağlantısı:
Bir sonraki somut adım:
```

Proje tamamlandığında README, nihai bağlantı tablosu, kalibrasyon tablosu, mekanik yerleşim, kurulum, model kaynağı ve kabul testleri bu kayıtlardan hazırlanacak. Detaylı aktarım planı: [GitHub hazırlığı](GITHUB_HAZIRLIK.md).
