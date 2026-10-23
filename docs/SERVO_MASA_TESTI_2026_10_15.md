# Tek servo yüksüz hareket denemeleri — 15 Ekim 2026

SG90 ve büyük servo (proje listesinde MG995) tek tek denendi. ESP32 COM8 üzerinde `servo_test` ortamıyla programlandı. Her iki deneme için geçici sinyal pini GPIO26 kullanıldı; nihai iki servo bağlantısı ve kontrol yazılımı ayrıca hazırlanacak.

ESP32 USB üzerinden, servo harici etiketi 5V DC 5A merkez pozitif olan adaptörden beslendi. Artı ve eksi iki ayrı beş girişli mandallı klemense ayrıldı. Adaptör eksi hattı ESP32 ile ortak GND yapıldı. Adaptör artısı ESP32 5V pinine bağlanmayacak.

Firmware açılışta PWM üretmez. ARM komutu 1500 µs, LEFT 1400 µs, RIGHT 1600 µs, CENTER 1500 µs darbe ayarlar; STOP PWM'yi kapatır. Komutsuz 5 saniye sonunda otomatik durdurma bulunur. Otomatik durdurmanın fiziksel davranışı bu oturumda ayrıca sınanmadı. STOP yalnız kontrol sinyalini keser, güç bağlantısını kesmez.

## Gözlenen sonuç

- SG90: İlk denemelerde hareket bildirilmedi; sonraki kısa hareket denemesinde kullanıcı ses ve hareket olduğunu doğruladı. Kartın komut yanıtları kaydedildi.
- Büyük servo: İki kısa deneme yapıldı; sonrasında kullanıcı ses ve hareket olduğunu doğruladı. Kartın komut yanıtları kaydedildi.

Bu sonuçlar yalnız yüksüz temel hareketi gösterir. Gerçek açı, tork, güç akımı, ısınma, uç konumlar, tutma kararlılığı, iki servonun eşzamanlı çalışması veya mekanizmanın yük altında çalışması doğrulanmadı. Geçici ince jumper besleme bağlantıları büyük servonun kalıcı/yüklü besleme yeterliliğini kanıtlamaz; montajdan önce uygun besleme bağlantısı hazırlanacak. Servo tipi (konum kontrollü/sürekli dönüş) fiziksel davranışla ayrıca doğrulanmalı.

Ham yanıtlar: `data/servo_sg90_repeat_trial.log`, `data/servo_mg995_first_trial.log`, `data/servo_mg995_repeat_trial.log`. Fiziksel hareket bilgisi kullanıcı gözlemidir; seri yanıt servo konum geri bildirimi değildir.
