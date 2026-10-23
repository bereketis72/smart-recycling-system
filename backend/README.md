# BTU backend

FastAPI olay ve doluluk uçları, cihaz anahtarı doğrulaması, kimlik bazında tekrar gönderim ayıklama, çakışan içerikte 409, sayfalı geçmiş ve eski/geçersiz sensör verisini ayıran durum hesabı uygulanmıştır.

```powershell
python -m uvicorn backend.app:configured_app --factory --host 127.0.0.1 --port 8767
python -m simulator.api_demo --cycles 2
```

Takip ekranı: `http://127.0.0.1:8767`. API dokümantasyonu: `/docs`. Varsayılan demo cihazı `btu-simulator`, anahtarı `local-demo-key`; yalnız simülasyon kaydı kabul edilir. Demo anahtarı bir üretim sırrı değildir. Kalıcı yerel dosya `data/backend.sqlite3`; eski simülatörün JSONL kayıtları değiştirilmez.

Gerçek cihaz modu için `BTU_MODE=device`, `BTU_DEVICE_KEYS` değişkeninde cihaz kimliği→en az 16 karakterli anahtar JSON'u gerekir. Örnek cihaz kimliği `btu-control-01`. Sırları kaynak koduna yazma. Varsayılan localhost bağlanması telefon/ESP32 için erişilebilir değildir; yerel ağ testinde uygun bilgisayar IP'sine bind edilmesi ve yerel güvenlik duvarı ayarı gerekir. İnternete yayın bu hazırlığın parçası değildir.

SQL Server bağlantısı `BTU_SQLSERVER_CONNECTION` üzerinden pyodbc ile seçilir. `database/api_schema.sql` seçilen veritabanına ayrıca uygulanır; sunucu başlangıcı mevcut SQL Server'a otomatik şema değişikliği yapmaz. Yerel SQL Express ve ODBC Driver 17 ile `BTU_Preparation_20261005` adlı projeye özel geliştirme veritabanında uçtan uca doğrulandı. Kurulum diğer veritabanlarını değiştirmedi; proje sahipliği extended property ile işaretlendi. Bağlantı kaydı `data/mssql_dev_config.json` içindedir. Windows bütünleşik kimlik doğrulaması kullanılır; parola kaydedilmez. Yerel SQLite yolu ve API davranışı testlidir. Eski `database/schema.sql` ilişkisel tasarım taslağıdır; etkin adaptör `BtuApiEvents` / `BtuApiTelemetry` JSON yük tablolarını kullanır.

Bir kimlik aynı içerikle tekrar gelirse başarılı ve `duplicate=true` döner; farklı içerikle gelirse 409. Doluluk geçersizse mesafe ve yüzde null olmalıdır. Son ölçüm 15 saniyeyi aşınca güncel doluluk null gösterilir. Bu süre izleme için başlangıç ayarıdır; kontrol kartındaki güvenlik tazelik sınırı ayrıca uygulanır.

Bu sürümde uzaktan motor çalıştırma API'si bulunmaz. Donanım çevrimi kart üzerinde yürütülür; sunucu izleme ve kayıt işini yapar.

Doğrulanan MSSQL bağlantısını otomatik kullanan yerel başlatıcı: `python -m scripts.start_demo`. SQL Server entegrasyonunu yeniden sınamak için `python -m scripts.check_mssql`.
