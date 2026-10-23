# Ortak doluluk kuralı — 16 Ekim 2026

Kullanıcının “ne kaldıysa yap” isteğiyle mevcut tek sensör canlı ekranına 24 cm boş referans ve <=4 cm uyarı kuralı eklendi. Fiziksel kablolama değiştirilmedi.

## Davranış

- `scripts/bin_level.py`: ortak sınıf, her fiziksel kutu için bağımsız örnek oluşturulabilir. Doluluk `100*(24-mesafe)/24`, sonuç 0–100 ile sınırlı. 4 cm yaklaşık %83,3; 24,7 cm %0.
- Art arda üç geçerli <=4 cm ölçümde uyarı; art arda üç >4 cm ölçümde temizlenir. Tek uzak sıçrama uyarıyı silmez. Tek yakın okuma alarm üretmez.
- Yankı kaybı/geçersiz ölçüm, USB kopması veya üç saniyeden eski veri doluluğu bilinmiyor yapar; yüzde/uyarı değeri null olur. Kayıp ve yeniden bağlantı onay dizisini sıfırlar. Beklemiş veri sonrası üç yeni ölçüm gerekir.
- Ham mesafe değiştirilmedi. Kesin sınır korunur: 4,1 cm uyarı başlatmaz. Önceki fiziksel 4 cm hedefteki 4,1 cm ham sonuç bu sebeple gerçek alarm kabulü değildir.
- `scripts/start_sensor_panel.py`: kural USB okumalarına bağlı, `/state` alanları `fill_pct`, `level_status`, `warning`, `near_count`, `empty_cm`, `warning_cm`, `confirm_samples`. Yeni uyarı başlangıcı JSONL'de `bin_warning` olayı.
- `web/sensor.html`: yüzde, doğrulanıyor, “Kutu dolmak üzere” ve bilinmiyor durumları. Sunucuya ulaşılamayınca önceki doluluk gizlenir. Bu ekran tek bağlı sensörün yerel görsel uyarısıdır.

## Doğrulama ve gerçek sonuç

`python -m unittest tests.test_bin_level tests.test_controller -v`: 10 test geçti. Tam sınır/4,1 cm, 24,7 cm alt sınırlama, üçlü onay, tek sıçrama, üçlü temizleme, kayıp/geçersiz/eski veri ve beş bağımsız izleyici ayrılığı kontrol edildi. Monitör `receive`–`snapshot` bütünleşme kontrolünde sentetik seri satırlarıyla uyarı, zaman aşımı, boş ve eski veri geçti; sentetik veri canlı kayda eklenmedi ve fiziksel test sayılmadı. Geçici klasör testinin ilk çalışması sandbox iznine takıldı, izinli tekrar geçti. İlk sözdizimi kontrolünde eklenen satırın girinti hatası düzeltildi; son `py_compile` başarılı.

Yalnız komut satırı kimliği doğrulanan eski sensör ekranı süreci durdurulup aynı başlatıcıyla yenisi açıldı; ikinci seri okuyucu açılmadı. Gerçek COM8 kontrolünde yeni 7 yanıt, sıfır zaman aşımı; son mesafe 24,1 cm, doluluk %0, normal, uyarı false. Güncel JSONL: `data/sensor_trials/live_20261016_181518_859040.jsonl`. HTTP sayfasında yeni doluluk alanı ve uyarı metni mevcut; tarayıcıda görsel ekran görüntüsü doğrulaması yapılmadı. Kullanıcının açık sayfayı yenilemesi gerekir.

## Kapsam ve kalan iş

### Kullanıcı ekranıyla gerçek uyarı doğrulaması

**Uyarının temizlenmesi de görüldü:** Kullanıcı kartonu kaldırma isteğinin ardından saat 18:21 civarında ikinci ekran görüntüsünü gönderdi: COM8 bağlı, güncel ve ortanca mesafe 24,6 cm, **%0,0 doluluk · Uyarı sınırının üzerinde**. Önceki kırmızı uyarı kalkmış. Böylece mevcut dördüncü sensör/PC ekranında gerçek hedefle uyarı çıkışı ve hedef kaldırılınca temizlenme iki görüntüyle doğrulandı. Görüntüler kesin geçiş süresini veya her ara örneği kanıtlamıyor. Toplam 789 yanıt/80 yankı kaybı birikimlidir; kayıpsız uzun çalışma sonucu çıkarılmadı. Yeni görüntü ham dosya olarak sürüme eklenmedi.

Bir sonraki fiziksel iş güç kesilerek beşinci sensörün kutuda kısa çalışma kontrolüdür. Dördüncü sensörün aynı alarm testi gerekçesiz tekrarlanmayacak. Ortak beşli kablolama, firmware/telefon bütünleşmesi ve gerçek atık kabulü açık kalıyor.

Kullanıcının 16 Ekim saat 18:20 civarında gönderdiği ekran görüntüsünde COM8 bağlı, güncel mesafe 3,4 cm ve kırmızı **“%85,8 doluluk · Kutu dolmak üzere”** metni görüldü. Böylece mevcut dördüncü sensörün yerel ekranda gerçek ölçümle uyarı oluşturduğu görsel olarak doğrulandı. Ekrandaki toplam 558 yanıt/32 yankı kaybı farklı konumları kapsayan birikimli sayaçtır; bu görüntüden uyarı penceresinin kayıpsız olduğu çıkarılmadı. Cetvel alanındaki 10 cm eski karşılaştırma girdisidir, doluluk referansı değildir. Fotoğrafın kendisi sürüme eklenmedi.

Güncel sıradaki adım kartonu tamamen kaldırıp üç geçerli uzak okumadan sonra uyarının temizlendiğini kontrol etmek. Telefon bildirimi, beş sensörün ortak takibi ve nihai sistem kabulü bu görselle doğrulanmış sayılmaz.

Bu sürüm PC'deki canlı sensör ekranında etkindir. ESP32'ye yeni yazılım yüklenmedi; `sensor_test` mesafe göndermeyi sürdürüyor. Tam kontrol firmware'inin eski kalibrasyon hesapları, backend/telefon bildirimleri ve beş sensörün birlikte telemetrisi bu değişiklikle bütünleştirilmedi. `CALIBRATION_CONFIRMED=false` korundu. Dolayısıyla telefona bildirim gittiği veya cihazın PC olmadan bu alarmı çalıştırdığı iddia edilmez.

Sıradaki kısa fiziksel kabul: sayfayı yenileyip mevcut dördüncü sensörde hedefi ham okumalar <=4 cm olacak şekilde (örneğin cetvelle 3,5 cm) sabitlemek ve ekrandaki uyarıyı görmek; sonra hedefi kaldırıp temizlemeyi kontrol etmek. Bu yeni test aynı kalibrasyonu tekrarlamak değil, ilk kez uygulanan uyarı davranışının kabulüdür. Sonrasında beşinci sensörün kısa çalışma kontrolü, ortak kablolama ve tam sistem/telefon bütünleşmesi ayrı işlerdir.
