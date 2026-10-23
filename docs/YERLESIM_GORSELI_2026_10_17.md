# Tek tabanda genel yerleşim görseli — 17 Ekim 2026

## Kullanıcının taşıyıcı ve uç kutu erişimi itirazı — 17 Ekim

Kullanıcı gri metal taşıyıcıların sipariş edilmediğini belirtti ve kanalın1 ve5 numaralı kutuların ağzına nasıl geleceğini sordu. Gri iskele çizime öneri olarak eklendi; elde hazır parça gibi gösterilmesi yanıltıcıydı. Metal zorunlu değil; vidalı rijit ahşap yapı bir seçenek, ancak kesitleri/bağlantıları seçilmedi ve malzemesi elde varsayılmayacak. Kanal yükünü servo mili veya fotoblok tek başına taşımayacak; ayrı yataklı dönüş desteği tasarlanmalı.

Sabit uzunluktaki kanal düşey eksen çevresinde dönünce çıkış noktası üstten bakışta daire yayı çizer. Düz sıradaki beş kutunun tam merkezine yalnız açı değiştirerek aynı yarıçapla gelemez. Ancak ağızların ön–arka derinliği vardır; uygun eksen konumu ve kanalın yatay erişimi seçilirse yay beş açıklığın içinden geçebilir. Bu uygunluk gerçek ölçülerle henüz hesaplanmadı. Kesikli çizgiler erişim doğrulaması değildir. Servo açılarını yazılımdan seçmek tek başına eksik geometrinin çözümü sayılmaz.

Sıradaki iş: bitişik düz sıra korunarak gerçek kutu ağızları, toplam sıra boyu ve150 ×120 taban üzerinde kanal çıkış izi hesaplanacak; kanal genişliği/düşüş payı ve bağımsız destek dahil ölçülü plan ve eksik malzeme listesi hazırlanacak. Önceki yaklaşık60 cm eksen önerisi ve yapıştırma sırası bu kontrol olmadan üretim talimatı olarak kullanılmayacak; kutular kuru yerleşimde tutulmalı. Yeni fiziksel değişiklik veya test yok; bu kayıt belge/görsel incelemesi ve geometrik değerlendirmedir.

Kullanıcı fotoğraflarındaki kutular/sensörler, servolar, breadboard ve tek kontrol ESP32'sinin birlikte nasıl duracağını tek resimde görmek istedi. [Seçilen yerleşim görseli](images/btu_150x120_yerlesim_taslagi_2026_10_17.png) yerleşik image_gen aracıyla üretildi ve proje içine kaydedildi. İki kullanıcı fotoğrafı yalnız donanım biçimi referansıydı; özel oda/arka plan veya ham fotoğraflar proje sürümüne kopyalanmadı.

## Gösterilen düzen

- 150 cm soldan sağa,120 cm ön–arka ahşap taban; önde tek düz sıra, bitişik1–5 kutular.
- Her kutuda aşağı ölçen bir HC-SR04; kabloların açık kutuların üstünden değil arka/kenar güzergâhından toplanması.
- Arkada ortada öneri taşıyıcı iskele, sabit üst giriş/kamera ve giriş sensörü. SG90 bırakma kapağı için, MG995 önerilen döner kanalı yönlendirmek için gösterildi. Kanal yükünü ayrı taşıyıcı/pivot destekler.
- Arka sağda tek kontrol ESP32'si ve breadboard/dirençler muhafaza taslağı; harici5V servo besleme dağıtımı, USB bilgisayar bağlantısı ayrı gösterildi.
- Yanlardaki kesikli kanal çizgileri hareket/erişim niyetidir, ek fiziksel kanallar değildir.

## Gerçek hazırlıkla taslağın ayrımı

Beş kutu/sensör ortak işlevi ve iki servonun kısa yüksüz hareketleri mevcut kayıtlarla doğrulanmıştır. 150 ×120 tahta kullanıcı tarafından planlanmış, henüz alındığı bildirilmemiştir. Çizimdeki metal görünümlü iskele, destekli pivot, kanal, üst giriş/kamera ayağı, elektronik muhafaza ve uzun kabloların mevcut malzeme envanterinde olduğu veya üretildiği iddia edilmez; ayrıca hazırlanacak parçalar olarak açıklanmalıdır. Özellikle taşıyıcı malzemesi seçilmedi. Nihai mekanizmanın geometrisi, rijitliği, kanalın beş hedefe gerçek erişimi ve yük performansı henüz doğrulanmadı. Görsel teknik kesim/üretim veya pin düzeyinde elektrik bağlantı şeması değildir; alt yazıda taslak olduğu belirtilir. Görselden motor montaj ölçüsü veya kablo uzunluğu okunmayacak.

İlk üretimde sensör yüzleri ve güç hattı yeterince net değildi; seçilen ikinci sürümde aşağı ölçüm yönü, servo harici besleme dağıtımı/ayrı ESP32 USB ve MG995 gövde görünürlüğü hedefli düzenlemeyle düzeltildi. Son görsel incelendi; beş sıra kutu, tek kontrol kartı ve iki servo etiketleri mevcut. Motor-pivot kuplajının uygulama detayı resimle onaylanmadı.

## Üretim istemi kaydı

Yerleşik araç modu, ilk üretim ve hedefli düzenleme kullanıldı. İstem özeti: referanstaki beyaz fotoblok kutular ve HC-SR04 tutucuları, MG995 ve SG90 ile150 ×120 tabanda tek izometrik genel görünüş;1–5 önde yatay sıra, arkada ortada bağımsız destekli döner kanal ve SG90 kapak, girişte kamera/6.sensör, arka sağda tek ESP32 ve breadboard, ayrı5V servo beslemesi/USB, düzenli kenar kabloları, Türkçe açıklamalar. Son düzenleme istemi sensörlerin aşağı bakması, adaptörün USB'ye doğrudan bağlanmaması ve gerçek MG995 gövdesine işaret edilmesiyle sınırlandı; üretim ölçüsü/çalışmış mekanizma iddiası istenmedi.

Bu yanıtta kablolama, satın alma, tahta kesimi, kutu yapıştırma, firmware veya motor komutu değişikliği yapılmadı. Kullanıcının önce tahta/kutu yerleşimi, sonra sabitleme/iskelet/motor, ardından kablolama sırası korunur.
