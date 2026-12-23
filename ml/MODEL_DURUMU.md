# Model deneyi ve dağıtım durumu

**Son dosya kontrolü:** v7 bu görevde aktif edilmedi. Çalışma sürerken `ml/artifacts/metadata.json` yeniden oluşmuş ve kimliği `btu-mixed-mnv1-192-hopper-v6` olarak okunmuştur. Bu v7 görevi o dosyaları geri yüklemedi veya üzerlerine yazmadı. Dosya kimliği canlı hizmetin onu yüklediğini kanıtlamaz. Aşağıdaki “aktif model yok” bilgisi önceki silme anına ait tarihsel kayıttır.

## Yeni eğitim isteği

Kullanıcı daha çok veriyle yeniden eğitim istedi. ImageNet'ten başlayan v7 adayı ayrı `ml/artifacts_retrained_v7` dizinine eğitiliyor. Eğitim başladığında 15.458 eğitim, değişmeyen 3.089 doğrulama ve 3.104 test görüntüsü vardı. Eğitim tamamlanması veya aktif dağıtım kabulü henüz işaretlenmedi. [Yöntem ve gerçek durum](../docs/YENIDEN_EGITIM_V7_2026_12_24.md).

**Tamamlanan deneyin son durumu:** v7 eğitimi ve karşılaştırması tamamlandı, aday aktif edilmedi. Genel test INT8 %88,92 (v5 %90,01), Float32 %90,56. İki fiziksel nesnenin 12 hazne karesinde v5 10, v7 INT8 8, v7 Float32 9 doğru verdi. Boş hazne sorunu sürüyor. [Yeni adayın kartı ve kullanım kararı](artifacts_retrained_v7/MODEL_KARTI.md). Önceki paragraf eğitim başlangıcı kaydıdır; son durumu bu sonuç belirler.

24 Aralık 2026 sıfırlaması sırasında mevcut model ve eğitim çıktıları doğrulanmış yerel yedeğe alındıktan sonra yalnız `ml/artifacts/` aktif dağıtım klasörü kaldırıldı. Kamera tanıma hizmeti durduruldu. O silme anında varsayılan `Classifier()` için kullanılabilir model yoktu. Güncel dosya kimliği için üstteki son kontrol notu esas alınır.

- `ml/` klasörünün tamamı, `data/camera_trials`, `data/camera_review` ve mevcut kullanıcı örnekleri yedek kapsamına alındı. Toplam 638 dosyanın arşivden okunan içerik özetleri kaynaklarla eşleşti.
- Yedekte tarihsel v5 ve inceleme sırasında aktif görülen `btu-mixed-mnv1-192-hopper-v6` dahil mevcut sürümler korunur. v6 bu sıfırlama görevi kapsamında eğitilmedi veya doğrulanmadı.
- Yedek konumu yalnız yerel `data/backups/latest_model_reset_backup.json` makbuzundan okunur. Arşiv ve dosya bazlı doğrulama listesi Git'e eklenmez.
- Eğitim kodları, tarihsel `artifacts_retrained_*` dizinleri ve ham veri kümeleri silinmedi. Bunlar otomatik olarak aktif modele geri alınmayacak.
- ESP32-CAM, kontrol kartı yazılımı, Wi-Fi ve servo ayarları değiştirilmedi.

Geri yükleme gerektiğinde önce yedek makbuzu ve arşiv doğrulanır, yalnız `ml/artifacts/` üyeleri eski konumuna geri açılır. Kullanıcı yeni eğitim veya geri yükleme istemeden hiçbir model etkinleştirilmez.
