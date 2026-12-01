# BTU yeniden eğitim — 2 Aralık 2026

Model: `btu-mixed-mnv1-192-retrained-v5`.

12,955 eğitim, 3,089 doğrulama ve 3,104 test görüntüsü. Ayrılmış doğrulama/test görüntüleri korunmuştur. Eğitim ve test arasında birebir aynı decoded RGB görüntü bulunmadı; 6 eğitim tekrarı çıkarıldı.

76 eğitim örneğinin etiketleri görsel olarak incelendi. İki belirsiz/uygunsuz diğer örneği karantinaya alındı. Tüm etiketler elle doğrulanmış değildir. Kaynakların görsel ve sahne grupları korundu; bu fiziksel nesne bağımsızlığını garanti etmez.

Mimari: v1; alpha: 1.0; giriş: 192×192 RGB; başlık gizli katmanı: 256 ReLU6 birim; etiket yumuşatma: 0.05; CosineDecay öğrenme takvimi. Sınıf ağırlıkları (üs=0.35), yatay çevirme, dönüş/ölçek değişimi, kontrast/aydınlık, RGB kazanç ve yatay renk geçişleri yalnız eğitimde uygulandı. Son 65 katmana kadar ince ayar; BatchNorm sabit. En iyi sürüm doğrulama kaybıyla seçildi.

| Değerlendirme | Eski INT8 doğruluk | Yeni INT8 doğruluk | Eski makro F1 | Yeni makro F1 |
|---|---:|---:|---:|---:|
| validation | 81.32% | 91.58% | 0.795 | 0.903 |
| test | 80.54% | 90.01% | 0.788 | 0.889 |

| Sınıf | Yeni test precision | Recall | F1 |
|---|---:|---:|---:|
| glass | 0.856 | 0.845 | 0.850 |
| metal | 0.850 | 0.883 | 0.866 |
| plastic | 0.920 | 0.918 | 0.919 |
| paper | 0.900 | 0.903 | 0.901 |
| other | 0.917 | 0.902 | 0.910 |

0,80 eşikte kapsam 76.13%; kabul edilenlerde doğruluk 97.42%. Float32–INT8 argmax uyumu: 95.68%. Model skoru garantili olasılık değildir; eşik hâlâ geçicidir.

| Kamera tanı denemesi | Eski sınıf / skor | Yeni sınıf / skor |
|---|---|---|
| model_plastic_trial.jpg | plastic / 92.58% | plastic / 94.14% |
| model_plastic_clean_trial.jpg | plastic / 70.70% | plastic / 89.45% |
| model_plastic_full_trial.jpg | plastic / 67.58% | plastic / 87.50% |
| model_plastic_retry.jpg | plastic / 82.03% | plastic / 71.48% |

Kamera görüntüleri aynı şişenin daha önce görülen dört karesidir. Eğitime katılmadı; bağımsız kamera doğruluğu ölçümü değildir. Gerçek hazne içi kamera/LED doğrulaması ayrıca yapılacaktır.

## Kullanım kararı

Yeni model PC fotoğraf ve kamera çıkarımına alındı; önceki v4 modeli ayrı yedek klasöründe korunuyor.

INT8 boyutu: 3,781,600 bayt (3,492,549 parametre). Operatörler: CONV_2D, DEPTHWISE_CONV_2D, FULLY_CONNECTED, MEAN, SOFTMAX.

Bu model PC üzerinde yüksek doğruluklu INT8 TFLite çıkarımı içindir (~3.7 MB); ESP32-CAM kartı USB üzerinden görüntü aktarır ve sınıflandırma bilgisayarda çalışır. Cihaz içi TinyML doğrulaması yapılmamıştır.

Etiket ve veri audit kaydı: ml/retraining_audit.json. Kaynak lisansları DATA_ATTRIBUTIONS.txt ve LICENSE_TrashNet.txt içinde. Test sonuçları model seçimi ölçütü değildir; seçim doğrulama INT8 doğruluk, makro F1 ve plastik F1 üzerinden yapıldı.
