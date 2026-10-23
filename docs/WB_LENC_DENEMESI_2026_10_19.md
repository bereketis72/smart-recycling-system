# WB/LENC kontrollü deneme hazırlığı — 19 Ekim 2026

## Gerçek karşılaştırma ve geri dönüş

Kullanıcı “bağlandı” dedi. CH340 COM9 OK/hata0 yeniden görüldü. EskiPID26744/WB1-LENC0 hizmetinden filtresiz başlangıç kare `049e3720-4299-4ff1-9470-1bcde0e8a1e1`3,3 saniyede alındı. Gerçek etiket bilinmiyor;PC kağıt%89,84375 adayı. Ardından aktif seri çekim olmadığı kontrol edilip yalnız doğrulanan kamera hizmeti kapatıldı; yeni kod `--wb-mode 0 --lenc 1` ilePID26244 başlatıldı. Sağlık yanıtı aday ayarı doğruladı. Yeni filtresiz kare`94b8894b-06cb-4d0b-8853-b02f1614a613`10,9 saniyede alındı;PC kağıt%73,046875/belirsiz. Süreler süreçte ilk model yüklemesini de içerir; USB aktarım karşılaştırması gibi sunulmaz.

İki320 ×240 JPEG açılıp görsel olarak karşılaştırıldı. Sahne benzer, ufak yer değişimleri var; nötr/renk kartı ve gerçek etiket doğrulaması yok. Yeni kare daha parlak görünmesine rağmen soldaki pembe/mor pus ve sağdaki yeşilimsi/koyu alan sürüyor. Aday paket renk sorununu çözmedi; WB veyaLENC tek başına neden diye ayrıştırılmadı. Model skoru düşüşü genel doğruluk kötüleşmesi diye sunulmadı. Ham fotoğraflar korunarak yan yana etiketli karşılaştırma`data/color_research/wb_lenc_comparison_20261019.png` oluşturuldu; piksel renkleri değiştirilmedi. Ham özel görüntüler sürüme eklenmedi.

Panel doğrulanmışPID26244'ten öncekiWB1/LENC0 ayarıylaPID8304'e geri alındı. İlk dönüş çekiminde COM9 `PermissionError13/access denied` verdi; aygıtPnP'de hâlâCOM9 OK idi, USB kaybolması değil. Aktif başka seri süreç kontrolünde yalnız panel görüldü. Geçici erişim engeli sonrası bir kez tekrar denendi;`1d221385-c6bd-4533-a5e9-d02bb7eab378`10,9 saniyede gerçek çekim başarılı ve eski ayarlar helper tarafından uygulandı. SonuçPC kağıt%87,5; kamera rengi çözümü sayılmaz. Erişim engelinin kesin nedeni bilinmiyor.

Güncel hizmetPID8304/COM9/WB1/LENC0, çözünürlükQVGA/JPEG12/tek tampon; gömülü firmware ve ayna değiştirilmedi. Aktif tam kare renk profili yok. Sıradaki yeni fiziksel ayırıcı deneme, kamera ve hedef sabitken lense dokunmadan yandan gelen ışığı kadraj dışında el/kartonla kesmek; henüz kullanıcı bu hazırlığı yaptığını bildirmedi, karşılaştırma çekilmedi. Kalibrasyon kontrolü kaldırılmadı.

Kullanıcı “tamam yap … deneyelim” diyerek kamera ayar denemesini istedi. Önce mevcutWB1/LENC0 filtresiz kare, sonraWB0/LENC1 filtresiz kare planlandı; aynı sahne korunacak, renk düzeltmesi/çözünürlük/ayna/firmware bu aşamada değiştirilmeyecek. Bu karşılaştırma iki ayarın birlikte aday paketidir; fark tek başınaWB veyaLENC'e atfedilemez.

Başlangıçta8890 hizmetiCOM9 olarak yanıt verdi, fakat çekim COM9 açılışındaFileNotFoundError(2) verdi. WindowsPnP kontrolündeCH340/CP210 görünmedi. Eski sağlıklı görüntü güncel baz alınmadı; gerçek yeni başlangıç fotoğrafı alınamadı. Kullanıcıya doğru yönde birleşik kartların USB'sini bağlayıp “bağlandı” yazması soruldu; henüz yanıt/USB dönüşü doğrulanmadı.

Bu sırada `scripts/start_camera_panel.py` kamera ayarları başlatıcıdan seçilebilir yapıldı: `--wb-mode 0..4`, `--lenc 0/1`; varsayılan tarihsel1/0 korunur. Aynı değerler hem gerçek seri çekim komutuna hem kalibrasyon ayar kimliğine aktarılır. `/health` iki ayarı da bildirir. Böylece tek sabit satırı değiştirerek eskiyi kaybetmeden karşılaştırma yapılabilir; mevcut çalışanPID26744 henüz yeniden başlatılmadığından yeni kod/aday ayar gerçek kameraya uygulanmış değildir.

Yeni seri komut/ayar kimliği tutarlılığı testi dahil `python -m unittest tests.test_spatial_color tests.test_camera_panel -q`:17 test12,525 saniyedeOK. Bu yazılım doğrulaması gerçek kamera rengi sonucu değildir. Paket kurulumu/firmware yüklemesi/motor komutu/kadraj kırpma yapılmadı. Kalibrasyon doğrulaması korunuyor, aktif tam kare profil yok.

Sıradaki iş USB algılanınca mevcut hizmetten geçerli başlangıç kare almak; aktif çekim olmadığını kontrol edip yalnız doğrulanmış kamera hizmetiniWB0/LENC1 ile başlatmak, ayrı yeni aday kare almak ve görüntüleri birlikte incelemek. Sonuç iyi değilse varsayılan1/0'a dönüş mümkün. Hiçbiri denemeden başarılı sayılmaz.
