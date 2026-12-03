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


## Sunum paneli (3 Aralık 2026)

Proje kökünde `python -m scripts.start_presentation` çalıştırın; adres `http://127.0.0.1:8870`.
Bağımlılıklar: `python -m pip install -r backend/requirements.txt`.
Bu başlatıcı yerel SQLite `data/presentation.sqlite3` kullanır; gerçek MSSQL ayarını otomatik okumaz ve seri port açmaz.
`--port` ve `--database` seçenekleriyle değiştirilebilir. Örnek kimlik `btu-presentation`, yalnız demo erişimi için açık örnek anahtar `local-presentation-demo`.
Gerçek cihaz modunda kendi kimlik ve anahtarlarınızı `BTU_DEVICE_KEYS` üzerinden tanımlayın; örnek anahtarları üretimde kullanmayın.

Panel beş doluluk kartı, son sınıflandırma, tüm kayıtların özeti, malzeme/sonuç/kaynak filtreleri, 25 kayıtlık sayfalama ve CSV indirme içerir.
CSV seçili filtrelere uyar, en yeni 5000 kayıtla sınırlıdır; sınır aşılırsa panel bildirir. Formül başlangıçları kaçırılır.
Özet seçili filtrelerden bağımsız olarak cihazın tüm geçmişini sayar. Model skoru ölçülmüş doğruluk oranı değildir.
Demo çevrimleri yalnız `btu-presentation` kimliğine, `simulation` kaynak etiketiyle yazılır. Fiziksel hareket veya kamera çıkarımı yapılmaz.
Örnek senaryolar: başarılı ayırma, düşük skor, dolu kutu, geçersiz sensör, kamera zaman aşımı.
Ölçümler 15 saniye sonra güncelliğini kaybeder; geçmiş kayıtlar kalır. Gerçek veri akışı mevcut olay/telemetri POST uçlarına bağlanmalıdır.
Yeni sorgular SQLite ve mevcut MSSQL depolama yolunu destekler; bu değişiklikte canlı MSSQL testi yapılmadı.


### Sunum panelini MSSQL ile açma

`python -m scripts.start_presentation --mssql`

Bağlantı sırasıyla `BTU_SQLSERVER_CONNECTION` veya Git dışında tutulan `data/mssql_dev_config.json` üzerinden okunur. Bağlantı yoksa hata verir, sessizce SQLite'a dönmez. Var olan proje tabloları kullanılır; otomatik DDL yoktur.
İsteğe bağlı, kaynağı koruyan aktarım: `python -m scripts.start_presentation --mssql --import-sqlite data/presentation.sqlite3`. Yalnız `btu-presentation` simülasyon kayıtları aktarılır. Aynı kimlikler yeniden eklenmez; çelişkili içerik hata verir. Özgün olay zamanı korunur; sunucunun alınma zamanı aktarım anıdır. Aktarım kayıt başına commit eder; kesinti halinde yeniden çalıştırılabilir.

SSMS içinde yapılandırılmış proje veritabanı → Tables → `dbo.BtuApiEvents` ve `dbo.BtuApiTelemetry` tablolarını açın. JSON alanlarını okunur görmek için [sunum sorguları](../database/presentation_queries.sql) kullanılabilir. Bu değişiklikle canlı MSSQL üzerinde aktarım, filtreleme, özet, CSV ve durum sorguları doğrulandı.
