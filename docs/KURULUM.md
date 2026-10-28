# PC kurulumu ve başlatma

Bu prototipin Windows ortamı Python **3.12** ile doğrulandı. Başka bilgisayarda temiz kurulum henüz sınanmadı; aşağıdaki adımlar donanım kabulü veya model doğruluğu garantisi değildir.

## Python ve paketler

Proje klasöründe PowerShell aç:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-desktop.txt
```

Bu dosya PC kamera çıkarımı ve takip API'sini kapsar. Eğitim için ayrıca `ml/requirements-training.txt`, firmware derlemek için `firmware/platformio.ini` kullanılır. Salt sensör paneli için `python -m pip install pyserial==3.5` yeterlidir. CH340 USB sürücüsü gerekebilir; bu paketler USB sürücüsü kurmaz.

Başlatıcı `-Python` yolu, `BTU_PYTHON` ortam değişkeni, proje `.venv` klasörü, ardından PATH'teki `python`/`py` sırasını kullanır. Açıkça verilen yanlış yol/sürüm hata verir. Eski yerel `data/pio_tools` varsa PYTHONPATH'e eklenir; mevcut PYTHONPATH korunur. Başlatıcı paket indirmez veya küresel kurulum değiştirmez.

## Flutter arayüzü

Flutter SDK'yı kurup `flutter` komutunu PATH'e ekle. Projenin `mobile/pubspec.yaml` içindeki SDK sınırlarını kullan; bağımlılık kilidi `pubspec.lock` içindedir:

```powershell
cd mobile
flutter pub get
flutter build web --base-href /mobile/
cd ..
```

`mobile/build/web` Git'te bulunmaz; her yeni bilgisayarda derlenir. Aktif INT8 model ve metadata `ml/artifacts` içinde sürümlüdür. Ham eğitim fotoğrafları gerekli değildir.

## USB olmadan ön kontrol

```powershell
.\scripts\start_btu.ps1 -Check
.\scripts\start_sensor_panel.ps1 -Check
```

Bu kontrol paket/dosya varlığını inceler; USB portu, HTTP hizmeti, veritabanı veya TensorFlow modeli açmaz. Paketlerin gerçekten çalışması, temiz bilgisayar kurulumu, USB iletişimi ve fiziksel sistem ayrıca doğrulanır.

## Gerçek ekranları açma

```powershell
.\scripts\start_btu.ps1 -CameraPort COM9
.\scripts\start_sensor_panel.ps1
```

COM9 yalnız örnektir; Windows'ta o anda kameraya ait portu kullan. Tek CH340 adayı varsa kamera portu otomatik seçilebilir; sıfır/birden çok adayda COM5'e düşmez. Tek adayın kamera olduğu fiziksel olarak kesinleşmiş sayılmaz; protokol çekim sırasında doğrulanır. Sensör ekranı kendi USB okuma işçisini açar; başka seri monitörle aynı portu açma. `-NoBrowser` tarayıcı açılmasını engeller. `.cmd` dosyaları da aynı parametreleri iletir.

PC başlatıcısı kamera `8890` ve yalnız okuma Flutter/API `8768` hizmetlerini açar. Aynı proje klasörü, başlatıcı protokolü, kamera portu/ayarları ve gerçek/test modu uyuşan hizmet yeniden kullanılır. Eski veya başka hizmet bulunursa durur; süreç öldürmez. Güncellemeden önce açık hizmetleri kendi terminalinden kapatıp yeniden başlat. Sağlık yanıtı HTTP hazırlığını gösterir; USB/kamera sağlığını veya en son kaynak kodunun çalıştığını kanıtlamaz. Tarayıcıyı kapatmak hizmeti kapatmaz. Başlatılan PID ve hata kayıtları `data/service_logs` altında kalır.

Takip varsayılanı **yerel SQLite/demo** modudur; eski yerel MSSQL ayar dosyası kendiliğinden kullanılmaz. Önceki MSSQL kayıtları silinmez, SQLite ekranında görünmez. MSSQL bilinçli seçilir:

```powershell
python -m scripts.start_mobile --storage mssql
```

Bu mod `BTU_SQLSERVER_CONNECTION` veya Git dışındaki `data/mssql_dev_config.json` ayarını kullanır; bağlantı bilgisini paylaşma. Cihaz modu istenirse `BTU_MODE=device` ve `BTU_DEVICE_KEYS` ayrıca gerekir. `scripts.start_demo` tarihsel MSSQL davranışını korur; bu yeni başlatıcının parçası değildir. Ağ erişimi varsayılan olarak kapalıdır; `--host 0.0.0.0` ayrı telefon anahtarı gerektirir.

Simülasyon paneli ayrı çalışır: `python -m simulator.server`, ardından `http://127.0.0.1:8765`. HTML dosyasını `file://` ile açmak bir API sunucusu başlatmaz.
