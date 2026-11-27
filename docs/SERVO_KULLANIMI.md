# Tek servo kontrolü ve beş kutu konumu

Bu araç, USB üzerinden kontrol ESP32'sine bağlı **tek SG90 veya MG995** ile masa denemesi yapar. Kamera kontrolü ve nihai otomatik ayırma çevriminden ayrıdır. Aynı pin üzerinden iki servoyu bağımsız sürmez.

## Bağlantı ve başlatma

Bağlantıları USB ve harici adaptör çıkarılmışken yap:

| Bağlantı | Hedef |
|---|---|
| Servo sinyali, turuncu/sarı | ESP32 GPIO26 |
| Servo kırmızı | Harici 5V artı klemensi |
| Servo kahverengi | Harici eksi klemensi |
| ESP32 GND | Aynı harici eksi klemensi |

ESP32 USB'den beslenir. Harici adaptör artısını ESP32'nin 5V veya 3V3 pinine bağlama. Ölçüm dirençleri servo hareket devresinde kullanılmaz. İlk konum ayarı motor kapak/kanaldan ayrıyken yapılır. Kart üzerindeki pin etiketlerini esas al.

Kartta PlatformIO `servo_test` ortamının yazılımı yüklü olmalı. Derleme/yükleme için kontrol ekranını önce kapat ve kontrol kartının doğru seri portunu seç. Yalnız derleme:

```powershell
python -m platformio run --project-dir firmware -e servo_test
```

PC çalışma ortamı için [kurulum rehberi](KURULUM.md) geçerlidir: Python 3.12, pyserial ve yerel PlatformIO paketleri. Mevcut çalışma ortamında çift tıklanacak dosya **SERVO_KONTROL.cmd**. Açılan pencereyi kullanım boyunca açık tut; çıkış Ctrl+C. Ardından [yerel servo ekranını](http://127.0.0.1:8892/) aç. Sayfa zaten çalışıyorsa ikinci başlatıcı açma. HTML dosyasını dosya olarak açmak motoru çalıştırmaz.

Başlatıcı tek CP2102 aygıtını seçer. Birden çok/yoksa tahmin etmez; doğru portu örneğin `SERVO_KONTROL.cmd -SerialPort COM8` ile açıkça seçebilirsin. Port numarası bilgisayara göre değişebilir.

## Kapak aç ve geri kapat

Ekranın üstünde **30° aç → kapat**, **45° aç → kapat**, **90° aç → kapat** düğmeleri bulunur. Bunlar önce kapalı referansa gider (1000 µs, 0,8 s), seçilen hedefe açılır (1333/1500/2000 µs), bu hedef komutundan 1,5 s sonra kapalı referansa döner (0,8 s), ardından PWM kapanır. Bunlar ölçülmüş kapak açıları veya nesnenin geçtiği onayı değildir. Gerçek açılma süresi bu bekleme aralığının içindedir.

Firmware `LID_ANGLES` yanıtıyla üç hedefi doğrulamadan çevrim düğmeleri etkinleşmez. L30/L45/L90 doğrudan hedefe gider; ARM ara hareketi yoktur. Durdur beklemeyi keser ve sonraki açma/geri kapatma adımları gönderilmez. İletişim hatasından sonra hareket yeniden oynatılmaz ve otomatik kapatma denenmez; STOP gönderilmeye çalışılır. Besleme kesilmez. Yük altında güvenilir kaldırma/tutma ve kapanma algılaması ayrı doğrulama gerektirir.

## Konumlar ve sınırlar

MG995 için **Kutu 1–5** düğmeleri merkeze göre −32°, −16°, 0°, +16°, +32° **nominal hedefleri** temsil eder. Darbeler sırasıyla 1144, 1322, 1500, 1678, 1856 µs. Yaklaşık 16° komşu aralığı başlangıç modelidir; gerçek motor açısı ve kanalın fiziksel kutuya isabeti ölçülerek ayrı kalibre edilmelidir. Düğme numaraları kutu etiketleriyle bire bir adlandırılmıştır; atık sınıfı ataması bu araçta yapılmaz.

SG90 kapak ayrıntısındaki kapalı/açık referansları 1000/1500 µs. Yaklaşık 45° aralık hedeflenir; açı ölçülmeden tam 45° kabul edilmez. Panel açık hedef için mevcut firmware’in doğrudan 1500 µs üreten B3 komutunu kullanır; önce ARM ile başka konuma geçmez. Bu nedenle kapak düğmeleri CAPS ve BIN_CAPS birlikte doğrulanınca açılır. Beş kutu referansı değişmedi. Firmware’in doğrudan OPEN komutu eski 2000 µs referansını korur; panel bu komutu göndermez. Yön veya mekanik montaj motorun fiziksel yerleşimine göre değişebilir.

Her düğme doğrudan hedefe kısa komut gönderip 0,8 saniye sonra STOP ile PWM'yi kapatır. **Bu araç yük altında kapağı/kanalı sürekli tutan nihai kontrol uygulaması değildir.** STOP adaptörün elektriğini kesmez. Firmware ayrıca son komuttan 5 saniye sonra sinyali kapatır; açılışta PWM üretmez.

Panel kontrol kartının seri portunu kalıcı tutar. Açıkken ikinci seri okuyucu, sensör ekranı veya firmware yükleyici açma. Kamera ayrı karttaysa kendi portuyla kullanılabilir.

## Bağlantı toparlanması

Durum ve durdurma onayı kaybolursa yalnız bu iki komut bir kez tekrarlanabilir. Hareket komutları otomatik tekrarlanmaz. Windows USB aygıtını yeniden tanırsa, yeni bir kullanıcı hareketinden önce geçersiz bağlantı kapatılıp aynı port yeniden açılır; kart kimliği ve STOP doğrulanmadan hareket başlamaz. Hareket başladıktan sonra kopma olursa sonuç bilinmiyor kabul edilir ve otomatik yeniden oynatılmaz. Port numarası değiştiyse doğru portla yeniden başlat.

Kartın pasif CAPS/BIN_CAPS sorguları ilgili konumları desteklediğini doğrulamadıysa yeni düğmeler etkinleşmez. HTTP health yalnız hizmet/yetenek bilgisidir; motorun gerçek açısı veya güç gerilimi geri bildirimi değildir.

## Tanılama ortamları

- `pwm_loopback_test`: motor ve harici güç tamamen ayrıyken GPIO26→GPIO34 tek jumperıyla dijital seviye ve 50Hz PWM sürelerini ölçer. CHECK ve LEVELS sonrası çıkışı kapatır.
- `dc_voltage_test`: ayrı, yalnız gerilim ölçüm kolu için GPIO34 ADC okur. Harici + → **2kΩ** → ölçüm noktası/P34 → **1kΩ** → harici −/ESP32 GND. Doğrudan 5V girişe verilmez. Dirençler ve bağlantılar doğrulanmadan harici güç uygulanmaz. Bu araç kalibre multimetre değildir; üst sınıra dayanmış veya sıfıra yakın okumada kaynak tahminini geçersiz işaretler.

Bu ortamlar servo yazılımının yerini alır; hareket denemesine dönmeden `servo_test` yeniden yüklenmelidir. Üretilen günlükler, derleme çıktıları ve gerçek bağlantı fotoğrafları kaynak deposuna dahil değildir.

## Doğrulama

```powershell
python -m unittest tests.test_servo_panel -v
```

Testler sahte seri bağlantıyla protokol, komut sınırları, doğrudan hedef seçimi, hata sonrası STOP ve kopmada hareketin tekrar edilmemesini doğrular. Bunlar gerçek açı, yük, besleme veya tam fiziksel sistem kabulü değildir.

### 27 Kasım 2026 üç açı doğrulaması

25 sahte seri test ve servo firmware derlemesi geçti. Uygulama kontrol kartına yazılıp flash hash'i doğrulandı. Panelin pasif STATUS/CAPS/BIN_CAPS/LID_ANGLES sorguları ve HTTP ekranı üç çevrim desteğini doğruladı. Bu doğrulamada motor hareketi gönderilmedi; fiziksel30/45/90derece, yük altında kaldırma ve kapanma kabulü henüz yapılmadı.

### Ardışık çevrimlerde PWM çıkışı

İlk açma ve geri kapanma sonrasında sonraki komutlara tepki alınmadığı kullanıcıca bildirildi. GPIO26 PWM yolu ilk hareket komutunda bir kez kurulur; STOP ve zaman aşımı görev oranını sıfırlar, pini ayırıp yeniden kurmaz. Bu değişiklik ardışık başlatma yolunu sadeleştirir; bildirilen sorunun kesin nedeni veya fiziksel çözümün kanıtı değildir. Açılışta PWM üretilmez, STOP sonrasında servo darbeleri kesilir. Harici besleme kesilmez; kapanma yük altında tutulmuş sayılmaz. Servo firmware derlemesi geçti; gerçek ardışık hareket doğrulaması ayrıca yapılmalıdır.
