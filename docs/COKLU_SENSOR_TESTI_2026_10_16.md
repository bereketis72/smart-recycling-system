# Beş sensörün ortak devre testi — 16 Ekim 2026

## Güncel sonuç: kısa ortak devre işlev kontrolü tamam

### Son genel fotoğraf ve montaj düzeltmesi

Kullanıcı sensör yerlerinin zaten tamam olduğunu belirterek genel fiziksel fotoğraf gönderdi. Beş HC-SR04'ün kutu kenarlarındaki metal tutucularda ve aynı ESP32/büyük breadboard'a jumperlarla bağlı olduğu görüldü. Dolayısıyla önceki “sensörleri kutularına geri tak/kablo boyunu ölç” adımı mevcut durum bilinmeden önerilmişti; yeniden sensör montajı veya tüm kabloları uzatma gerekli diye varsayılmayacak. Mevcut yerleşimde kabloların bağlantıya ulaştığı görülüyor; ileride elektronik muhafaza konumu değişirse yalnız gereken hatların boyu ele alınacak.

Fotoğrafta ESP32/breadboard merkezde kutu kenarlarına dayalı ve kablolar açıkta/geçiş alanlarında. Bu, çalışan ölçüm prototipidir; kalıcı elektronik muhafaza, düzenli sabit kablo güzergâhı ve atık giriş/yönlendirme mekanizması tamamlandı sonucu çıkarılmaz. Kutuların bu fotoğraftaki dizilimi için nihai otomatik ayırma geometrisi onayı verilmedi. Kablo/delik/pinler fotoğrafta örtüşüyor; her bağlantı görsel tek tek onaylanmadı. Bu yanıtta yeniden seri test veya fiziksel değişiklik yapılmadı. Fotoğraf sürüme eklenmedi.

Son hedefin tamamen kaldırılması isteğine kullanıcı “hazır kontrol et” ve ekran görüntüsüyle yanıt verdi. Görüntüde beş sensörün tamamı %0 ve uyarısız; mesafeler fiziksel 1..5 için 24,6/24,6/24,3/24,5/24,2 cm. Böylece çoklu devrede son kanal 5'in de uyarısının temizlenmesi görsel doğrulandı.

Aynı yanıtta tek canlı `/state` kontrolü COM8 bağlı/çoklu mod; son mesafeler 25,1/24,6/24,8/24,5/24,2 cm, hepsi geçerli, %0, warning=false, yaşlar 0,09–0,41 saniye. Kullanıcı görüntüsü ile API farklı anlara aittir. API sayımları 2774/2774/2775/2774/2774, birikimli zaman aşımı 40/83/2/33/26 idi; bu sayılar hedef taşıma ve önceki konumları da kapsar. Bu kontrol için yeni zaman penceresi veya kayıpsız çalışma iddiası yapılmadı. Kayıt aynı `live_20261016_200956_019766.jsonl`; fotoğraf sürüme eklenmedi.

Tamamlanan kapsam: beş sensörün ortak devrede okunması, fiziksel 1–5 etiketlerinin ekrana doğru eşleşmesi, tek tek yakın hedefte yalnız ilgili kanalda yerel uyarı ve hedef kaldırılınca temizlenme. Test tekrarına gerek yok. Nihai kutu konumuna kablo uzatma/sabitleme, giriş sensörü, gerçek atıklarla/uzun süreli montaj kabulü, tam kontrol firmware'i, motorlar ve telefon bildirimi tamamlanmadı. Ortak devre görsel delik kontrolü yapılmış sayılmaz. Sıradaki fiziksel iş mevcut bağlantıları ve numaraları koruyarak kutulardaki nihai yerleşim için kablo boyunu hazırlamak; bağlantı değişikliği güç kesikken yapılacak.

## Değişiklik

Kullanıcı ortak tabloyla bağlantıların ardından USB'yi bağladığını bildirdi. İlk API kontrolünde COM8 bağlıydı; eski tek sensör testi 13/34 pinlerinden yankı alamıyordu. Ortak kablolamanın yeni fotoğrafı gelmedi; elektriksel/fiziksel delik kontrolü görsel doğrulanmış değil.

`firmware/src/multi_sensor_test.cpp` ve PlatformIO `multi_sensor_test` ortamı eklendi. Fiziksel numaralara göre 1..5 kanalları TRIG14/18/19/21/22, ECHO35/36/39/32/33. Giriş13/34 ayrılmış ve bu testte kullanılmıyor. Sensörler sırayla tetikleniyor; en çok 30 ms yankı bekleme ardından 80 ms sessizlik. Servo, ağ, kamera veya yönlendirme kodu çalıştırılmıyor.

Canlı ekran beş kanalın `BIN n ...` satırlarını ayrıştırıyor. Her kanala bağımsız son ölçüm, üçlü uyarı ve kayıp sayacı; `/state` içinde `mode=multi`, `bins` listesi. Bir kanaldaki kayıp, başka kanalın yüzde/uyarısını etkilemiyor. Eski/verisiz kanal bilinmiyor; tüm devre kopunca eski değer gösterilmiyor. Arayüz beş ayrı kart gösteriyor; eski tek sensör istatistikleri çoklu modda gizleniyor. Bu aşamada telefon bildirimi yok.

## Doğrulama

- Beşli ayrıştırıcı ve ortak kural için 5 birim testi geçti: bağımsız uyarı, kayıp/eski veri/kopma, bilinmeyen kanal, deneme sıfırlama ve eşik sınırları. Python sözdizimi kontrolü geçti.
- İlk derleme gereksiz ortak ArduinoJson bağımlılığını indirmeyi bekledi; motorsuz test bu kütüphaneyi kullanmadığından ortam bağımlılığı boşaltıldı. Sonraki sandbox derleyici çalıştırma engeli izinli derlemeyle aşıldı. Son derleme başarılı: RAM 21.464 bayt, program 270.053 bayt.
- Yalnız süreç kimliği/komut satırı doğrulanan sensör ekranı durduruldu; COM8'e aynı anda ikinci okuyucu açılmadı. Firmware yüklemesi başarılı, flash hash doğrulandı, cihaz yeniden başladı. Sonra güncel ekran tekrar başlatıldı.
- Gerçek `/state` kontrolü: COM8 bağlı, çoklu mod. İlk kısa pencerede kanal1 13 yanıt/24,6 cm; kanal2 13/24,2; kanal3 14/24,8; kanal4 13/25,2; kanal5 13/25,3. Beşinin de zaman aşımı sıfır, yaşı 0,05–0,38 saniye; yüzde 0, uyarı false. Bu sayılar başlangıç kontrolüdür; uzun süreli kararlılık veya bağımsız fiziksel kimlik testi değildir.
- Ham kayıt: `data/sensor_trials/live_20261016_200956_019766.jsonl`. Kullanıcı fotoğrafları sürüme eklenmedi. Tarayıcının görsel düzeni henüz kullanıcı ekranıyla doğrulanmadı; sayfa yenilenmeli.

## Kalan kabul

### Fiziksel 5 numaralı hedef — kullanıcı ekranı

Hedefin yalnız fiziksel 5'e taşınması isteğine kullanıcı “hazır” ve ekran görüntüsüyle yanıt verdi. COM8 bağlı; sensör 5 **3,2 cm / %86,7 / Kutu dolmak üzere**. Sensör 1/2/3/4 sırasıyla 24,2/24,6/24,8/24,1 cm, %0 ve uyarısız. Fiziksel 5–ekran 5 eşleşmesi ve 4'ün uyarısının temizlenmesi görsel doğrulandı. Ayrı API penceresi alınmadı; kayıp sayısı, kesin geçiş süresi veya cetvel hassasiyeti bu görüntüden çıkarılmadı. Ham fotoğraf sürüme eklenmedi.

Ortak devrede beş fiziksel etiketin ekran 1–5 ile eşleşmesi ve her hedef konumunda yalnız ilgili kartın uyarı vermesi kısa kullanıcı ekranlarıyla tamamlandı. Kanallar 1–4'ün hedef kaldırılınca temizlenmesi sonraki hedef görüntülerinde görüldü. Son kalan adım kartonun 5'ten tamamen kaldırılıp bütün kartların %0/uyarısız dönmesini kontrol etmek. Bu sonuçlar uzun süreli çalışma, nihai kutu montajı, her geometride çapraz yankı yokluğu veya telefon/tam sistem kabulü değildir. Önceki açık kabul maddeleri tarihsel sırayı korur.

### Fiziksel 4 numaralı hedef — kullanıcı ekranı

Hedefin yalnız fiziksel4'e taşınması isteğine kullanıcı “hazır” ve ekran görüntüsüyle yanıt verdi. COM8 bağlı; sensör4 **3,8 cm / %84,2 / Kutu dolmak üzere**. Sensör1/2/3/5 sırasıyla24,7/24,6/24,8/25,9 cm, %0 ve uyarısız. Böylece fiziksel4–ekran4 eşleşmesi ve3'ün uyarısının temizlenmesi görsel doğrulandı. Ayrı API penceresi alınmadı; kayıp sayısı, geçiş süresi veya kesin cetvel mesafesi görüntüden çıkarılmadı. Ham fotoğraf sürüme eklenmedi.

Son numara eşleşme adımı: karton4'ten kaldırılıp yalnız fiziksel5 önüne yaklaşık3,5 cm'ye taşınacak;5 eşleşmesi ve4'ün temizlenmesi kontrol edilecek. Ardından hedef kaldırılarak5'in çoklu modda temizlenmesi açık. Bu kısa kontroller nihai kutu montajı, telefon bildirimi veya tam sistem kabulü değildir.

### Fiziksel 3 numaralı hedef — kullanıcı ekranı

Kartonun yalnız fiziksel3'e taşınması isteğinin ardından kullanıcı ekran görüntüsü gönderdi. COM8 bağlı; sensör3 **3,9 cm / %83,8 / Kutu dolmak üzere**. Sensör1/2/4/5 sırasıyla 24,6/24,2/24,3/24,5 cm, %0 ve uyarısız. Fiziksel3–ekran3 eşleşmesi ve2'nin uyarısının temizlenmesi görsel doğrulandı. Ayrı API penceresi yok; kayıp sayısı, süre veya hedefin kesin cetvel mesafesi bu görüntüden çıkarılmadı. Ham fotoğraf sürüme eklenmedi.

Sıradaki adım aynı hedefi3'ten kaldırıp yalnız fiziksel4'e taşımak; yeni devrede4 eşleşmesi ve3'ün temizlenmesi kontrol edilecek. Fiziksel4/5'in ortak devre eşleşmeleri açık. Aşağıdaki önceki adımlar tarihsel sırayı korur.

### Fiziksel 2 numaralı hedef — kullanıcı ekranı

Kartonun1'den kaldırılıp yalnız fiziksel2'ye taşınması isteğine kullanıcı “hazır” ve ekran görüntüsüyle yanıt verdi. Görüntüde COM8 bağlı; sensör2 **3,4 cm / %85,8 / Kutu dolmak üzere**, sensör1 **24,7 cm / %0 / Uyarı yok**. Sensör3/4/5 sırasıyla24,8/24,8/24,5 cm, %0 ve uyarısız. Fiziksel2–ekran2 eşleşmesi ve çoklu devrede1'in uyarısının temizlenmesi kullanıcı ekranıyla doğrulandı. Ayrı API örnek penceresi alınmadı; kayıp sayısı, kesin geçiş süresi veya cetvel hassasiyeti bu görüntüden çıkarılmadı. Ham ekran fotoğrafı sürüme eklenmedi.

Sıradaki yeni kabul yalnız fiziksel3'e hedef taşınmasıyla ekran3 eşleşmesi ve2'nin temizlenmesidir. Fiziksel3..5'in yeni ortak devre eşleşmeleri hâlâ açık; önceki tekli testlerle tamamlandı sayılmaz. Aşağıdaki önceki adımlar tarihsel sırayı korur.

### Fiziksel 1 numaralı hedef — ekran ve canlı API

Kullanıcı yalnız fiziksel 1 numaralı sensöre hedef koyma isteğine “hazır” yanıtıyla beşli ekran görüntüsü gönderdi. Görüntüde sensör1 **3,8 cm / %84,2 / Kutu dolmak üzere**; sensör2..5 24,2/24,8/24,9/24,9 cm, %0 ve uyarısız. Yeni beş kartlı düzen kullanıcı ekranıyla görsel doğrulandı. Hedefin tam cetvel mesafesi görüntüden çıkarılmadı.

Ardından beş saniyelik canlı `/state` fark kontrolünde kanallar 1..5 sırasıyla 12/13/13/12/12 yeni yanıt verdi, hepsinde yeni zaman aşımı sıfır. Son ölçümler 3,8/24,3/24,4/24,4/24,9 cm; yalnız kanal1 uyarı true (%84,2), diğerleri false (%0). Yaşlar 0,05–0,38 saniye. Bu kısa konumda fiziksel1–ekran1 eşleşmesi ve diğer kanallarda yanlış uyarı oluşmaması doğrulandı; her geometride çapraz yankı yok sonucu çıkarılmadı. Ham kayıt aynı JSONL dosyasında; ekran fotoğrafı sürüme eklenmedi.

Sıradaki yeni soru fiziksel2–ekran2 eşleşmesi: aynı karton 1'den kaldırılıp yalnız fiziksel2 önünde yaklaşık 3,5 cm'de tutulacak. Bu yeni devrede kanal eşleşme kontrolüdür; tekli kalibrasyon tekrarı değildir. 2..5 eşleşmeleri ve çoklu modda 1 uyarısının temizlenmesi henüz doğrulanmadı. Aşağıdaki önceki kabul listesi bu son kanıtla kısmen ilerledi.

Yeni çoklu devrede fiziksel sensör–ekran kanal eşleşmesi ve çapraz yankı henüz hedefle doğrulanmadı. Sıradaki kısa adım: yalnız fiziksel 1 numaralı sensörün önüne yaklaşık 3,5 cm'de düz sert hedef koyup sadece 1. kartın uyarı verdiğini ve diğerlerinin etkilenmediğini görmek. Kullanıcı numaraları kategori/atık türleriyle eşleştirilmedi. Sensörlerin kutularda nihai yerleşimi, kablo uzatma, giriş sensörü, tam kontrol firmware'i, motorlu mekanizma ve telefon entegrasyonu açık. `CALIBRATION_CONFIRMED=false` korundu; tam sistem tamamlandı denmez.
