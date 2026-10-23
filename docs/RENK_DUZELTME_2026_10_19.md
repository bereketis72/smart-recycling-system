# Bölgesel renk düzeltmesi — 19 Ekim 2026

## Sonuç ve mevcut sınır

Kullanıcı renk sorununu araştırıp filtre/işleme dahil çözmemizi istedi. Bölgesel sabit renk düzeltmesi, beyaz referans kalibrasyonu ve ham/düzeltilmiş karşılaştırma yazıldı;16 hedefli test geçti ve8890 ekranına eklendi. Ancak güncel tam karede renk çözümü henüz doğrulanmadı. Güncel beyaz referanslarda sağ tarafta koyu/desenli alan ve çok düşük mavi sinyal var; aktif tam-kare profil kaydedilmedi. Önceki başarısızlıklar korunur. Kullanıcıdan kamera ile kâğıdın birlikte göründüğü fiziksel kurulum fotoğrafıyla gerçek görüş alanını ayırmak gerekecek; kartlar tekrar ayrılmayacak.

## Araştırma

- [Espressif OV5640 sürücüsü](https://github.com/espressif/esp32-camera/blob/master/sensors/ov5640.c): WB1 sabit güneşli gün RGB kazançlarıdır. DurumdaAWB açık olması tek başına dinamik otomatik kazanç kanıtı değildir. `set_lenc` bir blok etkinleştirmesidir, modüle özel lens kalibrasyonu yapmaz.
- [OV5640 veri sayfası, bölüm5.2](https://docs1.toradex.com/103996-omnivision-ov5640-datasheet.pdf): bölgesel lens gölgeleme/renk düzeltmesi modüle uygun ayar gerektirir. Kök neden yalnız bu görüntülerle optik/sensör/ışık olarak kesinleştirilmedi.
- [Basler düz alan düzeltmesi](https://docs.baslerweb.com/flat-field-correction-%28pylon-viewer%29): homojen hedef, gerçek çalışma ortamı ve kurulum değişince yeniden kalibrasyon. Bu üreticinin özelliğini ESP32'ye aktardığımız iddia edilmez; nötr referansla uzaysal düzeltme ilkesi kullanıldı.
- [Düz alan ve renk düzeltmesi araştırması](https://arxiv.org/abs/1911.13295): uzaysal renk/gölgeleme düzeltmesi ile genel beyaz dengesi ayrımı.

Mevcut `ml/color_filter.py` tüm kareye tek RGB kazanç üçlüsü ve doygunluk azaltma uyguluyordu; zıt yönlü pembe/yeşil alanları tek başına gideremez. Geçmiş WB/LENC/renk çubuğu donanım kontrolleri gerekçesiz tekrarlanmadı. Firmware veya ham sensör register ayarı değiştirilmedi.

## Uygulama

- `ml/spatial_color.py`: onaylanmış nötr hedefin6 ×8 bölgesinden log(R/G),log(B/G) için düzgün ikinci dereceden yüzey; sabit,0,5–2 aralığındaRGB kazançları. Her nesneye göre yeniden beyaz dengesi veya doygunluk silme yok. JPEG/sRGB uzayında yaklaşık düzeltmedir; RAW fiziksel kalibrasyon veya kaybolmuş sinyali geri kazanım değildir. Aydınlık değişimini düzleştirmek yerine referansın yaklaşık parlaklık gölgelenmesini korur.
- Koyu/aşırı parlak/karışık/desenli/keskin geçişli referanslar reddedilir. Bu testler tek başına hedefin gerçekten beyaz olduğunu kanıtlayamaz; kullanıcı onayı gereklidir.
- `scripts/start_camera_panel.py`: `/color-profile`, `/color-profile/calibrate`; ortak kamera kilidi, açık beyaz hedef onayı, ayrı referans ve kontrol çekimi. Başarısız kalibrasyon eski aktif profili değiştirmez. Başarılı profil ayrı kontrol karesinde ortalama mutlak log-kroma<=0,035 veP95<=0,09 gerektirir; başlangıç sapması>0,04 ise en az%45 azalma da gerekir.
- Profil kaynak kimliği/hash'i, sensörPID,WB1/LENC0/BARS0, çözünürlük ve zamanla kaydedilir. Boyut/ayar uyuşmazlığı reddedilir. Kamera/lens/ışık fiziksel değişimi otomatik algılanamaz; yeniden referans gerekir. Tek sensörPID cihazın benzersiz seri numarası değildir.
- Profil ve referanslar yerel `data/camera_calibration/` ve `data/camera_trials/` altında kalır. Kalibrasyon kareleri yeni uç noktada model başarısı denemesi/veritabanı sınıflandırması sayılmaz. Eski uç noktadan alınan bu turdaki referansların `expected=null` kayıtları korunur; bunlar sınıf doğruluğu hesabına alınmayacak.
- HamJPEG korunur, ayrı düzeltilmişPNG üretilir. İki sınıf tahmini farklıysa sonuç belirsiz kalır. Geçerli profil varsa arayüz/varsayılan yeni istek onu kullanabilir; mevcut durumda geçerli profil yoktur. Ham/filtresiz seçimi ve eski deneysel genel filtre ayrıca korunur.
- `web/camera.html`: beyaz referans düğmesi, ayrı ham/düzeltilmiş görünüm, referans reddedilince ham referansı gösterme. DüzeltmePC tarafındadır; gömülü TinyML'e aktarılmadı.

## Yeni gerçek çekimler ve deney sonuçları

1. Kullanıcı tam beyaz referansı onayladı. İlk yeni çekim`14891db9-954e-416f-b952-3fc40be1619c` hâlâ sağda koyu alan içeriyordu. Kullanıcıya somut sınır açıklanıp A4'ün tüm görüntüyü kaplaması istendi; “tamam” yanıtı sonrası iki ayrı çekim alındı.
2. Referans`091ef7ec-a505-454e-8251-a15cda5b6a74`, kontrol`c6eda345-a79c-4d9e-a8b3-2e214097383c`; her biri3,2 saniyede gerçek COM9 JPEG. Üstteki yazılımWB1/LENC0/BARS0 ayarlarını kullandı. Görseller açılıp incelendi; tam kare yine uygun nötr referans kabul edilmedi.
3. İki karede48 bölgenin24/26'sı geçersiz; sağ80 pikselde mavi<=5 oranı yaklaşık%67/%81. Sağ bölümün RGB medyanı yaklaşık61/55/0 ve46/44/0. Bu kısımda tüm renk bilgisini kazançla geri getirmek mümkün değil. Desen/koyu alanın nedenini fiziksel görüş doğrulanmadan belirleyemeyiz; donanım arızası diye kesinleştirilmedi.
4. **Yalnız çevrimdışı sol120 ×160 bölge** `(20,20,140,180)` nötr referans olarak ayrılınca ilk kareden öğrenilen profil ayrı kontrol karesinin aynı bölgesinde ortalama mutlak log-kromayı0,24692→0,01581 indirdi(**%93,60 azalma**). Bu tam kare veya gerçek renkli nesne doğruluğu değildir; kırpılmış profil canlı sisteme etkinleştirilmedi. Ayrı rapor`data/color_research/fresh_left_roi_validation.json`.
5.10 Ekim tarihli`white_field_rotated.jpg` referansı yöntemi görsel olarak gösterdi; kaynak ayarları/gerçek dönüşü kesin olmadığı için eski profil de canlıya alınmadı. Aynı referansı düzeltmek öz-doğrulama sayılmaz. Ayrı eski beyaz karenin sol bölgesinde yaklaşık%75 azalma görüldü; güncel karelere tam aktarım başarısız. Sonuçlar`data/color_research/offline_historical_comparison.json` içinde.

## Test ve işletim

- `python -m unittest tests.test_spatial_color tests.test_camera_panel -q`:16 test,13,176 saniye,OK. Ayrı nötr/renkli sentetik sahneler; solda/ortada/sağda kırmızı/mavi korunması; kötü referans/gain/ayar/boyut reddi; kilit/origin kontrolü; önceki profilin korunması; ham fotoğraf ve gerçek etiketin ayrı kalması; tahmin uyuşmazlığı belirsizlik kapsamları.
- İlk sandbox denemesinde yerelHTTP soket erişimi WinError10013 nedeniyle engellendi. Onaylı yükseltilmiş tekrar testler başarılı; uygulama başarısızlığı diye gizlenmedi. Son hata mesajı/gösterim düzenlemesinden sonra hedefli testler tekrar geçti. Mevcut ortamda requests bağımlılık uyarısı var; bu görevde paket değiştirilmedi.
- Aktif eski kamera hizmeti doğrulanıp çekim yokken yeniden başlatıldı. YeniPID26744; `/health` COM9/test_mode=false, `/color-profile` `available=false`. Tarayıcıda sayfa yenilenip yeni bölüm, devre dışı profil seçimi ve geçmiş görüldü. Ekran kanıtı yerel`data/color_research/camera_color_panel_20261019.png`; kişisel ham görseller sürüme eklenmeyecek.
- Motor/sensör bağlantısı, servo komutu, firmware yüklemesi veya satın alma yapılmadı. Renk sorunu tamamen çözülmüş/kalibrasyon kabulü tamamlandı diye işaretlenmedi.
# VGA son deneme güncellemesi — 19 Ekim 2026

Yeni640 ×480 referans `73fd6c9f-135e-45c8-9472-3324d8c5e0d1` tam beyaz onayı sonrası çekildi, ancak karanlık/kanal kaybı nedeniyle reddedildi.48 hücrenin7'si sınır dışında; sağ üst mavi medyanı0–1. Görselde desen, gölge ve sağda açık şerit var. Geçerli aktif profil ve bağımsız kontrol yok; doğrulama kuralları değiştirilmedi. Ayrıntı: [VGA deneme kaydı](KAMERA_VGA_DUZELTME_2026_10_19.md). Önceki kırpılmış bölge yüzdeleri bu tam kareye başarı olarak taşınamaz.

