# Kablo düzenleme — 17 Ekim 2026

**Çalışma sırası değişti:** Kullanıcı kalıcı sensör/kablo yerleşimini en sona bırakıp motor işine geçilmesini istedi. Bu fiziksel iş şimdilik ertelendi; otomatik görev/hatırlatma oluşturulmadı. Tamamlanan sensör testleri ve [yeniden kurulum tablosu](DEVREYI_YENIDEN_KURMA_TABLOSU.md) korunur. [Aktif motor hazırlığı](MOTOR_MEKANIZMA_DEVAM_2026_10_17.md).

## Son kullanıcı kararı: devreyi tamamen sökmek

Kullanıcı “tabloyu kaydet devreyi komple sökeceğim” dedi. Önceki yalnız gerilen hatları ayırma adımı bu kararla değişti. [Bağımsız yeniden kurulum tablosu](DEVREYI_YENIDEN_KURMA_TABLOSU.md) kaydedildi; pinler mevcut firmware/settings dizileriyle karşılaştırıldı. Söküm henüz kullanıcıca tamamlandı bildirilmedi. Güç kesilerek söküm yapılacak; sensör/kutu etiketleri1–5, direnç1 kΩ/2 kΩ ayrımı ve geçmiş testler korunacak. Kod/yazılım yüklemesi veya USB okuması bu istekte yapılmadı. Kalıcı yerleşim ve kablo uzunlukları henüz çözülmüş sayılmaz.

## Güncel kullanıcı tercihi ve engel

Kullanıcı **kutuları yatay tek sırada kullanacağını**, kabloların kısa kaldığını ve gerildiğini bildirdi; beş sensörün kutularda bağlı, ortak breadboard/ESP32'nin ortada olduğu genel fotoğraf gönderdi. Bu kullanıcı tercihi sonraki yerleşim planında esas alınacak. Önceki yay üzerinde dönen kanal konseptinin yatay sıraya uygulanabilirliği henüz mekanik olarak doğrulanmadı; bu fotoğraf/tercih otomatik yönlendirme mekanizmasının tamamlandığı anlamına gelmez.

Önceki “kablolar mevcut düzene ulaşıyor” değerlendirmesi yeni yatay sıra ve dış elektronik konumuna otomatik taşınamaz. Kablo gerilmesi artık açık kullanıcı gözlemidir. Kartları dışarı çekme, gerili kabloyu bant/makaronla sabitleme veya kutuları bağlı kablolara karşı açma istenmeyecek. Makaron yalnız yalıtım sağlar, elektriksel ek/uzatma yapmaz.

Yeni küçük adım: USB ve adaptörü çıkarmak; kutuları daha fazla ayırmadan mevcut gerilimi zorlamamak. Gerilen en uzak sensörün dört bağlantısını yalnız sensör tarafından, kabloları o sensör numarasıyla işaretleyerek ayırmak; breadboard uçlarını korumak. Sonra kutular istenen yatay sıraya konup breadboard/ESP32 için orta kutunun arka dış tarafında düşünülen konuma göre, kabloyu çekiştirmeden en uzak sensörden devreye kenarlardan izlenecek güzergâhın toplam mesafesi ölçülecek. Bu adımlar henüz kullanıcıca yapılmış sayılmadı. Gereken iletken/bağlantı türü ve ek işçiliği netleşmeden kalıcı uzatma tamamlandı denmeyecek. Eski gevşek demetleme adımı bu engel çözülene kadar ertelendi.

Kullanıcı kutu ve sensör numaralarının belli olduğunu belirterek adım adım devam istedi. Önceki beşli ortak ölçüm, fiziksel kanal eşleşmeleri ve yerel uyarı çıkış/temizleme kontrolleri korunuyor; aynı testler tekrar başlatılmayacak. Son genel fotoğrafta sensörler zaten kutu tutucularında; söküp yeniden takma talep edilmeyecek.

İlk küçük adım tarif edildi: USB/adaptör çıkarılmışken fiziksel 1 numaralı sensörün VCC/TRIG/ECHO/GND dört kablosunu bağlantılarını sökmeden takip edip sensöre yakın bölümde tek gevşek demette toplamak, küçük bantla tutturup demeti 1 diye etiketlemek. Kabloları germemek, tüm sensör kablolarını tek demete karıştırmamak; henüz kartları taşımamak veya kalıcı yapıştırma yapmamak. Sensör ve kutu numaraları değişmeyecek.

Bu kayıt talimat/plan aşamasıdır; güç kesildiği veya demet yapıldığı henüz kullanıcıca doğrulanmadı. Kod, firmware, USB servisi veya fiziksel bağlantıda asistan tarafından değişiklik yapılmadı. Kullanıcının ilk demet için hazır bildirimi bekleniyor. Sonra aynı düzen diğer sensörlerde ve dış kenar güzergâhlarında ilerleyecek; kalıcı elektronik yerleşimi mekanik/geometriyle birlikte netleştirilecek.
