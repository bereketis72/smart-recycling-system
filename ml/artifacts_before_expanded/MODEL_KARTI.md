# İlk kamera modeli — 4 Ekim 2026

Bu dosya eğitim çıktılarından üretilmiştir. Model bilgisayarda çalışır; ESP32-CAM üzerinde doğrulanmadı.

Model: `trashnet-mnv1-96-prototype-v1`. Girdi: 96×96 RGB. Çıktı sırası: cam, metal, plastik, kağıt, diğer.

INT8 dosya boyutu: **307,376 bayt** (300.2 KiB). Parametre: 219,829.

## Veri ve ayrım

Kaynak: [TrashNet / Gary Thung ve Mindy Yang](https://github.com/garythung/trashnet). [Resmi veri dağıtımı](https://huggingface.co/datasets/garythung/trashnet), MIT lisansı. Lisans kopyası `data/trashnet/LICENSE.txt` içinde.

2.527 görüntü. Karton → kağıt; trash → diğer. 1.794 eğitim, 359 doğrulama ve 374 değerlendirme görüntüsü. Aynı veya çok benzer görüntü grupları kümeler arasında paylaşılmadı. Fiziksel nesne kimlikleri mevcut olmadığından tamamen farklı nesnelerle test garantisi yok.

Bu açık veri holdout kümesi ilk INT8 küçültme sorununu fark etmekte kullanıldı; sonuçlar geliştirme kıyaslamasıdır. Nihai bağımsız kabul testi gerçek kamerayla daha sonra toplanacak.

## Ölçülen sonuç

Float model doğruluğu: **%71.7**. INT8 model doğruluğu: **%71.7**. Bunlar 374 açık veri görüntüsüne ait sonuçlardır; gerçek kutunun başarı yüzdesi değildir.

INT8 macro-F1: **0.649**. Float/INT8 karar uyumu: %90.1.

| Sınıf | Örnek | Precision | Recall | F1 |
|---|---:|---:|---:|---:|
| Cam | 71 | 0.700 | 0.592 | 0.641 |
| Metal | 58 | 0.569 | 0.707 | 0.631 |
| Plastik | 84 | 0.746 | 0.631 | 0.684 |
| Kağıt | 142 | 0.909 | 0.845 | 0.876 |
| Diğer | 19 | 0.308 | 0.632 | 0.414 |

Başlangıç 0,80 eşiğinde 136/374 görüntü kabul ediliyor (kapsama %36.4). Kabul edilenlerde doğruluk %94.9.
Skor doğruluk olasılığı olarak kalibre edilmedi; 0,80 eşiği mekanik hareket için güvenlik garantisi değildir.

Bu bilgisayarda INT8 model çağrısı ortancası 0.12 ms; p95 0.27 ms. ESP32 süresi değildir; fotoğraf okuma ve yeniden boyutlandırma hariçtir.

## Nasıl denersin?

```powershell
python -m ml.photo_server
```

http://127.0.0.1:8766 adresinde kendi JPG/PNG fotoğrafını seç. Fotoğraf yerel işlenir ve sunucu tarafından kaydedilmez.

Komut satırında:
```powershell
python -m ml.predict "C:\fotograflar\atik.jpg"
```

## Kameraya aktarım

`btu_int8.tflite`: tam INT8 model. `btu_model.h`: C++ byte dizisi. `metadata.json`: girdi/çıktı ölçeği, zero point, sınıflar ve gereken işlemler.

Tüm görüntü RGB olarak 96×96 boyutuna bilinear yöntemle ölçeklenir; kırpılmaz. Önce `pixel/127.5 - 1`, sonra `round(normalized/input_scale + input_zero_point)` ile INT8 giriş hazırlanır. Çıktı `(int8_output-output_zero_point)*output_scale` olarak açılır. Kamerada RGB/BGR sırası ve yeniden boyutlandırma uygulaması altın test görüntüsüyle karşılaştırılacak.

Gereken TFLite işlemleri: CONV_2D, DEPTHWISE_CONV_2D, FULLY_CONNECTED, MEAN, SOFTMAX.
Tensor arena boyutu, kamera + model toplam RAM ihtiyacı ve TFLite Micro işlem/sürüm uyumluluğu cihazda ölçülecek. Model dosyasının küçük olması tek başına karta uyduğu anlamına gelmez.

## Sınırlar ve sonraki adım

- Beyaz fondaki tek nesnelerle çalışıldı; karanlık, karmaşık fon, el ve birden fazla nesne henüz doğrulanmadı.
- Diğer sınıfı yalnız 137 görüntü; bu sınıf bütün tanınmayan nesneleri kapsamaz.
- Kamera geldiğinde her sınıf için farklı nesnelerden kendi fotoğraflarımız toplanacak; nesne bazında ayrılmış eğitim ve bağımsız test yapılacak.
- ESP32-CAM üzerinde bellek, süre ve ardışık çevrim kararlılığı doğrulanmadan motorla otomatik kullanım yapılmayacak.

## Yeniden üretim

```powershell
python ml/prepare_data.py
python ml/train.py --architecture v1 --output ml/artifacts --fine-epochs 12
python ml/make_report.py
```

Eğitim ortamı `ml/requirements-training.txt` içinde. Seed 42. CPU işlemleri platformlar arasında bit düzeyinde aynı sonuç vermeyebilir. Veri SHA256 değerleri ve sabit manifest mevcut. Başlangıç ağırlıkları Keras MobileNet/ImageNet dağıtımından alınmıştır.
Kaynaklar: [TensorFlow MobileNet](https://www.tensorflow.org/api_docs/python/tf/keras/applications/MobileNet), [Google tam sayı nicemleme rehberi](https://developers.google.com/edge/litert/conversion/tensorflow/quantization/post_training_integer_quant).
