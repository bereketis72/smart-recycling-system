# Kamera kontrolü — 19 Ekim 2026

## Görüntünün kötüleştiği bildirimi

Kullanıcı daha kötü görüntü ekranı gönderdi. Yeni kare`0c69cafa-20a7-4704-8357-478d47fc65d7`,19 Ekim18:29:59, filtresiz gerçekUSB, PCkağıt%89,0625. Dosya açıldı;320 ×240 JPEG, solda güçlü pembe/beyaz pus, sağda yeşil/koyu alan sürüyor. Kullanıcının gösterdiği bozulma kabul edildi; sınıflandırma sözcüklerini düzeltmenin görüntü sorununu çözmediği açıklandı.

Sağlık kontrolüCOM9/WB1/LENC0; aktif renk profili `available=false`, son kayıtta `color_filter=null`/`color_mode=null`. Son arayüz değişikliği yalnız sonuç anlatımına yönelikti, piksel veya model ayarı değiştirmedi. Görüntü webde yaklaşık600 ×450 gösterilince320 ×240 kaynak büyütülüyor; görünür piksellenmeye bu da katkı yapabilir, ancak renk pusunun kaynağı bu büyütme değildir ve hamJPEG'de mevcut. Ayar denemesi sonrası eski konfigürasyona dönülmüş olması renk sorununu çözmüş sayılmaz.

Kötüleşmenin kesin nedeni bu sahneyle ayrıştırılamadı; sahne/ışık/pozlama farklılıkları ile optik/sensör olasılıkları açık. Yeni filtre veya kesin kamera arızası hükmü yok. Kullanıcının görüntü kalitesi itirazı yerine yalnız model skoru açıklamasına odaklanma hatası kabul edildi. Bu kontrolde yeni fiziksel çekim, seri komut, lens/firmware/ayar değişikliği yapılmadı; mevcut kayıt incelendi. Yan ışığı kesme kontrollü hazırlığı kullanıcıca hâlâ doğrulanmadı.

## “Çek ve tanı çalışmıyor” bildirimi sonrası kontrol

Kullanıcı açıklama sorusunda **“Görüntü veya tanıma sonucu yanlış”** seçeneğini seçti. Sorun sayfa/düğme erişimi değil; renk ve tanıma güvenilirliği olarak netleşti. Açılan son karede sağ tarafta oda/eşyalar görülüyor; tam beyaz hedef kabulü yapılmayacak. Aynı kör çekim/USB sıfırlaması tekrarlanmayacak. Kullanıcıdan lens yönünü ve hedef mesafesini gösterecek şekilde kamera ile önündeki beyaz kâğıdın birlikte göründüğü tek telefon fotoğrafı istenecek; bu önceki ayrı kart fotoğraflarından farklı, gerekli fiziksel görüş kanıtıdır. Kamera arızası veya modelin genel başarısı bu yanıttan çıkarılmadı.

Kullanıcı BTU çek ve tanı çalışmıyor dedi. CH340 COM9 OK/hata0, hizmetPID26744 ve `/health` gerçekCOM9 doğrulandı; aktif çekim işlemi yoktu. Hata günlüğünde önceki iki çekimHTTP200 görünüyordu. Yeni filtresiz gerçek çekim`d4264997-f283-4e02-b605-5010259b4edf`3,3 saniyede başarılı; model kağıt%95,3125, `expected=null`. Bu işlev erişimi kanıtı; doğru renk/gerçek malzeme doğruluğu değil. Yeni görüntü açıldı ve aynı pembe/yeşil görünüm sürdü.

Önceki tarayıcı sekme bağı artık geçersizdi; sekmelerden mevcut8890 sayfası yeniden seçildi. Sayfada yeni ayrı kullanıcı çekimi kimliği`d1e882e8-6052-41e8-9df6-d5364545141f`,3,3 saniye, kağıt%96,1 görünüyordu; bu çekimi ajan kendisinin yaptığı diye sunmadı. Düğme etkin, yeni sonuç/ham renk düzeltmesi kapalı ve geçerli profil yok bilgileri görüldü. Arıza bu kontrolde yeniden üretilemedi; yeniden başlatma/firmware/kod değişikliği yapılmadı. Kullanıcıdan sayfa erişimi, düğme yanıtı veya yanlış görüntü/tahmin belirtisi ayrımı istendi. Renk sorunu hâlâ açık.

## Yeniden montaj sonrası USB ve firmware yanıtı

Kullanıcı USB'nin bağlandığını bildirdi. Windows `USB-SERIAL CH340(COM9)` OK/hata kodu0,8890 sağlık kontrolü COM9 gerçek mod. İşlem kontrolünde aktif `camera_usb_check` yoktu; panel USB'yi sürekli tutmadığından yalnız durum sorgusu için kısa seri bağlantı açıldı, STATUS gönderildi ve bağlantı kapatıldı. Fotoğraf/firmware yüklemesi/motor komutu yok.

Gerçek yanıt: `BTU_STATUS ready=1 psram=1 bytes=4192107 pid=0x5640 ver=0x0 awb=1 awb_gain=1 wb_mode=1 effect=0 saturation=0`. USB ve kamera test firmware iletişimi yeniden çalışıyor, sensör OV5640 olarak bildiriliyor ve başlatma hazır. Bu hasarsızlık, yeni JPEG başarısı veya renk sorununun çözülmesi kanıtı değildir. Önceki ters takma/USB yokluğu kayıtları korunur; kök neden kesinleşmedi. Sırada kartları ayırmadan beyaz referans sahnesini yeniden hazırlamak ve ardından görüntü doğrulamak var. Yanlış anlaşılan180° döndürme bu aşamada tekrar istenmeyecek.

## Birleştirilmiş kart fotoğrafı

Kullanıcı kartların takılı fotoğrafını gönderdi. USB soketi boş; ESP32-CAM yazısı/flaş USB tarafında, SD yuvası karşı uçta ve lens dışarıda. Görünen mekanik yön önceki tarifle uyumlu; fotoğrafta belirgin sıra kayması seçilmiyor. Tüm gizli pinlerin tam oturması veya elektriksel sağlamlık fotoğraftan kesinleşmez. Sıradaki tek adım USB'yi bilgisayara bağlamak ve kullanıcı bildirimi ardından aygıt/seri durumunu kontrol etmek. Belirgin hızlı ısınma olursa USB çıkarılacak. Yeni enerji/USB algılama veya kamera çalışması henüz doğrulanmadı; firmware/çekim komutu verilmedi.

## Beş yeni fotoğrafla yerleşim yönü incelemesi

Programlama kartının alt yüzünde pin etiketleri yok; üst yüz ESP32-CAM-MB, IO0/RST ve USB konumu net görüldü. Kameralı kartın ön/arka yüzleri ve iki pin sırası görüldü. İkinci fotoğrafta MB USB'si aşağıda ve soketler üst tarafta; üçüncü fotoğrafta kameralı kart SD yuvası yukarı, ESP32-CAM yazısı/açık renkli flaş LED aşağıda ve pin sıraları SD tarafında. Bu iki görünüşün aynı yönle üst üste mekanik yerleşimi tarif edilecek: USB ile ESP32-CAM yazısı/flaş aynı uçta, SD karşı uçta, lens dışa/pimler soketlere. Bu yön fotoğraf geometrisine dayanır; MB pinleri iki taraftan elektriksel ölçülmüş sayılmaz. Takılı hâlin iki sıra ve kaymasız hizası enerji verilmeden görülecek; kullanıcıya USB'yi henüz bağlamama talimatı verilecek. Takıldı/enerjilendi veya kamera sağlam diye sonuç çıkarılmadı. İlk yeni karede USB takılı, diğerlerinde ayrılmış görünüyor; güncel enerji kesikliği sözle ayrıca talimatta korunacak. Ham fotoğraflar sürüme eklenmedi.

## Ayrı kartların kullanıcı fotoğrafı

Kullanıcı iki kartı ayrı gösteren fotoğraf gönderdi. Solda USB programlama kartı, sağda kameralı ESP32-CAM görülüyor. USB kablosu soldaki karta hâlâ takılı görünüyor; fotoğraftan güç kesildiği doğrulanamaz. Kameralı kartın bazı pin yazıları görünse de programlama kartının soket pin etiketleri bu açıdan okunmuyor. Bu nedenle takılma yönü veya elektriksel pin eşleşmesi onaylanmadı. Sıradaki tek kanıt: USB çıkarılmışken programlama kartının alt yüzündeki yazıların net görüntüsü. Kamera kartı henüz geri takılmayacak. Ham kişisel fotoğraf proje sürümüne kopyalanmadı; yeni elektrik testi/firmware komutu yok.

## Programlama kartı tek başına USB testi

Kullanıcı güç kesikken kamera kartını ayırma hazırlığına “tamam hazır”, ardından yalnız USB programlama kartını bilgisayara bağlama talimatına “bağlandı” dedi. Windows PnP kontrolünde `USB-SERIAL CH340 (COM9)`, `Status=OK`, `ConfigManagerErrorCode=0` görüldü. Bu sonuç programlama kartının USB-seri kısmının tek başına algılandığını doğrular;5V/3V3 beslemenin yük altında yeterliliği veya kamera kartının sağlamlığı doğrulanmadı. Önceki aygıt yokluğu bu yeni fiziksel durumla giderilmiş görünüyor; kesin neden bilinmiyor. Kamera kartı ayrıyken seri çekim/firmware komutu verilmedi.

Sıradaki adım USB'yi çıkarıp iki kartın pin etiketleri ve takılma yönünü fotoğrafla doğrulamak. Daha önce ters yönde takıldığı bildirildiği için doğru pin eşleşmesi görülmeden kamerayla yeniden enerji denemesi istenmeyecek. Kamera arızası hükmü yok.

## Kartın ters takılması bildirimi ve USB kaybı

180° sahne karşılaştırma tarifi kullanıcı tarafından kartı programlama kartından çıkarıp ters yönde takmak olarak uygulandı; kullanıcı USB/COM9 bulunamadığını bildirdi. İstenen işlem iki kart bağlıyken bütün düzeneği görüş doğrultusunda döndürmekti. Tarifin bu ayrımı yeterince açık kurmadığı kullanıcıya belirtildi. USB'nin çıkarılması, güç kesikken kameranın önce çalıştığı doğru yöne dönmesi, yön belirsizse takmadan fotoğrafla kontrol önerildi. Yeni fiziksel pin hizası görsel olarak doğrulanmadı; kartın hasarlı olduğu hükmü verilmedi.

Kullanıcı “tamam” dedikten sonraki Windows PnP kontrolünde CH340 veya CP210 aygıtı listelenmedi.8890 `/health` hâlâ COM9/test_mode=false döndü; bu yalnız hizmet yapılandırmasıdır ve USB donanımı varlığını göstermez. Seri port açma, yeni çekim, firmware veya motor komutu yapılmadı. Sıradaki iş doğru yönde takılı kartın USB kablosunun bilgisayar/programlama kartına bağlı olduğunun kullanıcıca doğrulanması; ardından yeniden aygıt kontrolü. Bağlı olduğu doğrulanıp aygıt yine görünmezse güç kesilerek bağlantı/ısınma/USB kablosu incelemesine geçilecek; körlemesine enerji tekrarı yapılmayacak.

## Beyaz zemin referansı

Kullanıcı beyaz kâğıt hazırlığına “hazır” dedi. COM9 panelinden filtresiz tek gerçek çekim3,2 saniyede alındı, kimlik `0e5930a6-ce5c-4700-8d91-066ba726426e`. Görüntü320 ×240; solda pembe/mor, sağ tarafta yeşilimsi görünüm nötr zemin üzerinde de sürüyor. Sağ uçta oda/karanlık alan bulunduğundan tüm kadraj homojen beyaz dolmuş sayılmaz. Kâğıt dokusu/şekli, ortam ışığı ve kamera etkisi bu kareyle tek başına ayrılmadı. Model kağıt%97,65625; renk doğruluğunun kanıtı değil.

9–10 Ekim geçmişi `HAZIRLIK_DURUMU.md` üzerinden incelendi: dahili renk çubukları doğru alınmış; WB0/1/3 ve LENC açık/kapalı daha önce karşılaştırılmış, renk kayması bitmemiş. Mevcut panel her çekimde WB1/LENC0/BARS0 uygular. Aynı ayarları gerekçesiz tekrar etmeyeceğiz. Sıradaki ayırıcı test kâğıt/ışık sabitken kamera kartını görüş doğrultusu çevresinde180° döndürmek(üst-alt ters), lensi vidalı yuvasında çevirmemek. Renk alanının görüntü koordinatında mı yoksa sahnedeki tarafta mı kaldığı karşılaştırılacak; henüz dönüş veya sonraki kare alınmadı. Firmware/kalibrasyon değişikliği ve arıza hükmü yok.

## Kadraj değişikliği sonrası ikinci çekim

Kullanıcı kadraj düzeltmesine “hazır” dedi. Aynı COM9 gerçek hizmetinden tek filtresiz çekim3,3 saniyede alındı; `expected=null`, kimlik `eeab834a-c27f-439b-afcd-2bf3d07871ad`. PC v4 INT8 model plastik0,98828125, cam0,0078125, diğerleri0; bu tek kare model skoru genel doğruluk değildir ve cihaz üzerinde model çalışması sayılmaz.

Yeni320 ×240 görüntü açıldı: şişe gövdesi önceki kareye göre daha ortada/büyük görünüyor; üst ve alt sınırları hâlâ kesik, şişenin tamamı görünmüş sayılmadı. Sol tarafta pembe/mor, sağda yeşilimsi görünüm devam ediyor. Sınıf sonucu tek karede plastik adayı oldu; renk sorunu çözülmedi. Aynı kadrajı tekrar ettirmek yerine sonraki tanı adımı: şişeyi çıkarıp aynı ışık altında tüm kadrajı düz beyaz kâğıtla doldurmak; bilinen nötr referansla renk/aydınlatma farkını incelemek. Henüz bu referans çekilmedi veya kamera ayarı değiştirilmedi.

Amaç: tahta beklenirken gerçek kamera görüntüsünün renk/kadraj sorununu ilerletmek. Kullanıcı beyaz zemin/nesne hazırlığına “hazır” dedi. Motorlara komut veya firmware yüklemesi yapılmadı.

İlk çekim isteğinde8890 hizmeti COM5 olarak sağlıklı görünmesine rağmen seri port açılamadı: `FileNotFoundError(2)` / COM5 bulunamadı. Bu yeni bir kamera sensörü başlatma arızası kanıtı değildir. Windows yeniden kontrolünde CH340 COM9 OK bulundu. USB numarasının neden değiştiği bilinmiyor. Hizmetin önceki gerçek COM5 çekimleri de tarihçede mevcut; yeni fotoğraf diye sunulmadı.

Doğrulanmış kamera paneli PID15192 durdurulup aynı hizmet COM9 ile başlatıldı(PID23756). `/health`: gerçek mod, COM9. Kullanıcının hazır bildirimi kapsamında yeni çekim yapıldı; gerçek malzeme bağımsız doğrulanmadığından başarılı kayıtta `expected=null`, renk filtresi kapalı tutuldu. Çekim9,8 saniyede başarılı. Yerel özel dosya kimliği `34ec4573-ef58-4afa-b12c-18e8729408d9`,320 ×240 JPEG. Ham görüntü `data/camera_trials/` içinde; yayımlanabilir rapora kopyalanmadı.

PC v4 INT8 model sonucu: kağıt0,93359375, plastik0,0390625, metal0,0078125, diğer0,015625, cam0. `candidate` yazılım kararı; gerçek malzeme doğruluğu veya cihaz üzerinde TinyML başarısı değil (`device_validated=false`).

Görüntü açılıp incelendi: şişe benzeri nesne sol kenarda kesiliyor, çoğunlukta açık zemin ve sağda karanlık alan var. Solda pembe/mor, sağda yeşilimsi görünüm sürüyor; gerçek renk referansı/aydınlatma bilinmediği için nicel renk doğruluğu iddiası yok. Tam nesne görülmediğinden model sonucuyla sınıflandırma kabulü yapılmadı. Sıradaki tek fiziksel düzeltme kamerayı/nesneyi hizalayıp nesnenin tamamını kadrajın ortasında, çevresinde beyaz zeminle göstermek. Aynı kadrajda gerekçesiz tekrar istenmeyecek; yeni “hazır” sonrasında çekim yapılabilir.
