# Kamera VGA müdahalesi — 19 Ekim 2026

## Kâğıt kaldırıldıktan sonra kontrollü VGA ayar denemesi

Kullanıcının “hazır” yanıtıyla ham çekim `07f0201a-0e54-405a-b7ce-5d8065efd861` API üzerinden4,7 saniyede alındı. Önceki neredeyse siyah kareden farklı olarak oda/nesne görünür; sol pembe pus sürüyor. PC kağıt%83,59375 tahmini gerçek etiket/başarı kanıtı değil. Hiçbir geçerli renk profili yok.

Yeni soru: kâğıt kaldırılmış güncelVGA sahnede WB veyaLENC bu bozulmayı gideriyor mu? Bilinen panelPID9808 doğrulanıp kapatıldı; başka Python seri sahibi görünmedi. İlk iki yardımcı çağrı seriye erişmeden `ModuleNotFoundError: serial` ile durdu; açıkPython yolu da tek başına yetmedi. Proje başlatma betiğindeki yerel `data/pio_tools` PYTHONPATH eklenince bağımlılık çözüldü; kurulum yapılmadı. Bu çağrılar kamera ayarını değiştirmedi.

Sıralı gerçek çekimler: `data/color_research/vga_auto_lenc0_20261019.jpg` WB0/LENC0,640 ×480/10961bayt; `vga_auto_lenc1_20261019.jpg` WB0/LENC1,640 ×480/29481bayt. WB0 geçişi ve herLENC komutu error=0. İlkinde genel mor/pembe görüntü, ikincide sol pus ve sağ karanlık/yeşil alan var. İkisi de çözüm sayılmadı; nötr hedef olmadığından renk doğruluğu yüzdesi hesaplanmadı. Kamera/hedef sabit tutulması istendi, gerçek sahne/aydınlatma sabitliği ölçülmedi; kesin optik arıza veyaLENC nedenselliği çıkarılmadı.

WB1/LENC0'a yalnız seri komutlarla dönüldü; iki error=0 yanıtı alındı. Yeni panelPID21148/COM9,8890 başlatıldı. Firmware/model/renk algoritması değişmedi, profil etkinleştirilmedi. Sonraki ayırıcı fiziksel kontrol, kamerayı ve hedefi oynatmadan lense temas etmeyen ayrı kartonla sol yandan ışık kesme; kullanıcıya tekrar beyaz referans tutturulmayacak. Optik/sensör/besleme kaynakları hâlâ kesin ayrılmadı.

## Son referans: neredeyse siyah görüntü

Kullanıcı yeniden “hazır” dedi. Sağlık gerçekCOM9/WB1/LENC0. Kalibrasyon POST'u referans `e4cc8d56-2960-4594-94ac-91945db08156` ile HTTP503 verdi; günlük aynı karanlık/kırpılmış/açık hücre reddini gösterdi. Ham JPEG doğrudan açıldı: neredeyse bütün kare siyah, üstte ve ortada küçük yeşil aydınlık alanlar var. Önceki pembe beyaz yüzey görünmüyor. Lensin örtülmesi veya çok yakın hedef/ışık engeli olası ama fiziksel kurulum görülmeden kesin neden söylenemez; sensör arızası kanıtı değil. Yeni ayar, firmware, profil etkinleştirme veya model çıkarımı yapılmadı. Ham görüntü yerelde korunuyor. Aynı kâğıt talimatının kör tekrarı yerine kamera ve hedefin birlikte yandan fiziksel fotoğrafı gerekli; kullanıcıya gerçek kare gösterilecek.

## Yeni VGA beyaz referans — reddedilen gerçek deneme

Kullanıcı beyaz yüzeyin hazır olduğunu bildirdi. Sağlık yanıtı gerçekCOM9/WB1/LENC0; POST `/color-profile/calibrate` confirm_white=true ile çalıştırıldı. HTTP503, reference_id `73fd6c9f-135e-45c8-9472-3324d8c5e0d1`; hizmet günlüğü gerekçesi `Reference has dark, clipped, or uncovered tiles`. Ham640 ×480 JPEG yerelde korundu ve gözle incelendi: yüzeyde kareli desen, büyük gölge ve sağ uçta hedef dışında açık şerit görülüyor. Bunun yalnız kâğıt kaynaklı olduğu veya sensörün sağlam olduğu çıkarılamaz; pembe/yeşil sapma sürüyor.

Sayısal inceleme:6 ×8 hücrenin7'si kullanılabilir piksel oranı/aydınlık sınırını geçemedi; sağ üst iki hücrenin RGB medyanı55/63/0 ve67/70/1. Özellikle mavi kanalın tabana vurması güvenilir renk geri kazanımını engelliyor. Eşikler gevşetilmedi, profil kaydedilmedi/etkinleştirilmedi; referans başarısız olduğundan bağımsız kontrol çekilmedi ve model sınıflandırması yapılmadı. Kullanıcının “hazır” beyanı ile kamerada görülen kapsama farklılığı ayrı tutuldu. Aynı koşulda kör tekrar yok. Sonraki adım desensiz opak beyaz yüzeyin sağ kenarı da kaplaması ve büyük gölgenin giderilmesi; kartlar ayrılmayacak ve lens çevrilmeyecek. Görüntü/renk çözümü hâlâ tamamlanmadı.

## USB kilidinin gerçek kaynağı, yükleme ve VGA sonucu

Kullanıcı USB çıkar/tak sonrası “TAKILI” dedi. CH340 COM9 OK, bilinen panel/çekim/esptool aramasında süreç yoktu; yükleme yine portu açamadan access denied verdi. Ayrı kısaSTATUS seri açılışı da aynı hatayı verdi. Bunun üzerine Python işlemleri yalnızBTU modül adı filtresiyle değil tümüyle incelendi. Ayrı bir kamera projesinin `hizli_kamera_web.py` süreci(PID4372) bulundu. Kaynağı salt okunur incelendi: COM9'u sürekli açık tuttuğunu belirtiyor ve gerçekten kalıcıseri bağlantı açıyor. Önceki dar süreç filtresi bu programı kaçırmıştı; USB çıkar/tak tekrarının yeterli olmamasının açıklaması budur. Programın parlama giderme/renk filtrelerinin BTU8890 görüntülerine uygulandığı iddia edilmez; ayrı8895 hizmetidir.

Kullanıcının kamera düzeltme/yükleme kapsamı içinde, yalnız tam süreç yolu doğrulanmışPID4372 geçici durduruldu; diğer proje dosyaları değiştirilmedi. Sonra yükleme23,412 saniyede başarılı,353392 bayt firmware yazıldı vehash doğrulandı. BOOT fiziksel müdahalesi gerekmedi. YeniBTU kamera paneliPID9808/COM9/WB1/LENC0 ile başlatıldı. Ayrı8895 programı portu yeniden kilitlememesi için yeniden başlatılmadı; bu yan etki kullanıcıya bildirilmeli. İki program aynıCOM9'u birlikte kullanamaz.

Gerçek yeni çekim`616304b5-199f-430d-a1eb-a18bd5f3056c`11,7 saniyede başarılı. Dosya açılıp incelendi: **640 ×480 JPEG,22048 bayt**; böylece yalnız derleme değil yeni çözünürlük fiziksel çekimle doğrulandı. Süre ilkPC model yüklemesini içerir, yalnızUSB aktarımı veya cihaz çıkarım süresi değildir. PC modeli kağıt%97,265625 verdi; gerçek etiket bilinmiyor ve bu renk başarısı değil.

Soldaki pembe pus/sağdaki yeşil alan yeniVGA ham görüntüde de mevcut. Ayrıntı çözünürlüğü artırıldı, renk sorunu çözülmedi. Yeni karede nesne ve oda var; beyaz kalibrasyon referansı sayılmadı. Kullanıcıdan yalnız nesneyi çıkarıp kadrajı düz beyazA4 ile doldurması istendi; kartlar ayrılmayacak/lens çevrilmeyecek. Sonraki adım bu yeni çözünürlükte geçerli nötr referans ve bağımsız kontrol; mevcut profil yok ve eski320 ×240 profil yeni boyuta uygulanmayacak. Aktif ayarlarWB1/LENC0/JPEG12/tek tampon; ayna, model ve diğer mekanizma değişmedi.

Kullanıcı görüntünün kötüleştiğini belirterek düzeltme istedi. Sınıflandırma metni yerine ham görüntü ayrıntısını artıracak kontrollü firmware değişikliği başlatıldı. Renk pusunun yalnız çözünürlükle giderileceği iddia edilmedi.

`firmware/src/camera_usb_test.cpp`: PSRAM varsaVGA640 ×480, yoksa eskiQVGA320 ×240;JPEG12 ve tek tampon korunur, grab mode açıkçaWHEN_EMPTY. WB/LENC/gamma/parlaklık/kontrast/ayna değiştirilmedi. STATUS'a sürümkimliği`usb_vga_20261019`, framesize/quality/hmirror/vflip alanları eklendi; gerçek yükleme/çalışma doğrulanacak. Bu değişiklik ayrı`camera.cpp` ve gömülü modeli etkilemez.

PlatformIO camera_usb_test derlemesi29,565 saniyede başarılı; statikRAM26068, program353021 bayt. Aday ikili ve hash/ayar raporu yerelde`data/firmware_backups/camera_usb_vga_candidate_20261019.*` altında korunur. Bunlar fiziksel yükleme başarısı değildir.

COM9 CH340 OK ve kamera hizmetiPID8304 doğrulandı. Aktif çekim yokken yalnız doğrulanmış kamera hizmeti kapatıldı. İki yükleme girişimi COM9'u açamadan`PermissionError13/access denied` verdi; flash yazım aşamasına geçilmedi. İlk hatadan sonra başka kamera/seri/esptool işlemi aranıp bulunmadı; ikinci girişim aynı erişim engelini verdi. Firmware'in değiştiği veya yeniVGA kare alındığı söylenemez. Önceki kod hâlâ kartta varsayımı flash yazımı başlamamasına dayanır, yeni STATUS ile henüz teyit edilmedi.

Kullanıcıya kartları ayırmadan yalnızUSB'yi bilgisayardan çıkarıp5 saniye sonra takması soruldu; sürücü/port kilidini serbest bırakma gerekçesi açıklandı. Bu sırada8890 kamera hizmeti yükleme için kapalı; ekranın geçici çalışmaması beklenir. USB dönüşü sonrası port kimliği doğrulanıp yükleme, STATUS, gerçekJPEG boyut/renk incelemesi ve panel yeniden başlatması tamamlanmalı. Lens, güç kaynağı, sensör/motor devresi değiştirilmedi; aktif renk profili yok.
