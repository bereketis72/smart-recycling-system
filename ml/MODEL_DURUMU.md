# Aktif model yok — kullanıcı isteğiyle sıfırlama

## Yeni eğitim isteği

Kullanıcı daha çok veriyle yeniden eğitim istedi. ImageNet'ten başlayan v7 adayı ayrı `ml/artifacts_retrained_v7` dizinine eğitiliyor. Eğitim başladığında 15.458 eğitim, değişmeyen 3.089 doğrulama ve 3.104 test görüntüsü vardı. Eğitim tamamlanması veya aktif dağıtım kabulü henüz işaretlenmedi. [Yöntem ve gerçek durum](../docs/YENIDEN_EGITIM_V7_2026_12_24.md).

24 Aralık 2026: mevcut model ve eğitim çıktıları doğrulanmış yerel yedeğe alındıktan sonra yalnız `ml/artifacts/` aktif dağıtım klasörü kaldırıldı. Kamera tanıma hizmeti durduruldu. Varsayılan `Classifier()` için şu anda kullanılabilir model yoktur; yeni model kurulmadan kamera sınıflandırması çalıştırılmamalıdır.

- `ml/` klasörünün tamamı, `data/camera_trials`, `data/camera_review` ve mevcut kullanıcı örnekleri yedek kapsamına alındı. Toplam 638 dosyanın arşivden okunan içerik özetleri kaynaklarla eşleşti.
- Yedekte tarihsel v5 ve inceleme sırasında aktif görülen `btu-mixed-mnv1-192-hopper-v6` dahil mevcut sürümler korunur. v6 bu sıfırlama görevi kapsamında eğitilmedi veya doğrulanmadı.
- Yedek konumu yalnız yerel `data/backups/latest_model_reset_backup.json` makbuzundan okunur. Arşiv ve dosya bazlı doğrulama listesi Git'e eklenmez.
- Eğitim kodları, tarihsel `artifacts_retrained_*` dizinleri ve ham veri kümeleri silinmedi. Bunlar otomatik olarak aktif modele geri alınmayacak.
- ESP32-CAM, kontrol kartı yazılımı, Wi-Fi ve servo ayarları değiştirilmedi.

Geri yükleme gerektiğinde önce yedek makbuzu ve arşiv doğrulanır, yalnız `ml/artifacts/` üyeleri eski konumuna geri açılır. Kullanıcı yeni eğitim veya geri yükleme istemeden hiçbir model etkinleştirilmez.
