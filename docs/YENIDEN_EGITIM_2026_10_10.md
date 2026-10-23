# BTU yeniden eğitim — 10 Ekim 2026

Model: `btu-mixed-mnv1-128-retrained-v4`.

11.477 eğitim, 3.089 doğrulama ve 3.104 test görüntüsü. Ayrılmış doğrulama/test görüntüleri korunmuştur. Eğitim ve test arasında birebir aynı decoded RGB görüntü bulunmadı; altı eğitim tekrarı çıkarıldı.

76 eğitim örneğinin etiketleri görsel olarak incelendi. İki belirsiz/uygunsuz diğer örneği karantinaya alındı. Tüm etiketler elle doğrulanmış değildir. Kaynakların görsel ve sahne grupları korundu; bu fiziksel nesne bağımsızlığını garanti etmez.

Mimari: v1; alpha: 0.5; giriş: 128×128 RGB. Sınıf ağırlıkları, yatay çevirme, dönüş/ölçek değişimi, aydınlık, RGB kazanç ve hafif yatay renk değişimleri yalnız eğitimde uygulandı. Son 60 katmana kadar ince ayar; BatchNorm sabit. En iyi sürüm doğrulama kaybıyla seçildi.

| Değerlendirme | Eski INT8 doğruluk | Yeni INT8 doğruluk | Eski makro F1 | Yeni makro F1 |
|---|---:|---:|---:|---:|
| validation | 64.75% | 81.32% | 0.632 | 0.795 |
| test | 66.40% | 80.54% | 0.645 | 0.788 |

| Sınıf | Yeni test precision | Recall | F1 |
|---|---:|---:|---:|
| glass | 0.725 | 0.775 | 0.749 |
| metal | 0.637 | 0.825 | 0.719 |
| plastic | 0.934 | 0.764 | 0.841 |
| paper | 0.747 | 0.890 | 0.812 |
| other | 0.807 | 0.832 | 0.819 |

0,80 eşikte kapsam 59.38%; kabul edilenlerde doğruluk 93.87%. Model skoru garantili olasılık değildir; eşik hâlâ geçicidir.

| Kamera tanı denemesi | Eski sınıf / skor | Yeni sınıf / skor |
|---|---|---|
| model_plastic_trial.jpg | paper / 42.58% | plastic / 92.58% |
| model_plastic_clean_trial.jpg | paper / 41.80% | plastic / 70.70% |
| model_plastic_full_trial.jpg | paper / 54.69% | plastic / 67.58% |
| model_plastic_retry.jpg | paper / 78.91% | plastic / 82.03% |

Kamera görüntüleri aynı şişenin daha önce görülen dört karesidir. Eğitime katılmadı; bağımsız kamera doğruluğu ölçümü değildir. Renk sorunu sürmektedir.

## Kullanım kararı

Yeni model PC fotoğraf demosuna alındı; eski model ayrı klasörde korunuyor.

INT8 boyutu: 985,312 bayt. Operatörler: CONV_2D, DEPTHWISE_CONV_2D, FULLY_CONNECTED, MEAN, SOFTMAX.

Kamera kartına model yüklenmedi. Mevcut kart USB görüntü yazılımıyla çalışır. Yeni model için firmware giriş boyutu, operatörleri, arena belleği ve hız fiziksel cihazda doğrulanmalıdır. Firmware içindeki önceki model dosyaları ve derleme raporu bu yeni modelin doğrulandığı anlamına gelmez.

Etiket ve veri audit kaydı: ml/retraining_audit.json. Kaynak lisansları DATA_ATTRIBUTIONS.txt ve LICENSE_TrashNet.txt içinde. Test sonuçları model seçimi ölçütü değildir; seçim doğrulama INT8 doğruluk, makro F1 ve plastik F1 üzerinden yapıldı.

## Son kontroller
Veri holdoutlarının değişmediği ve kamera fotoğraflarının eğitime sızmadığı iki otomatik kontrol geçti. Etkin modelin gerçek HTTP fotoğraf sonucunun dışa aktarılan INT8 değerlendirme skorlarıyla eşleşmesi, hatalı fotoğrafın reddi ve simülasyon kilidi doğrulandı. Etkin model dosyalarının tüm SHA256 değerleri doğrulandı. Aynı şişenin dört karesinde plastik en yüksek sınıf olsa da ikisi 0,80 eşiği altında belirsizdir; eşik düşürülmedi.
