# Mimari ve donanım hazırlığı

Kaynak: önceki **Btu** konuşmasının son kart ayrımı ve eski proje önerisi. Bitki projesi bu kapsamda değildir.

```text
Girişte tek nesne
    → ESP-WROOM-32 kontrol kartı / giriş HC-SR04
    → ESP32-CAM / fotoğraf / TinyML tahmini
    → olay kimliği + sınıf + skor
    → kontrol kartı / hedef doluluk kontrolü
    → MG995 / yönlendirme oluğu
    → SG90 / bırakma kapağı
    → beş HC-SR04 / bölme dolulukları
    → Wi-Fi / FastAPI / MSSQL
    → Flutter takip ekranı
```

ESP32-CAM görüntü ve modelden; ayrı ESP32 kartı altı mesafe sensörü, iki servo ve çevrim sırasından sorumlu olacak. TinyML hedefi sağlanırsa sınıflandırma sunucuya bağlı olmayacak. Wi-Fi kesintisinde izleme verileri kuyruklanabilir; kamera bağlantısı kaybolursa kapak kapalı kalır.

## Kesinleşen sipariş envanteri

| Bileşen | Adet | Not |
|---|---:|---|
| ESP32-CAM + programlama arabirimi | 1 | Varyantı ve PSRAM doğrulanacak |
| ESP-WROOM-32 geliştirme kartı | 1 | Kart pin etiketleri doğrulanacak |
| HC-SR04 | 6 | 1 giriş, 5 doluluk |
| Büyük servo | 1 | MG995; son sohbet kararı esas alındı |
| SG90 | 1 | Kapak yüküyle sınanacak |
| 5 V / 5 A adaptör | 1 | Konuşmada Mervesan MRW-2505 olarak geçti |
| Kalıcı anahtar | 1 | IC-180W kalıcı anahtar; bağlantı uçları teslimde karşılaştırılacak |
| 1 kΩ ve 2 kΩ direnç | 6'şar | Konuşmada 10'lu paketler seçildi |

## Bağlantı hazırlığı

- HC-SR04 Echo hattı 5 V olabileceğinden ESP32 GPIO'suna doğrudan bağlanmayacak. Her Echo için aday bölücü: **Echo → 1 kΩ → GPIO noktası → 2 kΩ → GND**. 5 V girişte ideal çıkış yaklaşık 3,33 V; toleranslar ve gerçek çıkış ölçülerek kontrol edilecek.
- ESP32 GPIO girişleri 5 V toleranslı kabul edilmeyecek. [Espressif ESP32 datasheet](https://documentation.espressif.com/esp32_datasheet_en.html) ve [Espressif FAQ](https://docs.espressif.com/projects/esp-faq/en/latest/esp-faq-en-master.pdf).
- Servolar GPIO veya kartın 3,3 V hattından beslenmeyecek. Servo güç hattı, ortak GND ve uygun güç dağıtımı kurulacak. Yük akımını breadboard üzerinden taşımayacağız; adaptörün 5 A etiketi mekanik yük altında kararlılık garantisi değildir.
- Birden fazla ultrasonik sensörü aynı anda tetiklemeyeceğiz; ölçümler sırayla yapılacak. Yanlış yankı, ölçüm zaman aşımı ve tekrar ölçümleri donanım testinde değerlendirilecek.
- Kesin GPIO numaraları bu sürümde verilmedi. Altı sensör için 12 GPIO, iki servo için 2 GPIO ve aday UART için 2 GPIO gerekiyor. Kartta dışarı çıkarılmış pinler, giriş-only pinler, boot pinleri ve flash bağlantıları birlikte kontrol edilecek.
- UART seçilirse iki kart arasında TX→RX, RX→TX ve ortak GND; sinyaller 3,3 V seviyesinde olacak. Kamera pinleriyle çakışma kontrol edilmeden pin atanmayacak.

## Kamera doğrulaması

[Espressif kamera sürücüsü](https://github.com/espressif/esp32-camera) kamera yapılandırması, bellek ve PSRAM gereksinimlerinin resmi referansıdır. Önce görüntü alma, ardından model, ardından iletişim birlikte test edilecek. Kamera fotoğrafı çekebilmek sınıflandırma modelinin hazır olduğu anlamına gelmez.

## Mekanik sınırlar

Beş bölme sabit; kanal yay üzerindeki hedef girişlere dönüyor. Büyük servo yalnızca yönlendirir; kanal yükünü yatak/taşıyıcı taşır. SG90 kapak yükü altında yeterli olup olmadığı test edilmeden uygun kabul edilmez. Kanal hedefe gelmeden kapak açılmaz. Geri besleme sensörü sipariş edilmiş olduğu doğrulanmadığından konumun gerçekten tutturulduğunu yazılımla kanıtlayamayacağız; başlangıç sürümünde kalibre açı ve süre varsayımı açıkça raporlanacak.
