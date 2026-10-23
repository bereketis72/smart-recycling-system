# Sensör montaj takibi — 16 Ekim 2026

Fiziksel etiketler kullanıcının verdiği numaralardır. Kullanıcı bildirimi, görsel kontrol ve elektriksel/işlevsel doğrulama ayrı tutulur.

| Fiziksel sensör | Yer | Bildirilen / doğrulanan durum | Açık adım |
|---|---|---|---|
| 1 | Birinci kutu | Tekli temel ölçüm, ortak devrede kanal1 eşleşmesi ve 3,8 cm uyarı/temizleme görsel doğrulandı | Nihai kablo boyu/montaj, gerçek atık ve uzun süreli kabul |
| 2 | İkinci kutu | Boş cetvel yaklaşık24 cm; ortak devrede kanal2 eşleşmesi ve 3,4 cm uyarı/temizleme görsel doğrulandı | Nihai kablo boyu/montaj, gerçek atık ve uzun süreli kabul |
| 3 | Üçüncü kutu | Boş cetvel24,5 cm; ortak devrede kanal3 eşleşmesi ve 3,9 cm uyarı/temizleme görsel doğrulandı | Nihai kablo boyu/montaj, gerçek atık ve uzun süreli kabul |
| 4 | Dördüncü kutu | Boş cetvel24 cm; ortak devrede kanal4 eşleşmesi ve 3,8 cm uyarı/temizleme görsel doğrulandı; eski2 cm okumama kaydı korunur | Nihai kablo boyu/montaj, gerçek atık ve uzun süreli kabul |
| 5 | Beşinci kutu | Ortak devrede kanal5 eşleşmesi ve 3,2 cm uyarı, son hedef kaldırılınca temizleme görsel/API doğrulandı | Nihai kablo boyu/montaj, gerçek atık ve uzun süreli kabul |
| 6 | Giriş | Giriş için ayrıldı | Giriş mekanizmasına uygun konum ve kablolama |

## Son işlem

**Son genel fotoğraf:** Beş sensör kutu kenarlarındaki metal tutucularda ve ortak ESP32/breadboard devresine bağlı görülüyor. Kullanıcı sensör yerlerinin zaten hazır olduğunu belirtti. Tekrar sök/tak veya tüm kabloları uzat gereği varsayılmayacak. Elektronik kartlar merkezde açıkta ve kablolar atık geçişine yakın; kalıcı elektronik muhafaza/kablo düzeni ve giriş-yönlendirme mekanizması henüz tamamlanmadı. Fotoğraftaki kutu dizilimi nihai mekanik tasarım kabulü değildir. Aşağıdaki eski “tek sensör fotoğrafı” kaydı daha önceki aşamaya aittir.

Ortak bağlantı hazırlığı için kullanıcı mevcut devrenin fotoğrafını gönderdi: bir HC-SR04, ESP32, büyük breadboard ve iki dirençli tek sensör düzeni görülüyor. USB kablosu kartta takılı; beslemenin kesildiği fotoğrafla doğrulanmadı. Fotoğraf açısı ve kablo örtüşmeleri tüm delik/pinleri kesin doğrulamaya yetmedi; bağlantı onayı verilmedi. Önce USB ve adaptörün çıkarılması, ardından beş kutu için mevcut çift dışında dört adet 1 kΩ ve dört adet 2 kΩ direnç olup olmadığının netleşmesi gerekiyor. Giriş sensörü de eklenirse toplam altı ayrı bölücü gerekir. Aynı ECHO bölücüsü birden çok sensörde ortak kullanılmayacak; mevcut tek sensör firmware'i çoklu okumaya geçirilmiş sayılmıyor. Ham kullanıcı fotoğrafı proje sürümüne eklenmedi.

Son görsel doğrulama: dördüncü sensör 3,4 cm'de %85,8 ve kırmızı uyarı verdi; hedef kaldırılınca 24,6 cm/%0/uyarısız döndü. Yerel tek sensör alarm çıkış/temizleme kontrolü tamam. Sırada beşinci sensörün kısa kutu kontrolü var; ortak kablolama ve nihai sistem kabulü henüz yok. [Rapor](DOLULUK_KURALI_2026_10_16.md).

İkinci kutu güncellemesi: kullanıcı boş mesafeyi yaklaşık 24 cm bildirdi. 12 cm sert hedef kontrolünde altı saniyede 12 geçerli örnek, 11,4–12,7 cm, ortanca 11,75 cm, bu pencerede kayıp yok. Temel ölçüm kontrolü kayıtlı; nihai doluluk kalibrasyonu açık. Sırada güç kesilerek üçüncü kutu montajı var. [Kayıt](IKINCI_KUTU_OLCUMU_2026_10_16.md).

Güncelleme: Kullanıcının isteğiyle ikinci kutunun ölçümü önceye alındı. Bağlantı sonrası “hazır” yanıtıyla canlı ekrandan 13 geçerli okuma (23,9–24,7 cm, ortanca 24,3 cm), sıfır kayıp alındı. Cetvel mesafesi henüz doğrulanmadı; üçüncü kutuya geçiş ertelendi. [Ölçüm kaydı](IKINCI_KUTU_OLCUMU_2026_10_16.md).

- Kullanıcı ikinci kutunun hazır olduğunu bildirdi. Bu, önceki geçici sensör yerleştirme adımının kullanıcı bildirimi olarak kaydedildi; elektrik bağlantısı, sensör okuması veya doluluk eşiği doğrulaması değildir.
- Kod veya fiziksel kablo değişikliği yapılmadı; USB'den yeni ölçüm alınmadı.
- Sonraki somut adım: güç bağlantıları çıkarılmışken **3 numaralı sensörü üçüncü kutunun üst kenarının ortasına, iki metal göz tabana bakacak şekilde geçici yerleştirmek**. Kablolama montajların ardından ortak planla yapılacak.
