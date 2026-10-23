# TinyML ve görüntü veri hazırlığı

Hedef cihaz üzerinde beş sınıf: cam, metal, plastik, kağıt, diğer. İlk model 4 Ekim 2026'da TrashNet ile eğitildi; ayrıntılar `ml/artifacts/MODEL_KARTI.md` içinde. Kontrol simülasyonundaki sınıf ve skor elle girilir; gerçek model fotoğraf demosu ayrı olarak 8766 portunda çalışır.

## Veri toplama

1. Her fiziksel nesneye `object_id` ver. Kamera koşullarına benzer sabit arka plan/ışıkta farklı yönlerden fotoğraf çek.
2. Sınıfı malzemeye göre elle doğrula. Karışık ambalajlar ve `other` için yazılı etiketleme kuralları koy.
3. Aynı nesnenin tüm görüntülerini tek kümeye koy. Başlangıç ayrımı yaklaşık %70 eğitim, %15 doğrulama, %15 test; nesne kimliğiyle gruplanacak.
4. Boş hazne, el, birden çok atık ve kapsam dışı nesneleri ayrı zorluk testinde değerlendir. Model skoru tek başına kapsam dışı nesneleri güvenilir biçimde ayırmayabilir.
5. Telefonla ön veri hazırlanabilir; nihai testte gerçek ESP32-CAM görüntüleri gerekir. Kullanıcı yüzü veya kişisel bilgi içeren fotoğraflar gerekmiyor.

Manifest sütunları: `image_path,object_id,category,split,camera,lighting,notes`. Örnek satırlar `ml/manifest.example.csv` içinde; örnek dosyalar gerçek görüntü değildir.

## Eğitim sırası

Küçük görüntü modeli → sınıf bazında değerlendirme → temsilî görüntülerle INT8 nicemleme → TFLite Micro desteklenen işlemler kontrolü → ESP32-CAM bellek ve süre ölçümü.

İlk aday 96×96 RGB, MobileNet alpha 0,25 ve tam INT8 biçiminde üretildi. Ön işleme eğitim ve cihazda aynı olacak. TensorFlow 2.20.0 ile mevcut ortam kullanıldı; bağımlılıklar `ml/requirements-training.txt` içinde kaydedildi. TinyML'in karta sığdığı doğrulanmadan hazır firmware olarak sunulmayacak.

## Raporlanacak ölçümler

- Ayrı test kümesinde sınıf başına precision/recall/F1, macro-F1 ve karışıklık matrisi.
- Float model ile INT8 model arasındaki başarı farkı.
- Flash/RAM/PSRAM kullanımı, ortanca ve yüksek yüzdelik çıkarım süreleri.
- Kamera + model + iletişim ile art arda çevrimlerde reset/çökme sayısı.
- Düşük skor nedeniyle reddedilen nesneler ve yanlış yönlendirilenler.

Başlangıç skor eşiği 0,80 yalnız geliştirme ayarıdır; doğrulama verisiyle seçilecek. Nihai test kümesi eşik seçmek için kullanılmayacak. Cihaz modeli çalıştıramazsa bilgisayara taşınan analiz açıkça sunucu üzerinde AI diye tanımlanır; internetsiz TinyML hedefi tamamlandı sayılmaz.

Dolma zamanı tahmini için gerçek zaman serisi, boşaltma olayları ve yeterli dolma döngüsü gerekir. Simüle doluluklardan XGBoost eğitip gerçek tahmin başarısı raporlanmayacak.
