# Motor bölümü sıfırlama — 28 Kasım 2026

Kullanıcının açık isteğiyle önceki servo çalışması kaldırıldı; bölüm sıfırdan hazırlanacak. Eski açı, yön, kapalı konum ve montaj varsayımları geçerli ayar değildir.

- Servo paneli STOP onayından sonra kapatıldı;8892 hizmeti kaldırıldı.
- Servo ekranı, başlatıcılar, deneme/kalibrasyon kodu, ilgili testler, PWM/gerilim tanılama uygulamaları ve PlatformIO ortamları kaldırıldı.
- Servo görsel/video üreticisi, bağımlılık tanımı, oluşturulmuş görseller/animasyonlar/video, yerel servo ayarları ve deneme çıktıları kaldırıldı.
- Ana firmware'deki fiziksel motor sürücüsü ile eski pin/açı sabitleri kaldırıldı. Fiziksel ayırma devre dışı; sensör/kamera proje bileşenleri korunuyor.
- `idle_reset` ortamı hareket üretmeyen başlangıç uygulamasıdır; yalnız kimlik bildirir. Kart doğrulaması aşağıda kaydedilecek.

Önceki başarısız çalışmalar başarılı sayılmadı. Kaldırılan sürümlü kaynakların geçmişi private Git deposundadır; geçmiş yeniden yazılmadı. Eski raporlara yönelik bağlantılar bu sıfırlama durumuna yönlendirilmiştir. Kişisel kaynak fotoğraf/video dosyaları projenin dışındaki özgün konumlarında değiştirilmedi.

Sıradaki iş: önce motorun gerçek tipini ve yüksüz konum/yön davranışını belirleyen yeni bir başlangıç; henüz yeni servo kodu, açı ayarı veya mekanik kabul yok.

Sonuç: controller_dry, controller_hardware ve idle_reset derlemeleri geçti. Kartın eski uygulaması270336bayt/52,1s yazımla değiştirildi; flash hash doğrulandı. Pasif seri sorguda BTU_IDLE_RESET motion=disabled alındı.8892paneli kapalıdır. Kontrol/sensör11testi geçti. Geniş başlatıcı testi tamamlanmadan takıldı ve durduruldu; başarılı sayılmadı. Yeni servo hareketi veya kalibrasyonu yapılmadı. Önceki servo çalışması sıfırdan başlanacak duruma alındı.
