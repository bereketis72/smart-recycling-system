# Genişletilmiş v7 adayı — aktif edilmedi

Sürüm: `btu-mixed-mnv1-192-expanded-v7`. MobileNetV1 alpha 1.0, 192×192 RGB, 256 ReLU6 başlık, beş malzeme sınıfı. Önceki v5/v6 proje ağırlıklarından değil ImageNet ön eğitiminden başlandı. 15.458 eğitim görüntüsü, sabit 3.089 doğrulama ve 3.104 test görüntüsü kullanıldı.

## Ölçülen sonuçlar

| Sürüm | Genel test doğruluğu | Makro F1 | Hazne tanı karşılaştırması |
|---|---:|---:|---:|
| Korunan v5 INT8 | %90,01 | 0,889 | 10/12 kare |
| v7 INT8 | %88,92 | 0,877 | 8/12 kare |
| v7 Float32 | %90,56 | 0,895 | 9/12 kare |

v7 doğrulama doğruluğu Float32'de %91,97, INT8'de %90,55. INT8 testte 0,80 eşiğinin kapsamı %74,55; kabul edilen alt kümedeki doğruluk %96,97. Bu alt küme sonucu tüm görüntülere mal edilemez. Float32–INT8 argmax uyumu %95,26. Model bilgisayarda çalışır, kart üzerinde çıkarım doğrulanmadı.

Hazne karşılaştırması kullanıcı tarafından malzemesi doğrulanan yalnız iki fiziksel nesne grubunun (kırmızı kapaklı plastik şişe ve ezilmiş metal kutu) 12 karesidir. Bu kareler bu v7 eğitimi veya doğrulamasında kullanılmadı. Kareler aynı nesnelerin farklı pozları olduğu için sonuç beş sınıfın bağımsız saha doğruluğu değildir. Dört boş hazne karesinde her iki v7 biçimi de yüksek güvenle malzeme tahmini üretti. Beş sınıflı modelde boş sınıfı yoktur.

## Kontrol noktası ve başarısız denemeler

24 dönemlik başlık eğitimiyle doğrulama kaybı 0,4937 oldu. İlk agresif ince ayar iki tamamlanan dönemde 0,8912/0,7915 kayba geriledi ve durduruldu. Daha düşük öğrenme hızıyla dört dönemlik devam denemesi 0,5456/0,5279/0,5124/0,5044 kayıp verdi. Hiçbiri korunan başlık kontrol noktasını geçmedi. Dışa aktarılan model, doğrulama kaybıyla seçilen bu başlık kontrol noktasıdır. İnce ayarın modeli iyileştirdiği iddia edilmez.

`evaluation.json` son devam koşusunu ve onun süresini içerir; ilk başlık koşusunun süresi dahil değildir, başlık geçmişi bu yüzden boş görünür. Tam deney zinciri ve ilk ayarlar [raporda](../../docs/YENIDEN_EGITIM_V7_2026_12_24.md) korunur. Test grubu eğitim/ince ayar seçimi için kullanılmadı; yayıma uygunluk değerlendirmesinde sonuçlar karşılaştırıldı.

## Kullanım kararı

**Aktif dağıtıma alınmadı.** Genel INT8 sonuç ve mevcut hazne tanı örnekleri v5'e karşı iyileşme göstermedi. Float32 genel testte biraz daha yüksek sonuç verse de hazne tanı sonucunu iyileştirmedi. Daha fazla genel fotoğraf bu deneyde hazne sorununu çözmedi. Yeni, doğru etiketli ve fiziksel nesne bazında ayrılmış hazne verisiyle uyarlama ve ayrı yeni nesnelerle doğrulama gerekir. Boş hazne için ayrı sınıf veya nesne-varlığı denetimi gerekir.

Model dosyaları ve çalışma kayıtları yerelde korunur. Kaynak/lisanslar `DATA_ATTRIBUTIONS.txt`, `LICENSE_TrashNet.txt`; veri sayıları `data_audit.json`; model bütünlük özetleri `checksums.json` içindedir. Ham kullanıcı fotoğrafları Git'e eklenmez.
