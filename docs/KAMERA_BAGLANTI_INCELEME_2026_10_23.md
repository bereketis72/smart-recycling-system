# Kamera hataları ve bağlantı kararlılığı

## Kapsam

23 Ekim2026 kullanıcı şehir dışında; kayıtlı kamera hataları ve bağlantı kararlılığının incelenmesini istedi. YeniUSB/seri bağlantı, fotoğraf, firmware yüklemesi veya motor işlemi yapılmadı. Çalışan gerçek hizmetler başlatılmadı/durdurulmadı. Kod değişiklikleri kaynaklarda hazır; açık eskiPython hizmeti varsa yeni sunucu kodunu sonraki başlatmada alır. Kullanıcı döndüğünde gerçek kartla kabul yapılacak.

## Kayıtlı görüntülerin incelenmesi

144USB kaydının114'ünde gerçek etiket yok.30 etiketli kaydın tamamı modelv4; etiketler cam14,metal5,plastik8,kâğıt3,diğer0. Bu çalışma içinde farklı model sürümlerinden kaynaklanan bir karşılaştırma yapılmadı.27 etiketli kayıtta flaş bilgisi yok; bu durum “flaş kapalı” olarak yorumlanmadı. Flaş açık işaretli3cam kaydı var; bunlardan ikisinde hedef yerine çevre/kullanıcının eli görülüyor. Bu üç kayıt flaşın tanıma başarısı üzerindeki etkisini ölçmek için geçerli karşılaştırma oluşturmaz.

9yüksek skorlu uyuşmazlık ile3flaşlı uyuşmazlığın12ham karesi yerel temas sayfasında gözle incelendi. Pembe/sarı/yeşil sapma, kısmi hedef ve belirgin arka plan var. Plastik etiketli bir karede beyaz yüzey baskın; cam etiketli bazı karelerde hedef görünmüyor. Etiketlerin çekimler arasında seçili kalması olası açıklamadır, kullanıcı davranışı kesin kanıtlanmadı. Malzeme etiketleri görüntüden otomatik düzeltilmedi. Bu sorunlar modelin hatasız olduğunu göstermez; cam→metal hatası kullanıcı beyanıyla kayıtlıdır.25uyuşmazlığın tamamının nedeni tek bir etkene bağlanamaz.

`ml/train.py`, `ml/predict.py` ve aktifmetadata karşılaştırıldı:RGB,128 ×128tam kare bilinear ölçekleme ve pixel/127,5−1normalizasyon birbiriyle uyumlu. Kod incelemesinde eğitim/PCön işlem farkı bulunmadı; bu yeni çalışmada cihazC++ölçekleme testi tekrarlanmadı. Kadrajın tamamının modele verilmesi arka plan etkisini olası kılar; keyfi kırpma veya filtre varsayılan yapılmadı.

Yerel özel çıktılar: `data/camera_review/summary_20261023.json`, `error_contact_20261023.jpg`, `manual_review_20261023.json`. Ham fotoğraf,SQLite ve mevcut etiketler değiştirilmedi. Renk profili/model/eşik değiştirilmedi, yeniden eğitim yok. Genel doğruluk oranı raporlanamaz; aynı nesnenin tekrarları ve etiket kapsamı yetersizdir.

## Bağlantı kodunda düzeltilenler

1. Yeni `scripts/camera_errors.py`: port_busy,device_missing,usb_io,status_timeout,camera_not_ready,protocol_mismatch,capture_timeout,invalid_image,flash_off_unconfirmed kodları. Seri yardımcı hatayıUTF8yapısal işaretle aktarır; panelkodu503yanıtında error_code ve açıklayıcı metin döndürür. Port kilidi artık firmware yükleme zorunluluğu gibi sunulmaz. Başka süreç otomatik kapatılmaz, otomatik yükleme yapılmaz.
2. `camera_usb_check.py`: seri yazma zaman aşımı3sn;WB/LENC/BARSyanıtlarında sınırlı bekleme ve araya giren durum/gürültü satırlarına tolerans. STATUSgelmeden flaş temizleme komutu gönderilmez. Flaş istenmişse hata yolunda kapatma denenir; kapatma hatası ilk hatayı gizlemez, ayrı uyarı yazılır. Yalnız kapanış başarısızsa başarı bildirilmez. Bağlantı kopukken fizikselLEDkapanışı yazılımla garanti edilmez; önceki kartzamanlayıcısı bu çalışmada denenmedi.
3. JPEGbaşlığı,boyut,sınırlar,eksik aktarım vePillowile gerçekJPEGçözülebilirliği kontrol edilir. Bozuk görüntü dosyası kaydedilip tanımaya gönderilmez. Panelin toplam yardımcı zaman aşımı55'ten80sn'ye çıkarıldı; iç bekleme/aktarım/temizleme bütçesiyle uyumlu. BaşkaUSBokuyucu veya sınırsız yeniden deneme eklenmedi.
4. Yeni kamera kayıtlarında camera_settings saklanır; eski kayıtlara bilinmeyen ayar bilgisi yazılmaz. `file://` ileHTMLdoğrudan açıldığında çekim düğmeleri kapalı ve doğru8890panel bağlantısı gösterilir. YerelHTMLaçılışıUSBhatasıyla karıştırılmayacak.

## Doğrulama

İlk sürüm27kamera/panel/renk testini geçti. BozukJPEGçözme veHTTP hata aktarımı kontrolleri eklendikten sonra son29test15,798sn'de geçti. `tests/test_camera_connection.py` gerçekseri yerine sahteport kullanır: portkilidi,aygıtyok,statusgelmemesi,değişen FLASH auto protokolü,USB/temizlemehatasında ilkhatanın korunması,eksik/sahteJPEG,kapanışveportserbestbırakma. Paneltestleri bu hata kodlarınıncaptureveflashendpointlerinden doğru gelmesini,hatalarda kayıt yaratılmamasını ve kilidin bırakılmasını doğrular. KameraUSBkontrolü ve donanım hareketi yapılmadı. WebJavaScript `node --check` geçti;fileaçılışıtarayıcıda görsel test edilmedi.

## Dönüşteki kabul

Önce bağlı aygıtın portu ve firmwarekimliği okunacak. Tekuyumlu panelle otomatikflaşlı gerçekJPEGveflaşkapanışı kontrol edilecek. Ardından ikinci programın portu tutması,USBkopması ve uyumsuzfirmwareyanıtı kontrollü koşullarda doğrulanacak; sırf arızayı üretmek için karta başka yazılım yüklenmeyecek. SabitLED/nihai kamera konumunda farklınesnekimlikleriyle beş sınıfın ayrı kontrolü yapılacak. Nesnegerçektenkadrajdayken etiket kaydedilecek; hedef olmayan kareler eğitim veya başarı hesabına katılmayacak. Fizikseltest ve renk/tanıma başarısı tamamlandı işaretlenmedi.
# 18 Kasım 2026 devam kaydı

Kullanıcı USB bağlantısını yaptı. Aygıt listesinde USB-SERIAL CH340COM5 görüldü.8890 portunda dinleyici bulunmadığı için `scripts.start_camera_panel --serial COM5` başlatıldı; gerçek mod/WB1/LENC0 sağlık yanıtı doğrulandı. Hizmet günlükleri `data/service_logs` altında. Yeni firmware yükleme veya çekim yapılmadı. Sonraki adım kullanıcı hedefi yerleştirince Çek ve tanı ile gerçek görüntü/model sonucunu kontrol etmek.
