# Hazırlık durumu — 4 Ekim 2026

**16 Ekim 2026 güncel yönlendirmesi:** Fiziksel sensör/servo denemeleri, ilk kutu ölçümleri, canlı ekran ve sonraki adım [PROJE_GUNLUGU.md](PROJE_GUNLUGU.md) içinde birleştirildi. [SENSORLER_DEVAM_NOTU.md](SENSORLER_DEVAM_NOTU.md) kullanıcının fiziksel numaralarına göre devam noktasıdır. Aşağıdaki kayıtlar tarihsel aşamaları korur; eski “fiziksel test bekleniyor” ifadeleri son tarihli raporlarla birlikte okunmalıdır.

**Son yazılım güncellemesi: 12 Ekim 2026.** Yeni 128×128 model için iki kamera firmware derlemesi, fotoğrafla tahmin ekranı, kalıcı deneme kaydı ve tek tık PC başlatıcısı hazır. Ayrıntı: `YAZILIM_HAZIRLIK_2026_10_12.md`. Yeni firmware'in kart üzerinde çalışması henüz doğrulanmadı; aşağıdaki tarihler önceki aşamaları gösterir.

Tamamlanan doğrulama:

- 7 otomatik kontrol testi geçti.
- Yerel HTTP testi: HTML sayfası, başarılı çevrim, giriş boşalmadan tekrarın reddi, dolu hedefin reddi, hatalı kategoride 400 ve kalıcı olay geçmişi geçti.
- Panel JavaScript sözdizimi `node --check` ile doğrulandı.
- Test sonunda demo giriş kilidi açıldı ve cam bölme doluluğu %0'a döndürüldü. Test olayları `data/events.jsonl` içinde **simulation** etiketiyle duruyor.

Çalışan önizleme: http://127.0.0.1:8765

Henüz doğrulanmayanlar: tarayıcıda görsel düzen incelemesi, MSSQL şemasının gerçek SQL Server'a uygulanması, firmware derlemesi, fiziksel sensör/servo, kamera, TinyML'in cihazda çalışması ve uçtan uca gerçek ayrıştırma.

Ek model çalışması aynı gün tamamlandı: 2.527 TrashNet fotoğrafı indirildi; 8 otomatik test geçti. İlk tam INT8 model 307.376 bayt ve 374 açık veri değerlendirme görüntüsünde %71,7 doğruluk sağladı. Fotoğraf panelinin HTTP çıkarımı, kayıtlı INT8 değerlendirme vektörüyle eşleşti; bozuk fotoğraf 400 ile reddedildi. Fotoğraf paneli http://127.0.0.1:8766 adresinde. Ayrıntılar `ml/artifacts/MODEL_KARTI.md` içinde.

Önceki çalışma alanından yalnız PDF ve konsept görselleri kopyalandı; kaynak dosyalar taşınmadı veya değiştirilmedi.

Ek veri toplama: dört yeni kaynaktan 42.900 sınıflandırma fotoğrafı eklendi; önceki setle toplam 45.427 görüntü incelendi. Otomatik tekrar/etiket/kapsam denetimlerinden sonra 20.658 yeni aday kaldı; 1.551 kaynak testi için ayrıldı, 19.107 sonraki eğitim/doğrulama ayrımına aday. Bozuk/açılamayan görüntü bulunmadı. 12 test geçti; mevcut model checksum'ları değişmedi. Yeni model eğitimi bu veri toplama turunda yapılmadı. Ayrıntılar `ml/data_pool/VERI_RAPORU.md` içinde.

## 5 Ekim 2026 güncellemesi

- 42 görüntüyle örnek etiket incelemesi yapıldı; tüm havuz elle doğrulanmadı.
- Kaynak ve sınıf katmanlı görsel/sahne gruplarıyla genişletilmiş ayrım donduruldu: 8.157 eğitim, 3.089 doğrulama, 3.104 test.
- Yeni MobileNet V1 0,25 modeli eğitilip tam INT8 dışa aktarıldı. Boyut 307.376 bayt.
- Aynı doğrulamada INT8 doğruluk %46,2 → %64,7; makro F1 0,398 → 0,632. Bu iki doğrulama ölçütüyle yeni sürüm aktif edildi.
- Aynı genişletilmiş testte doğruluk %45,6 → %66,4; makro F1 0,384 → 0,645. Test sonuçları seçim için kullanılmadı. Eski TrashNet testinde %71,7 → %65,8 gerileme var.
- 0,80 eşiğinde test kapsamı %17,9; kabul edilenlerde doğruluk %90,8. Eşik hâlâ geçici; otomatik fiziksel ayırma için yeterlilik doğrulanmadı.
- Eski aktif dosyalar `ml/artifacts_before_expanded` içinde yedeklendi.
- Fotoğraf tahmini güvenlik simülasyonuna bağlandı. Bölme doluluğu/sensör durumu fotoğraf sunucusunda ayrı demo oturumudur.
- Veri ayrımı ve kontrol mantığına ait 15 otomatik test geçti.
- Kamera çekim protokolü `docs/KAMERA_VERI_TOPLAMA.md` içinde hazır.

ESP32-CAM RAM/hız, kamera ön işleme uyumu, gerçek nesne tutma testi ve mekanik hareketler henüz doğrulanmadı.

Fotoğraf sunucusunun HTTP testi de geçti: tahmin vektörü kayıtlı INT8 değerlendirmeyle eşleşti; bozuk görsel reddedildi; model sürümü simülasyon olayına aktarıldı ve giriş boşalmadan ikinci çevrim engellendi. Panel JavaScript sözdizimi doğrulandı.

## ESP32 derleme tamamlandı — 5 Ekim 2026

`controller_dry`, `controller_hardware`, `camera_capture` ve `camera_tinyml` ortamlarının tamamı başarıyla derlendi. Yukarıdaki tarihsel “firmware derlemesi doğrulanmadı” kaydı artık güncel değildir. Yerel C++ kontrol güvenliği senaryoları yeniden geçti. Yükleme dosyaları ve checksum manifesti `firmware/releases/` içinde hazır. Ayrıntılı sonuçlar `ESP32_DERLEME_RAPORU.md` içindedir. Fiziksel sensör/servo, kamera, PSRAM/tensor arena ve TinyML çalışma testi hâlâ malzemeleri bekliyor.

## Telefon takip arayüzü — 5 Ekim 2026

Windows + iPhone, Mac yok bilgisine göre Flutter web sürümü hazırlandı. Flutter 3.47.6 / Dart 3.13.5 ile analiz temiz, iki API ve bir 390 × 844 widget testi geçti; web release derlemesi başarılı. Beş bölme, geçersiz/eski ölçüm, yetkisiz bağlantı ve geçmiş gösterimi kontrol edildi. Yerel HTTP kontrolü ve gerçek MSSQL/API bağlantısı geçti. Bilgisayar önizlemesi `http://127.0.0.1:8768/mobile/` adresindedir.

iOS proje dosyaları hazır fakat native iOS derlemesi ve fiziksel Safari testi yok. iPhone için yerel ağ açılışı, otomatik onay incelemesinin ağ paylaşımı reddi nedeniyle yapılmadı. Telefon sunucusu yalnız okuma sağlar; LAN için ayrı güçlü anahtar gerektirir. Ağ erişimi kullanıcı onayını bekler. Ayrıntılar `mobile/README.md` içindedir.

## Bütünleşik kontrol — 5 Ekim 2026

Gerçek INT8 model, kontrol simülasyonu, HTTP API, MSSQL ve Flutter ekranı birlikte doğrulandı. Bağlantı kesintisi, yeniden bağlanma, yanıt kaybı ve tekrar kayıt engeli geçti. Flutter üç testi ve C++ güvenlik testi geçti. Ayrıntılar BUTUNLESIK_TEST_RAPORU.md içindedir. Fiziksel ESP32 Wi-Fi/servo/kamera ve iPhone testi hâlâ bekliyor.

## Gerçek iPhone/Safari testi — 6 Ekim 2026

Kullanıcının LAN erişimi onayıyla güçlü ayrı anahtarlı, salt okunur takip sunucusu bilgisayarın Wi-Fi adresinde açıldı. Yerel HTTP kontrollerinde ekran 200, anahtarlı durum 200, anahtarsız durum 401 ve yazma isteği 405 döndü. Kullanıcının gerçek iPhone ekran görüntüleriyle takip ekranı, eski ölçüm göstergeleri ve MSSQL simülasyon geçmişi doğrulandı. Wi-Fi kapatılınca 5 saniyelik zaman aşımı ve önceki verilerin temizlenmesi görüldü. Kullanıcı Wi-Fi yeniden açılınca bağlantının geri geldiğini doğruladı. Gerçek iPhone erişimi ve kesintiden toparlanma testi geçti; fiziksel ESP32, kamera, sensör ve servo doğrulaması hâlâ bekliyor. Ağ adresi ve sunucu çalışması oturuma bağlıdır.

## ESP32-CAM ilk fiziksel test

COM5 üzerindeki ESP32-D0WD-V3 karta camera_usb_test başarıyla 115200 baud hızında yüklendi; flash hash doğrulaması geçti. Kamera ready=1, PSRAM=1, bildirilen PSRAM boyutu 4192107 bayt. USB üzerinden 320x240 JPEG (3056 bayt) alındı; data/camera_test/first_capture.jpg içinde. İlk 460800 aktarımı kesildi, 115200 tekrar başarılı. Bu yalnız kamera çekim/USB testidir; cihaz üzerinde TinyML ve kontrol kartı entegrasyonu henüz doğrulanmadı.

## Kamera renk incelemesi — 9 Ekim 2026

Gerçek sensör PID=0x5640: OV5640; önceki sipariş kaydındaki OV2640 ile farklı. USB test firmware'i sensör kimliği/ayar durumunu bildirir, eski kareyi ve 8 geçiş karesini atar. İlk açılışta ready=0 görüldü; yeniden başlatmada ready=1. Otomatik beyaz dengesi başlangıçta awb=1 fakat awb_gain=0 idi; awb_gain=1 ve WB0 sonrası mor ton belirgin azaldı. WB0–4 beş ayrı gerçek JPEG ile karşılaştırıldı; sahne çekimler arasında hareket ettiğinden kontrollü renk kalibrasyonu değildir. Test sonunda WB0'a dönüldü. color_comparison.jpg ve color_auto_final.jpg data/camera_test içinde. Bu değişiklik yalnız camera_usb_test sürümündedir; üretim kamera firmware'ine aktarım, OV5640 ön işleme/model uyumu ve tekrar açılış kararlılığı henüz doğrulanmadı.

## USB kamera çekim ekranı

Yerel Fotoğraf çek paneli scripts/start_camera_panel.py içinde hazır. Adres http://127.0.0.1:8890. COM5 USB kameradan otomatik beyaz dengesi ile JPEG alır; eşzamanlı çekim kilitlidir, başarısız çekimde önceki görüntü gizlenir. Ağ yayını ve nesne sınıflandırması eklenmedi. Yeniden başlatmak için PYTHONPATH=data/pio_tools ayarlanıp python -m scripts.start_camera_panel çalıştırılır.

### 2026-10-10 OV5640 renk teşhisi
USB test firmware yeniden derlendi/yüklendi; LENC ve BARS komutları eklendi. Dahili renk çubukları JPEG olarak doğru renklerle alındı (data/camera_test/color_bars.jpg). Aynı sahnede lens düzeltmesi açık/kapalı ve WB 0,1,3 karşılaştırıldı. Lens düzeltmesini kapatmak soldaki mor, sağdaki yeşil tonu tamamen kaldırmadı. WB1 sıcak, daha az belirgin kaymalı görünüm veriyor; kesin çözüm veya kamera arızası doğrulanmadı. Panel her çekimde WB1,LENC0,BARS0 uygular. Sonraki gerekli fiziksel test: yalnız beyaz kâğıt tüm kadrajda, sabit aydınlatma; gerekirse kamera 180 derece döndürülerek renk alanının sensör koordinatını mı sahneyi mi izlediği karşılaştırılacak. Dijital fotoğraf rötuşu uygulanmadı.

### 2026-10-10 yeniden eğitim tamamlandı
Etkin PC modeli btu-mixed-mnv1-128-retrained-v4 (MobileNetV1 alpha 0.5, 128x128 RGB, INT8 985.312 bayt). 11.477 eğitim, 3.089 doğrulama, 3.104 test görüntüsü; holdoutlar korundu. Altı eğitim tekrarı ve görsel incelemede şüpheli iki örnek çıkarıldı. 76 eğitim örneği elle görsel incelendi; tüm etiketler elle doğrulanmış değildir. Kamera şişe fotoğrafları eğitime katılmadı.
Aynı test kümesinde eski INT8 doğruluk %66,40, yeni %80,54; makro F1 0,645 -> 0,788. Doğrulama INT8 doğruluk 0,647 -> 0,813, plastik F1 0,686 -> 0,852. İlk MobileNetV2 adayı INT8 kaybı nedeniyle seçilmedi; iki adayın raporları ayrı saklandı.
Dört önceki şişe karesinin en yüksek sınıfı yeni modelde plastik; skorlar %92,58 / %70,70 / %67,58 / %82,03. İki kare 0,80 eşik altında, karar belirsiz. Bunlar aynı şişe olduğundan bağımsız kamera doğruluk testi sayılmaz.
Eski etkin model ml/artifacts_before_retraining_v3 içinde korunuyor. Yeni yerel fotoğraf sunucusu 127.0.0.1:8766 üzerinde çalışıyor. Veri ayrımı kontrolleri (2 test), gerçek HTTP fotoğraf/simülasyon testi ve tüm etkin model dosyalarının SHA256 kontrolü geçti.
ESP32 üzerindeki USB kamera yazılımı değiştirilmedi; yeni model karta yüklenmedi. Firmware/include içindeki önceki 96x96 model ve önceki derleme raporu yeni 128x128 model için doğrulama değildir. Donanım entegrasyonunda ön işleme giriş boyutu, model belleği ve hız ayrıca doğrulanmalı.
Ayrıntılı rapor: docs/YENIDEN_EGITIM_2026_10_10.md.
