# HC-SR04 tek sensör masa denemeleri — 15 Ekim 2026

ESP32 COM8, `sensor_test` yazılımı, TRIG GPIO13, ECHO GPIO34. ECHO hattı 1 kΩ üst / 2 kΩ alt direnç bölücü üzerinden bağlandı. Hedef mesafeleri kullanıcı cetvelle ayarladığını bildirdi; bağımsız mesafe doğrulaması yapılmadı. Numaralar kullanıcının sensör değiştirme sırasını ifade eder; fiziksel seri numarası kaydedilmedi.

| Sensör | 10 cm hedef, son okuma aralığı | 20 cm hedef, son okuma aralığı | Not |
|---|---|---|---|
| 1 | 9,7–10,2 cm | 19,0–19,8 cm | Son okumalar yanıtsızlık/yeniden başlama içermedi. |
| 2 | 9,1–10,4 cm | 19,6–20,9 cm | Değişkenlik ve sapma kutu kalibrasyonunda kontrol edilmeli. |
| 3 | 10,2–10,7 cm | 19,7–20,2 cm | İlk denemelerde büyük sıçramalar ve yanıtsız okuma vardı; yeniden yerleştirmeden sonraki kısa okumalar kararlı. Uzun süreli ve kutu içi doğrulama gerekli. |
| 4 | 10,1–11,4 cm | 19,7–20,5 cm | 10 cm'de ortanca 10,6 cm. |
| 5 | 9,7–10,2 cm | 19,8–20,7 cm | Son okumalar kararlı. |
| 6 | 10,1–10,2 cm | 20,0–21,7 cm | 20 cm'de ortanca 20,9 cm; sapma not edildi. |

Bu kayıtlar tüm sensörlerden mesafe alınabildiğini gösteren kısa tek sensör denemeleridir; altı sensörün birlikte çalışması, kutu doluluk kalibrasyonu, kesin doğruluk toleransı veya uzun dönem güvenilirlik onayı değildir. Her sensörün kutuda boş/dolu mesafesi ayrı ölçülecek. Mevcut firmware ayarındaki kalibrasyon onayı değiştirilmedi.

İlk kurulumda sensör beslenince flash hataları gözlendi. Kullanıcı GND pini ve kabloları değiştirdi; sonraki okumalar kararlı oldu. Hangi değişikliğin sorunu giderdiği izole edilmedi, eski GND pininin arızalı olduğu doğrulanmadı. Çalışan GND bağlantısı GPIO12 ile GPIO13 arasındaki GND olarak fotoğraflandı.

Ham seri kayıtları `data/sensor_trials/` ve ilk sensör için `data/sensor_measured_20cm_check.log`, `data/sensor_10cm_recheck.log` içinde bulunur.
