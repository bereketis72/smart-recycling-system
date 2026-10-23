# Kamera geldiğinde veri toplama protokolü

Amaç: internet fotoğraflarıyla hazırlanan modeli kendi haznemizin görüntülerinde ölçmek.

1. Önce kamerayı ve hazne ışığını sabitle. Normal çalışma sırasında görülecek arka planı kullan. Her çekimde tek nesne bulunsun; çok nesneli görüntüler ayrı hata senaryosudur.
2. Her fiziksel nesneye bir kimlik ver: örneğin `plastic-001`. Aynı şişenin tüm açıları ve tekrarları aynı kimlikte kalır. Oturum kimliğine gün ve ışık koşulunu ekle.
3. Cam, metal, plastik, kağıt ve diğer için farklı fiziksel nesneler seç. İlk denemede sınıf başına 20 farklı nesne ve nesne başına 10 farklı açı/konum başlangıç hedefidir; başarı garantisi değildir. Ezilmiş, kirli ve kısmen görünen nesneleri de kaydet.
4. Fotoğrafları `data/camera/raw/<sinif>/<nesne_id>/` içine koy. Orijinal görüntüyü koru; model ön işleme sırasında RGB 96×96 boyutuna çevrilir. Eğitim ve cihaz aynı yeniden boyutlandırma yöntemini kullanmalı.
5. Nesne kimliklerini eğitim/doğrulama/test için yaklaşık %70/%15/%15 ayır. Aynı nesne hiçbir zaman iki bölüme girmesin. Testi ayrıca farklı bir çekim oturumunda toplamak arka plan ve ışık bağımlılığını ölçmeye yardımcı olur.
6. Boş hazne, el, bilinmeyen nesne, birden çok nesne, karanlık görüntü ve hareket bulanıklığını ayrı güvenlik testine koy. Bunları otomatik olarak `other` diye etiketleme; `other` mevcut bir malzeme sınıfıdır.
7. Test sonuçlarında her sınıf için precision, recall ve karışıklık tablosu; 0,80 eşiğinde kabul kapsamı ve kabul edilenlerin doğruluğunu ayrı kaydet. Eşiği yalnız doğrulama bölümünden ayarla, test bölümünden ayarlama.
8. ESP32 üzerinde ayrıca model belleği, tensor arena, tek kare süresi, kamera ile birlikte çalışma ve güç kararlılığını ölç. Bilgisayardaki süre cihaz süresi sayılmaz.

Pil ve diğer tehlikeli atıkları prototipin normal girişine koyma. Bu nesneler mevcut sınıflandırma kapsamı dışında tutulmuştur.

Etiket kaydı için alanlar: `image_path,category,object_id,session_id,split,lighting,notes`. Fotoğrafta sınıfın belirsiz olduğu örnekler eğitimden önce ayrı inceleme listesine alınmalı.
