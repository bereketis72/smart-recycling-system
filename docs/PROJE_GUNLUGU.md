# 24 Aralık — Nihai çalışan sistem ayarları ve `btu-hopper-hybrid-v7` hazne motoru kaydedildi

Kullanıcı tüm sistemin tam istediği gibi çalıştığını onayladı ve güncel ayarların kalıcı olarak kaydedilmesini istedi.

- **Donanım & Wi-Fi (Canlı Doğrulandı):**
  - **ESP32-CAM (Wi-Fi LAN, port `8890`):** Yedek ESP32-CAM kartının tam 4 MB flash yedeği yerelde (`data/backups/`) korundu *(sunum bitince `esptool` ile geri yüklenecek)*; BTU Wi-Fi kamera yazılımı yüklendi ve canlı doğrulandı.
  - **Kontrolcü ESP32 (Wi-Fi LAN, port `8897` / `8898`):**
    - **Kanal Servosu (`SG90`, `GPIO25`):** `[25°, 60°, 85°, 120°, 150°]` (`1: Kağıt, 2: Plastik, 3: Cam, 4: Metal, 5: Diğer`), `step_ms: 5` ([kanal_ayarlari.json](file:///c:/Users/berek/Desktop/btu%20projesi/integrations/kanal_panel/kanal_ayarlari.json)).
    - **Kapak Servosu (`MG995`, `GPIO26`):** `60° → 110°`, `hold_ms: 3000`, `step_ms: 5`, `hold_close: true` ([kapak_ayarlari.json](file:///c:/Users/berek/Desktop/btu%20projesi/integrations/kapak_panel/kapak_ayarlari.json)).
  - **6× `HC-SR04` Sensörleri:**
    - **Kutu 1..5 Doluluk Kilidi:** `≤ 8.0 cm` (`≥ %66.7 Dolu`, 3 ardışık okuma) → kırmızı bar, `⛔ Kutu Dolu — Boşaltın` uyarısı ve motor kilitleme (`otomatik_ayirma_sitesi.py`, `analiz.html`, `scripts/bin_level.py`).
    - **6. Giriş Sensörü (`P13/P34`):** Otomatik başlatma aktif, tetik eşiği `≤ 23.0 cm`; `> 40 cm` / yankı yok okumaları mavi `Önü Açık · Hazne Boş` gösterilir.
- **Hazne-Özel Yapay Zekâ Motoru (`btu-hopper-hybrid-v7`, [ml/hopper_engine.py](file:///c:/Users/berek/Desktop/btu%20projesi/ml/hopper_engine.py)):**
  - **Boş Hazne Kilidi + ROI Nesne Odaklama + Otomatik Beyaz Dengesi:** Güncel boş hazne referansı (`data/hopper_profile/empty_ref.jpg`, `wb_gains: [0.9064, 1.0868, 1.024]`, eşik `fg < %4.2`) ile boş hazne yanlışlıkla ayrılmıyor (`Hazne Boş`), nesne varken yan duvar/vidalar dışarıda bırakılıp nesneye odaklanıyor.
  - **15 Saniyelik Canlı Hazne Eğitimi & Belirsiz Eşik (`%28`):** Eski masa fotoğrafları hariç tutularak sadece gerçek hazne fotoğraflarıyla eğitilen hibrit başlık (`data/hopper_profile/hopper_head.npz`) + `8899` ekranına `📷 Boş Hazne Referansı Al` ve `⚡ Hazne Modelini Eğit (15 sn)` butonları eklendi. Canlı denemelerde boş hazne engelleme ve `Kağıt`, `Plastik`, `Cam`, `Metal`, `Diğer` sınıfları doğrulandı (`11/11` auto_sort + bin_level, `16/16` camera_panel birim testleri geçti).
- **Altın Yedek (Yerel):** Tüm güncel ayarlar ve hazne profili `data/backups/golden_config_20261224/` klasörüne yedeklendi (`GOLDEN_SETTINGS_SNAPSHOT.json`). *(Kullanıcının önceki talimatı gereği GitHub'a push yapılmadı; istendiğinde gönderilebilir.)*

# 24 Aralık — Model yedeklendi ve aktif dağıtım kaldırıldı

Kullanıcı yalnız mevcut modeli yedekleyip silmemizi istedi. Aktif dizinde sonradan oluşturulmuş v6 metadata'sı görüldü; v5/v6 dahil ml kaynakları ve kamera kayıtları 638 dosyalık yerel arşive alınarak dosya bazında doğrulandı. Kamera tanıma hizmeti durduruldu; mutlak yolu kontrol edilen yalnız ml/artifacts kaldırıldı. Aktif model yok, tanıma çalışmaz. Ham veri/eğitim kaynakları, tarihsel modeller, kart ve Wi-Fi ayarları korundu. [İşlem ve doğrulama raporu](MODEL_YEDEKLEME_VE_SIFIRLAMA_2026_12_24.md). Yeni eğitim kullanıcı isteğini bekliyor.

# 21 Aralık — Kısa teknik savunma sunumu hazır

Kullanıcı projeyi tamamladığını bildirdi ve öğretim elemanının teknik sorularına hazırlanmak için kısa sunum istedi. Aktif kaynaklardan doğrulanan 10 slayt, konuşmacı soru-cevap notları ve çevrimdışı okuma kopyası hazırlandı; tüm slaytlar görsel kontrol edildi. SDLC, veri kaynakları, transfer öğrenme, iki gerçek MSSQL tablosu/görünümler ve normalizasyon tercihi açıklandı. Yeni hareket, yükleme veya donanım testi yapılmadı. [Sunum ve kapsam raporu](BTU_KISA_SUNUM_2026_12_21.md). Sırada sunum provası ve kullanıcının içerik düzeltmeleri var.

# 18 Aralık - Kamera Wi-Fi yeniden erişim denemesi (tamamlanmadı)

- Kullanıcı USB ile kamera kartını taktığını ve ardından iPhone paylaşımına bağlandığını bildirdi. Windows seri aygıt listesinde yalnız Bluetooth COM portları görüldü. PC'nin IP aralığı önceki Wi-Fi testiyle uyumlu hale geldi; eski kamera adresine anahtarlı salt okunur sağlık sorgusu WinError 10013 erişim kısıtlaması nedeniyle tamamlanamadı. Kartın güncel adresi, firmware'i ve erişilebilirliği doğrulanmadı. Yeni kod, yükleme veya hareket yok. Sırada tarayıcıda `/health` yanıtını kontrol etmek var. Önceki başarılı testin kapsamı: [8 Aralık raporu](WIFI_BAGLANTI_TESTI_2026_12_08.md).

- Kullanıcının tarayıcı ekranında önceki kamera IP adresi için ERR_CONNECTION_TIMED_OUT görüldü. USB tekrar kontrolünde yalnız Bluetooth COM3/COM4 mevcut; ARP sorgusu da sistem hatasıyla sonuçlandı. Kartın elektrik beslemesi ve iPhone ağına katılımı henüz doğrulanmadı; sırada güç göstergesi ve bağlı cihaz sayısını kontrol etmek var. Yeni geliştirme veya fiziksel hareket yok.

- Kullanıcı iPhone paylaşımında iki bağlantı olduğunu bildirdi. İkinci cihazın kamera olduğu henüz kanıtlanmadı; yerel komşu tablosu sorguları adres vermedi. Kamera beslemesi kesildiğinde bağlantı sayısının değişip değişmediği gözlenecek.

- Kullanıcı kamera USB kablosu çıkarılınca iPhone bağlantı sayısının ikiden bire düştüğünü doğruladı (Wi-Fi katılımına ilişkin fiziksel gözlem; HTTP erişimi ve cihazın IP kimliği henüz doğrulanmadı). PC yine aynı paylaşım alt ağında, yalnız Bluetooth COM portları mevcut; yerel komşu tablosu okunamadı. Sırada mevcut özel alt ağda yalnız sağlık uç noktasını kontrol ederek güncel kamera adresini tespit etmek var.

- Kullanıcının kendi PowerShell sağlık taramasında bir LAN adresi HTTP 401, önceki kamera adresi HTTP 000 döndürdü (ekran görüntüsü). Yeni adres adayında HTTP erişimi var; anahtarlı cihaz rolü doğrulaması henüz yapılmadı. Gerçek IP adresi yalnız yerel Wi-Fi kayıtlarında korunacak; firmware veya hareket değişikliği yok.

- Kullanıcı bir önceki gün aynı ağa farklı bir ESP bağladığını bildirdi. HTTP 401 veren adresin fiziksel kamera kartına ait olduğu varsayılmayacak; anahtarlı rol sorgusu ve gerekirse fiziksel güç ile adres eşleştirmesi yapılacak.

# 19 Aralık — 6 sensör + 8870 MSSQL canlı bağlandı; çift modlu (USB + Wi-Fi) tam akış yazılımları yüklendi

- **USB Tam Akış ve 6× HC-SR04 Canlı Doğrulama (`8899`):** Kamera (`COM9`) + 6× `HC-SR04` (`Giriş P13/P34: 23.2 cm`, `Kutu 1..5: 24.4 / 25.0 / 23.9 / 25.1 / 24.3 cm`) + Kanal (`30/60/90/120/150`, `5 ms`) + Kapak (`60°→130°`, `3.0 sn`, sürekli tutma) birlikte canlı doğrulandı. 6. giriş sensörü `5 sn` aralıklı `≤ 18 cm` otomatik tetikleme ve ayrı canlı kart eklendi.
- **1. Adım Tamamlandı — `8870` Sunum Paneli + MSSQL Canlı Entegrasyonu (`bfa60a6`):** `scripts.start_presentation --mssql --device` başlatıldı; `8899` üzerindeki `45` gerçek donanım ayırma kaydı ve 5 kutunun canlı `HC-SR04` telemetrisi SQL Server (`dbo.BtuApiEvents` ve `dbo.BtuApiTelemetry`) veritabanına aktarıldı ve canlı senkron çalışıyor (`online: true`, `storage: mssql`, `mode: device`), ayrıca dolu kutu (`≤ 4 cm` uyarısı) engellemesi eklendi.
- **2. Adım Canlı Doğrulandı — Kablosuz (`Wi-Fi`) Tam Akış + Bağımsız `5V` Besleme:** Kontrol ESP32'si bilgisayar USB kablosu (`COM8`) tamamen çıkarılıp harici `5V` klemens hattından beslenerek, Kamera ESP32'siyle birlikte yerel ağ üzerinden doğrulandı. Kablosuz 6 sensör okuması (`56.3 / 25.4 / 25.0 / 24.4 / 26.0 / 24.4 cm`) ve kablosuz tam ayırma çevrimi (`Kağıt %94.5 → Kutu 1 · 30°`, kanal `1.24 sn`, kapak `4.63 sn`, toplam `13.07 sn`, hatasız) başarıyla tamamlanıp SQL Server'a (`8870`, `hardware: 46`, `sorted: 41`) otomatik kaydedildi. DHCP IP keşifli tek tık başlatıcı (`SUNUM_BASLAT_KABLOSUZ.cmd`, `scripts/start_wireless_system.py`, `integrations/auto_sort/BASLAT_KABLOSUZ.cmd`) eklendi; `8899` panelinde `6. Sensör (P13/P34) Otomatik Başlat (≤ 35 cm)` başlangıçta otomatik mavi tikli (`entry_auto_enabled=True, threshold_cm=35.0`) açılacak şekilde kalıcı yapıldı ve `8899` ile `8870` panelleri aynı ağdaki telefondan da izlenip kontrol edilebilecek şekilde `--host 0.0.0.0` LAN erişimine açıldı. Kapak servosu güncel açıları kullanıcı kalibrasyonuyla `60° → 110°`, `3.0 sn` açık bekleme, `5 ms/derece` adım gecikmesi ve `hold_close: true` olarak kalıcı kaydedildi. [Rapor](WIFI_TAM_AKIS_VE_MSSQL_2026_12_19.md).
- **6. sensör boş hazne gösterimi (20 Aralık):** Kullanıcı elini `10–15 cm` tutunca sayı geldiğini, çekince `Yankı yok` yazdığını doğruladı; kablo sağlam, boş hazne sesi yansıtmıyor. `8899` kartı artık yankı yokken sarı hata yerine mavi `Önü Açık · Hazne Boş (Bekliyor)` gösteriyor (yalnız arayüz; tetik mantığı `≤ 35 cm` aynı).
- **8898 kutu açıları kalıcı kayıt düzeltmesi (20 Aralık):** Kullanıcı elle girdiği kutu açılarını kaydettiğinde eski değerlere döndüğünü bildirdi. Kök neden: `kanal.html` her `850 ms`'de `pollState()` ile `INPUT` dışı odaklarda kutuları sunucu `st.bins` değeriyle eziyordu; `kapak_ekrani.py` ve `kanal_ekrani.py` de ESP32 bağlı değilken `SETBINS` değerini dosyaya kaydetmiyordu. `binsDirty` kilidi, kayıt durum mesajı (`binSaveMsg`) ve çevrimdışı `SETBINS` kalıcı kaydı eklendi.
- **5 kutu dolu uyarısı ve engelleme eşiği 8.0 cm yapıldı (23 Aralık):** Kullanıcı gözlemiyle `7.7 cm` (%67.9) seviyesinde kutu taşmak üzere olduğundan, tüm 5 kutu için dolu uyarısı ve motor kilitleme eşiği `4.0 cm` yerine `≤ 8.0 cm` (`≥ %66.7 Dolu`, 3 ardışık geçerli okuma) olarak güncellendi (`otomatik_ayirma_sitesi.py`, `analiz.html`, `scripts/bin_level.py`).
- **6. sensör eşiği 40 cm yapıldı (22 Aralık):** Kullanıcı isteğiyle `6. Sensör (P13/P34)` otomatik başlatma eşiği varsayılanı ve canlı `8899` ayarı `35 cm`'den `40.0 cm`'ye güncellendi (`otomatik_ayirma_sitesi.py`, `analiz.html`).
- **22–23 Aralık gece durumu:**
  - Kontrol ESP32 (`172.20.10.5`) Wi-Fi üzerinden yeniden bağlandı; elektrik kesintisi sonrası eski `30°` açısına dönmemesi için `kapak_ekrani.py` içine `BIN` öncesi `SETBINS` otomatik senkronu eklendi (`4ea0d9c`). 6× `HC-SR04` sensörün tamamı (`0..5`: `32.5 / 19.4 / 12.3 / 19.6 / 25.6 / 25.4 cm`) canlı ve kayıpsız doğrulandı.
  - ESP32-CAM (`COM9`) USB olmadan harici 5V'ta kısa süre `VCC` (`3.3V`) pinine 5V verilmesi sonrası Wi-Fi ve işlemci sağlam kalsa da (`psram=1`), kamera lens modülü `Camera probe failed with error 0x105 (ESP_ERR_NOT_FOUND)` / `camera_not_ready` hatası vermeye başladı (şerit kablo çıkar-tak sonrası da değişmedi). Yedek kamera/ESP32-CAM veya B planı (telefon/USB kamera) sonraki oturuma bırakıldı.
- **Yeni kanal açıları sabitlendi (21 Aralık):** Kullanıcı kalibrasyonuna göre 5 kutu kanal açıları tüm ayar dosyaları, sunucular, arayüz ve firmware varsayılanlarında `[25°, 50°, 80°, 120°, 150°]` olarak güncellendi (`1: Kağıt 25°, 2: Plastik 50°, 3: Cam 80°, 4: Metal 120°, 5: Diğer 150°`). Eski `[20, 55, 85, 115, 145]` varsayılanları değiştirildi.
- **Ders rubriğine uyumlu Final Proje Raporu üretildi (21 Aralık):** Ders değerlendirme rubriği (`Çoklu Platform`, `MSSQL Veri Tabanı`, `SDLC`, `BM SKA` + `Yapay Zekâ/Bilgisayar Görüsü`, `IoT/Web Servisleri`, `Gömülü Yazılım/Otonom Sistemler`) ve örnek rapor şablonuna tam uyumlu rapor üretici (`scripts/build_final_report.py`) yazıldı. Teslime hazır kapaklı `.docx`, `.pdf`, `.html` ve `.md` çıktıları yerel `output/raporlar/` altında, kişisel veri içermeyen teknik sürüm ise [FINAL_PROJE_RAPORU.md](FINAL_PROJE_RAPORU.md) olarak üretildi.
- **9 slaytlık Sunum ve Kritik Soru–Cevap Notu hazırlandı (21 Aralık):** `scripts/build_presentation_deck.py` ile 16:9 tam ekran HTML/PDF sunum slaytları (`SDLC`, `MSSQL/3NF normalizasyon`, `TrashNet/RealWaste/Garbage Dataset/WaRP-C`, `MobileNetV1 v5`, fiziksel kalibrasyon ve kritik sorular) ve sunum öncesi okuma çalışma kağıdı yerel `output/raporlar/` içine üretildi.
- **Sıradaki (son) iş:** `120×150 cm` taban üzerinde nihai mekanik sabitleme, kablo düzenleme ve sunum provası.

# 14 Aralık — 5 kutu HC-SR04 doluluk sensörü canlı doğrulandı

- **Canlı doğrulama (`COM8`, `8899`):** `integrations/kanal_panel/firmware/src/main.cpp` ve `8899` paneline 6× `HC-SR04` `MEASURE/MEASURESET` desteği eklendi ve yüklendi. Beş kutu sensörünün tamamı (`Kutu 1..5`: `25.0 / 24.5 / 25.1 / 26.0 / 19.7 cm`, `seq: 654–655`) canlı olarak geçerli ölçüm vermeye başladı.
- **Sıradaki iş:** 6. hazne giriş sensörünün (`P13/P34`) bağlanıp otomatik nesne algılama tetiklemesinin eklenmesi, ardından Wi-Fi tam akış ve `8870` MSSQL + nihai montaj.

# 13 Aralık — Kamera (8890) + Kanal (8898) + Kapak (8897) birleşik 8899 USB akışı doğrulandı

- **Canlı doğrulanan ve sabitlenen ayarlar (`COM8` + `COM5`):**
  - **Kanal Servosu (`GPIO25`, port `8898`):** 5 kutu açıları `[30°, 60°, 90°, 120°, 150°]` (`1: Kağıt, 2: Plastik, 3: Cam, 4: Metal, 5: Diğer`), adım gecikmesi `5 ms/derece` (`integrations/kanal_panel/kanal_ayarlari.json`). Bozuk kanal servosu kullanıcı tarafından sağlam servo ile değiştirildi.
  - **Kapak Servosu (`GPIO26`, port `8897`):** Kapalı `60°`, Açık `130°`, açık kalma `3000 ms`, adım gecikmesi `10 ms/derece`, kapanış sonrası sürekli tutma `hold_close: true` (`integrations/kapak_panel/kapak_ayarlari.json`).
  - **Birleşik Otomatik Ayırma Paneli (`8899`, `integrations/auto_sort/`):** `COM5` kamera çekimi + `v5` sınıflandırma → `BIN 1..5` kanal yönlendirme → `LID1CYCLE` kapak aç/bekle/kapat çevrimi gerçek donanım üzerinde uçtan uca çalıştırıldı ve doğrulandı (`5/5` birim testi geçti).
  - **Sıradaki iş:** 5 kutu `HC-SR04` doluluk sensörlerinin testi, ardından 6. giriş sensörü (`P13/P34`), Wi-Fi tam akış ve `8870` MSSQL + nihai montaj.

# 12 Aralık — Güncel öncelikli durum (tarihsel)

Küçük/büyük servo kontrol modülleri, panelleri, ayarları ve özel testleri kullanıcı isteğiyle kaldırıldı. Kontrol kartına pasif yazılım yüklendi ve seri yanıtı doğrulandı. 8899 motorsuz kamera analiziyle sınırlı; geçmiş ve kamera/sensör kaynakları korunur. Geniş tarihsel dosya/yedek silme otomatik onay tarafından reddedildi, kullanıcı kapsam onayı bekleniyor. [Rapor](SERVO_KALDIRMA_2026_12_12.md). Aşağıdaki motor/Wi-Fi kontrol başarıları tarihsel; güncel çalışan işlev değildir.

# BTU — proje günlüğü ve güncel durum

## 8 Aralık — İki kartın Wi-Fi bağlantısı doğrulandı

Kullanıcının sonraki açık isteğiyle kamera ve kontrol ESP32’si iPhone ağına bağlandı; bilgisayardan anahtarlı sağlık sorgusu ve anahtarsız 401 doğrulandı. Yükleme öncesi tam flash/ayar yedekleri yerelde korundu. Motor PWM’leri 0; hareket/çekim/tam akış yapılmadı. 5 yardımcı test ve üç derleme (iki Wi-Fi + normal USB kontrol) başarılı. Sonraki iş USB 8899 tüm akış; en son Wi-Fi tam akış. [Rapor](WIFI_BAGLANTI_TESTI_2026_12_08.md).

## 8 Aralık — Wi-Fi için yalnız pasif hazırlık

Kullanıcı sırası: önce USB ile 8899 tüm akış kabulü, en son Wi-Fi geçişi. Örnek yapılandırma ve yerel ağ ön kaydı hazır; parola/ağ erişim doğrulaması yok. Motorlara ve kart yazılımlarına dokunulmadı. [Rapor](WIFI_HAZIRLIK_2026_12_08.md).

## Güncel Durum Özeti ve Açık İşler (6 Aralık 2026)

- **Otomatik tanıma + kanal + kapak analiz paneli (`8899`):** Kullanıcı hazne kapağı uzatma kablosu düşümünü giderdikten sonra kamera (`8890`), `SG90` kanal (`8898`, `[30°, 60°, 90°, 120°, 150°]`) ve `MG995` kapağı (`8897`, `180° → 135°`, `3000 ms`) adım adım doğruladı. İsteği üzerine `1: Kağıt, 2: Plastik, 3: Cam, 4: Metal, 5: Diğer` eşlemesiyle tek tuş otomatik ayırma ve canlı model analiz sitesi (`integrations/auto_sort/`, `http://127.0.0.1:8899/`) kuruldu; 4 Python birim testi ve JS kontrolü geçti ([rapor](OTOMATIK_AYIRMA_PANELI_2026_12_06.md)). Sırada `8899` üzerinden gerçek nesne atış kabulü ve `6× HC-SR04` + `8870` MSSQL entegrasyonu var.

- **Sunum MSSQL geçişi (3 Aralık):** Kullanıcı isteğiyle 8870 paneli mevcut proje SQL Server veritabanına bağlandı; 2 simülasyon olay + 10 telemetri aktarıldı, tekrar aktarım 0/0. Canlı sorgular ve tarayıcıdaki SQL Server bilgisi doğrulandı; 17 Python testi geçti. [Rapor](WEB_MSSQL_2026_12_03.md). Gerçek cihaz kabulü bekliyor.

- **Öne alınan web/veritabanı hazırlığı:** Sunum paneli, filtreli arşiv, CSV ve yalıtılmış simülasyon senaryoları hazır. SQLite kalıcılığı dahil 16 Python + 5 JS testi geçti. Gerçek birleşik donanım akışı ve yeni canlı MSSQL testi bekliyor. [Rapor](WEB_SUNUM_PANELI_2026_12_03.md). Yerel adres `http://127.0.0.1:8870`. İlgili kaynak/test/anonim rapor private GitHub main dalına gönderildi; uzak SHA doğrulandı (`31b6d50`).

- **GitHub durumu:** `origin/main` ve yerel `HEAD` `31b6d50489d007bd5cf1048233a96a9e39a13bca` ile eşleşiyor (`bereketis72/btu-projesi`, private).
- **Tamamlanan adımlar:**
  1. **Kamera modeli `v5` (`btu-mixed-mnv1-192-retrained-v5`):** INT8 test doğruluğu `%80,54 → %90,01`, validation `%81,32 → %91,58` ([rapor](YENIDEN_EGITIM_2026_12_02.md)).
  2. **Gerçek ESP32-CAM (`COM5`, `OV5640`) nesne testi:** Denenen tüm gerçek geri dönüşüm nesnelerinde 1. sıra sınıf doğru ([rapor](KAMERA_V5_GERCEK_NESNE_TESTI_2026_12_02.md)).
  3. **SG90 kanal mekanizması ve 5 kutu yönlendirmesi (`COM8`, `BTU_SERVO_ROLES_V4`, `GPIO25`, port `8898`):** `[58°, 74°, 90°, 106°, 122°]` ile 20+ geçiş doğrulandı; `integrations/servo_roles/SG90_KANAL_GUNCEL.json` kaydedildi ([rapor](KANAL_SG90_DOGRULAMA_2026_12_02.md)).
- **Şu anki adım (Sıradaki İş):**
  4. **Hazne ve kanal birleşimi:** Kullanıcının hazırladığı hazne (`20×35 cm` alt açıklık + `MG995` kapak `GPIO26`, port `8897`, profil `integrations/servo_roles/MG995_KAPAK_GUNCEL.json`: kapalı `180°`, açık `120°`, açık bekleme `3000 ms`, kapanış sonrası `5000 ms` tutup PWM kesme) ile döner `SG90` kanalının (`GPIO25`, port `8898`) fiziksel birleştirilmesi ve birlikte atık düşürme testi (`python integrations/servo_roles/servo_siteleri.py`).
- **Kalan adımlar:**
  5. **Montaj öncesi tüm bileşenlerin birlikte testi:** `6× HC-SR04` (`Kutu 1..5`: `TRIG 14/18/19/21/22`, `ECHO 35/36/39/32/33`; `Giriş`: `TRIG 13 / ECHO 34`) + `2 servo` + `ESP32-CAM` + `5V/3W` beyaz LED ile tam otomatik akış testi.
  6. **Sunumluk Web Dashboard + İlişkisel Veritabanı** (`backend/` + `web/` + `database/`).
  7. **`120×150 cm` tabana nihai sabit montaj ve kablolama.**

---

- **28 Kasım3Dservo bağlantı videosu hazır:** Kullanıcı yakın bağlantıyı gerçek video dosyasında istedi.31s/720pMP4üretildi;620karenin tamamı okundu, kontrolkareleri incelendi. Gövde/destek yakınplanda şeffaf, beyazkol ve kapakbağlantısı görünür. Şematik geometri; yeni fizikseltest veya sürekli tutma kodu yok. [Üretim ve sınırlar — eski servo kaydı kaldırıldı](MOTOR_SIFIRLAMA_2026_11_28.md).

- **28 Kasım gerçek hazne/sol dış SG90 animasyonu:** Son yedi fotoğraftaki dört duvar ve yan kanatlara göre genel/yakın iki bakış hazır. Gövde sabit, beyaz kol önerilen bağlantıyla kapakla aynı eksende dönüyor. Tut–az aç–kapat–tut hedefi gösterimdir; yeni hareket/yük testi ve sürekli tutma kodu yok. [Güncel anonim taslak — eski servo kaydı kaldırıldı](MOTOR_SIFIRLAMA_2026_11_28.md).

- **28 Kasım kapak çalışma amacı düzeltildi:** Yeni parça siparişi istenmiyor. Mevcut servo nesne öncesi ve nesne üzerindeyken kapağı tutacak; kanal hazır olunca az açıp nesneyi eğimli kanala bırakacak, geri kapatıp tutacak. Mandal/karşı ağırlık seçilmiş çözüm değil. SG90 yük yeterliliği ve sürekli tutma uygulanmış/doğrulanmış değil; mevcut panel STOP ile sinyali kesiyor. [Yerel kayıt — eski servo kaydı kaldırıldı](MOTOR_SIFIRLAMA_2026_11_28.md).

- **27 Kasım kapak yükünü taşıma alternatifi:** Kullanıcı kapalı kapağa nesne geldiğindeki taşıma sorununu belirtti. Mandal+sabit dayama, SG90 yalnız kilit açma, arka karşı ağırlıkla boş kapağı kapatma önerildi. Gerçek hazne/Ukanal/beş kutuyla birleşik3Dgösterim hazır; ek parçalar, denge ve yük doğrulanmadı. [Anonim taslak — eski servo kaydı kaldırıldı](MOTOR_SIFIRLAMA_2026_11_28.md).

- **27 Kasım üç açı karta yüklendi:** USB geri geldi; servo uygulaması hash doğrulanarak yüklendi.8892ekranı30/45/90çevrim yeteneklerini ve düğmelerini doğruladı. Henüz hareket gönderilmedi; sırada kullanıcının30derece denemesi ve gerçek gözlemi var. [Kayıt — eski servo kaydı kaldırıldı](MOTOR_SIFIRLAMA_2026_11_28.md).

- **27 Kasım 30/45/90° kapak çevrimleri:** Üç aç→1,5s bekle→kapat düğmesi üstte;25test ve servo derlemesi geçti. Flash COM8 kaybı nedeniyle başlamadı; USB dönüşü bekleniyor, yeni hareket yok. [Montaj kaydı — eski servo kaydı kaldırıldı](MOTOR_SIFIRLAMA_2026_11_28.md).

- **27 Kasım kapak 45° isteği:** Panel referansları1000/1500us yapıldı;20test geçti, motor hareketi yok. Yeniden başlatmada COM8 kayboldu; USB kartı görünmeden servis açılamıyor. Gerçek açı/yük doğrulanmadı. [Montaj kaydı — eski servo kaydı kaldırıldı](MOTOR_SIFIRLAMA_2026_11_28.md).

- **27 Kasım gerçek menteşe düzeltmesi:** Üç fotoğraf iki menteşenin 20 cm kısa kenarda olduğunu gösterdi; önceki 35 cm kenarlı animasyon mevcut montaj değildir. SG90 dış yanda ortak eksende yalnız geçici yerleşim önerisi; bağlantı kulağı elde sayılmıyor. Yeni hareket/yük/açı doğrulaması yok. [Montaj kaydı — eski servo kaydı kaldırıldı](MOTOR_SIFIRLAMA_2026_11_28.md).

- **27 Kasım3D kapak montaj taslağı hazır:** Kullanıcı hazne/kapak/SG90 yerini animasyonda istedi.20×35cm taban,35cm uzun kenarda menteşe ve dışta sabit/coaxialSG90 önerisi; beş montaj aşaması, dört bakış ve örnek90° hareket hazır. Gerçek fotoğraf/uyum/yük doğrulaması yok. JS/oynatma/geometri kontrolleri geçti; anonim kaynak/açıklama/README66fcee6 ile private GitHub'a gönderildi, uzakSHAdoğrulandı. [Taslak ve sınırlar — eski servo kaydı kaldırıldı](MOTOR_SIFIRLAMA_2026_11_28.md), [yerel montaj kaydı — eski servo kaydı kaldırıldı](MOTOR_SIFIRLAMA_2026_11_28.md).

- **27 Kasım kapak montajına başlama isteği:** Kullanıcı hazır olduğunu bildirdi. SG90 kapak/MG995 kanal ayrımı ve20×35cm hazne altı kaydı korundu. Yeni bağlantı/montaj veya hareket yok; ilk adım enerjisiz güncel alt kapak/menteşe veSG90 fotoğrafıyla gerçek yerleşimi görmek. [Montaj başlangıcı — eski servo kaydı kaldırıldı](MOTOR_SIFIRLAMA_2026_11_28.md).

- **27 Kasım kapak montaj planı ve GitHub kuralı:** Kullanıcı kapak–motor montajını27KasımCuma veya28KasımCumartesi yapacağını belirtti; önceki yalnızCumartesi planı esnetildi. Yeni fiziksel montaj/gerçek açı/yük sonucu bildirilmedi, bugün motor komutu gönderilmedi. Kalıcı gönderim talimatının AGENTS.md veGitHub rehberi değişiklikleri f7ef1d9 ile private origin/main'e gönderildi, uzak tamSHA doğrulandı. İlgili kaynakları her anlamlı geliştirme sonrası gönderme kuralı artık depoda da var; yerel özel notlar hariç.

- **26 Kasım kalıcı her geliştirmede GitHub talimatı:** Kullanıcı gerekli değişikliklerin atlanmadan gönderilmesini tekrar istedi. AGENTS.md veGitHub hazırlık rehberi ilgili kaynak/test/anonim belgeleri her anlamlı geliştirme sonunda commit/push etme ve uzakSHA'yı doğrulama kuralıyla güncellendi. Yerel özel çalışma kayıtları/hamveri/anahtarlar hariç; repo private kalacak. Bu kuralın kendi gönderimi de tamamlanacak, yerel yazım gönderim sayılmayacak.

- **26 Kasım gerekli kaynaklar GitHub'a gönderildi:** Kullanıcının hatırlatması üzerine servo paneli, beş kutu/kapak referansları, USB toparlanması, iki tanılama kaynağı,20test ve anonim kullanım rehberi dahil11dosya a581dc0 commit'iyle private origin/main'e gönderildi. UzakSHA doğrulandı. Üç firmware derlemesi geçti; kişisel fotoğraf/hamlog/kurulum ve ayrıntılı çalışma notları eklenmedi, motor hareketi/yükleme yapılmadı. [Yerel gönderim makbuzu](GITHUB_GONDERIM_2026_11_26.md).

- **26 Kasım kutu numaraları ve cumartesi planı:** Kullanıcı Hedef1..5'in Kutu1..5'e bire bir eşlenmesini belirtti; ekran adları güncellendi. Gerçek kutu yönü/açı/isabet ve atık sınıfı ataması doğrulanmış sayılmaz. Kapak açılımı/montajı28KasımCumartesi yapılacak; bugün yeni hareket veya montaj yok, otomatik hatırlatma istenmedi. [Eşleme ve plan — eski servo kaydı kaldırıldı](MOTOR_SIFIRLAMA_2026_11_28.md).

- **26 Kasım MG995 beş hedef yüklendi:** Kullanıcının16° isteği komşu hedefler arasında olarak uygulanıp merkeze göre−32/−16/0/+16/+32° nominal referanslar eklendi; gerçek açı henüz ölçülmedi.20Python testi, JS yetenek kilidi ve ESP32 derleme geçti. COM8 uygulama ROM yüklemesi/hash başarılı; yeni panel19260/8892 BIN_CAPS desteğini doğruladı. Motor hareketi gönderilmedi; sırada kanaldan ayrıkHedef3/Merkez denemesi var. [Beş hedef raporu — eski servo kaydı kaldırıldı](MOTOR_SIFIRLAMA_2026_11_28.md).

- **26 Kasım MG995 USB hazır:** Kullanıcı tekMG995/kanal ayrık bağlantı tarifine hazır dedi. PanelCOM8/yetenek doğru, yalnızDurdur200 ve sinyal kapalı onayı alındı; hareket yok. Harici adaptör takılı bildirimi bekleniyor. [Devam](MOTOR_MEKANIZMA_DEVAM_2026_10_17.md).

- **26 Kasım MG995 iki-konum hazırlığına geçiş:** Kullanıcı aynı denemeyi büyük motor için istedi. Aynı firmware/P26 ekranı kullanılacak; sayfa tekSG90/MG995 olarak etiketlendi. Önce enerji kesilipSG90 ayrılarak kanaldan ayrıkMG995 bağlanacak. Motor değişimi/gerçek90°/yüklü hareket henüz yok. [Motor devamı](MOTOR_MEKANIZMA_DEVAM_2026_10_17.md).

- **26 Kasım USB yeniden tanınma hatası onarıldı:** AynıCOM8 Silabser1 olarak yeniden görünmüş, eski panel tanıtıcısı WriteFile hatası vermişti. Hareket öncesi pasif kimlik/STOP ile yeniden açma eklendi; hareketler otomatik tekrar edilmez.18test geçti. Yeni panel18716; gerçek tek CLOSE/sonSTOP HTTP200 veACK, sonPWM kapalı. OPEN veya gerçek90° yok; fiziksel kapalı referans kullanıcı gözlemi bekleniyor. [Kanıt ve sınırlar — eski servo kaydı kaldırıldı](MOTOR_SIFIRLAMA_2026_11_28.md).

- **26 Kasım iki konumlu servo yazılımı yüklendi:** Kullanıcı kapak bağlantısını ayırdığını bildirdi. İlk yükleme%80'de kesildi; yalnız uygulama ROM yöntemiyle277.504bayt/53,3sn/hash başarılı yazıldı. Yeni panel22512/COM8/8892; gerçek STATUS/CAPS ve `lid_presets=true`,HTTP200. Hareket gönderilmedi; sırada kapaktan ayrık halde Kapalı konum referansı var. Gerçek90° ve yük hâlâ açık. [Yükleme ayrıntısı — eski servo kaydı kaldırıldı](MOTOR_SIFIRLAMA_2026_11_28.md).

- **26 Kasım90° kapak hazırlığı, henüz yüklenmedi:** Kullanıcı kapalıdan toplam90° açılma istedi ve servonun kapağa bağlı olduğunu bildirdi. Geniş hareket gönderilmedi; önce bağlantıyı ayırması istendi. CLOSE/OPEN iki nominal referans, pasifCAPS ve düğme kilidi hazır; ESP32 derleme,14Python testi veJS yetenek kilidi geçti. Gerçek90°, yük ve mekanik açılma doğrulanmadı. Çalışan hizmet/kart henüz eski küçük hareket sürümünde. [Hazırlık ve sıradaki iş — eski servo kaydı kaldırıldı](MOTOR_SIFIRLAMA_2026_11_28.md).

- **26 Kasım servo paneli yanıt kaybı düzeltildi:** Kullanıcı hata ekranı gönderdi; günlükte3HTTP200 sonra503 vardı, fiziksel neden kesinleşmedi. Parçalı yanıt birleştirme, yalnız STATUS/STOP tek tekrar ve ilk hatayı koruma eklendi;10test geçti. Doğrulanmış eski hizmet yeniden başlatıldı (yeni3332/COM8). Gerçek panelden STOP ve tek kısa RIGHT/sonSTOP200 ve kart onayları alındı; son PWM kapalı. Yeni mekanik hareket gözlemi henüz yok. [Düzeltme ve kanıt — eski servo kaydı kaldırıldı](MOTOR_SIFIRLAMA_2026_11_28.md).

- **26 Kasım SG90 hareketi kullanıcıca doğrulandı; kendi kontrol ekranı hazır:** Kullanıcı yeni ortak GND tarifinden sonraki kısa komutta hareket ve ses olduğunu bildirdi. Yüksüz kısa hareket doğrulandı, kapak/yük/açı açık. Kullanıcının kendisi kullanabilmesi için `SERVO_KONTROL.cmd` ve8892 yerel düğme ekranı eklendi;6birim testi veJS/PS sözdizimi geçti. Gerçek hizmet COM8/HTTP200 açıldı, panel düğmesinden hareket henüz kullanıcı bekliyor. Hizmet kontrol USB portunu kalıcı tutar; ikinci seri bağlantı açılmayacak. [Kullanım ve kanıt — eski servo kaydı kaldırıldı](MOTOR_SIFIRLAMA_2026_11_28.md).

- **26 Kasım yeni GND ile kısa SG90 komutu:** Kullanıcı adaptörü takılı bildirdi. ARM/LEFT/RIGHT/CENTER kısa dizisi onaylandı; STOP/PWM kapalı. Gerekçe ortak GND konumunun değişmesidir; gerçek hareket/ses kullanıcı gözlemi bekleniyor. [Son deneme — eski servo kaydı kaldırıldı](MOTOR_SIFIRLAMA_2026_11_28.md).

- **26 Kasım yeni ortak GND ile SG90 USB hazır:** Kullanıcı direnç ölçüm kolu ayrılmış, klemensli servo tarifine hazır ve USB takılı dedi. COM8 STATUS/servo_test/PWM kapalı doğrulandı. Adaptör takılı bildirimi bekleniyor; henüz yeni hareket gönderilmedi. [Son bağlantı — eski servo kaydı kaldırıldı](MOTOR_SIFIRLAMA_2026_11_28.md).

- **26 Kasım diğer GND ve servo yazılımına dönüş:** P12–P13 arasındaki GND tarifine hazır sonrası ADC ortanca155mV (142–298) çıktı; önceki925mV'ye göre düştü, kesin GND arızası teşhisi değil. Servo test yazılımı57600baud53,917sn/hash başarılı geri yüklendi, STATUS/PWM kapalı doğrulandı. Motor komutu yok; sırada SG90'ı bu ortak GND konumuyla yeniden bağlamak var. [Gerçek sonuç ve hazırlık — eski servo kaydı kaldırıldı](MOTOR_SIFIRLAMA_2026_11_28.md).

- **26 Kasım ADC sıfır referansı geçmedi:** Kullanıcı yalnız P34→GND veUSB hazır dedi; ADC142–2670mV,ortanca925mV değişken çıktı. Gerçek GND sürekliliği/ADC yolu hâlâ belirsiz. Sırada yalnız GND ucunu P12–P13 arasındaki diğer GND pinine taşıyarak ayırmak var; motor/adaptör ayrık kalacak. [Sıfır kontrolü — eski servo kaydı kaldırıldı](MOTOR_SIFIRLAMA_2026_11_28.md).

- **26 Kasım ADC kart pin fotoğrafı:** Mor kablolar P34 ve GND etiketlerinde doğru görünüyor. Sırada breadboard/DC ayrılarak yalnız P34→GND tek jumperla ADC sıfır referansı var; yeni firmware gerekmiyor. Bu test henüz yapılmadı. [Ayırıcı kontrol — eski servo kaydı kaldırıldı](MOTOR_SIFIRLAMA_2026_11_28.md).

- **26 Kasım adaptör kapalıyken de ADC3145mV:** Kullanıcı adaptörü çıkarma tarifine hazır dedi; aynı devrede tek okumada yine3145mV sabit. Bu değer adaptör çıkışı değildir; yüksek adaptör voltajı sonucu çıkarılmayacak. Sırada mevcut iki mor kablonun ESP32 pin etiketlerini yakın fotoğrafla doğrulamak var; adaptör kapalı kalacak. [Karşılaştırma — eski servo kaydı kaldırıldı](MOTOR_SIFIRLAMA_2026_11_28.md).

- **26 Kasım ADC beklenenden yüksek:** Bölücü fotoğrafları sonrası izinli tek okumada P34=3145mV (31 örnekte aynı), yaklaşık1667mV beklentisine uymuyor; ADC üst sınıra dayanmış olabilir. Kodun9435mV kaynak tahmini gerçek adaptör ölçümü sayılmayacak. Kullanıcıya adaptörü çıkarması söylendi; sırada bugünkü adaptör OUTPUT etiketi var. Motor komutu/tekrar ölçüm yok. [Gerçek okuma ve sınırlar — eski servo kaydı kaldırıldı](MOTOR_SIFIRLAMA_2026_11_28.md).

- **26 Kasım ADC yazılımı yüklendi, okuma engellendi:** Kullanıcı adaptör takılı olduğunu yineledi. COM8'e `dc_voltage_test`36,013sn/hash başarılı yüklendi. Bölücü fotoğrafla doğrulanmadığından enerjili ADC okuması otomatik onay incelemesince reddedildi; hiçbir ADC ölçümü alınmadı. Sırada adaptör çıkarılmışken bağlantı fotoğrafını kontrol etmek var. [Ret gerekçesi ve gerçek durum — eski servo kaydı kaldırıldı](MOTOR_SIFIRLAMA_2026_11_28.md).

- **26 Kasım besleme bölücüsü hazır bildirimi:** Kullanıcı2k/1k dirençli ADC ölçüm tablosuna hazır dedi; yeni fotoğraf yok. Motorsuz `dc_voltage_test` yazılımı derlendi, henüz yüklenmedi ve besleme ölçülmedi. Önce fotoğrafla bölücü doğrulanacak; adaptör kapalı kalacak. [Tek bağlantı tablosu ve kapsam — eski servo kaydı kaldırıldı](MOTOR_SIFIRLAMA_2026_11_28.md).

- **26 Kasım PWM sonucu düzeltildi — gerçek ölçüm PASS:** Jumper fotoğrafı ve LEVELS0/1 kontrolü geçti. İlk PWM FAIL ölçüm kodundaki30ms düşük-darbe zaman aşımından kaynaklanıyordu;60ms düzeltmesi yüklendi. P34 üzerinden1400/1500/1600µs darbelerin her biri8/8,20.000µs periyotla ölçüldü. P26 sinyali mevcut motorsuz bağlantıda doğrulandı; servonun harici5V beslemesi ve soket yolu açık. Kartta hâlâ teşhis uygulaması/PWM kapalı. Sırada1k/2k direnç hazırlığıyla besleme ölçümünü ayırmak var. [Düzeltme ve ham kanıt — eski servo kaydı kaldırıldı](MOTOR_SIFIRLAMA_2026_11_28.md).

- **26 Kasım P26–P34 fotoğrafı:** İki jumper ucu etiketlerde doğru görünüyor. Sabit seviye ayrımı için LEVELS kodu derlendi; USB çıkarılması isteği sonrasında COM8 bulunamadığından yükleme flash yazmadan durdu. LEVELS henüz kartta değil; sırada yalnız USB'yi yeniden takmak var. [Ölçüm devamı — eski servo kaydı kaldırıldı](MOTOR_SIFIRLAMA_2026_11_28.md).

- **26 Kasım gerçek PWM giriş ölçümü başarısız:** Kullanıcı P26–P34 jumperını ve yalnız USB bağlantısını hazır bildirdi. Ayrı teşhis yazılımı COM8'e yüklendi (ilk aktarım kesildi,57600baud tekrar/hash başarılı). Kartta şimdi `pwm_loopback_test` var. P34'te1400/1500/1600µs için0/8 geçerli darbe; PWM test sonunda kapalı. Motor/P26 arızası henüz kesin değil; sırada jumperın gerçek pinlerini fotoğrafla doğrulamak var. [Ölçüm raporu — eski servo kaydı kaldırıldı](MOTOR_SIFIRLAMA_2026_11_28.md).

- **26 Kasım MG995 de hareket etmedi:** Kullanıcı karşılaştırmaya hayır dedi. Motor denemeleri durduruldu; sırada harici adaptör kapalıyken P26→P34 geri bağlantısıyla gerçek PWM ölçümünü ayırma önerisi var. Henüz bağlantı, ölçüm kodu/yükleme veya sonuç yok. [Güncel teşhis sınırları — eski servo kaydı kaldırıldı](MOTOR_SIFIRLAMA_2026_11_28.md).

- **26 Kasım MG995 karşılaştırması gönderildi:** Kullanıcı motor değişimi ve beslemeleri hazır bildirdi. Aynı P26/1400–1600µs kısa hareket dizisi onaylandı, STOP sonrası PWM kapalı. Büyük motorun fiziksel hareket/ses sonucu henüz bekleniyor. [Kayıt — eski servo kaydı kaldırıldı](MOTOR_SIFIRLAMA_2026_11_28.md).

- **26 Kasım SG90 jumper değişimi çözmedi:** Kullanıcı kolun yine hareket etmediğini bildirdi. Aynı SG90 komutu tekrar edilmeyecek; sırada enerjisiz motor değişimiyle aynı hattın yüksüz MG995 üzerinde karşılaştırılması önerisi var. Motor arızası henüz kesin değil. [Güncel sonuç — eski servo kaydı kaldırıldı](MOTOR_SIFIRLAMA_2026_11_28.md).

- **26 Kasım sinyal jumperı sonrası SG90 kontrolü:** Kullanıcı değişim tarifine hazır dedi; kısa sağ–sol dizisi yeniden gönderildi, seri yanıtlar ve STOP/PWM kapalı son durum doğrulandı. Tek değişken sinyal jumperı; fiziksel hareket gözlemi bekleniyor. [Deneme ve sınırlar — eski servo kaydı kaldırıldı](MOTOR_SIFIRLAMA_2026_11_28.md).

- **26 Kasım SG90 sağ–sol fiziksel kabul başarısız:** Kullanıcı yeniden ses gelmediğini bildirdi; hareket kanıtı yok. Yeni komut tekrarı durduruldu. Sıradaki ayırıcı kontrol servo uçlarındaki gerçek DC beslemedir; multimetre varlığı sorulacak. Servo arızası henüz teşhis edilmedi. [Kayıt — eski servo kaydı kaldırıldı](MOTOR_SIFIRLAMA_2026_11_28.md).

- **26 Kasım kısa SG90 sağ–sol komutu:** Kullanıcı adaptörü takılı bildirdi. ARM1500→LEFT1400→RIGHT1600→CENTER1500 µs komutları onaylandı; ardından STOP/armed0 doğrulandı. Gerçek hareket ve ses kullanıcı gözlemi bekliyor; henüz fiziksel başarı sayılmaz. [Kayıt — eski servo kaydı kaldırıldı](MOTOR_SIFIRLAMA_2026_11_28.md).

- **26 Kasım beyaz jumper yorumu düzeltildi:** Kullanıcı beyaz jumperın servo **kahverengi** ucuna bağlı olduğunu bildirdi; DC − hattında kalacak. Önceki kırmızı/beyaz eşlemesi ve + hattına taşıma önerisi yanlıştı, kablolama arızası kanıtı değildir. Kullanıcı USB'yi yeniden taktı; COM8 STATUS PWM kapalı döndü. Harici adaptörün yeniden takıldığı henüz bildirilmedi, hareket gönderilmedi. [Güncel düzeltme — eski servo kaydı kaldırıldı](MOTOR_SIFIRLAMA_2026_11_28.md).

- **26 Kasım SG90 kablolama hatası fotoğrafta görüldü:** Servonun kırmızısından gelen beyaz jumper, ESP32 GND mor jumperıyla aynı klemense bağlı. Enerji kesilerek kırmızı→DC +, kahverengi→DC −/ortak GND düzeltmesi tarif edildi; uygulanması ve gerçek besleme henüz doğrulanmadı. Yeni motor komutu gönderilmedi. [Fotoğraf değerlendirmesi — eski servo kaydı kaldırıldı](MOTOR_SIFIRLAMA_2026_11_28.md).

- **26 Kasım SG90 fiziksel sonucu:** Kullanıcı orta referans komutunda hareket ve ses olmadığını bildirdi. Seri onay fiziksel başarı sayılmadı; servo mevcut konumu ve besleme/kablolama belirsiz. Komut tekrarlanmadı; sırada enerjisiz bağlantı fotoğrafı kontrolü var. [Ayrıntı — eski servo kaydı kaldırıldı](MOTOR_SIFIRLAMA_2026_11_28.md).

- **26 Kasım SG90 orta referans komutu gönderildi:** Kullanıcının hazır bildiriminden sonra COM8'e 0,8 saniye ARM/1500 µs ve ardından STOP gönderildi. Kart aç/kapat yanıtı verdi; son `armed=0 pulse_us=0`. Beyaz kolun fiziksel hareketi kullanıcı gözlemi bekliyor; kapak/yük/açı kabulü yok. [Kayıt — eski servo kaydı kaldırıldı](MOTOR_SIFIRLAMA_2026_11_28.md).

- **26 Kasım SG90 hazırlığı:** Kullanıcı bağlantıları hazır bildirdi. Kontrol kartı COM8; yalnız STATUS ile `BTU_SERVO_TEST pin=26 armed=0 pulse_us=0 timeout_ms=5000` alındı. Yeniden yükleme veya hareket komutu yok. Sıradaki adım kapaktan ayrık SG90 için harici adaptörü kullanıcının prize takması; ardından kısa orta referans hareketi. [Deneme kaydı — eski servo kaydı kaldırıldı](MOTOR_SIFIRLAMA_2026_11_28.md).

- **26 Kasım hazne ve kapak güncellemesi:** Kullanıcı haznenin yapıldığını ve altının **20 × 35 cm** kesildiğini bildirdi. Kapak atığı kanala bırakacak sınırlı açıyla açılacak; gerçek açı belirlenmedi. Menteşe/SG90 bağlantısı için üç boyutlu anlatım hazırlandı; fiziksel montaj/yük testi yapılmadı. Kullanıcının düzeltmesine göre **10 mm mil sipariş edilmedi**; görülen metal parça MG995 braketidir. Eski sepet kayıtları teslim sayılmaz. [Güncel fiziksel bilgiler ve taslak sınırları — eski servo kaydı kaldırıldı](MOTOR_SIFIRLAMA_2026_11_28.md).

- **26 Kasım kamera paneli yeniden açıldı:** 8890 sunucusu çalışmıyordu. USB takıldıktan sonra güncel PnP/registry denetiminde CH340 COM5 OK bulundu. Gerçek panel başlatıldı; /health doğru proje, COM5 ve test_mode=false döndürdü. Yeni fotoğraf, firmware veya motor testi yok. [Kayıt](KAMERA_PANELI_2026_11_26.md).

- **26 Kasım mekanik envanter ve yerleşim düzeltmesi** Asıl Btu sipariş sohbetinde Mermak UFL000 Ø10mm yatak, n11 10mm mil ve Amazon MG995 metal braket bulundu. Sonraki çıkarma önerisi teslim yokluğu sayılmayacak. Kullanıcı döner parçanın elde olduğunu bildirdi.120 ×150cm taban,120cm kenarda kavisli kutular ve işaretlenmiş65cm deneme ekseni kaydedildi. Hesaplama şimdilik bırakıldı, döner mekanizma öncelikli. [Kaynak ve sınırlar](ENVANTER_DUZELTME_2026_11_26.md).

**Son kayıt: 26 Kasım 2026, Europe/Istanbul.** Bu belge mevcut kodu, tarihli raporları ve kullanıcı tarafından doğrulanan fiziksel adımları birleştiren başlangıç noktasıdır. Ayrıntılı ham kayıtlar ve eski raporlar korunur. Geçmişin her sohbet adımı için eksiksiz bir Git geçmişi olduğu iddia edilmez.

## Şimdi kaldığımız yer

- **18 Kasım USB kamera paneli yeniden açıldı:** Kullanıcı USB'yi taktığını bildirdi. Windows CH340 aygıtınıCOM5'te gösterdi;8890 dinleyicisi yoktu. Gerçek kamera paneliCOM5 ile başlatıldı, `/health` yanıtında `btu-camera`, `test_mode=false`,WB1/LENC0 doğrulandı. Fotoğraf çekimi/model sonucu ve kart firmware durumu bu adımda henüz sınanmadı. Kullanıcı8890 sayfasını yenileyip nesneyle çekim yapacak.

- **2 Kasım 2026 — tahta alındı, montaj sınav haftası sonrasına bırakıldı:** Kullanıcı tahtayı aldıklarını bildirdi. Satın alınan ürünün gerçek ölçüsü, malzemesi ve kalınlığı ayrıca bildirilmedi; önceki teklif adayları satın alınmış ürünle eşleştirilmedi. Yeni montaj/bağlantı/test yapılmadı. Dönüşte önce eldeki taban üzerinde kutuları yapıştırmadan kavisli yerleştirip kanal erişimini kontrol edeceğiz. Otomatik hatırlatma istenmedi. [Taban devam notu](TABAN_VE_ISKELE_PLANI_2026_10_17.md).

- **30 Ekim son taban bütçe/ölçü düzeltmesi:** Kullanıcı120 ×150cm,10mm kalınlık ve1000TL üst sınır istedi. Büyük pazar yerleri/levha satıcılarında üç koşulu birlikte sağlayan doğrulanmış ilan bulunamadı; Amazon erişimi sınırlı.937,50TL gösteren15mm marin farklı kalınlıkta ve birim/fiyat/kesim/teslim teyidi gerektiren adaydır. Sipariş yok. [Güncel araştırma](TABAN_TEDARIK_2026_10_30.md).

- **30 Ekim taban tedarik araştırması:** Kullanıcı150 ×120cm taban için Kayseri/internet satıcısı istedi. Firma sitelerinden üç Kayseri adayı ve bir çevrimiçi özel ölçü seçeneği bulundu; tek adet kesim/teslim/fiyat teyidi yok.18mm kontrplak yalnız teklif adayıdır; sipariş, ödeme, malzeme onayı veya fiziksel işlem yapılmadı. [Araştırma](TABAN_TEDARIK_2026_10_30.md).

- **28 Ekim kurulum ve başlatma üçüncü adımı:** Sabit Python yolu/COM5 varsayımı kaldırıldı; ortak Python seçimi, donanımsız `-Check`, proje/hizmet/gerçek-test kip kimliği ve sınırlı başlatma beklemesi eklendi. Takip varsayılanı SQLite/demo; MSSQL açıkça seçilir.38 farklı Python testi ve iki Windows PowerShell ön kontrolü geçti. İlk sandbox HTTP engeli ayrıca kaydedildi. Gerçek USB/MSSQL veya başka bilgisayarda temiz kurulum yok; mekanik ve fiziksel kabul açık. [Rapor](BASLATICI_KURULUM_2026_10_28.md), [kurulum rehberi](KURULUM.md).

- **28 Ekim takip ve veri akışı ikinci adımı:** Gecikmiş ölçümün kendi zamanı, eksik/hatalı/eski ayrımı, istemcide ölçüm ömrü, geçmiş açıkken devam eden durum sorgusu ve hata sonrası temizleme/toparlanma eklendi.34 Python+10 Flutter+5 web testi geçti; Flutter analiz ve web derlemesi doğrulandı. Bellek SQLite/sahte HTTP ve geçici simülasyon önizlemesi kullanıldı; gerçek USB/MSSQL/telefon testi yok. Timestamp'siz cihaz verisinde kuyruk yaşı hâlâ bilinmez. [Rapor ve sınırlar](TAKIP_VERI_AKISI_2026_10_28.md).

- **28 Ekim donanımsız kontrol adımı tamam:** Kullanıcı birinci yazılım adımını istedi. Yüksek skorlu ama belirsiz/filtre uyuşmaz tahminin karar köprüsünde kabul edilmesi açığı düzeltildi; `uncertain_prediction` ret ve giriş boşalma kilidi eklendi. Dolu/sensör hatası/düşük skor/tekrar nesne kuralları kontrol edildi.21Python/izoleHTTP testi ve PC C++ çekirdek senaryoları geçti. C++ üretim çekirdeği değişmedi; USB, firmware yükleme, motor veya MSSQL yok. Gerçek kabul ve mekanik montaj açık. [Çalışma raporu](KONTROL_AKISI_2026_10_28.md).

- **28 Ekim 30cm kanal önerisi geri çekildi:** Kullanıcı150 ×120cm taban ve görseldeki kavisli beş kutuya erişen kanal planını tekrar doğruladı.30cm modül/parça önerisi uygulanmayacak; çizildi/kesildi kabul edilmedi. Kavisli ön plandaki65cm yatay erişim ve30cm düşüm yaklaşık71,6cm eğimli kanal verir; bu nihai kesim onayı değildir. Sonraki çalışma mevcut kavisli planı esas alacak, keyfi kısa kanal bölümüne dönülmeyecek. [Düzeltme](MOTOR_MEKANIZMA_DEVAM_2026_10_17.md).

- **28 Ekim tahta beklemeden kanal hazırlığı:** Kullanıcı somut üretime geçmek istedi. İlk düz bölüm için30 ×12cm taban+iki30 ×5cm yan duvar önerildi; nominal30 ×22cm yerleşim eski31 ×50cm rezervle uyumlu. Bu30cm son kanal boyu değil; gerçek erişim, ek/destek ve akış doğrulaması açık. Henüz kesildi/yapıştırıldı veya servo bağlantısı yapıldı sayılmadı. [Öneri ve sınırlar](MOTOR_MEKANIZMA_DEVAM_2026_10_17.md).

- **28 Ekim kanal malzemesi kaydı düzeltildi:** Kullanıcı envanterin önceki sipariş/gelen parça kayıtlarından bilinmesini istedi. Kayıtlı kanal/kapak prototipi malzemesi kutulardan kalan fotoblok; hazır kanal siparişi kayıtta yok. MG995/SG90 ve kolları doğrulanmıştı. Ayrı döner yatak/mil/rulman/iskele satın alınmış varsayılmayacak; tam sipariş envanteri yeniden kullanıcıya sorulmayacak. Sonraki hazırlık uzun fotoblok artıklarını ayırmak; nihai boy/yeterlilik ve yeni montaj henüz yok. [Malzeme düzeltmesi](MOTOR_MEKANIZMA_DEVAM_2026_10_17.md).

- **28 Ekim kanal ve servo mekanizmasına öncelik:** Kullanıcı kanalı ve servoları ayrı mekanizma olarak hazırlayıp sonra ana tabana monte etmek istiyor. SG90 bırakma kapağı/MG995 yönlendirme görevleri korunuyor; ayrı döner destek hâlâ gerekli ve elde olduğu doğrulanmadı. Sırada kanal malzemesi ile mil/yatak/döner destek envanterini netleştirmek var. Kesin kanal boyu, yeni montaj veya motor hareketi henüz yok. [Motor devam notu](MOTOR_MEKANIZMA_DEVAM_2026_10_17.md).

- **26 Ekim kalıcı public hazırlık isteği:** Kullanıcı public geçişinde gereksiz geliştirme kalıntılarının ayıklanmasını özellikle hatırlatmamızı istedi. Görünürlük değiştirilmeden önce dosya ağacı ve Git geçmişi incelenecek; gerekli kaynak/test/eğitim yeniden üretim bilgisi korunurken tekrarlı/geçici içerik sadeleştirilecek. Bugün silme, geçmiş yeniden yazma veya public geçişi yapılmadı. [Zorunlu public hazırlığı](GITHUB_HAZIRLIK.md#public-geçişinden-önce-zorunlu-sadeleştirme).

- **24 Ekim ilkprivate sürüm GitHub'da:**285denetlenmiş dosya `dcfea6c` ilkcommit'iyle `bereketis72/btu-projesi` main dalına gönderildi. Yerelözelveri/anahtar/araçıktı hariç, aktifINT8model ve lisanslar dahil. RepoPrivate; commit e-postası noreply, globalayarlar değişmedi. Eskiçalışmalara geriye dönük sahteGitgeçmişi üretilmedi. [Gönderim ve kapsam](GITHUB_BASLANGIC_2026_10_24.md).

- **24 Ekim privateGitHub yetkisi ve depo açılışı:** Kullanıcı artık değişiklikleri GitHub'da saklamayı istedi. `bereketis72/btu-projesi` private oluşturuldu; parola alınmadı. YerelGit/main başlatıldı, ilk dosya ve gizli bilgi denetimi sürüyor. İlkcommit/push henüz doğrulanmadı. Gelecektepublicniyeti bugünpublicyapma yetkisi sayılmadı. [Başlangıç kaydı](GITHUB_BASLANGIC_2026_10_24.md).

- **23 Ekim kamera hata ve bağlantı çalışması tamamlandı donanımsız kapsamda:**12eski hata karesi incelendi; bazıcametiketli çekimlerde hedef yerine el/çevre var. Modelv4/etiket kapsamı ve flaşbilgisi eksikleri ayrıldı, etiket/model/eşik değiştirilmedi. Portkilidi/aygıtyok/USBkopması/uyumsuzprotokol için ayrık hata kodu ve metin, boundedyanıtbekleme, ilkhatanın korunması, gerçekJPEGdoğrulama ve fileHTMLyönlendirmesi eklendi.29test+JSsözdizimi geçti. USB/kart/hizmetyenidenbaşlatma yok; canlıfiziksel kabul dönüşte yapılacak. [İnceleme ve doğrulama](KAMERA_BAGLANTI_INCELEME_2026_10_23.md).

- **23 Ekim şehir dışındayken yazılım hazırlığı başladı:** Donanıma erişim yok; USB/yükleme/motor/çekim yapılmadı. Donanımsız plan çıkarıldı; kayıtlı kamera denemeleri salt okunur analiz edildi.144 denemenin30'u etiketli:5 eşleşme/25 uyuşmazlık,9 yüksek skorlu uyuşmazlık. Tekrarlı nesne ve değişen ayarlar nedeniyle doğruluk oranı değildir. Yeni tekrar kullanılabilir `scripts/review_camera_trials.py` ve yerelJSON çıktı var; model/ayar/eşik değişmedi. [Plan, öncelikler ve inceleme](DONANIMSIZ_CALISMA_PLANI_2026_10_23.md).

- **21 Ekim PDF teslimi:** Kullanıcının isteğiyle rapor01'in sonWord sürümünden üretilmiş, üç sayfası görsel kontrol edilmişPDF'si teslim klasörüne kaydedildi. İçerik veya donanım değişikliği yok. [Rapor kaydı](HAFTALIK_RAPOR_DUZENI.md).

- **21 Ekim rapor01 hazır:** Kullanıcı hocaya haftalık ilerleme raporu istedi; devam raporları yalnız kendisi istediğinde hazırlanacak, otomatik zamanlama yok.4–21 Ekim birikimli çalışmalar üç sayfalıkWord raporuna aktarıldı; başarı/açık işler ayrıldı, tüm sayfalar render ile görsel kontrol edildi. Fiziksel ara korunuyor, yeni donanım testi yapılmadı. [Rapor düzeni ve kaynaklar](HAFTALIK_RAPOR_DUZENI.md); [rapor metni](RAPOR_01_2026_10_21.md).

- **21 Ekim 2026 — kullanıcı isteğiyle4–5 gün ara:** Kamera/model kontrolü, taban/mekanizma ve son montaj sonraya bırakıldı. Yeni çekim, firmware, motor hareketi veya donanım değişikliği yapılmadı. Son doğrulanmış çekim ve otomatik flaş19 Ekim kaydıdır; bugünkü canlı donanım durumu ayrıca kontrol edilmedi. Cam–metal ayrımı, renk sorunu ve tam sistem kabulü açık. Tahtanın geldiği henüz bildirilmedi. Dönüşte önce eldeki fiziksel kurulum ve tahta durumu sorulup uygun adımdan devam edilecek; eskiPID/COM bilgileri güncel varsayılmayacak. Hatırlatma veya otomatik takip istenmedi/kurulmadı. [Ara ve dönüş notu](ARA_VE_DONUS_2026_10_21.md).

- **8890 çekim arızası onarıldı:** Ayrı8895 kamera programıPID8624 COM9'u yeniden tutuyordu; durduruldu. Ardından gerçek seri yanıtı firmware flaş protokolünün de değiştiğini gösterdi. BTU usb_flash_20261019 yeniden yüklendi23,489sn/hash başarılı; panelPID19776. Gerçek otomatik flaşlı `33067b4e...` fotoğraf+model HTTP200/11,6sn verdi; model belirsiz, tanıma başarısı değil. Diğer kamera hizmeti kapalı bırakıldı/dosyaları değişmedi; kullanıcı8890'ı yenileyecek. [Arıza ve kanıt](KAMERA_FLASH_2026_10_19.md).

- **Otomatik çekim flaşı çalışıyor:** Kullanıcının isteğiyle panelde varsayılan işaretli otomatik flaş seçeneği eklendi; fotoğraf aktarımı sonunda PC analizinden önce kapatma, hata yolunda da finally kapatma var.20 test veJS kontrolü geçti. PanelPID9864; gerçek `6c1f913c...` çekimi capture_flash=true, ardından fiziksel kartSTATUS flash=0 doğrulandı. Yeni firmware yüklemesi gerekmedi; sürekli açık modu eklenmedi. Görüntü/renk veya model doğruluğu çözülmüş sayılmaz. [Akış ve sınırlar](KAMERA_FLASH_2026_10_19.md).

- **Flaş firmware yüklendi, gerçek API aç/kapat onayı var:** KullanıcıUSB bağladı;CH340COM9 OK doğrulandı. Yükleme23,758sn/hash başarılı;gerçekSTATUS fw=usb_flash_20261019/ready1/OV5640. PanelPID8832 yeniden açıldı; `/flash` gerçekmodda aç/kapat HTTP200, test sonunda kapalı. Kullanıcının LED gözlemi/otomatik kapanma süresi henüz doğrulanmadı; renk sorunu çözülmüş sayılmaz. Sıradaki adım sayfayı yenileyip flaş aç düğmesini kullanmak. [Yükleme kaydı](KAMERA_FLASH_2026_10_19.md).

- **Flaş kontrolü hazır, USB/yükleme bekleniyor:** Kullanıcı “ekle sonraUSB takacağım” dedi. GPIO4 FLASH0/1, otomatik süre, panel aç/kapat düğmeleri ve ortak seri kilidi eklendi. Flaş bilgisi profil ayarına katılıyor. Derleme ve18 test+JS sözdizimi başarılı; fiziksel yükleme/LED gözlemi yok. Eski panelPID21148 yeniden başlatılmadı; yeni firmware yüklenmeden yeni kontrol çalışır sayılmayacak. [Kayıt ve sonraki adım](KAMERA_FLASH_2026_10_19.md).

- **Kâğıt kaldırılınca kararma gitti, VGA ayar karşılaştırması pusu çözmedi:** Ham `07f0201a...` oda/nesne gösteriyor; pembe sol alan sürüyor. WB0/LENC0 tüm sahneyi mora yaklaştırdı; WB0/LENC1 sağ alanı kararttı. Aynı sahne korunması kullanıcıya söylendi ama mutlak sabitlik ölçülmedi. WB1/LENC0'a seri error=0 onaylarıyla dönüldü; panelPID21148/8890 yeniden açıldı. Profil yok, model başarısı iddiası yok. Sırada kamera/hedef sabitken sol yan ışığı ayrı kartonla kesme karşılaştırması; beyaz kâğıt tekrarı değil. [Deneme](KAMERA_VGA_DUZELTME_2026_10_19.md).

- **Son beyaz referans neredeyse siyah:** Yeni “hazır” sonrası gerçekCOM9/WB1/LENC0 çekimi `e4cc8d56-2960-4594-94ac-91945db08156` alındı; HTTP503/karanlık referans. Ham kare gözle neredeyse siyah, yalnız küçük yeşil aydınlık alanlar var. Lensin kapanması, hedefin konumu ve aydınlatma birbirinden henüz ayrılmadı; donanım arızası ilan edilmedi. Profil etkinleşmedi, ayar değiştirilmedi. Aynı A4 talimatını yinelemek yerine kamera ile kâğıdı birlikte gösteren yandan fiziksel fotoğraf istenecek. [Kayıt](KAMERA_VGA_DUZELTME_2026_10_19.md).

- **VGA beyaz referans denemesi reddedildi:** Kullanıcının “hazır” yanıtıyla `/color-profile/calibrate` çalıştırıldı; gerçek640 ×480 referans `73fd6c9f-135e-45c8-9472-3324d8c5e0d1` alındı. Görselde desen, büyük gölge ve sağda açık şerit var;48 hücrenin7'si karanlık/kanal kaybı sınırını geçemedi. Sağ üstte mavi medyanı0–1; kayıp renk bilgisi yazılımla güvenilir geri getirilemez. Profil etkinleştirilmedi, bağımsız kontrol aşamasına geçilmedi. Sonraki fiziksel adım desensiz opak beyaz yüzeyi gölgesiz yerleştirip sağ kenarı kapatmak; aynı koşulda tekrar çekim yapılmadı. [Ayrıntı](KAMERA_VGA_DUZELTME_2026_10_19.md).

- **VGA artık yüklü ve gerçek kare doğrulandı:** COM9 kilidinin ayrı8895 kamera programından geldiği bulundu; yalnız doğrulanmış süreç geçici kapatılıp firmware hash doğrulamasıyla yüklendi. BTU panelPID9808/COM9/WB1-LENC0; gerçek640 ×480/22048baytJPEG alındı. Pembe/yeşil pus sürüyor; renk çözümü tamamlanmadı. Ayrı kamera programı yeniden açılmadı. Kullanıcıdan nesneyi kaldırıp tüm kadrajı düz beyazA4 ile doldurması bekleniyor; yeni boyutta profil henüz yok. [Yükleme ve gerçek sonuç](KAMERA_VGA_DUZELTME_2026_10_19.md).

- **VGA kamera müdahalesi derlendi, yükleme henüz yok:** PSRAM varsa640 ×480;JPEG12/tek tampon/renk ayarları korunuyor, STATUS sürüm/ayna/boyut bilgisi eklendi. Derleme başarılı(RAM26068/program353021). Kamera hizmetiPID8304 kapatıldı;2yükleme COM9 erişim engeliyle flash yazmadan durdu. Kullanıcıdan yalnızUSB çıkar/tak bekleniyor;8890 yükleme için şu an kapalı. [Derleme ve yükleme kaydı](KAMERA_VGA_DUZELTME_2026_10_19.md).

- **Görüntü kötüleşmesi bildirimi incelendi:** Son ham320 ×240JPEG'de belirgin pembe/yeşil bozulma mevcut; hizmetWB1/LENC0, filtre kapalı ve geçerli profil yok. Son UI sözcük değişikliği pikselleri değiştirmedi. Webde büyütme piksellenmeyi artırabilir, renk pusunun kesin nedeni hâlâ ayrıştırılmadı. Model skoruna odaklanmanın asıl görüntü sorununu çözmediği kabul edildi; yeni kör ayar/çekim yapılmadı. [İnceleme](KAMERA_KONTROL_2026_10_19.md).

- **Cam→metal yüksek skorlu yanlış tahmin doğrulandı:** Kullanıcı cam olduğunu bildirdi; kayıt`c214e4a0...` zatenexpected=glass, modelmetal%97,65625. Önceki3cam etiketli tekrar da metal adayı; bağımsız nesne sayılmıyor. “Kabul eşiği” başarı çağrışımı arayüzde düzeltildi, bilinen etiketle uyuşmazlık açık yanlış tahmin gösterilecek. Model düzelmiş sayılmıyor; renk dışında gerçek kamera cam/metal ayrımı da açık. [Hata kaydı](CAM_METAL_YANLIS_TAHMIN_2026_10_19.md).

- **WB0/LENC1 gerçek denemesi tamamlandı, pus gitmedi:** Aynı sahneye yakın iki filtresiz kare alındı; aday daha aydınlık fakat pembe/yeşil fark sürüyor. EskiWB1/LENC0'a dönüldü, geçiciCOM9 erişim engeli kontrolü sonrası gerçek çekimle dönüş doğrulandı. GüncelPID8304/COM9; firmware/çözünürlük aynı. Sırada kamera/hedef sabitken yan ışığı lense dokunmadan kesme karşılaştırması var. [İki kare, geri dönüş ve hata kaydı](WB_LENC_DENEMESI_2026_10_19.md).

- **19 Ekim WB/LENC denemesi istendi:** Deneme başlatıldı amaCOM9 aygıtı kayıp olduğundan başlangıç fotoğrafı alınamadı; kullanıcıdan USB bağlantısı bekleniyor. Panelde WB/LENC seçilebilir başlatma parametreleri hazır, seri komut ve profil kimliği tutarlı;17 test geçti. Çalışan hizmet henüz yeniden başlatılmadı, yeni kamera ayarı/firmware uygulanmış değil. [Deneme kaydı](WB_LENC_DENEMESI_2026_10_19.md).

- **Üçüncü dış renk önerisi değerlendirildi:** Koyu kenarı yok sayıp profili tüm kareye yayma kabul edilmedi; doğrulama kaldırılmadı. WB0/LENC1 aday ayarlar, iç mekânda kesin çözüm değil. Siperliğin1cm boyu veVGA/ayna/çift tampon paketi doğrulanmadı; PC128'e küçültmesi USB/kalibrasyon uyumunu garanti etmez. Yeni kod/yükleme/çekim yok. [Teknik değerlendirme](KAMERA_TAVSIYE_DEGERLENDIRME_2026_10_19.md).

- **İkinci kamera tavsiyesi incelendi:** Adı geçen iki gerçek karede solda pus ve sağda renk farkı görüldü; yansıma/film/IR-cut nedenleri henüz hipotez. %93,6 yalnız sol kırpılmış nötr bölge metriği, tüm sorun/nesne doğruluğu değil. Doğru tam beyaz referans alınmadan WB/LENC/ayna/VGA değişikliği yapılmayacak; bu öncelik önceki VGA ilk deneme önerisini güncelliyor. Yeni donanım/çekim yok. [Ayrıntı](KAMERA_TAVSIYE_DEGERLENDIRME_2026_10_19.md).

- **19 Ekim dış kamera tavsiyesi değerlendirildi:** GerçekOV5640 ile tavsiyedekiOV2640 ayrıldı; JPEG12 zaten mevcut, çift tampon USB tek çekim için zorunlu değil. PanelWB1/LENC0 açılış ayarlarını üzerine yazar. Diğer ayarlar sabitken VGA ayrıntı denemesi olası sonraki adım; henüz uygulanmadı. Lens zorlanmayacak; renk/gerçek nesne başarısı açık. [Kod ve resmi kaynak karşılaştırması](KAMERA_TAVSIYE_DEGERLENDIRME_2026_10_19.md).

- **Arıza belirtisi netleşti:** Kullanıcı yanlış görüntü/tanıma sonucunu kastettiğini söyledi.USB/düğme çalışıyor; renk/model sorunu açık. Son karede sağda oda/eşyalar var. Aynı deneme tekrarı yerine kamera ile hedefin birlikte fiziksel fotoğrafı gerekli; kartlar ayrılmayacak. [Güncel ayrım](KAMERA_KONTROL_2026_10_19.md).

- **19 Ekim çek ve tanı arıza bildirimi kontrol edildi:** USB/hizmetCOM9 sağlıklı; gerçek yeni çekim3,3 saniyedeHTTP200 ve PC sonucu verdi. Açık tarayıcıda ayrı yeni kullanıcı çekimi/etkin düğme de görüldü. İşlev arızası yeniden üretilemedi; renk sapması sürüyor. Kullanıcıdan sayfa/düğme/yanlış sonuç belirtisi ayrımı bekleniyor; kod/firmware değişmedi. [Kontrol kaydı](KAMERA_KONTROL_2026_10_19.md).

- **19 Ekim bölgesel renk düzeltmesi yazıldı, tam kare hâlâ açık:** Nötr referans profili, bağımsız kontrol çekimi, ham/düzeltilmiş karşılaştırma ve hatalı referansı reddetme eklendi;16 test geçti. Gerçek iki yeni karede yalnız sol120 ×160 bölgenin ayrı kontrolünde kroma sapması%93,60 azaldı; tam-kare/nesne tanıma başarısı değil ve profil etkinleştirilmedi. Sağ bölüm koyu/desenli ve mavi sinyal çok düşük; güncel tüm kare referansı reddedildi. Kamera ekranıPID26744/COM9, renk profili yok. Sırada kamerayla kâğıdı birlikte gösteren fiziksel kurulum fotoğrafıyla görüş alanını ayırmak var; aynı kör tekrar yok. [Araştırma, kod ve sonuçlar](RENK_DUZELTME_2026_10_19.md).

- **19 Ekim bağlantı ve kamera firmware yanıtı geri geldi:** Yeniden montaj/USB sonrası CH340 COM9 OK; yalnız STATUS sorgusu `ready=1, psram=1, pid=0x5640` verdi. Yeni JPEG veya renk çözümü henüz doğrulanmadı; hasarsızlık garantisi değil. Sırada kartları ayırmadan beyaz zemin hazırlığı ve görüntü kontrolü. [Seri doğrulama](KAMERA_KONTROL_2026_10_19.md).

- **19 Ekim kamera yeniden takılı fotoğrafı:** Kart yönü tarifle uyumlu, USB fotoğrafta çıkarılmış; belirgin pin sırası kayması görünmüyor. Gizli kontak/sağlamlık doğrulanmadı. Sırada USB bağlanıp aygıt ve seri yanıt kontrolü var; yeni çekim/firmware yok. [Montaj kaydı](KAMERA_KONTROL_2026_10_19.md).

- **19 Ekim beş kart fotoğrafı incelendi:** MB soketlerinin ve kamera pinlerinin asimetrik konumuna göre USB ile kamera kartının ESP32-CAM yazısı/flaş ucu aynı yönde, SD yuvası karşı uçta olacak mekanik hizalama tarif edilecek. MB'de pin yazıları yok; elektriksel ölçüm/sağlamlık onayı değil. Kullanıcı taktıktan sonra USB bağlamadan iki sıra hizası görülecek. [Görsel gerekçe](KAMERA_KONTROL_2026_10_19.md).

- **19 Ekim ayrı kart fotoğrafı:** Kamera ve programlama kartı ayrı; USB kablosu fotoğrafta takılı. Programlama kartının pin etiketleri görünmediğinden montaj yönü onaylanmadı. USB çıkarılıp programlama kartının alt yüz yazıları görülecek; kamera geri takılmayacak. [Görsel inceleme](KAMERA_KONTROL_2026_10_19.md).

- **19 Ekim programlama kartı tek başına algılandı:** Kullanıcı kamera kartı ayrıyken USB'yi bağladı; CH340 COM9 OK, aygıt hata kodu0. Bu yalnız USB-seri algılama sonucu, kamera/besleme sağlamlık kanıtı değil. Önceki ters takma nedeniyle sırada USB çıkarılıp kartların etiket/pin yönünü fotoğrafla doğrulamak var; körlemesine tekrar enerji veya firmware yok. [Ayırıcı USB testi](KAMERA_KONTROL_2026_10_19.md).

- **19 Ekim USB bağlantısı kayıp:** Kullanıcı180° testini kamera kartını USB kartına ters takmak olarak uyguladığını söyledi; USB'yi kesip eski doğru yöne döndürme anlatıldı. “Tamam” sonrası PnP'de CH340/CP210 görünmüyor. Panelin COM9 sağlık yanıtı donanım bağlantı kanıtı değil. Yeni çekim/komut yok; USB kablosu bağlantısı doğrulanacak, kart hasarı bilinmiyor. [Olay ve kanıt sınırı](KAMERA_KONTROL_2026_10_19.md).

- **19 Ekim beyaz zemin çekildi:** Pembe/yeşilimsi alan beyaz kâğıtta da görünüyor; sağ uçta oda alanı olduğu için tam homojen referans değil. Geçmiş WB/LENC ve renk çubuğu denemeleri incelendi, tekrarlanmadı. Sıradaki ayırıcı test kâğıt/ışık sabitken kamera kartını180° üst-alt ters çevirip renk alanının konumunu karşılaştırmak; lens çevrilmeyecek. Kamera arızası/renk düzeltmesi henüz kesin değil. [Referans ve gerekçe](KAMERA_KONTROL_2026_10_19.md).

- **19 Ekim ikinci kamera karesi:** Kadraj değişikliği sonrası PC modeli plastik%98,83 adayı verdi. Şişe gövdesi daha ortada, ancak üst/alt hâlâ kesik; renk sapması görünümü sürüyor. Tek kare sonucu genel başarı veya renk düzeltmesi sayılmaz. Sırada aynı ışıkta kadrajı yalnız beyaz kâğıtla doldurarak nötr referans almak var; ayar/firmware değişikliği yok. [İkinci çekim](KAMERA_KONTROL_2026_10_19.md).

- **19 Ekim gerçek kamera çekimi alındı:** COM5 kaybolmuş, CH340 COM9 OK bulundu; kamera hizmeti COM9'a geçirildi. Yeni320 ×240 görüntüde nesne sol kenarda kesiliyor ve renk sapması görünümü var. PC modeli kağıt%93,36 dedi; kadraj/gerçek etiket doğrulanmadığından başarı kabulü yok. Sıradaki iş nesnenin tamamını beyaz zemin üzerinde kadrajın ortasına almak. Firmware/motor değişikliği yok. [Deneme ve başarısız ilk çekim kaydı](KAMERA_KONTROL_2026_10_19.md).

- **19 Ekim kamera USB bağlı:** Kullanıcı her şeyin sökülü olduğunu, ESP32-CAM'in kendi programlama kartında takılı olduğunu ve USB'yi bağladığını söyledi. Windows CH340 COM5 OK; kamera paneli başlatılıp `/health` gerçek mod/COM5 doğrulandı. Yeni görüntü, firmware yanıtı veya renk düzeltme başarısı henüz yok. Sırada beyaz zeminde renkli tek plastik nesneyle görüntü hazırlığı. [USB/hizmet kaydı](TAHTA_BEKLERKEN_PLAN_2026_10_19.md).

- **19 Ekim, tahta beklenirken:** Kullanıcı bağımsız ilerlenebilecek işleri sordu. İlk öneri ayrı ESP32-CAM ile açık kamera renk/model gerçek nesne sorununu ilerletmek; yeni TinyML cihaz doğrulaması da açık. Takip/bildirim yazılımı ve yerel GitHub hazırlığı da tahta beklemez. Yeni test, bağlantı veya yükleme yapılmadı. [Bekleme dönemi planı](TAHTA_BEKLERKEN_PLAN_2026_10_19.md).

- Kullanıcı önceki gerçekçi resmin tarzında kavisli örnek istedi. [Açıklamalı perspektif](images/kavisli_yerlesim_perspektif_2026_10_17.png) üretildi ve kaydedildi: numaralı beş kavisli kutu, aşağı sensörler, kamera/iki servo, öneri taşıyıcı ve ayrı güç dağıtımı.50 ×35 ×90 taşıyıcı ölçüsü hâlâ ön zarf; görsel erişim/yük veya üretim kanıtı değil. [Üretim kaydı ve sınırlar](KAVISLI_MEKANIK_ON_PLAN_2026_10_17.md). Fiziksel değişiklik yok.

- **Ölçülü kavisli ön çizim hazır:** Kullanıcının resim/taşıyıcı ölçüsü isteğine üstten+yandan deterministik çizim hazırlandı.150 ×120 taban, nominal20 ×20 ×25 kutular,65 cm yay yarıçapı ve50 en ×35 derinlik ×90 cm yüksek taşıyıcı dış zarfı önerildi. Nominal kutu ayak izlerinin sığması/çakışmaması hesaplandı; gerçek kutu, yük, kamera mesafesi veya yataklı pivot doğrulaması değil. Profil kesiti ve kesim listesi henüz yok; satın alma/kesim talimatı sayılmayacak. [Ön plan ve varsayımlar](KAVISLI_MEKANIK_ON_PLAN_2026_10_17.md). Fiziksel değişiklik/test yok.

- **Kullanıcı hafif kavisli kutu sırası önerdi:** Önceki düz sıra zorunluluğu kalktı. Döner kanal için ortak dönüş ekseni merkezli daire yayı tasarlanacak; hedef düşüş noktaları eşit yatay yarıçapta olacak. Kesin yarıçap/yerler henüz yok,150 ×120 tabana sığma ve ağız içi erişim kontrol edilecek. İlk adım yapıştırmadan yerleşim; fiziksel1–5 etiketleri korunur. Kullanıcı henüz kutuları yeniden dizdiğini bildirmedi. [Güncel yerleşim kararı](TABAN_VE_ISKELE_PLANI_2026_10_17.md).

- **Son düzeltme: görseldeki iskele ve uç kutu erişimi çözülmüş değil.** Kullanıcı metal parçaların sipariş edilmediğini ve1/5 kutularına kanal erişimini sordu. Gri taşıyıcı mevcut parça değil; rijit ahşap alternatif olabilir, ayrı yataklı destek gerekir. Sabit kanal çıkışı yay çizer; düz sırada beş ağzın içinde kalması hesaplanmalı. Sırada ölçülü mekanik plan ve eksik malzeme listesi var; önceki60 cm önerisi ve kalıcı yapıştırma bu incelemeden önce uygulanmayacak. Yeni fiziksel değişiklik/test yok. [İnceleme](YERLESIM_GORSELI_2026_10_17.md).

- Kullanıcının isteğiyle bütün parçaları tek görselde gösteren [150 ×120 taban yerleşim taslağı](images/btu_150x120_yerlesim_taslagi_2026_10_17.png) üretildi. Beş kutu önde, öneri iskele/kanal arkada ortada, tek ESP32/breadboard arka sağda; kablo demetleri kenarlarda. İskele, kanal/pivot, muhafaza ve uzun kablolar henüz elde/üretildi sayılmıyor; görsel kesim veya elektrik şeması değil. [Görselin kapsamı](YERLESIM_GORSELI_2026_10_17.md). Yeni fiziksel test veya değişiklik yapılmadı.

- **Kullanıcı taban ve çalışma sırasını belirledi:**150 ×120 cm tahta alacak; önce kutuların yerleri, sonra yapıştırma/sabit düzen üzerinden ölçüm, iskele ve motor yerleri. Sensör kablolaması kutular sabitlenince yapılabilir. Önceki120 cm taban ve masada60 cm motor yerleştirme ilk adımları bu planla güncellendi. Tahta henüz alındı/sabitleme yapıldı sayılmıyor. Tahta gelince1–5 bitişik sıra,150 cm yönünde ortalı, önde yaklaşık5 cm payla önce yapıştırmadan yerleştirilecek. [Güncel plan](TABAN_VE_ISKELE_PLANI_2026_10_17.md).

- **Sonraki somut iş enerjisiz yerleşim denemesi:** Kullanıcıya masada1–5 bitişik, arka kenarlar hizalı sıra ve3'ün arka dış kenarından60 cm geride orta hizaya MG995'i mil yukarı geçici koyma tarif edilecek. Henüz kesim/sabitleme veya yeni hareket yok; tahta elde varsayılmıyor. Nokta yalnız geçici pivot adayı; üstten fotoğrafla erişim/taşıyıcı tasarımı ilerleyecek. [Aktif mekanik adım](MOTOR_MEKANIZMA_DEVAM_2026_10_17.md).

- **Ortak ahşap alt taban isteği netleşti:** Kullanıcı bütün sistemi taban tahtasında birleştirmek istiyor. Boşluksuz toplam kutu boyu100 cm'den biraz fazla olduğundan iki yanda pay için taban uzunluğu120 cm planlandı. Ön–arka ölçü/kalınlık/malzeme henüz kesin değil; eski60 cm arka çalışma rezervi doğrudan kesim ölçüsü değil. Satın alma/kesim/montaj yapılmış sayılmıyor. [Mekanik kayıt](MOTOR_MEKANIZMA_DEVAM_2026_10_17.md).

- Kullanıcı mekanizma yerleşiminin asistan tarafından somut tarif edilmesini istedi. İlk geri alınabilir adım:1–5 bitişik yatay sıra korunup orta3'ün arka dış kenarından geriye60 cm boş çalışma alanı ayırmak. Bu yalnız başlangıç rezervi; kesin motor/kanal montajı veya erişim doğrulaması değil. Şimdilik kesim/sabitleme yok. [Mekanik devam](MOTOR_MEKANIZMA_DEVAM_2026_10_17.md).

- **Yatay beş kutu genişliği:** Kullanıcı boşluksuz toplamı “100 cm'den biraz fazla” bildirdi; kesin100 cm değil. Kutular henüz kalıcı yapıştırılmayacak. Sırada arkada mekanizmaya ayrılabilecek boş derinlik (cm) var; yaklaşık1 m sıraya tek döner kanal erişimi/taşıyıcı henüz doğrulanmadı. Boyut bilinmeden kesim veya motor yeri verilmeyecek. [Mekanik ölçü kaydı](MOTOR_MEKANIZMA_DEVAM_2026_10_17.md).

- **SG90 çift uçlu beyaz kol montajı kullanıcıca tamamlandı:** Sağdaki düz kol seçildi; kullanıcı “tamam” dedi, takılı hâl/yük ayrıca görülmedi. İki motorun kısa yüksüz hareketi ve kolları hazır. Sırada yatay beş kutunun toplam dış genişliğine göre üst kapak/yönlendirme taşıyıcı geometrisini belirlemek var. Eski yay konseptinin yatay sıraya uygunluğu varsayılmayacak; yeni kesim/hareket komutu verilmedi. [Motor kaydı](MOTOR_MEKANIZMA_DEVAM_2026_10_17.md).

- **SG90 son kullanıcı isteğiyle yapılan denemede hareket etti:** “Ol​du” kullanıcı yanıtı alındı; seri yönler→1500µs merkez referansı→STOP doğrulandı. Önceki başarısızlıklar korunur, fiziksel değişiklik/neden bilinmiyor. Sırada güçleri kesip küçük servonun düz iki uçlu beyaz kolunu kendi uygun merkez vidasıyla takmak var; henüz montaj/yük doğrulanmadı. [Motor kaydı](MOTOR_MEKANIZMA_DEVAM_2026_10_17.md).

- Yedek küçük servo yok. Aynı komutlar tekrarlanmayacak; güç kesikken küçük SG90 soketinin renkler ve jumper metal girişleri görünecek yakın fotoğrafı istenecek. Bu yeni kanıt pin hizası/teması için gerekli; kesin motor arızası veya satın alma kararı yok. [Motor devamı](MOTOR_MEKANIZMA_DEVAM_2026_10_17.md).

- **Aynı hatla büyük servo hareket etti:** Kullanıcının “ere” yanıtı bağlamda evet olarak yorumlanıp açıklandı. SG90 aynı hatta hareketsiz; SG90/soketi şüpheli, kesin iç arıza/voltaj ölçümü yok. Yeni motor komutu gönderilmeyecek; güçler kesilip yedek küçük servo varlığı öğrenilecek. Büyük servo disk montajı korunuyor, küçük kapak mekanizması açık. [Kanıt ve sınır](MOTOR_MEKANIZMA_DEVAM_2026_10_17.md).

- MG995 aynı hat karşılaştırması için kullanıcı güçleri takılı bildirdi; kısa1400/1600/1500µs ve STOP seri doğrulandı. Diskin fiziksel hareket sonucu bekleniyor. Bu sonuç olmadan SG90 arızası veya ortak hat sorunu kesinleştirilmez. [Motor devamı](MOTOR_MEKANIZMA_DEVAM_2026_10_17.md).

- Multimetre yok. Küçük servo yerine aynı üç jumperla MG995 takma karşılaştırması tarif edildi; kullanıcı hazır dedi. ESP32/klemens uçları değişmeden korunması istendi; henüz yeni güç/hareket doğrulaması yok. Şimdi USB+adaptör takılı bildirimi sonrası tek kısa karşılaştırma yapılacak. [Motor kaydı](MOTOR_MEKANIZMA_DEVAM_2026_10_17.md).

- **SG90 soket sonrası da hareket etmedi:** Kullanıcı “hayır” dedi; bu deneme fiziksel başarısız, seri STOP doğrulanmıştı. Yeni komut yok. Artık aynı test tekrarlanmayacak; güçler çıkarılıp multimetre varlığı öğrenilecek, motor soketinde besleme ayrımı yapılacak. Neden/voltaj/motor arızası henüz kesin değil. [Kayıt](MOTOR_MEKANIZMA_DEVAM_2026_10_17.md).

- Küçük servo soket müdahalesi sonrası güç takılı bildirimi alındı; tek kısa1400/1600/1500µs kontrolü ve STOP seri doğrulandı. Fiziksel hareket sonucu kullanıcıdan bekleniyor. Yine hareket yoksa yeni komut döngüsü değil, bağlantı/besleme kontrolü yapılacak. [Motor kaydı](MOTOR_MEKANIZMA_DEVAM_2026_10_17.md).

- Küçük SG90 soketini güç kesikken yeniden oturtma adımına kullanıcı “hazır” dedi. Yeni komut/elektriksel ölçüm yok. Şimdi USB ve harici adaptör yeniden takılı bildirimi bekleniyor; fiziksel soket müdahalesi sonrası tek kısa kontrol yapılacak. Henüz hareket veya merkez tamamlandı sayılmaz. [Motor devamı](MOTOR_MEKANIZMA_DEVAM_2026_10_17.md).

- **Küçük SG90 yön denemesinde de hareketsiz:** Kullanıcı “hayır” dedi; yeni komut yok, son PWM STOP. Sırada güçler çıkarılıp yalnız küçük motorun üçlü soketindeki jumperları renk hizasıyla yeniden tam oturtma var; merkez kırmızı+/kahverengi−/turuncu-sarıP26, ortak GND korunacak. Fiziksel nedeni henüz bilinmiyor; aynı komutlar değişiklik olmadan tekrarlanmayacak. [Motor devamı](MOTOR_MEKANIZMA_DEVAM_2026_10_17.md).

- Kullanıcı küçük servonun ilk merkez komutunda hareket etmediğini bildirdi. Ayrım için kısa1400/1600µs ve1500µs merkeze dönüş, ardından STOP seri doğrulandı; fiziksel sonuç bekleniyor. Yine hareket yoksa aynı deneme tekrarlanmayacak, bağlantı/besleme kontrol edilecek. [Motor raporu](MOTOR_MEKANIZMA_DEVAM_2026_10_17.md).

- Küçük servo için kullanıcı adaptörü takılı bildirdi; kısa1500µs orta referans ve ardından STOP gönderildi, seri armed1→0 doğrulandı. Fiziksel hareket/son konum henüz kullanıcı gözlemi bekliyor; beyaz kol montajı yapılmış sayılmaz. [Motor kaydı](MOTOR_MEKANIZMA_DEVAM_2026_10_17.md).

- **Küçük SG90 hazırlığı:** Kullanıcı fotoğrafsız doğrudan adım istedi; büyük servo yerine küçük servo aynı geçici P26/harici5V/ortakGND düzenine bağlanıp yalnızUSB takılması sonrası “hazır” dedi. COM8 STATUS armed=0/pulse=0 doğrulandı. Küçük motor hareket komutu yok; sırada adaptörün takılı olduğunun bildirimi ve montaj öncesi kısa orta referans var. Yeniden firmware yüklemek gerekmiyor. [Motor devamı](MOTOR_MEKANIZMA_DEVAM_2026_10_17.md).

- **Büyük servo disk vidası tamam (kullanıcı bildirimi):** Kullanıcı “tamam oldu” dedi; yeni görüntü/yük testi yok. Büyük motorun gövde/kanal taşıyıcısı henüz tamam değil. Şimdi güçler çıkarılmışken küçük mavi SG90 ve beyaz kol/vidaları fotoğrafla görülecek; kapak bağlantısı hazırlanacak, eski yüksüz test gerekçesiz tekrarlanmayacak. [Motor devamı](MOTOR_MEKANIZMA_DEVAM_2026_10_17.md).

- **MG995 diski mil üzerinde görsel doğrulandı:** Kullanıcı fotoğraf gönderdi; tam diş oturuşu/merkez açısı ve vida sıkılığı üstten kesinleşmiyor. Sırada güç kesikken uygun kısa merkez vidasıyla sabitleme var; sivri montaj vidası kullanılmayacak, zor giren vida sıkılmayacak. Henüz vida takıldı veya mekanik yük montajı tamamlandı sayılmaz. [Motor kaydı](MOTOR_MEKANIZMA_DEVAM_2026_10_17.md).

- **MG995 yön hareketi kullanıcıca doğrulandı:** “Şimdi oldu” yanıtı geldi. Sonra disk montajı için1500µs orta referansa dönüş komutu ve STOP seri doğrulandı; kesin fiziksel açı ölçülmedi. Şimdi adaptör/USB çıkarılıp mil çevrilmeden yuvarlak disk hafifçe oturtulacak, henüz vida takılmayacak; fotoğrafla oturuş bekleniyor. Kalıcı taşıyıcı/yönlendirme açık. [Motor devamı](MOTOR_MEKANIZMA_DEVAM_2026_10_17.md).

- Kullanıcı1500µs merkez komutunda hareket görmediğini bildirdi. Zaten merkezde olma ile güç/sinyal sorununu ayırmak için kısa1400/1600µs yön denemesi yapıldı; seri kabul ve STOP armed=0 doğrulandı, fiziksel sonuç bekleniyor. Aynı merkez testi gerekçesiz tekrarlanmadı; montaj/merkez henüz tamam sayılmaz. [Motor kaydı](MOTOR_MEKANIZMA_DEVAM_2026_10_17.md).

- **MG995'e kısa orta referans komutu gönderildi:** Kullanıcı adaptörü takılı bildirdi. STATUS doğrulamasından sonra1500µs ARM yaklaşık2 saniye, ardından STOP; seri armed1→0 yanıtları geldi. Fiziksel hareket/konum henüz kullanıcıca bildirilmedi; sırada bir konuma gelip durma mı sürekli dönme mi gözlemi var. Disk montajı henüz yapılmadı. [Motor raporu](MOTOR_MEKANIZMA_DEVAM_2026_10_17.md).

- **EN sonrası servo uygulaması yanıt verdi:** STATUS P26/armed=0/pulse_us=0 ve PWM disabled açılış mesajı alındı. Henüz hareket komutu yok. Şimdi USB bağlı, disk takılmadan harici5V adaptörün prize takıldığı kullanıcıca bildirilecek; ardından kısa orta referans komutu verilecek. [Kayıt](MOTOR_MEKANIZMA_DEVAM_2026_10_17.md).

- **Servo firmware'i BOOT yardımıyla yüklendi:** COM8 yükleme/hash başarılı; artık son yazılım `servo_test` (P26, açılışta PWM kapalı tasarım). Ancak sonraki STATUS kontrolünde yanıt gelmedi; çalışma/merkez komutu henüz doğrulanmadı. BOOT bırakılıp EN'e bir kez basılması istenecek, USB bağlı/adaptör kapalı. Önceki boot hatası tarihsel korunur. [Motor kaydı](MOTOR_MEKANIZMA_DEVAM_2026_10_17.md).

- **MG995 montaj öncesi merkez hazırlığı:** Kullanıcı motor bağlantılarını hazır bildirdi; COM8 göründü. Servo test derlemesi başarılı, fakat yükleme `Wrong boot mode (0x13)` ile bağlantı aşamasında başarısız; flash yazılmadı, motor komutu yok. Sırada USB bağlı/adaptör kapalı BOOT'a basılı tutup yüklemeyi yeniden başlatmak var. Servo firmware'i henüz yüklü/merkez tamamlandı sayılmayacak. [Ayrıntı](MOTOR_MEKANIZMA_DEVAM_2026_10_17.md).

- **Motor çizim/kesimi bırakıldı:** Kullanıcı MG995 ve gerçek kol/vida parçalarını fotoğrafladı. Yuvarlak delikli disk seçildi; takılmadan önce elektriksel orta referans hazırlanacak. Sırada güç kapalıyken harici5V +/- klemens, ortak GND ve geçici P26 sinyal bağlantısı var. Henüz motor firmware'i yüklenmedi/enerji verilmedi; mevcut çoklu sensör firmware'i motor sürmez. [Aktif adım](MOTOR_MEKANIZMA_DEVAM_2026_10_17.md).

- Motor gövde çiziminde mil engeli kullanıcıca bildirildi; motor kaldırılarak ortada3,9 ×1,9 cm gövde dikdörtgeni çizme alternatifi verildi. “Tamam sonra” yanıtının ardından yalnız yerleşim denemesi için gövde açıklığını küçükten açıp mil yukarı, kulaklar üstte kalacak biçimde vidasız oturuş kontrolü tarif edildi. Kesim/oturuş henüz doğrulanmadı; fotoblok nihai yük taşıyıcı kabulü değil, motor çalıştırılmayacak. [Motor devamı](MOTOR_MEKANIZMA_DEVAM_2026_10_17.md).

- Kullanıcının isteğiyle [servo–10 ×10 cm parça yerleşim örneği — eski servo kaydı kaldırıldı](MOTOR_SIFIRLAMA_2026_11_28.md) üretildi ve kaydedildi. Mevcut adım gerçek motoru ortalayıp dış sınırlarını kalemle işaretlemek; henüz çizim tamamlandı bildirimi, kesim veya montaj yok. Görsel kesim şablonu değil. [Motor notu](MOTOR_MEKANIZMA_DEVAM_2026_10_17.md).

- **Motor yerleşim çizimi için 10 × 10 cm parça hazır:** Kullanıcı elinde olduğunu bildirdi. Sonraki adım enerjisiz büyük servoyu mil yukarı ortalayarak gövde/kulak dış çizgilerini işaretlemek ve fotoğrafla göstermek; kesim/delme/yapıştırma yapılmayacak. Bu parça nihai rijit taşıyıcı olarak onaylanmadı. Gerçek servo ölçüleri A53/B39/C19 mm. [Motor kaydı](MOTOR_MEKANIZMA_DEVAM_2026_10_17.md).

- **Büyük servo ölçüleri kullanıcıdan alındı:** A5,3 cm=53 mm, B3,9 cm=39 mm, C1,9 cm=19 mm. Montaj kulakları toplam boyu gövde/delik aralığıyla karıştırılmayacak. Sırada uzunlamasına aynı hizalı karşılıklı montaj delikleri merkez aralığı var; henüz kesim veya taşıyıcı montajı yapılmadı. [Gerçek ölçüler](MOTOR_MEKANIZMA_DEVAM_2026_10_17.md).

- Motor hazırlığında kullanıcı fotoblok artık parçası olduğunu bildirdi. Büyük siyah servo için A kulaklar dahil toplam uzunluk, B gövde uzunluğu, C gövde genişliği mm ölçüleri bekleniyor. Örnek çizim üretildi ve [proje içine kaydedildi — eski servo kaydı kaldırıldı](MOTOR_SIFIRLAMA_2026_11_28.md); gerçek ölçü veya kesim şablonu değil. Henüz kesim/montaj yapılmadı. [Motor notu](MOTOR_MEKANIZMA_DEVAM_2026_10_17.md).

- **17 Ekim — motor/mekanizma işine geçiliyor:** Kullanıcı sensörlerin kalıcı yerleşim/kablolamasını sona bırakmayı istedi. Beşli kısa sensör testleri ve yeniden kurulum tablosu korunuyor; nihai montaj açık. Şimdi USB/adaptör çıkarılmışken büyük siyah servo, SG90 ve beraberindeki kol/vidalar masaya çıkarılıp fotoğraflanacak. Aynı yüksüz hareket testi tekrar edilmeyecek; mekanik bağlantı/taşıyıcı ve yatay kutu dizilimine uygun yönlendirme netleştirilecek. [Motor devam notu](MOTOR_MEKANIZMA_DEVAM_2026_10_17.md).

- **17 Ekim — kullanıcı komple söküm kararı verdi:** Kablo gerilmesi nedeniyle devreyi sökeceğini söyleyip tablonun kaydedilmesini istedi. Güncel, bağımsız [yeniden kurulum tablosu](DEVREYI_YENIDEN_KURMA_TABLOSU.md) kaydedildi; beş kutunun delik/direnç/pinleri, SVP/SVN adları ve ortak besleme dahil. Söküm henüz yapıldı sayılmıyor. Önce USB/adaptör çıkarılacak; fiziksel1–5 etiketleri ve direnç değerleri korunacak. Önceki başarılı ortak testler tarihsel kanıt olarak korunur, yeniden kurulan devre otomatik doğrulanmış sayılmaz.

- **17 Ekim yerleşim düzeltmesi:** Kullanıcı yatay tek sıra istiyor; kabloların kısa kaldığını/gerildiğini fotoğrafla bildirdi. Gerili düzen dışarı çekilmeyecek veya makaronla sabitlenmeyecek. Önce güç kesilip yalnız gerilen sensör uçları numaralı korunarak ayrılacak; sonra yatay yerleşimde orta arka dış elektronik konumuna en uzak kablo güzergâhı ölçülecek. Uygulama henüz doğrulanmadı. Yatay sıralamanın motorlu yönlendirme geometrisi ayrıca açık. [Güncel kayıt](KABLO_DUZENLEME_2026_10_17.md).

- **17 Ekim: kablo düzenlemeye geçiliyor.** Kullanıcı kutu/sensör numaralarının belli olduğunu belirtti. Bağlantılar ve numaralar korunarak, güç kesikken yalnız1 numaralı sensörün dört kablosunu sensöre yakın bölümde gevşek demetleyip1 etiketi koyma ilk adım olarak tarif edildi. Uygulanması henüz doğrulanmadı; aynı ölçüm testleri tekrar başlatılmadı. [Devam kaydı](KABLO_DUZENLEME_2026_10_17.md).

- **Genel fotoğrafla montaj durumu düzeltildi:** Beş sensör zaten kutu kenarlarındaki tutucularda, ortak breadboard/ESP32 bağlantıları mevcut ve kablolar bu yerleşime ulaşıyor. Yeniden sensör takma veya tüm hatları uzatma isteme. Açıkta merkezde duran elektronik/kabloların kalıcı düzeni ve giriş/yönlendirme mekanizması ayrı kalan işler; fotoğraftaki kutu dizilimi nihai mekanik tasarım olarak onaylanmadı. [Son fotoğrafın kanıt özeti](COKLU_SENSOR_TESTI_2026_10_16.md).

- **Beş sensörün ortak devrede kısa işlev kontrolü tamam:** Son kullanıcı ekranı ve güncel API beşinin de geçerli mesafe/%0/uyarısız durumunu gösterdi; kanal5 de temizlendi. 1–5 eşleşme, her kanalda uyarı çıkışı/temizleme tamamlandı; tekrar istenmeyecek. Birikimli yankı kayıpları var, uzun süreli kabul değil. Sırada numaralar/ortak devre korunarak kutulardaki nihai konum için kablo uzatma ve sabitleme var; giriş, motor ve telefon entegrasyonu açık. [Sonuç](COKLU_SENSOR_TESTI_2026_10_16.md).

- **Ortak devrede 1–5 numara eşleşmesi tamam:** Son kullanıcı ekranında yalnız 5, 3,2 cm/%86,7 uyarı verdi; 4 temizlendi, diğer dört kanal %0/uyarısız. Sırada kartonu 5'ten kaldırıp tüm kanalların uyarısız dönmesini kontrol etmek var. Bu kısa işlev kontrolü; nihai montaj/telefon/tam sistem kabulü açık. [Kanıt](COKLU_SENSOR_TESTI_2026_10_16.md).

- **Ortak devrede fiziksel4 → ekran4 doğrulandı:** Kullanıcı ekranında4 3,8 cm/%84,2 uyarı, diğer4 %0/uyarısız;3 temizlendi. Görsel kanıt, yeni API penceresi yok. Son eşleşme adımı hedefi yalnız fiziksel5'e taşımak. [Kayıt](COKLU_SENSOR_TESTI_2026_10_16.md).

- **Ortak devrede fiziksel3 → ekran3 doğrulandı:** Kullanıcı ekranında yalnız3 3,9 cm/%83,8 uyarı verdi;2 temizlendi, diğer4 %0/uyarısız. Ayrı API penceresi alınmadı. Sırada hedefi yalnız fiziksel4'e taşımak var. [Kayıt](COKLU_SENSOR_TESTI_2026_10_16.md).

- **Ortak devrede fiziksel2 → ekran2 doğrulandı:** Kullanıcı ekranında yalnız2 3,4 cm/%85,8 uyarı verdi;1 24,7 cm/%0'a dönüp uyarısı temizlendi,3–5 %0/uyarısız. Bu adım görsel kanıt, ayrı API/kayıp penceresi yok. Sırada kartonu yalnız fiziksel3'e taşıyarak ekran3 eşleşmesi var. [Kayıt](COKLU_SENSOR_TESTI_2026_10_16.md).

- **Ortak devrede fiziksel1 → ekran1 doğrulandı:** Kullanıcı görüntüsü ve beş saniyelik API kontrolünde yalnız1 3,8 cm/%84,2 uyarı verdi, diğer4 %0/uyarısız kaldı; her kanalda 12–13 yeni yanıt, yeni yankı kaybı yok. Beşli ekran görsel doğrulandı. Sırada aynı kartonu1'den kaldırıp2'ye taşıyarak yeni devrede kanal2 eşleşmesi var. [Kanıt](COKLU_SENSOR_TESTI_2026_10_16.md).

- **Beşli test yazılımı yüklendi ve ölçüm geliyor:** COM8'de motorsuz `multi_sensor_test` başarılı yükleme; güncel ekran beş bağımsız kanal gösteriyor. İlk kısa kontrolde her kanalda 13–14 yanıt, sıfır yankı kaybı; 24,2–25,3 cm, hepsi %0/uyarısız. Yeni devre fotoğrafla doğrulanmadı. Sırada sayfa yenilenip yalnız fiziksel 1 numaraya hedefle kanal eşleşmesi/çapraz etki kontrolü var. Telefon ve tam kontrol entegrasyonu açık. [Rapor](COKLU_SENSOR_TESTI_2026_10_16.md).

- Kullanıcı USB'yi bağlayacağını söyledi; ilk canlı API kontrolünde kart henüz görünmedi (`disconnected`, USB bekleniyor). Ortak devre fotoğrafla doğrulanmadı, çoklu test firmware'i henüz yüklenmedi. USB bağlantısı görününce motorları kapalı çoklu teste geçilecek. [Kayıt](ORTAK_SENSOR_BAGLANTISI_2026_10_16.md).

- **Beşli ortak bağlantı tablosu tarif edildi:** Kutu1 TRIG14/ECHO35, kutu2 18/36, kutu3 19/39, kutu4 21/32, kutu5 22/33; giriş 13/34 ayrıldı. Her ECHO ayrı bölücü, ortak 5V/GND. Uygulama/envanter henüz doğrulanmadı. Mevcut tek sensör firmware'i yeni pinleri okuyamaz; güç vermeden kontrol ve motorları kapalı çoklu test yazılımı gerekiyor. [Delik tablosu](ORTAK_SENSOR_BAGLANTISI_2026_10_16.md).

- **Ortak devre fotoğrafı geldi:** Tek HC-SR04, iki direnç, ESP32 ve büyük breadboard görülüyor; USB kartta takılı. Henüz çoklu kablo değişimi yok. Önce güç kesilip beş kutu için mevcut çift dışındaki dört 1 kΩ/dört 2 kΩ direnç envanteri netleştirilecek. Sonra delik tablosu hazırlanacak; giriş için ayrıca bir çift gerekiyor. [Montaj kaydı](SENSOR_MONTAJ_TAKIBI_2026_10_16.md).

- **Beşinci sensörün uyarısı kaldırılınca temizlendi:** Kullanıcı “kalktı” dedi; bu aşama kullanıcı bildirimi, yeni API/görüntü yok. Tekli kontrollerden ortak bağlantıya geçiliyor. Sırada güç kesilip mevcut ESP32/breadboard/direnç yerleşiminin fotoğrafla görülmesi var; çoklu pin/firmware geçişi ve telefon bildirimi açık. [Kayıt](BESINCI_KUTU_OLCUMU_2026_10_16.md).

- **Beşinci sensörde yerel uyarı görsel doğrulandı:** Kullanıcı ekranı 2,8 cm / %88,3 / “Kutu dolmak üzere” gösteriyor; hedefin kesin cetvel mesafesi ayrıca doğrulanmadı. Sırada karton kaldırılıp uyarının temizlenmesini görmek, ardından ortak bağlantıya geçmek var. [Kayıt](BESINCI_KUTU_OLCUMU_2026_10_16.md).

- **Beşinci kutu boş kontrolü alındı:** Kullanıcı montaj/kablo taşıma sonrası hazır bildirdi. Altı saniyede 12 yeni geçerli örnek 24,1–25,0 cm, ortanca 24,5 cm; yeni kayıp yok, ortak kuralla %0 ve uyarısız. Sırada beşinci sensörde tek kısa yakın hedef uyarı kontrolü var. [Kayıt](BESINCI_KUTU_OLCUMU_2026_10_16.md).

- **Dördüncü sensörde yerel alarm çıkışı ve temizlenme görsel doğrulandı:** İlk kullanıcı ekranı 3,4 cm / %85,8 / kırmızı uyarı; karton kaldırıldıktan sonraki ekran 24,6 cm / %0 / uyarı yok. Bu kısa fiziksel ekran kontrolü tamam; birikimli yankı kayıpları uzun süreli kabul sayılmıyor. Sırada beşinci sensörün kısa kutu kontrolü, ardından ortak kablolama ve bütünleşme var. [Kanıt ve sınırlar](DOLULUK_KURALI_2026_10_16.md).

- **Gerçek yerel uyarı ekranda doğrulandı:** Kullanıcı ekran görüntüsünde COM8 bağlı, 3,4 cm ve “%85,8 doluluk · Kutu dolmak üzere” görüldü. Sıradaki adım kartonu kaldırıp boşta uyarının temizlenmesini kontrol etmek. Toplam sayaçtaki kayıplar ayrı tutuluyor; telefon/bütünleşik sistem kabulü değil. [Kayıt](DOLULUK_KURALI_2026_10_16.md).

- **24/4 cm kuralı yerel canlı ekranda uygulandı:** 24 cm boş referans, art arda üç geçerli <=4 cm yanıtla görsel uyarı; kayıp/eski veri bilinmiyor, doluluk 0–100 sınırlı. 10 test ve sentetik monitör kontrolü geçti. Servis yeniden başlatıldı, gerçek COM8 son okuma 24,1 cm / %0 / uyarı yok. Firmware/telefon bildirimi henüz bütünleşmedi. Sıradaki adım sayfa yenilenip ilk gerçek alarm/temizleme kabulü. Önceki “henüz kodlanmadı” kayıtları tarihsel kaldı. [Uygulama ve kapsam](DOLULUK_KURALI_2026_10_16.md).

- **Dördüncü sensörde iki uç kontrolü kayıtlı:** 4 cm hedefte 12/12 ham 4,1 cm; karton kaldırılınca 12 yeni geçerli yanıt 24,7–25,2 cm, ortanca 24,7 cm, iki kontrol penceresinde kayıp yok. Kullanıcı ortak 24 cm boş referansı ve <=4 cm uyarı istiyor. Yeni fiziksel tekrar istenmedi; sıradaki iş kuralın yazılıma uygulanması. Etkin alarm/bildirim henüz yok; kesin <=4 cm sınırı ham 4,1 cm testinde tetiklenmedi. [Ayrıntı](DORDUNCU_KUTU_OLCUMU_2026_10_16.md).

- **Güncel iş dördüncü sensörde:** Kullanıcı ortak 24 cm boş / 4 cm veya altı uyarı kuralını kabul etti; beşinci kutuya geçmeden burada önce 4 cm, sonra boş kutu kontrolü istedi. 4 cm hedef hazır yanıtıyla 12 yeni okumanın tamamı 4,1 cm, yeni kayıp yok. Kesin 4,0 cm alarmı bu örneklerde tetiklenmez; alarm kodu/eşiği henüz değiştirilmedi. Sırada karton kaldırılarak boş kutu kontrolü var. [Kayıt](DORDUNCU_KUTU_OLCUMU_2026_10_16.md).

- **Dördüncü kutu yakın hedef:** Kullanıcı boş mesafeyi 24 cm, güncel sert hedefi 3,4 cm bildirdi. Altı saniyede 12 yeni geçerli yanıt: on kez 3,4 cm, iki kez 4,3 cm; yeni kayıp yok. 2 cm'de okumama ayrıca kullanıcı gözlemi olarak kaydedildi. Ortak 24 cm referans konuşuldu; alarm/kod değişmedi, %90 eşiği doğrulanmadı. Sırada beşinci sensör montajı var. [Ayrıntı](DORDUNCU_KUTU_OLCUMU_2026_10_16.md).

- **Dördüncü kutunun boş okuması alındı:** Kullanıcı kabloları bağladığını bildirdi. Altı saniyede 12 yeni geçerli yanıt; 24,2–25,2 cm, ortanca 24,7 cm, pencerede sıfır kayıp/geçersiz yanıt. Sırada dördüncü kutunun cetvel referansı ve sert hedef kontrolü var. [Kayıt](DORDUNCU_KUTU_OLCUMU_2026_10_16.md).

- **Üçüncü kutunun 12 cm kontrolü alındı:** Kullanıcı cetvelle 12 cm ölçtüğünü bildirdi. Altı saniyede 12 yeni geçerli yanıt; 11,6–12,0 cm, ortanca 11,6 cm, yeni kayıp/geçersiz yanıt yok. Boş referans 24,5 cm. Temel kontroller kayıtlı; nihai doluluk kalibrasyonu açık. Sırada güç kesilip dördüncü kutu sensör montajı var. [Kayıt](UCUNCU_KUTU_OLCUMU_2026_10_16.md).

- Üçüncü kutunun cetvel referansı kullanıcıca **24,5 cm** olarak bildirildi. Önceki 24,8 cm sensör ortancasıyla fark +0,3 cm; ham ölçüme düzeltme uygulanmadı. Sırada 12 cm düz sert hedef kontrolü var. [Üçüncü kutu kaydı](UCUNCU_KUTU_OLCUMU_2026_10_16.md).

- **Üçüncü kutuya geçildi:** Kullanıcı kabloların hazır olduğunu bildirdi. Canlı API'den altı saniyede 13 yeni geçerli örnek: 24,8–25,3 cm, ortanca 24,8 cm; bu pencerede kayıp yok. Üçüncü kutunun cetvel ölçüsü ve sert hedef kontrolü sırada. [Kayıt](UCUNCU_KUTU_OLCUMU_2026_10_16.md).

- **İkinci kutunun kısa hedef kontrolü alındı:** 12 cm sert hedef isteğine “hazır” yanıtı sonrası altı saniyede 12 geçerli örnek; 11,4–12,7 cm, ortanca yaklaşık 11,8 cm, bu pencerede kayıp yok. Boş referans kullanıcıca yaklaşık 24 cm. Nihai doluluk kalibrasyonu açık; sıradaki fiziksel adım güç kesilip üçüncü kutunun sensör montajına geçmek. [Sonuç](IKINCI_KUTU_OLCUMU_2026_10_16.md).

- İkinci kutunun cetvel mesafesi kullanıcı tarafından **“24 civarı”** diye bildirildi; yaklaşık referans önceki 24,3 cm ortancayla uyumlu. Hassas ofset veya nihai kalibrasyon sonucu çıkarılmadı. Sırada sensör ön yüzünden cetvelle 12 cm uzakta düz sert hedefle tek kısa kontrol var. [Kayıt](IKINCI_KUTU_OLCUMU_2026_10_16.md).

- **Güncelleme:** Kullanıcının isteğiyle üçüncü kutuya geçmeden ikinci kutunun ölçümü alındı. Bağlantı sonrası “hazır” bildirimi üzerine COM8 canlı ekranında 13 geçerli yanıt: 23,9–24,7 cm, ortanca 24,3 cm; yankı kaybı yok. İkinci kutunun cetvel referansı henüz alınmadı; sıradaki adım bu ölçüyü almak. Aşağıdaki önceki “3 numaraya geç” planı bu adım tamamlanana kadar ertelendi. [İkinci kutu kaydı](IKINCI_KUTU_OLCUMU_2026_10_16.md).

- Çalışmaya devam edildi. Kullanıcı **ikinci kutunun hazır olduğunu** bildirdi; bu, önceki 2 numaralı sensörün geçici yerleştirme adımına verilen kullanıcı yanıtıdır. Yeni fotoğraf veya elektriksel doğrulama henüz yok. Sonraki fiziksel adım: **3 numaralı sensörü üçüncü kutunun üst orta kenarına, metal gözleri tabana bakacak şekilde geçici yerleştirmek**. Ortak kablolama henüz yapılmış sayılmaz. [Güncel montaj takibi](SENSOR_MONTAJ_TAKIBI_2026_10_16.md).
- Birinci sensörün temel mesafe okuma aşamasından montaja geçildi. Doluluk alarmı, yakın mesafe güvenilirliği ve gerçek atıklarla son kabul tamamlanmadı.
- Canlı sensör ekranı `SENSOR_EKRANI.cmd` ile açılır: http://127.0.0.1:8891/ . Sonraki asistan seri port yerine `/state` ve JSONL kaydını kullanmalı.
- Altı sensör: beş kutu + bir giriş sensörü. Tek kontrol ESP32'si, ortak büyük breadboard, ortak 5V/GND, ayrı TRIG/ECHO hatları ve her ECHO için ayrı 1 kΩ/2 kΩ bölücü planı.
- %80 yüksekliğe dayalı ilk uyarı önerildi, etkinleştirilmedi. 24 cm boş referansta yaklaşık 4,8 cm kalan boşluk demektir. Yakın okuma doğrulanmadan sabit eşik kabul edilmez.

## Güncel bileşen durumu

| Bölüm | Doğrulanan | Açık kalan |
|---|---|---|
| Kutular | Kullanıcı beş fotoblok kutuyu fotoğraflarla gösterdi | Nihai mekanik yerleşim, rijitlik ve yönlendirme geometrisi |
| Kontrol kartı | NodeMCU ESP-32S, CP2102, COM8 üzerinde test yazılımı yüklendi | Son ortak kablolama ve gerçek kontrol çevrimi |
| Mesafe sensörleri | Altı modülde önceki kısa masa denemeleri; ilk kutu boşta yaklaşık 24,7 cm | Yeni fiziksel numara eşlemesi, her kutunun montaj sonrası kalibrasyonu, yakın hedef ve gerçek atık testi |
| Servolar | SG90 ve MG995'te kullanıcı kısa/yüksüz ses ve hareket doğruladı | Kalıcı montaj, yük, açı/süre kalibrasyonu ve iki motorun mekanizmayla çalışması |
| Besleme | Adaptör etiketinde 5V 5A; ayrı +/− bağlantı klemensleriyle geçici denemeler | Gerilim/akım ölçümü, kalıcı bağlantı ve yük altında doğrulama |
| Kamera | Gerçek OV5640, USB JPEG alımı | Renk kayması, açılış kararlılığı, kontrol kartı ve cihaz içi TinyML entegrasyonu |
| Görüntü modeli | PC'de v4 INT8 model ve ayrılmış veri değerlendirmesi | Gerçek nesnelerde güvenilir sınıflandırma; kamera üzerindeki RAM/hız doğrulaması |
| Uygulama/veri | Simülasyon, fotoğraf paneli, FastAPI/MSSQL/Flutter yazılım denemeleri; gerçek iPhone tarayıcı kontrolü | Gerçek ESP32 telemetrisi ve fiziksel ayrıştırma çevrimiyle bütünleşme |
| Tam sistem | Bileşen bazlı kanıtlar mevcut | Nesneyi tanıyıp doğru kutuya gönderen uçtan uca fiziksel kabul henüz yok |

## Tarihli çalışma özeti

### 4–6 Ekim: yazılım temeli ve telefon ekranı

Simülasyon, veri sözleşmeleri, model hazırlığı, kontrol/kamera kaynakları, gömülü derlemeler ve takip arayüzü geliştirildi. Model–simülasyon–HTTP–MSSQL–Flutter birlikte denendi; 6 Ekim'de gerçek iPhone/Safari erişimi ve bağlantı kesintisinden toparlanma kullanıcı ekranlarıyla doğrulandı. Bunlar gerçek fiziksel ayırma kabulü değildir.

Kanıtlar: [Hazırlık geçmişi](HAZIRLIK_DURUMU.md), [bütünleşik yazılım testi](BUTUNLESIK_TEST_RAPORU.md), [ESP32 derleme raporu](ESP32_DERLEME_RAPORU.md).

### 9–12 Ekim: kamera, yeniden eğitim ve PC yazılımı

Gerçek kamera OV5640 olarak belirlendi; renk ayarları ve USB görüntü alımı denendi. Aktif PC modeli `btu-mixed-mnv1-128-retrained-v4`, 128×128 RGB, INT8 985.312 bayt. Ayrılmış 3.104 görüntülük test doğruluğu %80,54; bu oran gerçek kamera nesneleri için doğrulanmış doğruluk değildir. Gerçek nesne denemelerinde yanlış sınıflandırmalar ve renk sorunu sürdü. Renk filtresi kesin çözüm sayılmadı. Yeni modele yönelik kamera derlemeleri, kayıtlı çekim paneli ve PC başlatıcısı hazırlandı; cihaz içinde TinyML çalışması doğrulanmadı.

Kanıtlar: [yeniden eğitim](YENIDEN_EGITIM_2026_10_10.md), [yazılım hazırlığı](YAZILIM_HAZIRLIK_2026_10_12.md), [aktif model kartı](../ml/artifacts/MODEL_KARTI.md).

### 15 Ekim: kontrol kartı, sensör ve servo masa denemeleri

CP2102 sürücüsü kurulup kontrol kartı COM8 üzerinden kullanıldı. Tek sensör testi ve elle komut verilen, zaman aşımında PWM'i durduran servo testi eklendi. Altı mesafe sensörü kısa masa denemelerinde 10/20 cm çevresinde karşılaştırıldı; SG90 ve MG995'te kısa yüksüz hareket kullanıcı tarafından doğrulandı. Beş kutu ve ilk sensörün metal tutuculu geçici montajı görüldü. Adaptör ve bağlantılar kontrol edildi; ölçülmemiş elektrik değerleri doğrulanmış sayılmadı.

Kanıtlar: [sensör masa testi](SENSOR_MASA_TESTI_2026_10_15.md), [servo masa testi — eski servo kaydı kaldırıldı](MOTOR_SIFIRLAMA_2026_11_28.md), [ilk kutu denemeleri](KUTU_SENSOR_DENEMESI_2026_10_15.md).

### 15–16 Ekim: ilk kutu, sorunlu hedefler ve canlı ekran

Kullanıcı boş mesafe ölçüsünü 22,5 cm'den **24 cm** olarak düzeltti. Boş kutu seri okumaları farklı kısa denemelerde ortanca 24,7–24,8 cm oldu. Kullanıcıca doğrulanan 14 cm hedefte 14,1–14,6 cm görüldü. Yakın hedeflerde yankı kaybı yaşandı; kutu/tutucu/modül değişimleri istendi ancak önceki her fiziksel değişim bağımsız doğrulanmadı. Son fotoğrafta karşı hedef havluydu; ultrason soğurması olası etken, tek kesin neden değil.

Kullanıcının kendi ölçümünü ayarlayıp kontrol istemesi için canlı ekran yapıldı. Ölçüm, son geçerli değer istatistikleri, güncel yanıt kaybı, cetvel referansı ve ham JSONL kayıtları eklendi. Yankı yokken veya veri eskimişken eski mesafe gösterilmiyor. İlk kullanıcı denemesinde 12,3–12,7 cm okundu; kullanıcı gerçek cetvel mesafesini **12 cm** olarak doğruladı, önceki 10 cm ekran girişi düzeltildi. Sonraki hedef hareketlerinde ölçümler değişti; bunlar sabit sensör ofseti olarak yorumlanmadı.

Kullanıcı bugünkü sensörün fiziksel etiketini **1** olarak bildirdi. Eski 1–6 masa sırası ile yeni fiziksel etiketler otomatik eşleştirilmedi. Sonraki adım 2 numaralı sensörün montajıdır.

Kanıtlar: [sensör devam notu](SENSORLER_DEVAM_NOTU.md), [canlı ekran ve kontrol kayıtları](CANLI_SENSOR_EKRANI.md), [ayrıntılı deneme raporu](KUTU_SENSOR_DENEMESI_2026_10_15.md). Ham günlükler `data/sensor_trials/` içinde yerelde tutulur.

### 16 Ekim: kayıt ve GitHub hazırlığı isteği

Kullanıcı bütün adımların korunmasını ve proje tamamlandığında GitHub'a aktarımın kolay olmasını istedi. Bu merkezi günlük, gelecekteki çalışma talimatları (`AGENTS.md`), GitHub hazırlık rehberi ve güncel README yönlendirmeleri eklendi. `.gitignore` yerel çalışma çıktıları için genişletildi. Kontrol sırasında klasör henüz Git deposu değildi; bu düzenleme uzak depo veya yayımlanmış Git geçmişi oluşturmaz.

Doğrulama: yeni/güncellenen belgelerde 23 yerel Markdown bağlantısı çözüldü; bozuk bağlantı bulunmadı. Kök `.gitignore` ayrı geçici depoda 15 dahil/hariç senaryosuyla geçti. Windows'taki ilk stdin tabanlı kontrol yönteminin uyuşmazlığı dosya adlarını doğrudan argüman olarak veren tekrar ile giderildi; kuralların kendisinde bu sebeple değişiklik yapılmadı. Uygulama kaynakları değiştirilmediğinden geniş uygulama testleri tekrarlanmadı.

## Bundan sonraki kayıt biçimi

Her anlamlı gelişme için şu bilgileri kaydet; çok sayıdaki ham örneği ilgili JSONL/log dosyasında tut:

```text
Tarih ve sensör/cihaz etiketi:
İstenen işlem / önceki sorun:
Yapılan gerçek değişiklik ve ilgili dosyalar:
Doğrulama yöntemi ve gerçek sonuç:
Kullanıcının gözlemi / cetvel referansı:
Başarısızlıklar, belirsizlikler ve tamamlanmayanlar:
Ham kayıt / rapor bağlantısı:
Bir sonraki somut adım:
```

Proje tamamlandığında README, nihai bağlantı tablosu, kalibrasyon tablosu, mekanik yerleşim, kurulum, model kaynağı ve kabul testleri bu kayıtlardan hazırlanacak. Detaylı aktarım planı: [GitHub hazırlığı](GITHUB_HAZIRLIK.md).

### 28 Kasım: kapalı konumdan açılıp başlangıca dönüş ekranı

45° ana düğme ve komut aşamaları eklendi; baştaki ek CLOSE kaldırıldı.26 sahte seri test ve JS syntax geçti; panel yeniden başlatılıp pasif health sürüm2/idle doğrulandı. Hareket gönderilmedi, gerçek açı/kapalı referans kabulü yapılmadı. [Yerel montaj kaydı — eski servo kaydı kaldırıldı](MOTOR_SIFIRLAMA_2026_11_28.md), [anonim kullanım — eski servo kaydı kaldırıldı](MOTOR_SIFIRLAMA_2026_11_28.md).

28 Kasım kullanıcı denemesi: yeni ekranla kapak yaklaşık90° açılıp45° geri kapanıyor; istenen45° açılıp başlangıca tam dönüş gerçekleşmedi. Seri kaydında L45→CLOSE→STOP onayları mevcut, bu fiziksel kapanma kanıtı değil. Dönüşhedefi1000us/açılma1500us; gerçekkapalıreferans ölçülmedi. Beyazkolun da geri dönememesi ile kolun dönüp kapak bağlantısının dönememesi ayrımı soruldu. Yeni hareket, firmware veya sayısal hedef değişimi yapılmadı; yazılım testleri fiziksel başarısızlığı geçersiz kılmıyor.

28 Kasım dönüş süresi denemesi: kullanıcı beyaz kolun da başlangıca dönemediğini doğruladı ve mekanik bağlantıyı ayırmayı reddedip arka tarafta düzenleme istedi. Önceki kapalı hedef uyumsuzluğu ifadesi kesin tanı değildir. Erken sinyal kesilmesi olasılığı için yalnız çevrimde CLOSE hedefinin uygulanma süresi1,5s→3,5s değiştirildi;1000µs kapalı/açılmahedefleri, firmware ve mekanik bağlantı değişmedi. Bu değişim45°kalibrasyonu/tamkapanma garantisi değildir.27sahte seri test ve JSsyntax geçti. Aktif hareket olmadığı health ile kontrol edilip panel yenilendi; health COM8/idle/dönüş3,5s doğrulandı. Motor hareketi gönderilmedi. Sıradaki kullanıcı gözlemi sinyal süresi ile hedef/gerçek konum ayrımını çözmeli; geçmiş90aç/45geri başarısızlığı korunuyor.

28 Kasım10/20/30/40isteği: dörtayrıaç-geridön düğmesi anaekrana eklendi;45/90ayrıntıda korundu. L10/20/30/40→1111/1222/1333/1444µs, sonrasında1,5s→CLOSE1000µs3,5s→STOP. Nominal hedefler, gerçek kapak açıları ölçülmedi. Yeni LID_STEPS yetenek sorgusu; eski kartta yeniistekler engelli.28sahte seri test,JSsyntax,firmwarederlemesi geçti. Hareketolmadığıhealthkontrolüsonrasıservoişlemikapatıldı;COM8üzerindenno-stub57600uygulamayazımı278528bayt53,6s hashverified. Panel yenidenbaşladı;healthsmallsteps=true/idle veHTTP200dörtbuton doğrulandı. Yeni hareketkomutu gönderilmedi;90aç45gerihatasının fizikselçözümü varsayılmadı. Kaynak/test/anonimkullanımGitHubagönderilecek;özelkayıtlar/binaryyerel. Sıradakiadım10derecehedefineaitkullanıcıgözlemi.

## 28 Kasım14.12.10 videosu — eksik geri dönüş

Kullanıcının yeni videosu6,2333s/186kare/~29,8396fps;12eşitaralıklı kare yerelde data/servo-video-141210 klasörüne çıkarıldı ve tamamı incelendi. Başta ahşap kol görüntüde sağa/yukarı uzanıyor. Açılmada kol sola geçiyor; ardından ters yönde bir miktar dönüyor, fakat ilk kol konumuna ulaşmıyor. Son karelerde kapakta aralık kalıyor. Video açı ölçümü değildir;90/45sayısal fiziksel ölçümü yapılmadı. Güncel panel kaydının enson L45/CLOSE/STOP onayları mevcut; videoilekomutları tam zaman eşleme yapılmadı.

Kullanıcının istediği videonun başındaki kapalı konuma geri dönmek. Önceki10aç90tersisteğini zorunluolarakbaşlangıcın80ötesine zorlama diye yorumlamak bu gözlemi karşılamıyordu; bu yorum düzeltildi. Yazılım CLOSE1000us referansı gerçekbaşlangıçkonumunun ölçümü değil. Hedefreferansı/servo konum tepkisi/yük altında ulaşma ayrımı henüz kesinleşmedi. Yeni hedef atanmadı, hareket gönderilmedi ve tamkapanma başarı sayılmadı. Fizikselmontaj değişmedi. Kişisel video/kareler GitHub'a eklenmez.

## Kapalı hedef ince ayarı ve başarısız yön gözlemleri

Kullanıcı bağlantıyı ayırmadan arka tarafta ayar istedi. Firmware P500..P2000 mutlakhedef komutları ve pasif PULSE_CAPS desteği eklendi; eski komut hedefleri korunuyor. Panel25µs azalt/artır tekadım0,35s+STOP, gözle onaylı hedefi hareket göndermeden yerel JSON'a atomikkayıt, çevrim hedeflerini kayıtlıkapalıya göre kaydırma, sınır/hata/yenidenoynatmama kontrolleri içeriyor. Kayıtsonrası gerçekkapak açısı doğrulanmış sayılmıyor.35sahte seri test,JSsyntax ve sahtefetchUIkapıları geçti; firmwarederlenipCOM8no-stub57600ile278528bayt53,5s yazıldıhashverified. HTTP200/PULSE_CAPS/idle görüldü.

Tek P975(1000'den−25)→STOPonaylıkomutu gönderildi; kullanıcı 'Tersine daha fazla açıldı' dedi. Önceki hedefe tek P1000(+25)→STOPonaylıdönüşgönderildi; kullanıcı 'Daha da açıldı' dedi. SonraSTOPtekrar onaylandı; yeni hareket gönderimi durduruldu. Kapalı konum kaydedilmedi. İki zıt hedef adımı da açılma arttı diye gözlendiğinden ilk yön varsayımı doğrulanmadı. Şuayrım soruldu: motorçalışırkenaynıyönde açılma mı, yoksa önce kapanıp sinyal kesilince yükün yeniden açması mı? Sürekli dönen tip, konum geri besleme sorunu veya yük/geometri bu gözlemlerden kesin tanılanmadı. Özelgörseller/çalışmakayıtlarıyerel;anonimtekniksonuç ve kaynak/testlerGitHubagönderilecek. Başarısızlıklar korunuyor.

Kullanıcı sonayrım sorusuna “baştan başla her şey bok oldu” yanıtını verdi. STOP tekrar onaylandı. Hareket ve kayıt düğmeleri kaldırılıp/engellenip hizmet setup_reset=true pasif başlangıçta açıldı; yalnızSTOP kullanılabilir. HTTPhealth idle/kalibrasyonfalse doğrulandı.36sahte seri test ve güncelpasifUItesti geçti. İnceayar1000altı/üstü ikiadımdan fizikselbaşarıveya kesinservotipi sonucuçıkarılmadı; kaynaklar başarısızdeneykaydıyla korunur. Şimdikiilkfizikseladım harici5Vadaptörbeslemesini kesmek; mekanikbağlantıyı sökmeisteği tekrarlanmadı. Yeni hareket gönderilmedi, kapalıhedefkaydedilmedi.

## Destekli yeniden başlangıç ve üç kısa hedef denemesi

Kullanıcı adaptörün çıkarıldığını, kapak altına destek konduğunu ve adaptörün yeniden takıldığını sırasıyla hazır yanıtlarıyla doğruladı. Desteğin konumu ve gerçek yükü taşıması fotoğrafla henüz doğrulanmadı. Bağlantı sökülmedi. Pasif panelde yalnız adı sabit tanılama isteği istisnası eklendi:1500/1600/1400µs ayrı hedef, heristekte ACK sonrası0,2s bekleme ve STOP; ARM/arahedef/otomatikdönüş/yineleme/kayıt yok. Toplam PWM süresi seri ACK gecikmesini de içerir ve fiziksel süre ölçülmedi.

Tektek, her yeni gözlem sonrası gönderildi: P1500→STOPonaylı, kullanıcı 'Açılma yönüne hareket etti'; P1600→STOPonaylı, kullanıcı 'Yine açılma yönüne hareket etti'; P1400→STOPonaylı, kullanıcı 'Hayır, yine açılma yönüne gitti'. Son STOPtekrar onaylandı,phase=stopped/setup_reset=true/kalibrasyonfalse. Doğru kapatma yönü veya motor tipi bu denemelerle doğrulanmadı; hareketvebeslemeverileri yalnızkullanıcıgözlemi/seriACK olarakayrı tutulur. Yeni hareket gönderimi kesildi. Sonraki adım beslemeyikesip destek/servo/kapak ilişkisini aynıgörselde incelemek. Tekrarlı açı denemesi yapılmayacak.

39testlikpaket ve sonradaneklenen3hedef/APItesti ayrıayrı geçti; pasifUIkapısı testi geçti. Firmwaredeğişmedi ve yeniyüklemeyapılmadı; yalnızPythonpaneli yenidenbaşlatıldı. Yerel özel raporlar/görseller/çalışmakayıtları GitHub'a konmaz; anonim kullanım+kontrolkaynağı+test korunur. Fizikselbaşarı/tamkapanma kabulü yok.

28Kasım açılmaaçısı bildirimi: kullanıcı özellikle istenenderecedeaçılmadığını vurguladı. Önceki45seçiminde yaklaşık90gözlemine dayanarak yazılım açıklıkfarklarına geçici0,5katsayı uygulandı;1000kapalıvarsayımıiçin10/20/30/40/45/90→1056/1111/1167/1222/1250/1500µs. MutlakPhedefleri kullanılıyor; firmwarelegacyLxxveMG995binhedeflerideğişmedi, kartayazımyok. Eski45=1500hedefiyeni45=1250. Bu doğrusalvarsayım adaydır; kalibrasyon/gerçek motor açısı, yön veya tamkapanma başarısı değil.42sahte seri test ve pasifUItesti geçti. Yeni hareketkomutu gönderilmedi; panel setup_reset=true pasif tutulacak. Anonimkullanımbelgesigüncel ve tarihselbaşarısızlıklar korunuyor.

Açılmaölçeği güncellemesinden sonra panel yenidenbaşlatma başarısız: COM8 açılamadı(FileNotFoundError),güncel seri listede yalnızBluetoothCOM3/COM4var.8892dinleyicisi yok. Son başarılıSTOPöncekiturda doğrulanmıştı; bu turmotorhareketigönderilmedi. Yazılım değişikliğiGitHub4778b11olarakgönderildiveuzakSHAdoğrulandı; servisçalışıyor/gerçekaçıdüzeldi iddiasıyok. Sıradaki işUSBkontrolkartınıngeri görünmesi, sonra pasifpanelibaşlatma.

28Kasım14:38ekranı bağlantıreddi: yenidenkontrolde COM8CP210x geri görünüyordu,8892dinleyicisiyoktu. Mevcutbaşlatıcıylapanel yenidenaçıldı;healthbtu-servo/COM8/idle/setup_reset=true/çevrimsürüm3/açıkhedef1250 veHTTP200doğrulandı. Hareketkomutu gönderilmedi; normaldüğmeler pasif, kalibrasyonyok. ÖncekiUSBkaybıkaydıtarihseldir; kaynak/firmwaredeğişmedi.

28Kasım kullanıcı pasifekranda hangidüğmeyle çalıştıracağını sordu. Açık isteği üzerine yalnızcycle10içinbaşlatıcı -AllowLid10Test /Python--allow-lid10-test seçeneği eklendi. Varsayılanpasifmodkorunur; buseçenekyalnız yaklaşık10aç-geridönçevrimini kullanıcıtıklamasıyla açar.20/30/40/45/90,MG995/eskiayar/kayıtistekleripasifmodda409. UIyalnız10veSTOPaçık,komut sırasında10kilitliSTOPaçık. HedefP1056→1,5s→P1000→3,5s→STOP; gerçek10/kapanmadoğrulanmadı. YeniAPIkapısı ve varsayılanpasifAPItesti(2test) ileUIkapıları geçti. HizmetbuyetkiyleyenidenaçıldıHTTP200/allow_lid10_test=true/idle; bu turgerçekmotorkomutugönderilmedi, kullanıcıkendideneyecek.

28 Kasım yaklaşık10° kullanıcı denemesi: fotoğrafta kapak aralık kaldı; kullanıcı geri kapanmadığını bildirdi. Seri kayıtta iki çevrim için P1056→P1000→STOP onayları var. Gerçek açı ve fotoğrafın hangi istekle tam eşleştiği ölçülmedi. STOP onaylandı. Deneme öncesi başlangıç konumunun1000µs hedefine eşleştiği doğrulanmadı. Açılma aralığını yarıya indirme fiziksel kapanmayı çözmüş sayılmıyor. Panel deneme seçeneği olmadan yeniden açıldı: setup_reset=true/allow_lid10_test=false/idle. Yeni hareket veya açı denemesi gönderilmedi. Özel fotoğraf yerelde kalır.

## Güncel karar — 28 Kasım 2026 servo sıfırlama

Kullanıcı servo ile ilgili önceki çalışmanın kaldırılmasını ve sıfırdan başlanmasını istedi. Panel ve motor sinyali durduruldu. Eski servo ekranı/kod/ayar/test/görsel ve yerel çıktı dosyaları kaldırıldı; ana firmware'de fiziksel motor sürüşü çıkarıldı. Başarısız testler başarılı kabul edilmedi; sürümlü geçmiş Git'te durur. Kaynak fotoğrafların özgün dış konumları değiştirilmedi. [Sıfırlama ayrıntıları](MOTOR_SIFIRLAMA_2026_11_28.md). Kart başlangıç yazılımı, derleme ve gönderim sonucu tamamlanınca kayda eklenecek.

Sonuç: controller_dry, controller_hardware ve idle_reset derlemeleri geçti. Kartın eski uygulaması270336bayt/52,1s yazımla değiştirildi; flash hash doğrulandı. Pasif seri sorguda BTU_IDLE_RESET motion=disabled alındı.8892paneli kapalıdır. Kontrol/sensör11testi geçti. Geniş başlatıcı testi tamamlanmadan takıldı ve durduruldu; başarılı sayılmadı. Yeni servo hareketi veya kalibrasyonu yapılmadı. Önceki servo çalışması sıfırdan başlanacak duruma alındı.

28Kasım yeni dışservo uygulaması: kullanıcı fotoğraftaki ayarları kaydet istedi ve canlı136ilefoto126farkı sorulunca126olarakonayladı. Kapalı126/açık55/bekleme3000ms/adım20ms/kapalıtutmaTrue/P26 dosya varsayılanları veAYARLAR.json olarak dışklasöre kaydedildi. Kaynakların kişiselyolları sadeleştirilmiş kopyası integrations/servo_panel altında. Import/çalıştırma yapılmadanPythonASTgeçti. CONFIG126553000201gönderildi; yanıt132, ardındanSTATUSyanıt131geldi. Canlıayarlar126olarak doğrulanmadı (eşzamanlıUIdeğişimi veya yanıt eşleştirme belirsiz). Yenidenkomut/gönderimyapılmadı. Motorhareketi/firmwareyüklemeyok. Kullanıcının başarıbildirimi korunuyor, videosubekleniyor; fiziksel açıölçümü veya kesinservo tipi sonucu yok.

28 Kasım16.26.04videosu:8,9s/266kare/~29,8876fps.12eşitaralıklı kontrolkaresi yerelde incelendi. Kapak başlangıçtakapalı, açılıp birkaçsaniyeaçıkbekliyor, sonra tersyöndedönüp başlangıçtakikapalıgörünümegeri geliyor. Bu videoda temel boşkapak aç-bekle-kapat davranışı gözlendi. Kesin açı, tam3s zamanölçümü, nesneyükü, dikçalışmakonumu, sıkışma veya tamayırmasistemi kabulü yapılmadı.126/55/3000/20/tutmaaçık kullanıcıcadosyayakaydetmeküzereonaylanmış profildir; videoileaynıandaayarkaydıkesinkorelasyonuyok. Önceki sürekli dönüş ihtimali kesinmotor tipi tanısı değildir; yeni video tersyöndegeri dönüşü gösteriyor. Hareketkomutugönderilmedi. Özelvideo/karelerGitHub'akonmaz.


29Kasım büyükservo yeni klasör:8896ekranı açıldı; send_command→connect kilidi RLockile düzeltildi. COM8connectedtrue fakatJSONdurumyanıtıhatası/fw_readyfalse. Yeni motorhareketiveyüklemeyok. Kaynak integrations/mg995_panel içindeanonimyollarlakorundu; küçükservo126/55profili değiştirilmedi.

29Kasım kanalplanı: Btu sonsepeti doğrudan okundu. Büyükdönerdisk yok; mil/yatak eski plandan çıkarılmış. Mevcutmenteşe/braket/telvevidasetiyle menteşelipivot+itmeçekmebağlantısı aday olarak seçildi. Ölçü/yük/montaj kabulü yok; docs/KANAL_MG995_MENTESE_TASLAGI.md. Yeni satınalma/hareket yok.


## 29 Kasım 2026 — Servo görev değişimi

Kullanıcı büyük MG995 servoyu kapakta, küçük SG90 servoyu kanalda kullanmaya karar verdi. Yeni kaynak integrations/servo_roles, web portu8897; kanalP25, kapakP26. Eski126/55profili ve önceki kaynaklar tarihsel olarak korunur. Yeni90/90kapak başlangıcı kalibrasyon değildir; kutu hedefleri de ölçülmemiştir. Görev ayarları ayrıdosyada. USBotomatikbağlantı/flash kaldırıldı, firmwarekimliğiV2 ile eskiyazılıma hareketkapısı eklendi. Yeni firmwarederlendi; PythonAST, JSsyntax, iki protokoltesti geçti. İlkderleme sandbox işlembaşlatma hatası verdi; izinli derlemebaşarılı. Ekranbaşlatma ilkotomatikdenetimde USBizleyiciriski gerekçesiyle reddedildi; izleyicinin kaldırıldığı kodla gösterilip pasifbaşlatma kabul edildi. Flash/motorhareketiyok. Fizikselkablolar/montaj değişimi henüzdoğrulanmadı; yeni servolarda açı/yük kabulüyok. Sonrakiadım beslemelerkapalıyken MG995P26/SG90P25bağlantısı, ardından kontrollü ayrı kalibrasyon.

29Kasım kullanıcı ekranın hâlâ kanal odaklı olduğunu düzeltti. MG995 kapak bölümü üstte, SG90 kanal altta; başlık kapak kontrolü olarak değiştirildi. PythonAST/JSsyntax ve iki protokoltesti geçti; ilk yerleşimassert CSS seçicisine takıldı, DOMid karşılaştırmasıyla düzeltildi. Webyenidenbaşlatılıp tarayıcıdagörünümdoğrulandı. Motorhareketi/flashyok.

29Kasım kullanıcı fotoğraftaki ayar ekranını yalnızMG995kapak için, SG90kanalı ayrısite için açıkçaistedi.8897kapak/8898kanal ayrıHTML, tekUSBsahibi servissüreci yapıldı. Kapakmanuel/çevrim/açı/bekleme/hız/tork ayarları ayrıLIDkomutlarıvekalıcıkayıt;V3firmware. Dört sahte-seritest, PythonAST, ikiJSsyntax, firmwarederleme geçti; ikisayfatarayıcıdadoğrulandı. Flash/hareket/yenikalibrasyonyok. İlktestçalıştırmaotomatikdenetimdeserierişimriskiylereddedildi; test serialmodülü tamamen sahte yapıldı, risksiztestgeçti. Yeni fw karta yüklenmedi.

29Kasım kullanıcı sonfotoğraftaki MG995kapak ayarlarını şimdilikkaydet istedi: kapalı180/açık120/bekleme2000ms/adım30ms/tutmaTrue/P26. Ayrı MG995_KAPAK_KAYIT_2026_11_29.json profili kaydedilip geriokumadoğrulandı. Diskteki canlıotomatikkayıt farklı:180/122/2000/40/True; fotoğrafprofilinin üzerine geçirilmedi, canlıdeğerlerdeğiştirilmedi. Motor/CONFIG/flashgönderilmedi. Geçiciprofil, fizikselkalibrasyonbaşarısıkabulüyok.

29Kasım kullanıcı kapanışsonrası5sinyalkesmesüresiniseçti. V4finishLidClose: kapanmarampasısonrası5000mshedefitut→yalnızkapakPWM0;STOPiptaledebilir. CYCLE/CLOSE/SORTkapsamı, manuelGOTO/açmahariç. Süresiztutmaistisnasıvarsayılankapalı. AST/JSsyntax/4sahte-seritest/firmwarederlemegeçti. MevcutservisSTOPok,webV4kontrolüyleyenidenaçıldı;flashyok. Canlıayarlar170/180/2000/5/falsegörüldü;değiştirilmedi,fotoğraf180/120profilikorundu. Fizikselsüre/kapanışkabulüyok. SonrakiadımadaptörkapalıUSBileyeniV4yükleme,sonrakullanıcıkontrollüdeneme.

29Kasım sonfotoğrafkayıtonayı: MG995kapak180/120/2000/30/süresiztutmafalse/kapanışsonrası5000ms/P26. integrations/servo_roles/MG995_KAPAK_GUNCEL.json kalıcıgüncelprofil; öncekitutmatrueprofilitarihselkorundu. Yerelgorev_ayarlari_v2.jsonaynıdeğerlerlegeriokumadoğrulandı. FotoğraftaPWM0durdurulmuşdurum;ayaralanıdeğil. Yeni motor/CONFIG/flashgönderilmedi. V4yüklemebaşarısıöncekiturcanlıpanelgünlüğündegörülmüştü;buadımfiziksel5ssüre/kapanışkabulüdeğil.

29Kasım yalnız açıkbekleme2→3s kullanıcıtalimatı: MG995_KAPAK_GUNCEL.json hold_ms3000olarakgüncellendi;difftekalanolduğudoğrulandı.180/120/30ms/süresizfalse/kapanışsonrası5skorundu. Canlıekranzaten3.0sgösteriyordu;yenihareket/CONFIGgönderilmedi. Fizikselçevrimbaşarısıçıkarılmadı.

29Kasım kanalekranında takılıyükleniyor/eskihazırhatası: sonflashInvalidhead0x48serigürültüsübağlantıhatasıylabaşarısız; yeniSTATUSyanıtıyok. Pythonpaneldisconnect/queryöncesifw_readytemizler, sessizkomutokfalse, sorguzamanaşımıKARTTANYANITALINAMADI; yüklemebitimibaşarısız/yanıtdoğrulanmadıdurumu.5sahte-seriregresyon+4ayrısitekontroltestigeçti;AST/JSsyntaxkontrolü. Yüklemeolmadığıdoğrulanıpeskihamdurumyereldekorunupwebservisyenidenaçıldı; mevcutservisconnectyalnızSTATUSdenedi,fw_readyfalse/yanıtyokdoğrulandı. Hareket/flash/ayar değişimiyok. FizikselbağlantıP25kullanıcıbildirimi, motorçalışmasıdoğrulanmadı.


## 1 Aralık 2026 — Gerçek malzeme envanteri (3 sayfalık PDF) ve 6 adımlık yol haritası

Kullanıcı Antigravity ortamına geçiş yaptı ve 3 sayfalık gerçek malzeme envanteri PDF'sini (Amazon, TLS Robotik, Robotistan/n11/Alkaya) paylaştı:
- **Mekanik ve montaj:** 5 mm beyaz fotoblok (50×70 cm, 5 levha), 120×150 cm ahşap taban, 30×30 mm metal yaprak menteşe (4 adet), MG995 metal montaj braketi (1 adet), SG90 servo tutucusu (1 adet), 1.5 mm paslanmaz çelik tel (1 m), M3/M4/M5 vida-somun-pul seti (770 parça), 20 W silikon tabancası + 10 çubuk, 300 mm kablo bağı (100 adet). (UFL000 yatak ve 10 mm çelik mil bu envanterde yer almıyor.)
- **Motorlar ve anahtarlar:** MG995 180° servo (1 adet — 29 Kasım kararıyla kapakta, GPIO26), SG90 180° mikro servo (1 adet — 29 Kasım kararıyla kanalda, GPIO25), makaralı kollu mikro anahtar SPDT (1 adet), IC-180W kalıcı ışıklı aç/kapa anahtarı (1 adet), 6×6 mm push button (2 adet).
- **Kartlar, sensörler ve aydınlatma:** NodeMCU ESP-32S kontrol kartı (sonradan temin edildi), ESP32-CAM + ESP32-CAM-MB USB tabanı (fiziksel sensör OV5640), 6 adet HC-SR04 + metal sabit braketler, Alkatronik 5730 5V/3W harici beyaz LED modülü (1 adet), 1 kΩ ve 2 kΩ dirençler (10'ar adet).
- **Güç ve kablolama:** Mervesan MRW-2505 5V/5A adaptör, 2.1 mm vidalı dişi DC jak, 1000 µF/25V elektrolitik kondansatör, 5 girişli mandallı klemens (3 blok), 830 pin breadboard, dişi-dişi / erkek-dişi / erkek-erkek 40'lı jumper paketleri, 2×0.75 mm² hoparlör kablosu (BTU için ~3 m), 2 adet 1 m Micro-USB veri kablosu, makaron seti.

**Kullanıcının belirlediği 6 adımlık sıra:**
1. Kanal açılarını ayarlama (SG90, GPIO25, 8898 ekranı)
2. Hazne ve kanal birleşimi (MG995 kapak GPIO26 + döner kanal uyumu)
3. Kamera model eğitimi (yüksek doğruluklu yeniden eğitim)
4. Montaj öncesi tüm bileşenleri birlikte test etme (otomatik akış)
5. Hocaya sunumluk web takip ekranı ve ilişkisel veritabanı oluşturma
6. Tüm sistemi çalışır şekilde 120×150 cm tabana monteleme


## 2 Aralık 2026 — Kamera sınıflandırma modeli v5 yükseltmesi (`btu-mixed-mnv1-192-retrained-v5`)

- **İstenen işlem / önceki sorun:** Kullanıcı mevcut `v4` modelinin (`%80,54` INT8 test doğruluğu, `0.788` makro F1, özellikle düşük metal precision `0.637` ve cam precision `0.725`) eğitim kapasitesinin yetersiz kaldığını belirterek doğruluğun yükseltilmesini ve gerekli değişikliklerin GitHub'a gönderilmesini istedi.
- **Yapılan gerçek değişiklikler ve ilgili dosyalar:**
  - `ml/prepare_retraining.py`, `ml/retraining_manifest.csv`, `ml/retraining_audit.json`: Ayrılmış `validation` (`3.089`) ve `test` (`3.104`) holdout kümeleri bire bir korunarak temiz aday havuzundaki kullanılmamış görseller denetlendi; eğitim seti `11.477` → **`12.955`** görüntüye çıkarıldı (`cross_split_exact_groups=0`, kamera fotoğrafları eğitime katılmadı).
  - `ml/train.py`, `ml/compare_retraining.py`, `ml/finish_retraining.py`, `ml/predict.py`: `MobileNetV1 alpha=1.0` (`192×192` RGB), `256` birimli `ReLU6` başlık katmanı, düz (flat) Functional grafik (temiz BatchNorm katlama), `CosineDecay` öğrenme takvimi, `0.05` etiket yumuşatma, dengeli sınıf ağırlıkları (`üs=0.35`) ve `1.000` örneklik katmanlı INT8 kalibrasyonu eklendi.
  - `ml/artifacts/` (`btu_int8.tflite` `3.781.600` bayt, `MODEL_KARTI.md`, `metadata.json`, `evaluation.json`, `comparison.json`, `checksums.json`), `docs/YENIDEN_EGITIM_2026_12_02.md`, `README.md`: Yeni `v5` modeli etkinleştirildi; önceki `v4` modeli `ml/artifacts_before_retraining_v5/` ve `ml/artifacts_retrained_v4/` altında korundu.
- **Doğrulama ve gerçek sonuçlar:**
  - Ayrılmış `validation` INT8 doğruluğu: `%81,32` → **`%91,58`** (`+10,26` puan; Float32 `%92,39`), makro F1 `0.795` → **`0.903`**.
  - Ayrılmış `test` INT8 doğruluğu: `%80,54` → **`%90,01`** (`+9,47` puan; Float32 `%91,17`), makro F1 `0.788` → **`0.889`**.
  - Sınıf bazlı yeni INT8 test F1 skorları: Cam `0.749` → **`0.850`**, Metal `0.719` → **`0.866`** (precision `0.637` → **`0.850`**), Plastik `0.841` → **`0.919`** (recall `0.764` → **`0.918`**), Kağıt `0.812` → **`0.901`**, Diğer `0.819` → **`0.910`**.
  - `0,80` güven eşiğinde kapsam `%59,38` → **`%76,13`**, kabul edilenlerde doğruluk `%93,87` → **`%97,42`**; Float32–INT8 argmax uyumu `%95,68`; PC INT8 medyan çıkarım süresi `1,82 ms`.
  - Veri bütünlüğü, karar köprüsü, renk profili, kamera paneli ve canlı `ml.photo_server` (`model_http_smoke.py`) testleri geçti.
- **Sınırlar ve sıradaki iş:** Eğitim kamuya açık veri setleriyle yapıldı; gerçek ESP32-CAM + hazne içi `5V/3W` beyaz LED aydınlatması altında gerçek nesne kabulü ayrıca doğrulanacaktır. Ayrıntılı rapor: [2 Aralık yeniden eğitim raporu](YENIDEN_EGITIM_2026_12_02.md).


## 2 Aralık 2026 — Gerçek ESP32-CAM (`COM5`) ile `v5` model nesne denemesi

- `scripts/camera_usb_check.py` içine yerel `data/pio_tools` yolu eklendi; `8890` kamera paneli `COM5` (`OV5640`) gerçek modda başlatıldı.
- Kullanıcının yaptığı gerçek atık çekimlerinde `btu-mixed-mnv1-192-retrained-v5` modeli denenen **tüm gerçek geri dönüşüm nesnelerinde 1. sırada doğru sınıfı** verdi: **Cam kavanoz `%94,5` (`candidate`, metal `%0,4` — eski `v4` aynı karede `%64,1 uncertain`)**, **Plastik şişe `%80,5` / `%79,7` (`8/8` çekimde 1. sınıf plastik)**, **Buruşturulmuş kâğıt `%59,4`**, **Siyah metal kutu `%53,5`**, **Karton ilaç kutusu `%43,4` (`2/2` çekimde kağıt)**. Atık dışı/küçük nesnelerde (2 küçük vida, kol saati) düşük skorla `uncertain` kalarak yanlış yönlendirmeyi engelledi.
- Sol pembe pus ve kenar kararması nedeniyle bazı doğru sınıflar geçici `0.80` eşiğinin altında kaldı; sabit hazne + `5V/3W` beyaz LED montajı sonrasında sabit aydınlatma ve eşik kalibrasyonu ile tamamlanacak. Rapor: [Gerçek kamera v5 testi](KAMERA_V5_GERCEK_NESNE_TESTI_2026_12_02.md). Sırada küçük servo kanal açılarının (`8898`) ayarlanması var.


## 2 Aralık 2026 — SG90 kanal mekanizması ve 5 kutu yönlendirme onayı

- Kanal–SG90 bağlantısı için dikey `30×30 mm` menteşe + alt kızak + zemine sabit kablo bağlı SG90 + `1.5 mm` çelik tel görselleri hazırlandı (`docs/images/sg90_3d_montaj_2026_12_02.jpg`, `docs/images/sg90_kanal_teknik_sema_2026_12_02.png`).
- Kullanıcı mekanizmayı kurup `8898` ekranından `COM8` / `BTU_SERVO_ROLES_V4` (`GPIO25`) ile `Kutu 1..5` (`[58°, 74°, 90°, 106°, 122°]`) arasında 20'den fazla ardışık yönlendirme denemesi yaptı (`1..5` sıralı ve `1↔5` uçtan uca geçişler seri kayıtta `HIZALANDI (DINLENMEDE)` ile tamamlandı) ve **"kanal tamam"** onayını verdi.
- Kalıcı kanal profili `integrations/servo_roles/SG90_KANAL_GUNCEL.json` ve rapor [SG90 kanal doğrulaması](KANAL_SG90_DOGRULAMA_2026_12_02.md) kaydedildi. Sırada **2. Adım: Hazne ve kanal birleşimi** (`MG995` kapak `GPIO26` + döner kanal birlikte çalışması) var.


## 12 Aralık 2026 — Sessiz servo tanısı ve yeniden yükleme isteği

Kullanıcı adaptör takılıyken küçük ve büyük servoda ses/hareket olmadığını bildirdi. Ortak sunucu üzerinden yeni STATUS yanıtı alındı. Büyük servo için P27 tanı denemesi sonrası da ses/hareket olmadığı kullanıcıca bildirildi. Kullanıcı güç kaynağında 5 V gördüğünü söyledi; servo fişi üzerinde yük altında gerilim ölçümü doğrulanmadı. Kullanıcı P25/P26 ile yeniden yükleme istedi. Disk ve canlı durum yerelde yedeklendi; servo sunucusunun USB sahipliği kontrollü bırakıldı. Wi-Fi test desteğini koruyan V4 firmware tekrar yükleniyor. Sonuç ayrı raporda kaydedilecek; fiziksel çalıştı varsayılmayacak.


**12 Aralık yeniden yükleme sonucu:** Kontrol karta Wi-Fi sağlık desteğini koruyan V4 yeniden yüklendi; hash kontrolü, yeni STATUS ve P25/P26 eşlemesi doğrulandı. Mevcut 180/160 kapak ve kanal disk ayarları korundu. Motor PWM’leri 0; hareket testi yok. Wi-Fi bu kontrolde bağlı değil. Büyük sinyal kablosu P27’den P26’ya geri taşınmalı. [Rapor](SERVO_YENIDEN_YUKLEME_2026_12_12.md).

## Renkli kutu etiketleri baskı hazırlığı
Kullanıcının onayladığı beş kategori tasarımı, ayrı A4 sayfalarında tam 12 × 15 cm olacak şekilde PDF'ye yerleştirildi. PDF ölçüleri ve beş sayfanın görünümü doğrulandı; fiziksel baskı ölçülmedi. Kesim işaretleri ve 5 cm kontrol çizgisi eklendi. Donanım veya uygulama ayarı değişmedi. [Baskı kaydı](KUTU_ETIKETLERI_BASKI.md).


## Kutu etiketleri 16 × 20 cm güncellemesi
Kullanıcı isteğiyle beş A4 etiket 160 × 200 mm boyutuna büyütüldü. PDF ölçüleri, başlıklar ve beş sayfanın görünümü kontrol edildi. Eski 12 × 15 cm dosyası korundu. Yeni baskı PDF'si output/pdf/BTU_Kutu_Etiketleri_A4_16x20cm.pdf. Gerçek baskı henüz ölçülmedi; donanım ayarı değiştirilmedi.


## 24 Aralık — Genişletilmiş veri ile v7 eğitimi başladı
Kullanıcı yeni model eğitimi istedi. Eğitim 12.955'ten 15.458 görüntüye çıkarıldı; 3.089 doğrulama ve 3.104 test görüntüsü sabit korundu. Yeni CC BY 4.0 kaynağından incelenen 27 görüntünün 25'i tekrar kontrolünden sonra eklendi. ImageNet başlangıçlı eğitim ayrı v7 klasöründe gerçek işlem olarak çalışıyor; tamamlandı veya aktif edildi sayılmadı. İki kullanıcı doğrulamalı fiziksel nesne grubuyla tanı karşılaştırması eğitim bitince otomatik çalışacak. [Yöntem ve durum](YENIDEN_EGITIM_V7_2026_12_24.md).


## 24 Aralık — v7 eğitimi tamamlandı, yeni aday aktif edilmedi
23 regresyon testi geçti. Genişletilmiş 15.458 görüntüyle yeni eğitim ve devam denemesi tamamlandı. İlk agresif ince ayar gerilediği için kaydı korunarak durduruldu; yavaş devam da başlık kontrol noktasını geçemedi. v7 test INT8 %88,92, Float32 %90,56; v5 INT8 %90,01. İki kullanıcı doğrulamalı nesnenin 12 hazne karesinde v5 10, v7 INT8 8, Float32 9 doğru verdi. Boş dört karede yüksek güvenli yanlış malzeme kabulü her sürümde sürdü. v7 aktif edilmedi; yeni etiketli, farklı fiziksel nesnelerle hazne verisi ve bağımsız kabul testi gerekiyor. Çalışma sürerken v6 dosyaları aktif dizinde yeniden görüldü; bu v7 görevi onları geri yüklemedi veya değiştirmedi, canlı kullanım doğrulanmadı. [Sonuç ve sınırlar](YENIDEN_EGITIM_V7_2026_12_24.md).


## Sunum soru-cevap PDF hazırlığı
Kullanıcı isteğiyle 34 soruluk güncel çalışma notu ve yeniden üretilebilir PDF hazırlayıcısı oluşturuldu. Genel v5 test sonucu ile hibrit hazne uyarlaması, normalizasyon sınırları ve fiziksel doğrulama kapsamı ayrı anlatıldı. Altı sayfalık PDF'de 34 başlık ve Türkçe metin kontrol edildi; örnek sayfalar görsel incelendi. Masaüstüne aynı PDF kopyalandı. Donanım, model ve çalışma ayarları değiştirilmedi. Kaynak: docs/sunum/BTU_GUNCEL_SORU_CEVAP.md; üretici: scripts/build_btu_qa_pdf.py. Sıradaki iş sunum provasıdır.
