# Genişletilmiş veri ile yeni model adayı — 24 Aralık 2026

## Sonuç — eğitim tamamlandı, aday aktif edilmedi

| Ölçüm | v5 INT8 | v7 INT8 | v7 Float32 |
|---|---:|---:|---:|
| Genel test doğruluğu | %90,01 | %88,92 | %90,56 |
| Test makro F1 | 0,889 | 0,877 | 0,895 |
| Mevcut hazne tanı kareleri | 10/12 | 8/12 | 9/12 |
| Dört boş haznede yüksek güvenli yanlış malzeme kabulü | 4/4 | 4/4 | 4/4 |

Hazne sonucu iki fiziksel nesnenin karelerine aittir, beş sınıflı bağımsız saha doğruluğu değildir. Yeni Float32 genel testte biraz daha iyi olsa da hazne sonucunda iyileşme yok. Bu nedenle ne INT8 ne Float32 aday aktif sisteme geçirildi. Yeni model yerelde ve teknik sonuçlar [model kartında](../ml/artifacts_retrained_v7/MODEL_KARTI.md) korunur. Başarı gibi sunulmayan bu başarısız deneme, daha çok genel veri eklemenin tek başına hazne alan farkını çözmediğini gösterir. Sıradaki gerekli iş farklı fiziksel nesnelerle doğru etiketli hazne eğitim verisi ve ayrı, yeni nesnelerle kabul testidir. Canlı çekim yapılabilirliği için kullanıcı yanıtı bekleniyor.

Aşağıdaki bölümler geliştirme sırasında tutulan yöntem ve ara durum kayıtlarıdır. Başlangıçtaki “eğitim sürüyor” ifadeleri sonucun yerine geçmez.

Çalışma sırasında `ml/artifacts` altında v6 dosyalarının tekrar oluştuğu görüldü. Bu görev onları geri yüklemedi veya silmedi. v7 karşılaştırmaları açık aday yolu kullanılarak yapıldı; varsayılan dizin veya çalışma alanındaki ayrı deneysel hazne motoru karşılaştırmaya dahil edilmedi. Canlı hizmetin hangi modeli tuttuğu bu dosya okumasıyla doğrulanmış sayılmaz.

## Kullanıcı isteği ve kapsam

Mevcut model yedeklenip aktif dağıtım kaldırıldıktan sonra kullanıcı daha çok veriyle modeli yeniden eğitmemizi istedi. Kullanıcı kırmızı kapaklı su şişesinin plastik, ezilmiş içecek kutusunun metal olduğunu doğruladı. Yeni eğitim ayrı `ml/artifacts_retrained_v7` dizininde yürütülür; motor komutu veya kamera kartı yüklemesi yoktur.

## Veri

- Eski eğitim: 12.955 görüntü. Genişletilmiş eğitim: **15.458** görüntü, net **2.503 ek örnek**.
- Eski 3.089 doğrulama ve 3.104 test görüntüsü/grubu değişmeden korunur.
- Mevcut kaynak havuzundaki kullanılmamış, ayrılmış gruplarla çakışmayan örnekler yalnız eğitime eklenir.
- Yeni kaynak: João Alves, [Recyclable Waste Image Dataset](https://data.mendeley.com/datasets/h5pxbsdz4m/1), DOI `10.17632/h5pxbsdz4m.1`, sürüm 1, CC BY 4.0. Yayıncı açıklaması 1.000 görüntü der; gerçek dosya API envanterinde 989 dosya görüldü. İndirme örneklemesindeki 27 kare görsel olarak incelendi. İki birebir tekrar çıkarıldıktan sonra 25'i bu eğitim listesine eklendi. Kaynağın tamamının eğitime katıldığı iddia edilmez. Tam envanter indirmesi daha sonra sınırlanarak durduruldu; yerelde bulunan ek dosyalar bu eğitim manifestine otomatik katılmadı.
- Plastik klasöründeki bazı dosyaların adı yanlışlıkla `Cardboard` içerir; incelenen görüntülerin kendisi plastik nesnelerdir. Dosya adı etiketi olarak kullanılmadı. Tüm yayıncı etiketlerinin insan tarafından doğrulandığı iddia edilmez.
- RGB tekrar kontrolü ve mevcut benzerlik/sahne grupları korunur. Bu kontroller tüm fiziksel nesnelerin benzersizliğini garanti etmez.
- Bu ilk yeniden eğitimde kamera deneme kareleri eğitime/doğrulamaya eklenmez. Eski modelin tahminleri gerçek etiket gibi kullanılmaz. Kullanıcının doğruladığı iki fiziksel nesne grubunun kareleri ayrı bir tanı karşılaştırmasıdır; beş sınıfın bağımsız saha testi değildir.

## Yöntem

ImageNet ön eğitimli MobileNetV1, 192×192 RGB. Önceki v5/v6 proje ağırlıklarından başlanmaz. Başlık en çok 24 dönem, ardından son 65 katmanda en çok 8 dönem ince ayar; BatchNorm sabit. Yalnız eğitimde tam dönüş aralığına kadar rotasyon (`0.5`), `0.08` öteleme, ışık/renk artırma ve sınıf ağırlığı üssü `0.7` uygulanır. Erken durdurma ve sürüm seçimi doğrulama kaybına dayanır. INT8 dönüşüm sonrasında sabit test grubunda ölçüm yapılır.

```powershell
python -m ml.collect_alves --per-folder 3
python -m ml.prepare_v7 --extra-reviewed data/training_v7/reviewed_new_source.csv
python -m ml.train --manifest data/training_v7/manifest.csv --output ml/artifacts_retrained_v7 --model-version btu-mixed-mnv1-192-expanded-v7 --camera-augmentation --feature-passes 2 --head-epochs 24 --fine-epochs 8 --fine-layers 65 --weight-power 0.7 --rotation-factor 0.5 --translation-factor 0.08
python -m scripts.evaluate_hopper_candidate --candidate ml/artifacts_retrained_v7
```

İncelenmiş ek kaynak listesi, eğitim manifesti, ayrıntılı dosya audit'i ve ham kamera karşılaştırmaları `data/` altında yerelde kalır. `--extra-reviewed` CSV'si `image_path,target_class,split_group,source` kolonlarını içerir. Yalnız dosya indirmek bu listeye kabul anlamına gelmez.

## Doğrulama ve mevcut durum

### İlk ince ayar denemesinde gerileme ve devam kontrol noktası

İlk 24 dönem başlık eğitiminde doğrulama doğruluğu `%91,97`, kayıp `0,4937` oldu. İlk ince ayar ayarı (`65` katman, öğrenme hızı `1,5e-4`, dönüş faktörü `0.5`) ilk iki dönemde `%76,08 / %77,31` doğrulama doğruluğuna geriledi (`0,8912 / 0,7915` kayıp). Bu deneme durduruldu; kaydı silinmedi. Başarısız denemenin kaydı `data/training_v7/train_initial_fine_stopped.log`, değişmemiş iyi başlık kontrol noktası `data/training_v7/initial_head.keras` olarak korundu.

Test grubuna bakmadan, doğrulamadaki bu gerileme nedeniyle aynı yeni deneyin kendi kontrol noktasından daha düşük öğrenme hızıyla devam edildi. Eski v5/v6 ağırlıkları yüklenmedi:

```powershell
python -m ml.train --manifest data/training_v7/manifest.csv --output ml/artifacts_retrained_v7 --model-version btu-mixed-mnv1-192-expanded-v7 --resume-head data/training_v7/initial_head.keras --camera-augmentation --fine-epochs 4 --fine-layers 35 --fine-learning-rate 0.00003 --weight-power 0.7 --rotation-factor 0.15 --translation-factor 0.04
```

Devam koşusunun `training_seconds` değeri ilk başlık koşusunun süresini içermez. `resume_head` kullanıldığında başlık eğitimi atlanır; çıktıdaki boş başlık geçmişi bunun göstergesidir. Sonuçlar tamamlandıktan sonra raporlanacaktır.

### Ayrı kamera deneme ekranı

Kamera hizmetine `--artifacts` seçeneği eklendi; aday model varsayılan aktif modele kopyalanmadan ayrı bir portta seçilebilir. Örneğin `python -m scripts.start_camera_panel --port 8893 --artifacts ml/artifacts_retrained_v7 ...` yalnız kamera/tanıma hizmetini açar; tüm akış portu `8899` bu portu kullanacak şekilde değiştirilmedi. Bu görevde gerçek kamera denemesi için hizmet başlatılmadı. Açık model seçimi testi ve mevcut kamera regresyonları dahil 23/23 test geçti. Gerçek Wi-Fi adresi veya anahtar örnek komuta yazılmaz.

Veri ayırma/regresyon testleri 6/6 geçti. Eğitim gerçek işlem olarak başlatıldı; bu kayıt yazılırken tamamlanmamıştı. Başarı oranı, hazne sorunlarının çözüldüğü veya modelin aktif edildiği iddia edilmez. Sonuçlar eğitim çıktısındaki `evaluation.json`, yerel `data/training_v7/train.log` ve tanı karşılaştırmasıyla kontrol edilecek. Genel test artışı tek başına hazne başarısının kanıtı değildir. Modelin beş malzeme sınıfı olduğu için boş hazne problemi ayrıca ölçülmelidir.

Önceki `finetune_hopper_v6.py` aynı hazne örneklerini eğitim ve doğrulamada tekrarladığı için onun hazne başarısı bağımsız doğrulama olarak kullanılmaz. Bu eski dosya bu görevde çalıştırılmadı ve değiştirilmedi.
