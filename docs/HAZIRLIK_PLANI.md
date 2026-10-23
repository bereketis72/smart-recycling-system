# Parçalar gelmeden hazırlık planı

## Hazırlananlar

- Beş sınıfı kullanan kontrol simülasyonu ve yerel takip ekranı.
- Düşük skor, dolu bölme, kamera yanıt hatası, sensör hatası ve aynı nesnenin tekrar işlenmesini engelleme senaryoları.
- JSON veri sözleşmesi, MSSQL tablo taslağı, test planı ve TinyML veri toplama planı.
- Önceki öneri PDF'i ve mekanik konsept görsellerinin referans kopyaları.

## Şimdi yapılabilecekler

1. `README.md` komutlarıyla paneli açıp beş sınıf için deneme yap. Kayıtlar sunum akışının erken provasında kullanılabilir; gerçek başarı ölçümü sayılmaz.
2. Cam, metal, plastik, kağıt ve diğer sınıflarına ait temiz, güvenli örnek nesneleri ayır. Karışık malzemeli nesneler için etiketleme kuralı yaz. Keskin/kırık camla prototip testi yapma.
3. Fotoğraf çekimi için sabit arka plan ve ışık yeri hazırla. Her nesneye farklı bir kimlik ver; aynı nesnenin fotoğraflarını eğitim ve test kümelerine karıştırma.
4. Sipariş faturalarından tam kart modeli, kamera modeli, servo modeli ve sensör sayısını doğrula. Önceki öneride MG996R, son konuşmada MG995 geçiyor; teslim edilen motor belirleyici.
5. Hazne ve atık boyutu sınırlarını belirle. Kartondan kanal/hazne maketi çıkar; ölçüler ve servo açıları şimdilik kesin değil.

## Parçalar geldiğinde sırayla

1. Envanter ve kart fotoğrafları üzerinden pin planını kesinleştir.
2. Güç polaritesini ve hat gerilimlerini ölç; kartları ve servo güç hattını ayrı ayrı kontrol et.
3. Tek HC-SR04 ve seviye uyarlamasını test et; sonra altı sensörü sırayla oku.
4. Servoları mekanizmaya takmadan ayrı ayrı dene; mekanik son noktaları ve akım ihtiyacını ölç.
5. ESP32-CAM görüntüsü, PSRAM ve ardından küçük INT8 model denemesi yap.
6. Kamera–kontrol kartı iletişimi, olay kimliği ve zaman aşımını doğrula.
7. Kanalı tak; kapak kapalıyken hedef konumu bul. Sonra hafif örnek nesnelerle bırakma testi yap.
8. Gerçek ölçümleri FastAPI/MSSQL'e bağla; panel ve ardından Flutter arayüzünü geliştir.
9. Sınıflandırma, mekanik başarı, çevrim süresi ve hata durumlarını raporla. Dolma zamanı tahmini yeterli gerçek geçmiş veri oluşunca eklenir.

## Açık kararlar

| Karar | Şimdiki durum | Ne zaman kesinleşir? |
|---|---|---|
| Kamera kartı varyantı / PSRAM | ESP32-CAM olarak biliniyor | Teslim kontrolü |
| Servo tipi | MG995 / önceki belgede MG996R | Fatura / teslim kontrolü |
| Kamera–kontrol kartı bağlantısı | UART aday; kesin pinler seçilmedi | İki kartın pin planı |
| Modelin nerede çalışacağı | Hedef ESP32-CAM üzerinde TinyML | Bellek ve süre denemesi |
| Servo açıları / bekleme süreleri | Henüz ölçülmedi | Mekanik kalibrasyon |
| Doluluk kalibrasyonu | Her bölmeye özel | Montaj sonrası |
| MSSQL ortamı ve Flutter kurulumu | Henüz doğrulanmadı | Backend aşaması |

Bu hazırlık sürümü fiziksel doğrulamayı ikame etmez. Eksik parçalar varmış gibi yeni alışveriş önerilmedi.
