# 12 Ekim yazılım hazırlığı

## Kullanım

Proje klasöründeki `BTU_BASLAT.cmd` dosyasına çift tıkla. Kamera ekranı `http://127.0.0.1:8890/`, takip ekranı `http://127.0.0.1:8768/mobile/` açılır. Sunucular zaten açıksa tekrar oluşturulmaz. Bilgisayar yeniden başladıktan sonra başlatıcıyı yeniden çalıştır.

ESP32-CAM-MB USB ile bağlı olmalı. Nesneyi kameranın karşısına koy, gerçek malzemeyi biliyorsan seç ve **Çek ve tanı** düğmesine bas. Fotoğraf, beş sınıfın model skorları ve model sürümü görünür. İlk kullanımda modelin yüklenmesi ek süre alır; sonraki çekimlerde model bellekte tutulur. Kamera portu tek CH340 kart bulunduğunda otomatik seçilir; aksi durumda COM5 kullanılır. Farklı port için PowerShell'de `./scripts/start_btu.ps1 -CameraPort COM6` çalıştırılabilir; açık kamera sunucusunun portu yeniden başlatılmadan değişmez.

Fotoğraf ve deneme kayıtları `data/camera_trials/` klasöründe tutulur. Gerçek malzeme seçimi model tahminine verilmez. Kayıtlar eğitim verisine otomatik eklenmez. Bunlar fiziksel ayrıştırma kayıtlarından ayrı kamera denemeleridir. Hizmet günlükleri `data/service_logs/` içindedir. Tarayıcıyı kapatmak sunucuları durdurmaz. Bu başlatıcı PC için yerel erişim açar; telefon için önceki aynı ağdan erişim kurulumu ayrıca kullanılır.

## Tamamlanan kontroller

- Yeni 128×128 INT8 v4 modeli firmware giriş boyutuna uyarlandı. `camera_capture` ve `camera_tinyml` derlemeleri başarılı: `data/software_camera_build.log`.
- C++ görüntü ölçekleme, 96 ve 128 piksel girişlerle Pillow karşılaştırmasında kanal başına en fazla 1 fark verdi.
- Kamera ekranı tarayıcıda mevcut plastik fotoğrafıyla sınandı: Plastik %90,6. Bu **yazılım testi**, yeni USB çekimi değildir; ayrı `data/camera_trials_test/` klasöründe işaretli tutulur.
- Üç otomatik test geçti: kalıcı kayıt ve gerçek etiketin tahminden ayrılması; eşzamanlı çekimin reddi ve hatada başarılı kayıt oluşturulmaması; hatalı istek/kaynak ve dosya yolu reddi.
- Windows'ta SQLite bağlantılarının işlem bitince kapanması doğrulandı.
- Tek tık başlatıcı kamera ve takip hizmetlerini başarıyla başlattı.

## Donanımda kalanlar

Yeni TinyML firmware karta yüklenmedi. Kart üzerindeki çalışma belleği, çıkarım süresi ve gerçek kamera tanıma başarısı hâlâ sınanmalı. Derleme çıktısındaki statik RAM ölçümü tüm çalışma belleği tüketimi değildir. Önceki paketlenmiş firmware sürümleri yeni derlemeden otomatik güncellenmedi.

Kamera renk sorunu çözülmüş sayılmıyor. Sensör/servo bağlantısı, kutulardaki yerleşimleri ve fiziksel ayırma ayrıca yapılacak. Takip ekranındaki mevcut simülasyon verileri gerçek sensör ölçümü değildir.
