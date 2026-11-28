# Tek servo kontrolü ve beş kutu konumu

**Güncel durum — 28 Kasım:** Kullanıcı başarısız montaj denemeleri sonrası ayara baştan başlanmasını istedi. Varsayılan panel pasif başlangıç modundadır (`setup_reset=true`); hareket ve kayıt istekleri HTTP409 ile reddedilir, kullanıcı ekranında yalnız STOP kullanılabilir. Destekli tanılama için ayrı1500/1600/1400µs tek hedef istekleri istisnadır; normal çevrimler açılmaz. İnce ayar ve çevrim bölümleri uygulamanın teknik/tarihsel açıklamasıdır; şu anda etkin veya fiziksel olarak başarılı sayılmaz. Yön/konum ve yük altında davranış yeniden doğrulanmalıdır.

Bu araç, USB üzerinden kontrol ESP32'sine bağlı **tek SG90 veya MG995** ile masa denemesi yapar. Kamera kontrolü ve nihai otomatik ayırma çevriminden ayrıdır. Aynı pin üzerinden iki servoyu bağımsız sürmez.

## Bağlantı ve başlatma

Bağlantıları USB ve harici adaptör çıkarılmışken yap:

| Bağlantı | Hedef |
|---|---|
| Servo sinyali, turuncu/sarı | ESP32 GPIO26 |
| Servo kırmızı | Harici 5V artı klemensi |
| Servo kahverengi | Harici eksi klemensi |
| ESP32 GND | Aynı harici eksi klemensi |

ESP32 USB'den beslenir. Harici adaptör artısını ESP32'nin 5V veya 3V3 pinine bağlama. Ölçüm dirençleri servo hareket devresinde kullanılmaz. İlk konum ayarı motor kapak/kanaldan ayrıyken yapılır. Kart üzerindeki pin etiketlerini esas al.

Kartta PlatformIO `servo_test` ortamının yazılımı yüklü olmalı. Derleme/yükleme için kontrol ekranını önce kapat ve kontrol kartının doğru seri portunu seç. Yalnız derleme:

```powershell
python -m platformio run --project-dir firmware -e servo_test
```

PC çalışma ortamı için [kurulum rehberi](KURULUM.md) geçerlidir: Python 3.12, pyserial ve yerel PlatformIO paketleri. Mevcut çalışma ortamında çift tıklanacak dosya **SERVO_KONTROL.cmd**. Açılan pencereyi kullanım boyunca açık tut; çıkış Ctrl+C. Ardından [yerel servo ekranını](http://127.0.0.1:8892/) aç. Sayfa zaten çalışıyorsa ikinci başlatıcı açma. HTML dosyasını dosya olarak açmak motoru çalıştırmaz.

Başlatıcı tek CP2102 aygıtını seçer. Birden çok/yoksa tahmin etmez; doğru portu örneğin `SERVO_KONTROL.cmd -SerialPort COM8` ile açıkça seçebilirsin. Port numarası bilgisayara göre değişebilir.

## Gerçek kapalı konumun ince ayarı

Video incelemesinde geri dönüşün başlangıç konumuna ulaşmadığı görüldüğü için yeni ana bölüm kapalı hedefin elle gözlenerek ayarlanmasıdır. **Biraz daha kapat** hedefi25µs azaltır, **Biraz geri aç**25µs artırır; her basış tek komut ve0,35s sonrasında STOP gönderir. Otomatik tarama veya düğmeyi basılı tutunca tekrar yoktur. İlk aday mevcut1000µs hedeftir;500–1500µs aday sınırı fiziksel güvenli hareketin garantisi değildir. Kol durur/mekanizma zorlanırsa ilerletme.

**Bu konumu kapalı kaydet**, son başarılı ince ayar hedefini kullanıcının gözle kapalı olduğunu doğrulaması üzerine kaydeder; hareket komutu göndermez. Kayıt yerel `data/servo-lid-calibration.json` içinde atomik olarak korunur, GitHub'a dahil edilmez. Başka hareket veya komut hatası sonrası eski aday doğrudan kaydedilemez. Panel açılışta bu kaydı okur, motoru hareket ettirmez. Bozuk kayıt başlangıçta reddedilir.

Kayıt sonrası açılma hedefleri kapalı hedefe göre kaydırılır:10/20/30/40/45/90 için geçici56/111/167/222/250/500µs eklenir; dönüş tam kayıtlı hedefedir.500–2000µs komut sınırı aşılırsa çevrim hareket başlamadan reddedilir. Bunlar yaklaşık motor hedefleridir; kapak açısı veya yük altında kapalı tutma garantisi değildir. Çevrim sonu PWM kapanır. İnce ayar firmware PULSE_CAPS desteği ister; destek yoksa yeni istekler reddedilir. STOP destek sorgusundan bağımsız kullanılabilir.

## Kapak aç ve geri kapat

İnce ayar bölümünün altında **10°,20°,30°,40° aç → geri dön** düğmeleri vardır;45° ve90° diğer açılar ayrıntısındadır. Kapak zaten kapalı konumdayken başlatılır. Baştaki ek CLOSE kaldırıldı: seçilen P1056/P1111/P1167/P1222 → 1,5 s bekleme → P1000 (kayıt öncesi1000µs) → 3,5 s dönüş süresi → STOP. ARM/merkez ara hareketi yoktur. Açılma süresi ilk bekleme aralığının içindedir; açık konuma ulaşıldığı sensörle ölçülmez. 45° ve90° seçenekleri diğer açılar ayrıntısında aynı sırayla çalışır (1250/1500 µs; kayıt öncesi).

Ekran açılma, bekleme ve başlangıca dönüş komut aşamalarını pasif `/health` üzerinden gösterir. Yeni çevrim için firmware PULSE_CAPS mutlak hedef desteği ve panel çevrim sürümü3 gerekir; eski LID_ANGLES sorgusu firmware uyumluluğu için korunur. Durdur beklemeyi keser ve henüz gönderilmemiş dönüşü iptal eder. İletişim hatasından sonra hareket otomatik tekrarlanmaz, STOP denenir; güç kesilmez.

1000 µs yazılımdaki mevcut kapalı hedeftir. Fotoğraf veya seri onay gerçek mil konumunu vermez. Bu montajda kapalı referans, gerçek 45° ve ters fiziksel dönüş henüz kalibre edilmedi. Bağlantı geometrisi nedeniyle motor açısı ile kapak açısı aynı olmayabilir. Yazılım sırasının doğrulanması mekanik kapanma kabulü değildir. PWM çevrim sonunda kapanır; yük altında sürekli tutma sağlanmaz.

## Konumlar ve sınırlar

MG995 için **Kutu 1–5** düğmeleri merkeze göre −32°, −16°, 0°, +16°, +32° **nominal hedefleri** temsil eder. Darbeler sırasıyla 1144, 1322, 1500, 1678, 1856 µs. Yaklaşık 16° komşu aralığı başlangıç modelidir; gerçek motor açısı ve kanalın fiziksel kutuya isabeti ölçülerek ayrı kalibre edilmelidir. Düğme numaraları kutu etiketleriyle bire bir adlandırılmıştır; atık sınıfı ataması bu araçta yapılmaz.

SG90 kapak ayrıntısındaki varsayılan kapalı/açık referansları1000/1250µs. Kullanıcının45°seçiminde yaklaşık90° açıldığı gözlemine dayanarak açma hedef farkları geçici olarak yarıya indirildi. Bu ölçülmüş bir kalibrasyon değildir. Panel PULSE_CAPS desteğiyle doğrudan mutlak Phedefleri gönderir; eski firmware Lxx/OPEN komutları ve MG995kutuhedefleri değiştirilmedi. Kapalı hedef kaydedilirse tüm açıklık hedefleri o referansa göre kaydırılır. Kapalı konum ve geri dönüş yönü hâlâ doğrulanmadı.

Çevrim dışındaki tek konum düğmeleri doğrudan hedefe kısa komut gönderip 0,8 saniye sonra STOP ile PWM'yi kapatır. **Bu araç yük altında kapağı/kanalı sürekli tutan nihai kontrol uygulaması değildir.** STOP adaptörün elektriğini kesmez. Firmware ayrıca son komuttan 5 saniye sonra sinyali kapatır; açılışta PWM üretmez.

Panel kontrol kartının seri portunu kalıcı tutar. Açıkken ikinci seri okuyucu, sensör ekranı veya firmware yükleyici açma. Kamera ayrı karttaysa kendi portuyla kullanılabilir.

## Bağlantı toparlanması

Durum ve durdurma onayı kaybolursa yalnız bu iki komut bir kez tekrarlanabilir. Hareket komutları otomatik tekrarlanmaz. Windows USB aygıtını yeniden tanırsa, yeni bir kullanıcı hareketinden önce geçersiz bağlantı kapatılıp aynı port yeniden açılır; kart kimliği ve STOP doğrulanmadan hareket başlamaz. Hareket başladıktan sonra kopma olursa sonuç bilinmiyor kabul edilir ve otomatik yeniden oynatılmaz. Port numarası değiştiyse doğru portla yeniden başlat.

Kartın pasif CAPS/BIN_CAPS sorguları ilgili konumları desteklediğini doğrulamadıysa yeni düğmeler etkinleşmez. HTTP health yalnız hizmet/yetenek bilgisidir; motorun gerçek açısı veya güç gerilimi geri bildirimi değildir.

## Tanılama ortamları

- `pwm_loopback_test`: motor ve harici güç tamamen ayrıyken GPIO26→GPIO34 tek jumperıyla dijital seviye ve 50Hz PWM sürelerini ölçer. CHECK ve LEVELS sonrası çıkışı kapatır.
- `dc_voltage_test`: ayrı, yalnız gerilim ölçüm kolu için GPIO34 ADC okur. Harici + → **2kΩ** → ölçüm noktası/P34 → **1kΩ** → harici −/ESP32 GND. Doğrudan 5V girişe verilmez. Dirençler ve bağlantılar doğrulanmadan harici güç uygulanmaz. Bu araç kalibre multimetre değildir; üst sınıra dayanmış veya sıfıra yakın okumada kaynak tahminini geçersiz işaretler.

Bu ortamlar servo yazılımının yerini alır; hareket denemesine dönmeden `servo_test` yeniden yüklenmelidir. Üretilen günlükler, derleme çıktıları ve gerçek bağlantı fotoğrafları kaynak deposuna dahil değildir.

## Doğrulama

```powershell
python -m unittest tests.test_servo_panel -v
```

Testler sahte seri bağlantıyla protokol, komut sınırları, doğrudan hedef seçimi, hata sonrası STOP ve kopmada hareketin tekrar edilmemesini doğrular. Bunlar gerçek açı, yük, besleme veya tam fiziksel sistem kabulü değildir.

### 27 Kasım 2026 üç açı doğrulaması

25 sahte seri test ve servo firmware derlemesi geçti. Uygulama kontrol kartına yazılıp flash hash'i doğrulandı. Panelin pasif STATUS/CAPS/BIN_CAPS/LID_ANGLES sorguları ve HTTP ekranı üç çevrim desteğini doğruladı. Bu doğrulamada motor hareketi gönderilmedi; fiziksel30/45/90derece, yük altında kaldırma ve kapanma kabulü henüz yapılmadı.

### Ardışık çevrimlerde PWM çıkışı

İlk açma ve geri kapanma sonrasında sonraki komutlara tepki alınmadığı kullanıcıca bildirildi. GPIO26 PWM yolu ilk hareket komutunda bir kez kurulur; STOP ve zaman aşımı görev oranını sıfırlar, pini ayırıp yeniden kurmaz. Bu değişiklik ardışık başlatma yolunu sadeleştirir; bildirilen sorunun kesin nedeni veya fiziksel çözümün kanıtı değildir. Açılışta PWM üretilmez, STOP sonrasında servo darbeleri kesilir. Harici besleme kesilmez; kapanma yük altında tutulmuş sayılmaz. Servo firmware derlemesi geçti; gerçek ardışık hareket doğrulaması ayrıca yapılmalıdır.


### 28 Kasım 2026 başlangıca dönüş güncellemesi

Ana ekran 45° açma ve ters yönde başlangıca dönüş için sadeleştirildi; baştaki ek kapatma kaldırıldı. Sahte seri testleri doğrudan açılma–dönüş sırasını, aşamaları, iptali ve dönüş hatasında tekrar yapılmamasını doğrular. Bu güncelleme sırasında fiziksel hareket veya açı kalibrasyonu yapılmadı.

Son fiziksel denemede yaklaşık90° açılma ve yalnız45° geri dönüş bildirildi; tam kapanma sağlanmadı. L45/CLOSE/STOP seri onayları alınması fiziksel dönüşü doğrulamıyor. Mevcut1500/1000µs hedefleri bu montajın kalibrasyonu değildir; kol hareketi ile kapak hareketi ayrı incelenmeli. Yeni sayısal hedef veya mekanik kabul sonucu çıkarılmadı.


### Sınırlı süreyle geri dönüş denemesi

Beyaz kolun da başlangıca dönemediği bildirildi. Sinyalin erken kesilmesi olasılığını ayırmak için çevrimde dönüş hedefinin uygulanma süresi1,5s yerine3,5s oldu. CLOSE1000µs ve açılma hedefleri değişmedi; firmware5s zaman aşımı korunuyor. Bu süre değişikliği gerçek45° ayarı veya tam kapanma çözümü değildir. Durdur dönüş süresini kesebilir. Güncelleme sırasında motor hareketi gönderilmedi; fiziksel sonuç bekleniyor.


### 10°/20°/30°/40° seçenekleri

Dört ayrı düğme doğrudan seçilen hedefe gider,1,5s sonra kayıtlı kapalı hedefe (kayıt öncesi1000µs) döner,3,5s sonra STOP gönderir. Arka arkaya otomatik dört hareket yapılmaz.10/20/40 seçenekleri pasif LID_STEPS yanıtı doğrulanmadan etkinleşmez; eski firmware desteklemediği istekte HTTP409 döner. Eski LID_ANGLES ve45/90 komutları korunur. İlk kapatma/ARM ara hareketi eklenmedi.

Bu sayılar1000µs/90° başlangıç modelinden türetilmiş nominal motor hedefleridir. Mevcut gerçek montajın kapak açısı değildir;90° açılıp45° geri gelme sorununun çözüldüğünü göstermez.28sahte seri test,JSsözdizimi ve servo firmware derlemesi geçti. Fiziksel açı ve tam kapanma sonucu ayrıca gözlenmelidir.

Yeni uygulama kontrol kartına yazılıp flash hash doğrulandı. Panelin pasif LID_STEPS sorgusu ve HTTPhealth küçük hedef desteğini doğruladı; dört düğme HTTP200sayfasında mevcut. Bu doğrulamada hareket komutu gönderilmedi.

Yeni görsel gözlemde açılmadan sonra kol ters yönde bir miktar dönüyor, ancak çevrim öncesindeki kol konumuna ulaşmıyor ve kapakta aralık kalıyor. Dolayısıyla eksik fiziksel geri dönüş var; yalnız komut onayı yeterli değil. İstenen sonuç önceki kapalı konuma dönmek. CLOSE1000µs mevcut yazılım referansıdır; gerçek başlangıç ölçümü veya yük altında bu konuma ulaşma doğrulaması değildir. Hedef uyumsuzluğu ile yük/servo konum tepkisi henüz ayrıştırılmadı; bu incelemede yeni hareket veya hedef değişimi yapılmadı.


### İnce ayar denemesinin sonucu

İlkP975/STOP komutundan sonra daha fazla açılma bildirildi. Ardından önceki hedefe dönüş içinP1000/STOP gönderildi; kullanıcı bu adımda da daha fazla açıldığını bildirdi. STOP tekrar onaylandı, kapalı konum kaydedilmedi. Dolayısıyla25µs azaltma yönünün bu mekanizmada kapatma olduğu doğrulanmadı ve ince ayar yöntemi fiziksel başarı sayılmıyor. Sonraki hareketten önce motor çalışırken aynı yönde hareket ile sinyal kesildikten sonra yükün kapağı açması ayrılmalıdır. Servo tipi veya kesin arıza bu iki gözlemden çıkarılmadı.

İnce ayar protokolü/persistans/komut iptali/hata sınırları için35sahte seri test geçti. Arayüzde kaydetme öncesi çevrim engeli ve kaydetme sonrası etkinleşme `node tests/servo_calibration_ui.cjs` ile sahte fetch üzerinde doğrulandı. Firmware derlendi ve karta yazılıp hash doğrulandı. Bunlar kapanma kabulü değildir.


Baştan başlama isteği sonrası STOP onaylandı, hizmet yeniden başlatılıp health setup_reset=true/idle/kalibrasyonfalse doğrulandı. Hareket düğmeleri arayüzde kapalı; sunucu da kayıt/hareket isteklerini engeller.36sahte seri test ve pasif arayüz testi geçti. Hiçbir kapalı hedef kullanıcıca onaylanıp kaydedilmedi.


### Destekli kısa hedef karşılaştırması — sonuç başarısız

Destek yerleştirilip güç geri bağlandıktan sonra, her gözlem arasında beklenerek ayrı P1500,P1600,P1400 hedefleri denendi. Her komut tek hedef ACK sonrası0,2s bekleme ve STOP içerir; hedefe ulaşma/gerçek açı ölçümü değildir. Üçünde de açılma yönünde hareket bildirildi. Doğru kapatma yönü, servo tipi veya arıza nedeni doğrulanmadı; denemeler durdurulup STOP onaylandı. Desteğin gerçek yük aktarımı görsel olarak incelenmelidir. Bu sonuç, eski başarısız ince ayarları başarıya dönüştürmez. Normal hareket/kayıt düğmeleri hâlâ pasif, kapalı hedef kaydedilmedi.

39testlik seri paket ve sonradan eklenen3hedef/APItesti ayrıayrı geçti. Bunlar tek komut/STOP, hata halinde tekrar etmeme, destek sorgusu ve pasif modda normal çevrimleri engellemeyi kontrol eder. Fiziksel kapanma doğrulaması değildir.


### Açılma hedefi için geçici ölçek düzeltmesi

45°düğmesinde yaklaşık90°açılma gözlemine göre yalnız açılma farkları yarıya indirildi: varsayılan1000µs kapalı referansta10/20/30/40/45/90seçimleri1056/1111/1167/1222/1250/1500µs. Eski45°hedef1500µs idi. Web mutlak Pkomutları kullanır, firmware legacyLxxhedefleri aynı kaldı; bu eski komutlar yeni web çevrimlerinde kullanılmaz. Panel sürüm3 ve PULSE_CAPS olmadan yeni çevrim etkinleşmez.

Bu bir aday düzeltmedir: tek bir yaklaşık gözlemden doğrusal ölçek varsayılır; mekanik geometri, gerçek motor tipi ve yön sorunu çözülmüş değildir.42sahte seri test ve pasif arayüz testi geçti. Bu değişiklik sırasında motor hareketi gönderilmedi; hareket/kayıt düğmeleri baştanbaşlama modunda kapalı kaldı, açı doğrulaması yapılmadı.

Son yeniden başlatma kontrolünde USB kontrol kartı görünmediği için panel açılamadı. Bu nedenle ölçek değişikliği dosyalarda ve depoda hazır olsa da çalışan panel/gerçek açı doğrulaması yapılmadı. Kart geri geldiğinde pasif panel yeniden başlatılmalıdır; hareket otomatik tekrarlanmaz.


### Yalnız yaklaşık10° kullanıcı denemesi

Kullanıcının düğmeyle deneme isteği için `SERVO_KONTROL.cmd -SerialPort COM8 -AllowLid10Test` seçeneği eklendi. Seçenek varsayılan olarak kapalıdır; mevcut yerel deneme hizmeti bu seçenekle açıldı. Yalnızcycle10 veSTOP düğmeleri etkinleşir; tüm diğer hareket/kayıt istekleri pasifmodda409almaya devam eder. Kendi kendine motor komutu göndermez. Yaklaşık10düğmesi P1056→1,5s→P1000→3,5s→STOP sırasını kullanıcıtıklamasıyla gönderir. Açının gerçek10°ve fiziksel geri kapanmanın doğru olduğu henüz doğrulanmadı.

APIistisnası/varsayılanpasifmod için2hedefli test ve UIetkinlik/komutkilidi testi geçti. HTTPhealth allow_lid10_test=true/idle ve sayfa200 doğrulandı; güncelleme sırasında hareket gönderilmedi.

28 Kasım yaklaşık10° kullanıcı denemesi: fotoğrafta kapak aralık kaldı; kullanıcı geri kapanmadığını bildirdi. Seri kayıtta iki çevrim için P1056→P1000→STOP onayları var. Gerçek açı ve fotoğrafın hangi istekle tam eşleştiği ölçülmedi. STOP onaylandı. Deneme öncesi başlangıç konumunun1000µs hedefine eşleştiği doğrulanmadı. Açılma aralığını yarıya indirme fiziksel kapanmayı çözmüş sayılmıyor. Panel deneme seçeneği olmadan yeniden açıldı: setup_reset=true/allow_lid10_test=false/idle. Yeni hareket veya açı denemesi gönderilmedi. Özel fotoğraf yerelde kalır.
