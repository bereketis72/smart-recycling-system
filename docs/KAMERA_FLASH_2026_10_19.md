# ESP32-CAM flaş kontrolü — 19 Ekim 2026

## Gece çekim arızası: port sahibi ve değişen firmware

Kullanıcı8890 panelinde flaş onayı hatası ekranı gönderdi. Günlükler23:37 çekim/flaş503 veCOM9 PermissionError13 gösterdi. PnP CH340COM9 OK; ayrı `kamera_sensoru/hizli_kamera_web.py` PID8624 tekrar çalışıyordu. Dosya salt okunur kontrolündeCOM9'u kalıcı tuttuğu doğrulandı; yalnız bu süreç geçici durduruldu, diğer projenin dosyaları değiştirilmedi ve8895 tekrar başlatılmadı.

Port serbest kaldıktan sonraki ilkBTU çekimi yine başarısız oldu: gerçekSTATUS'ta önceki fw etiketi yok, FLASH1 yanıtı `BTU_FLASH auto=1 error=0`; BTU helper'ın beklediği enabled alanı yok. Kapanış da beklenen onayı vermedi. Böylece yalnız port kilidi değil firmware protokol değişikliği de gerçek seri yanıtıyla saptandı; kimin/ne zaman yüklediği bilinmiyor. Diğer projenin firmware kaynağı salt okunur incelendi;FLASH otomatik mod,LED anlık ışık,CAPTURE_FLASH/NOFLASH komutları veQVGA/JPEG10 içeriyordu; bu inceleme tam ikili eşitliği kanıtı değildir.

Kullanıcının çekimi düzeltme isteği kapsamında BTU panelPID9864 kapatıldı; bilinen camera_usb_test/usb_flash_20261019 sürümüCOM9'a23,489 saniyede353680bayt/hash doğrulamasıyla yeniden yüklendi. Yeni panelPID19776/COM9/WB1/LENC0. Gerçek otomatik flaşlı çekim `33067b4e-443e-4751-ac5f-d78d0f813620` HTTP200/11,6 saniye/capture_flash=true. ModelDiğer%32,8125/uncertain; gerçek etiket veya tanıma başarısı iddiası yok. Fotoğraf ve model akışı tekrar çalışıyor. Kullanıcı sayfayı yenileyecek; aynıCOM9'u iki kamera hizmeti eşzamanlı kullanamaz. Pembe/yeşil kalite sorunu bu bağlantı onarımıyla çözüldü sayılmaz.

## Kullanıcı isteği: çekimle otomatik açılıp kapanma

Kullanıcı sürekli açık veya “Çek ve tanı”yla açılıp fotoğraf sonrası kapanma istedi; otomatik çekim seçeneği uygulandı. Yeni firmware gerekmedi: mevcutFLASH komutları kullanılıyor. Panelde varsayılan işaretli “Çekerken flaşı otomatik aç, fotoğraf alınınca kapat” seçimi var. POST `/capture` flash_capture boolean kabul eder. Yardımcı `--flash-capture` flaşı onayla açar; JPEG aktarımı tamamlandıktan sonra (PC modelinden önce) finally bloğunda kapatır ve kapanış onayını bekler. Hata yolunda da kapatma denenir;USB koparsa kartın önceki otomatik süre mekanizması yedektir. Donanımsal pozlama anında kapanma değil, fotoğraf USB aktarımı bitiminde kapanmadır. SeriSTATUS'ta kapalı kontrolü yapılır. Kalıcı açık modu eklenmedi; elle15 saniye aç/kapat korunur. Fotoğraftaki capture_flash kaydı ve profilsettings flash bilgisi tutulur.

20 panel/renk testi16,050 saniyede geçti; yeni test hata sırasında kapatma finally bloğu, otomatik çekim seri bayrağı/profil bilgisi ve geçersiz değer reddini kapsar. JS sözdizimi geçti. PanelPID9864 olarak yeniden başlatıldı. Gerçek POST otomatik flaşlı `6c1f913c-9753-4bc7-82ca-2d763fe8538f` karesini11,3 saniyede verdi;capture_flash=true. Ardından gerçekSTATUS fw=usb_flash_20261019,ready1,flash=0 geldi. Bu seri/çekim akışı doğrulamasıdır; kullanıcı LED gözlemi ayrı, kağıt%96,875 model sonucu doğru etiket/renk başarısı sayılmaz. Yeni derleme/yükleme yapılmadı. Kullanıcı sayfayı yenileyip işaretli seçenekle doğrudan“Çek ve tanı”ya basacak.

## USB dönüşü, gerçek yükleme ve seri/API doğrulaması

Kullanıcı “takılı” dedi. İlkWin32_SerialPort sorgusundaCOM9 görünmedi; hemen sonrakiPresentOnly PnP veSERIALCOMM kaydı CH340COM9 OK gösterdi. Kullanıcıya tekrarUSB çıkar/tak yaptırılmadı. Python süreçlerinde yalnızBTU kamera paneliPID21148 ve ayrımodel eğitim süreci vardı; eğitim sürecine dokunulmadı. Kamera paneli doğrulanıp durduruldu,COM9'a camera_usb_test yüklemesi23,758 saniyede başarılı;353680bayt ikili yazıldı/hash doğrulandı veRTS reset tamamlandı.

GerçekSTATUS: ready=1,psram=1,bytes=4192107,fw=usb_flash_20261019,flash=0,pid=0x5640,framesize=8,quality=12. Flaş kapatma `BTU_FLASH enabled=0 timeout_ms=0 error=0` yanıtıyla doğrulandı. Yeni panelPID8832/COM9/WB1/LENC0 başlatılıp `/health`200 alındı. Panel `/flash` gerçek test_mode=false ile önceenabled=true/15s, sonraenabled=false/0s HTTP200 verdi. Test sonunda kapalı bırakıldı. Bunlar firmware/seri/API doğrulamasıdır; kullanıcının LED'in gerçekten yandığı gözlemi ve otomatik kapanma süresi fiziksel olarak henüz doğrulanmadı. Yeni fotoğraf/model/renk başarısı yok. Kullanıcı sayfayı yenileyip “Flaşı15 saniye aç” düğmesini kullanacak.

Kullanıcı panelden flaş kontrolü eklenmesini, ardından USB'yi kendisinin bağlayacağını söyledi. Bu adımda USB komutu veya karta yükleme yapılmadı.

`camera_usb_test.cpp` GPIO4 için `FLASH 1`/`FLASH 0` ve `BTU_FLASH enabled=... error=0` yanıtı eklendi. Açılışta kapalı; açık komutundan15 saniye sonra ana döngü söndürür. Bloklayan JPEG çekimi/seri aktarımı sırasında süre kontrolü ana döngüye dönüşü bekleyebilir; sert gerçek zamanlı15 saniye garantisi değildir. Yeni sürümkimliği `usb_flash_20261019`; VGA/JPEG12/tek tampon veWB/LENC korunuyor.

Seri yardımcıya `--flash 0|1` ve `--control-only` eklendi; firmware onayı gelmezse başarı bildirilmez. Panel `/flash` POST'u yalnız boolean kabul eder, aynı kaynak ve ortakUSB kilidi uygulanır. Başarılı onaydan sonra süre tutulur; hata durumunda yazılım isteği değiştirilmez. Çekimler flaş isteğini tekrar gönderip flaş bilgisini renk profili ayarlarına katar. Aktif flaş isteğinde beyaz kalibrasyonu engellenir. Süre bilgisi bir istek takibidir, bağımsız LED ölçümü değildir; fiziksel yanma kullanıcı gözlemiyle ayrıca doğrulanmalı.

Arayüzde “Flaşı15 saniye aç” ve “Flaşı kapat” düğmeleri var. Diğer çekim/kalibrasyon sırasında devre dışı; cevap gelmeden açıldı denmez. Flaş açıkken kullanıcı “Çek ve tanı”ya basabilir. Süre bitti bildirimi ve hata metni ayrı gösterilir.

Doğrulama: PlatformIO camera_usb_test derleme6,935 saniyede başarılı;RAM26076/program353313bayt. Panel+renk18 test geçti20,423 saniye; yeni test geçersiz istek, ortak kilit, seri onayı, hata durumunda durum koruma ve çekim kaydı yaratmama davranışını kapsıyor. Arayüz JavaScript `node --check` geçti. Aday ikili/hash `data/firmware_backups/camera_usb_flash_candidate_20261019.*` yerelde saklı, upload_ok=false/physical_flash_verified=false.

Sıradaki iş: kullanıcıUSB bağlandığını bildirince doğruCOM ve başka port sahibi kontrolü; panel durdurularak yeni firmware yükleme; yeniSTATUS kimliği, flaş aç/kapat onayları, kullanıcının gerçekLED gözlemi, sonra yeni panel başlatma. Şu an çalışan eski panelPID21148 yeniden başlatılmadı; yeni kaynak/yardımcı yeni firmware bekliyor. Flaş kontrolü henüz fiziksel çalışır veya pembe pus çözülmüş sayılmaz.
