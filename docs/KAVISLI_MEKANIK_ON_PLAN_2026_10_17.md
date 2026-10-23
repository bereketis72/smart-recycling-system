# Kavisli mekanik ön plan — 17 Ekim 2026

## Kullanıcının istediği gerçekçi perspektif örneği

Kullanıcı önceki açıklamalı gerçekçi görselin tarzını istedi. Yerleşik image_gen ile referans görsel düzenlendi; [kavisli perspektif örneği](images/kavisli_yerlesim_perspektif_2026_10_17.png) proje içine kaydedildi. Ham kullanıcı ekran görüntüsü sürüme kopyalanmadı. İstem özeti:150 ×120 tabanda1–5 yay şeklinde kutular,3 önde, uçlar geride/içeri dönük; üstte kamera/SG90/giriş sensörü, bağımsız yataklı pivot yanında MG995;50 ×35 ×90 cm öneri taşıyıcı etiketi; arka sağda tek kontrol ESP32/breadboard ve ayrı servo gücü; Türkçe açıklamalar. İlk üretimde hayalet kanallar kutu ağızlarına erişimi belirsiz gösterdi ve sensör yönleri/güç kablosu yeterince doğru değildi. Hedefli düzenlemede hayalet kanallar kaldırıldı, beş sensör aşağı bakacak biçimde çevrildi, adaptör terminal dağıtımına ve ESP32 USB ayrı dış bağlantıya yönlendirildi. Son görsel incelendi. Kanal çıkışının ağız içi kesin konumu/rijitliği, kamera görüşü, motor kuplajı ve tüm donanım oranları bu raster perspektifle doğrulanmaz; ölçekli hesap yerine kullanılmayacak. Yeni fiziksel değişiklik/test yok. Üretim yöntemi yerleşik image_gen, ardından bir hedefli düzenleme; API/CLI kullanılmadı.

Kullanıcı örnek resim ve kamera/motorları taşıyacak demirin ölçülerini istedi. Önceki üretilmiş perspektifin erişimi kanıtlamaması nedeniyle yeni görsel deterministik Python/Pillow çizimidir: [üstten ve yandan ön plan](images/kavisli_yerlesim_on_olcu_2026_10_17.png). Kaynak: `scripts/draw_arc_layout.py`. Bu bir ön yerleşim önerisi; kesim, sipariş, yük yeterliliği veya tamamlanmış mekanizma onayı değildir.

## Varsayımlar ve önerilen dış ölçüler

- Kullanıcının taban planı150 ×120 cm; henüz satın alındığı bildirilmedi.
- Kutuların eski kesim planındaki nominal dış tabanı20 ×20 cm, yüksekliği yaklaşık25 cm kabul edildi. Kullanıcının gerçek toplamı “100 cm'den biraz fazla”; gerçek beş ayak izi kesin ölçülmüş sayılmaz. Kutu iç ağızları ve sensör tutucuları ayrıca kontrol edilecek.
- Taşıyıcı dış zarf önerisi **50 cm en ×35 cm ön–arka derinlik ×90 cm yükseklik**. Bu profil kesim boyları değildir. Metal profilin türü, kesiti/et kalınlığı, çaprazları, cıvataları, tabana ankrajı ve bağlantı plakaları henüz seçilmedi. Ahşap alternatif önceki kayıtta korunur; bu çizim metal için ön zarf gösterir. Elimizde metal taşıyıcı var sayılmadı.
- Üstten koordinatlar: tabanın sol arka köşesi(0,0), sağa x, öne y. Dönüş ekseni(75,25) cm. Taşıyıcı ayak izinin dış sınırı x50–100, y7,5–42,5 cm.
- Kutu hedef merkezleri eksenden65 cm yatay yarıçapta, örnek geometrik yönler−44°,−22°,0°,22°,44°. Bunlar servo komut açıları veya ölçülmüş servo sınırları değildir. Merkezler yaklaşık(29,85;71,76),(50,65;85,27),(75;90),(99,35;85,27),(120,15;71,76) cm. Kutular radyal doğrultuya dönük.
- Yandan yerleşim önerisi: kanal giriş tabanı yaklaşık65 cm, çıkış tabanı35 cm;25 cm kutu üzerinde10 cm düşüş payı.65 cm yatay erişim ve30 cm düşüm için ideal düz kanal eğimli tabanı yaklaşık71,6 cm, eğimi24,8° çıkar. Çıkış boyutu, duvar yüksekliği, bağlantı bindirmesi, atığın sürtünmesi/sıçraması ve gerçek akış hesaba katılarak değişebilir; bu değerle kesim yapılmayacak.
- SG90 kapağı giriş üzerinde; kamera üstte kaydırılabilir bağlantıda. Çizimde kamera yaklaşık80–85 cm seviyesinde, fakat kapak/görüntü alanına bu yakınlık optik olarak denenmedi.90 cm taşıyıcı yüksekliği bu nedenle de ön öneridir, kesin kamera ayağı boyu değildir.
- MG995 yalnız yönlendirir. Kanalın ağırlığını ayrı yataklı pivot/taşıyıcı almalı. Yatak tipi, mil, motor kuplajı ve yatak desteği ölçülendirilmedi; görsel montaj detayı içermez. Kanalın uzun konsol yükü, servo yönlendirme torku, dikmelere çarpmaması ve yapı rijitliği doğrulanmadı.

## Yapılan doğrulama ve sınırı

Çizim çalıştırıldı; hesaplanan beş merkez aynı65 cm yarıçapta. Nominal20 ×20 cm döndürülmüş kare ayak izleri için tüm köşelerin150 ×120 sınırında olduğu ve kareler arasında çakışma bulunmadığı ayırıcı eksen hesabıyla kontrol edildi. PNG görseli açılıp incelendi; ilk sürümde120 cm etiketiyle açıklama çakışması düzeltilip tekrar üretildi. Bu kontroller gerçek kutu ölçülerini, açık ağızları, kanalın atık düşüşünü, görüş alanını veya mekanik yükü doğrulamaz. Elektronik, firmware, motor hareketi ve fiziksel düzen değiştirilmedi.

## Sıradaki somut iş

Önce gerçek kutular yapıştırılmadan yay üzerinde yerleştirilecek ve gerçek ayak izleri/ağızları ile sensörlerin koruduğu alan ölçülecek. Geometri kesinleşince hafif kanal malzemesi ve bağımsız pivot desteği seçilecek; ardından taşıyıcı profil/bağlantı kesim listesi verilecek. Kullanıcı bu ön ölçüleri metal sipariş veya kaynak talimatı olarak kullanmamalı. Yeni sipariş veya montaj yapıldığı bildirilmedi.
