# Wi-Fi kablosuz tam akış ve 8870 MSSQL gerçek donanım doğrulaması — 19 Aralık 2026

## Kapsam

USB üzerinden doğrulanan birleşik sistem (Kamera `v5` + 6× `HC-SR04` + Kanal `GPIO25` + Kapak `GPIO26`), aynı oturumda hem **`8870` Sunum Paneli + SQL Server (`MSSQL`)** kalıcı depolamasına bağlandı hem de **USB veri kablosu olmadan Wi-Fi üzerinden** uçtan uca doğrulandı. Ağ adı, şifre ve `X-BTU-Key` kimlik bilgileri Git dışında (`data/wifi/` ve `firmware/shared/wifi_credentials.h`) tutuldu.

## Yapılan geliştirmeler

1. **`8899 → 8870 + MSSQL` canlı bağlantısı (`bfa60a6`):**
   - `scripts.start_presentation --mssql --device` modu eklendi (`dbo.BtuApiEvents` ve `dbo.BtuApiTelemetry`).
   - `otomatik_ayirma_sitesi.py` her tamamlanan donanım ayırmasını (`source="hardware"`, `status="sorted"`, `reason="accepted"`) ve dolu kutu engellemesini (`≤ 4.0 cm` 3 ardışık okuma uyarısında `status="blocked"`, `reason="bin_full"`) idempotent olarak SQL Server'a yazar; 5 kutunun `HC-SR04` ölçümlerini düzenli olarak `BtuApiTelemetry` tablosuna iletir.
2. **Çift modlu (`USB + Wi-Fi`) tam akış yazılımları (`b420d00`):**
   - `camera_wifi_full` (`firmware/src/camera_usb_test.cpp`): `X-BTU-Key` doğrulamalı `GET /capture` (VGA JPEG + flaş + WB/LENC) ve `POST /flash`.
   - `esp32_kanal_wifi` (`integrations/kanal_panel/firmware/src/main.cpp`): `X-BTU-Key` doğrulamalı `GET /state` ve `POST /command` (`BIN 1..5`, `LID1CYCLE`, `MEASURESET 0..63`, `STOP` vb.).
   - `scripts/start_camera_panel.py` (`8890`) ve `integrations/kapak_panel/kapak_ekrani.py` (`8897`) `--wifi-ip` parametresiyle kablosuz moda geçirildi.
   - `scripts/start_wireless_system.py`, `SUNUM_BASLAT_KABLOSUZ.cmd` (ana klasör) ve `integrations/auto_sort/BASLAT_KABLOSUZ.cmd`: Yerel ağdaki iki ESP32'nin DHCP IP adreslerini `X-BTU-Key` ile otomatik keşfedip tüm panelleri (`8870`, `8890`, `8897`, `8898`, `8899`) tek komutla başlatır; `8899` başlangıçta `6. Sensör (P13/P34) Otomatik Başlat (≤ 35 cm)` mavi tikli (`entry_auto_enabled=True, threshold_cm=35.0`) açılır ve `8899` ile `8870` `--host 0.0.0.0` ile açılarak aynı ağdaki telefondan (Safari/Chrome) doğrudan erişilebilir olur.

## Canlı fiziksel doğrulama sonuçları

- **Bağımsız güç:** Kontrol ESP32'si bilgisayar USB kablosu (`COM8`) tamamen çıkarılmış halde klemens üzerinden harici `5V` adaptörle beslendi; yerel özel ağda `role="controller"` olarak doğrulandı. Kamera ESP32'si aynı ağda `role="camera"` olarak doğrulandı.
- **Kablosuz 6× `HC-SR04` okuması:** `Giriş (0): 56.3 cm`, `Kutu 1..5: 25.4 / 25.0 / 24.4 / 26.0 / 24.4 cm` (`6/6` geçerli yankı).
- **Kablosuz tam ayırma ve MSSQL kaydı:** Wi-Fi kamera çekimi + `v5` sınıflandırma (`Kağıt %94.5`) → Wi-Fi kanal hizalama (`Kutu 1 · 30°`, `1.24 sn`) → Wi-Fi kapak aç/3 sn bekle/kapat ve kapalı tut (`60° → 130° → 60°`, `4.63 sn`) toplam `13.07 sn` içinde `error: null` ile tamamlandı; SQL Server (`8870`) özetinde `hardware` sayacı `45 → 46`, `sorted` `40 → 41`, `paper` `22 → 23` olarak doğrulandı.

- **Güncel kalıcı kapak servo profili:** Kullanıcı kalibrasyonuyla `Kapalı: 60°`, `Açık: 110°`, `Açık kalma: 3.0 sn (3000 ms)`, `Hız: 5 ms/derece`, `Kapandıktan sonra süresiz tut: true` olarak `integrations/kapak_panel/kapak_ayarlari.json`, `kapak_ekrani.py` ve `main.cpp` varsayılanlarına sabitlendi.

## Sıradaki iş

`120×150 cm` taban üzerinde nihai sabitleme, kablo düzenleme ve sunum öncesi yeniden başlatma / tekrarlı çalışma provası.
