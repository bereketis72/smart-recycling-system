# Hazne, alt kapak ve SG90 yerleşim taslağı

**28 Kasım güncel istek:** [Gerçek haznede sol dış SG90 ve doğrudan kapak bağlantısı](SERVO_KAPAK_DOGRUDAN_TASLAK.md), kullanıcının son yedi fotoğrafına göre gösterildi. İstenen tut–az aç–geri kapat–tut sırası ve bu sıranın henüz doğrulanmamış sınırları bu yeni nottadır. Aşağıdaki eski alternatifler uygulanmış veya seçilmiş montaj sayılmaz.

Kapalı kapağın nesne yükünü sürekli servoya taşımaması için hazırlanan [mandal, karşı ağırlık ve kanalla birleşik alternatif](KAPAK_MANDAL_KARSIDENGE_TASLAGI.md) ayrı bir öneridir. Bu yeni öneride SG90 kapağı doğrudan kaldırmaz; yalnız mandalı çalıştırır. İlave parçalar ve gerçek yük/denge doğrulanmamıştır.

Alt kapak için bildirilen20×35cm ölçüsünü esas alan üç boyutlu anlatımdır. Gerçek haznenin son montaj fotoğrafı ve duvar yüksekliği doğrulanmadığından delik/kesim şablonu veya yük onayı değildir. Duvarda ve takviyelerde gösterilen boyutlar temsilidir; servo montajı gerçek parçanın delikleriyle ölçülür.

## Gerçek montaj düzeltmesi — 27 Kasım 2026

Son montaj fotoğrafları kapağın iki menteşeyle **20 cm kısa kenardan** bağlandığını gösteriyor. Aşağıdaki 35 cm kenarlı animasyon farklı bir öneridir; mevcut yapıyı temsil etmez ve menteşeleri taşıma talimatı değildir. Mevcut bağlantıyla ilerlenir. Kapak 35 cm boyunca açıldığı için taradığı hacim buna göre değerlendirilmelidir.

İlk yerleşim önerisi, SG90 çıkış merkezini kısa kenardaki menteşe pimlerinin uzantısına hizalayıp gövdeyi sabit haznenin dış yanında geçici olarak tutmaktır. Fotoğraf üzerinde gösterilecek servo yerleşimi montaj şablonu veya yük onayı değildir. Gerçek servo ile yan görünüş kontrol edilmeden yapıştırma/delik yeri kesinleştirilmez. Animasyondaki bağlantı kulağı mevcut fotoğraflarda yoktur; üretilmiş veya elde bulunan parça sayılmaz. Beyaz kolun kapağa bağlantısı ve takviye ayrıca tasarlanacaktır. Yeni motor hareketi, gerçek açı veya yük testi yapılmadı.

## Önceki animasyonun yerleşim önerisi

- İki menteşe **35cm uzun kenarda** bulunur. Böylece kapak20cm genişliği boyunca aşağı döner;90° konumunda serbest kenar ideal geometride menteşe ekseninden20cm aşağı iner. Önceki kısa kenardan açılan örneğe göre bu farklı bir taslak seçeneğidir; gerçek menteşenin taşındığı varsayılmaz.
- Menteşelerin sabit yaprakları rijit/takviyeli hazne kenarına, hareketli yaprakları kapağa bağlanır. Yalnız fotoblok yüzeye zayıf yapıştırma veya servonun miline tüm yükü verme yeterli kabul edilmez.
- KüçükSG90 gövdesi haznenin dışındaki sabit köşeye yerleştirilir. Gövde kapakla birlikte hareket etmez.
- Gösterilen doğrudan bağlantı seçeneğinde **servo çıkış ekseni ile menteşe pimleri aynı doğru üzerinde** olmalıdır. Beyaz servo kolu, kapağa bağlı güçlendirilmiş küçük bağlantı kulağıyla birlikte döner. Kulak/takviye boyutu ve bağlantı uygunluğu henüz üretilmiş/ölçülmüş değildir; bu parçanın elde olduğu iddia edilmez.
- Bu eksen hizası gerçek haznede sağlanamıyorsa bağlantı zorlanmaz; ayrı mafsallı bağlantı geometrisi tasarlanmalıdır. Görsel bütün montajlara doğrudan uygulanamaz.
- Kapak açılırken taranan hacim boş kalmalıdır. Kanal ve taşıyıcılar bu hacme giremez. Görselde kanalın nihai yeri veya stand kesim planı verilmez.

SG90'ın gerçek kapak ve nesne yükünü açma/kapama/tutma yeterliliği doğrulanmadı. Mevcut masa testi yazılımı kısa hareketten sonra PWM'yi kapatır; kalıcı yüklü tutma düzeni veya mekanik kilit tamamlanmış değildir.

## Animasyon

[HTML kaynak parçası](visuals/kapak-montaji-3d.fragment.html): dış kütüphane gerektirmeyen üç boyutlu izdüşüm. Sohbet önizlemesi içinHTML parçasıdır; bağımsız site veya donanım kontrol ekranı değildir. Servo/API/USB çağrısı yapmaz. Gerçek20×35cm taban oranı korunur; diğer ayrıntılar temsilidir.

Oynatmada alt kapak, menteşeler, sabit servo ve bağlantı kolu sırayla birleşir; ardından0→90° örnek açılma gösterilir. Yakın plan, üstten ve alttan bakış seçilebilir. Zaman çizgisi durdurularak herhangi bir montaj aşaması incelenebilir. İlk görünüş montaj yerleşimidir; otomatik oynatma veya sonsuz tekrar yoktur.

Doğrulama: JavaScript sözdizimi; sahte çizim bağlamında oynatma/son aşama, beş aşama, dört bakış,320/736px çizim yolları, sonlu izdüşüm koordinatları, yerleşime dönüş ve ağ/cihaz çağrısı olmaması kontrol edildi. Tarayıcıda piksel düzeni görsel olarak incelenmedi; fiziksel montaj veya yük testi yapılmadı.
