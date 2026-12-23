# Model yedekleme ve aktif modelin kaldırılması — 24 Aralık 2026

Kullanıcı yalnız mevcut modeli önce yedekleyip sonra silmemizi istedi. Kartı sıfırlamak veya Wi-Fi bilgilerini silmek istemedi.

## Gerçekleştirilen işlem

1. İncelemede aktif metadata'nın v5 değil, sonradan oluşturulmuş `btu-mixed-mnv1-192-hopper-v6` olduğu görüldü. Bu görevde v6 eğitimi yapılmadı ve sonuçları kabul edilmedi. Mevcut tüm sürümler kayıp olmaması için korundu.
2. Bellekte model tutan yalnız `scripts.start_camera_panel` hizmeti kimliği kontrol edilerek durduruldu. Kart/servo hizmetlerine hareket komutu gönderilmedi.
3. `ml/` tamamı ve mevcut kamera deneme/inceleme/kullanıcı örnekleri yerel `data/backups/model_before_reset_20261224_004658/model_and_camera_records.zip` arşivine alındı. Arşiv 360.528.800 bayttır. Her dosya arşivden yeniden okunarak doğrulandı: 638/638 içerik özeti eşleşti. Aktif dosyalar da kaldırma öncesinde tekrar karşılaştırıldı.
4. Silinecek mutlak yolun çalışma alanı içindeki tam `ml/artifacts` olduğu doğrulandı, ardından yalnız bu klasör kaldırıldı. Kaldırma sonrasında klasörün bulunmadığı kontrol edildi.

## Sınırlar ve devam

Yeni model kurulmadı, yeniden eğitim yapılmadı ve mevcut tanıma sorununun düzeldiği iddia edilmez. Kamera sınıflandırması şu an devre dışıdır. Eğitim kaynakları, geçmiş model sürümleri ve harici ham veri kümeleri korunur. Kart yazılımları ve Wi-Fi aynı kalır. Yeni eğitim kapsamı kullanıcıyla belirlenecek.

[Güncel model durumu](../ml/MODEL_DURUMU.md). Yerel yedek makbuzu `data/backups/latest_model_reset_backup.json`, dosya listesi arşivin yanındaki `verified_manifest.json` içindedir.
