# Dördüncü kutu — 16 Ekim 2026

## Boş kutuya dönüş kontrolü

Kartonun kaldırılması isteğine kullanıcı “hazır” dedi. Altı saniyelik canlı `/state` kontrolünde sayım 4108'den 4120'ye çıktı: 12 yeni geçerli yanıt; 11 örnek 24,7 cm, bir örnek 25,2 cm. Aralık 24,7–25,2 cm, ortanca 24,7 cm; sıfır yeni zaman aşımı/geçersiz yanıt, son örnek yaşı 0,39 saniye. Aynı JSONL dosyasında kayıtlı. Bu, kullanıcının istediği 4 cm hedef (ham 4,1 cm) ve boş kutu (ham ortanca 24,7 cm) kontrol çiftinin ikinci aşamasıdır.

Kullanıcının ortak boş referans kararı 24 cm olarak korunuyor. Bu referansla doluluk yüzdesi 0–100 aralığına sınırlandırılmalıdır; 24,7 cm boş okuması negatif doluluk olarak gösterilmemelidir. İki kontrol farklı farklar verdiğinden otomatik sabit ofset çıkarılmadı. Tekrarlı fiziksel ayar istenmedi. Sonraki yazılım işi ortak 24 cm referansı ve art arda geçerli ölçümlerle <=4 cm uyarı kuralını uygulamak; etkin alarm ve kullanıcı bildirimi henüz uygulanmış/doğrulanmış değildir. 4 cm hedefin ham 4,1 cm sonucu kesin <=4 cm koşulunu sağlamadığından eşik kabulü ayrıca açık tutulur.

## Güncel karar ve 4 cm kontrolü

Kullanıcı ortak **24 cm boş referans**, **4 cm veya altında kalan boşlukta uyarı** kuralını kabul etti. Kural yaklaşık %83,3 yüksekliğe dayalı doluluğa karşılık gelir; her kutunun güncel ölçümü/uyarı durumu ayrı izlenecek. Art arda geçerli okumalarla doğrulama konuşuldu, sayısı henüz uygulanmadı; okuma kaybı dolu sayılmayacak. Bu karar henüz etkin alarm koduna uygulanmadı.

Kullanıcı kabloları dördüncü sensörde tutmayı ve önce 4 cm, sonra boş 24 cm kontrolünü istedi. Beşinci kutuya geçiş ertelendi. 4 cm hedef isteğine “ayarlandı” yanıtı sonrası `/state` altı saniyelik kontrolünde sayım 3914'ten 3926'ya çıktı: **12 yeni yanıtın tamamı 4,1 cm**, sıfır yeni zaman aşımı/geçersiz yanıt; son örnek yaşı 0,48 saniye. Kullanıcı hedefi 4 cm olarak ayarladı; yeni fotoğraf yok. Ham kayıt aşağıdaki aynı JSONL dosyasında. Ham veriye düzeltme uygulanmadı. Kesin `<=4,0 cm` koşulu bu 4,1 cm örneklerinde tetiklenmez; alarmın çalıştığı iddia edilmedi ve eşik sessizce genişletilmedi.

Sıradaki adım: karton tamamen kaldırılıp kablo/sensör konumu korunarak boş kutu okuması almak; kullanıcı hazır bildirimi beklenecek. Bu yeni boş kontrol, kullanıcının istediği iki uçlu ayarın ikinci aşamasıdır.

Kullanıcı dördüncü kutuyu hazır bildirdi ve üçüncü sensörün dört kablosunu dördüncüye pin yazılarına göre taşıma isteğinden sonra “bağladım” dedi. Yeni fotoğraf yok; fiziksel kimlik kullanıcı bildirimiyle 4 olarak takip ediliyor. Mevcut tek sensör testi TRIG13/ECHO34 ve ECHO için 1 kΩ/2 kΩ bölücüyle korunuyor.

Boş kutu için canlı `/state` kontrolünde altı saniyede sayım 1643'ten 1655'e çıktı. Yeni 12 yanıtın tamamı geçerli: 24,2–25,2 cm, ortanca 24,7 cm. Bu pencerede sıfır yeni zaman aşımı ve sıfır geçersiz yanıt; son örnek yaşı 0,34 saniye. Ham kayıt `data/sensor_trials/live_20261016_160328_660216.jsonl`. İkinci seri bağlantı açılmadı, yazılım yüklenmedi, motor komutu gönderilmedi.

Dördüncü kutunun cetvelle sensör ön yüzü–taban referansı henüz alınmadı; önceki kutuların cetvel değerleri bu kutuya kopyalanmadı. Sıradaki adım bu referansı kullanıcıdan almak, sonra düz sert hedefle kısa kontrol. Nihai doluluk kalibrasyonu açık.

## Kullanıcı referansı ve yakın hedef

- Kullanıcı dördüncü kutunun boş mesafesini **24 cm** bildirdi ve kutular için ortak 24 cm referans/4 cm kalan boşluk uyarısını sordu. Ortak referans yaklaşımı konuşuldu; kod veya etkin alarm ayarı değiştirilmedi. 24 cm referansta 4 cm boşluk %83,3; %90 için 2,4 cm gerekir.
- Kullanıcı sensörün 2 cm'yi göstermediğini bildirdi. Bu kullanıcı gözlemidir; o konumda ayrı API penceresi alınmadı. İstenen 2,4 cm ile bildirilen 2 cm aynı ölçü sayılmadı. Yakın okuma kaybı dolu/0 cm olarak yorumlanmadı.
- Kullanıcı güncel hedefi **3,4 cm** olarak bildirdi. Altı saniyelik `/state` kontrolünde sayım 2853'ten 2865'e çıktı: 12 yeni geçerli yanıt, sıfır yeni zaman aşımı/geçersiz yanıt. On örnek 3,4 cm, iki örnek 4,3 cm; ortanca 3,4 cm, aralık 3,4–4,3 cm. Son örnek yaşı 0,28 saniye. Ham kayıt aynı JSONL dosyasında.
- Bu kısa sabit hedef denemesinde 3,4 cm algılandı; yaklaşık %85,8 yüksekliğe dayalı doluluğa karşılık gelir. İki 4,3 cm sapması var. Sonuç tüm modüllerde veya gerçek atıklarla güvenilir yakın mesafe/alarm kabulü değildir. %90 eşiği doğrulanmadı; ofset, doluluk eşiği veya CALIBRATION_CONFIRMED değiştirilmedi. Sonraki adım yeni tekrar istemeden beşinci sensörün montaj/temel kontrolüne geçmek; ortak alarm kararı son bütünleşik doğrulamada verilecek.
