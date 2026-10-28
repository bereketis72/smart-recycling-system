# 28 Ekim 2026 — üçüncü donanımsız adım: kurulum ve başlatıcılar

## İstek ve kapsam

Kullanıcı taşınabilir kurulum/başlatma adımına geçilmesini istedi. Fiziksel sistem sökülü/erişim dışında kabul edildi. USB bağlantısı, seri komut, firmware yükleme, kamera çekimi, motor hareketi ve gerçek MSSQL işlemi yapılmadı. Önceki fiziksel başarılar bugün yeniden doğrulanmış sayılmaz.

## Değişiklik ve neden

- PC ve sensör PowerShell başlatıcıları ortak Python çözümlemesine geçti: açık yol/BTU_PYTHON, proje .venv, PATH python/py. Sabit kullanıcı klasörü ve Python312 kurulum yolu kaldırıldı; Python 3.12 doğrulanır. Mevcut PYTHONPATH korunur; eski yerel paket klasörü varsa eklenir.
- `-Check` yalnız paket/dosya varlığını denetler. USB, HTTP veya veritabanı açmaz; paket yüklemez. Eksiklerin adı ve rehber yolu gösterilir. Bu, TensorFlow modelinin gerçekten çalıştığı anlamına gelmez.
- Kamera otomatik seçiminde belirsizlik/yokluk durumunda COM5 varsayımı kaldırıldı. Açık portun mevcut aygıt listesinde olması gerekir. Tek CH340 adayı otomatik seçilebilir; bunun kamera olduğu ve firmware protokolü sonraki çekimde ayrıca doğrulanır.
- Sağlık yanıtına hizmet rolü, proje klasörü ve başlatıcı protokolü eklendi. Kamera gerçek/test modu, COM ve WB/LENC ayarları da denetlenir. Uyumsuz/eski/yanıtsız dinleyici bulunduğunda hizmet öldürülmez veya ikinci işlem açılmaz. İki PC hizmeti de başlatılmadan önce çatışma kontrolü yapılır. Hazırlık süresi sınırlı, günlük/PID dosyaları Git dışındaki data/service_logs altındadır.
- `scripts.start_mobile` varsayılanı SQLite/demo oldu. Yerel MSSQL ayarı ve miras alınmış bağlantı otomatik kullanılmaz; eski veri silinmez fakat SQLite ekranında MSSQL geçmişi görünmez. MSSQL için açık `--storage mssql` seçimi gerekir. Tarihsel `scripts.start_demo` davranışı değiştirilmedi.
- `requirements-desktop.txt` PC çıkarım ve takip bağımlılıklarını bir araya getirir; eğitim gereksinimleri ayrı tutulur. `.cmd` sarmalayıcıları parametreleri iletir. [Kurulum ve kullanım](KURULUM.md) güncellendi.

## Doğrulama ve gerçek sonuç

- İlk test çalışmasında sandbox yerel HTTP erişimini engelledi; kamera HTTP testleri hata/bekleme verdi. Bu sonuç başarılı sayılmadı. Yalnız bu komut satırıyla eşleşen test PID33432 kapatıldı; mevcut ürün hizmetleri durdurulmadı.
- Uygun izinle, sahte kamera komutları/geçici HTTP/bellek SQLite kullanan başlatıcı+kamera paneli+çoklu sensör paneli+backend testlerinin ilk35'i geçti (14,693sn).
- Başlatıcıya eklenen üç senaryo dahil10 başlatıcı testi ayrıca geçti (0,150sn). Toplam **38 farklı test** doğrulandı: kamera yok/çok aday/yanlış COM, test kipi/başka proje/eski kimlik reddi, HTTP olmayan dolu portta süreç açmama, kontrol kipinde bağlantı açmama, eksik pakette erken durma, SQLite'ın MSSQL mirasını kullanmaması, eşleşen hizmeti yeniden kullanma, boşluklu yolun ayrı süreç argümanları olarak korunması, bellek SQLite üzerinde doğru mobil rol ve yazma reddi.
- Windows PowerShell 5 ile iki gerçek `-Check` girişi de geçti; gerçek Python ve mevcut dosyalar kullanıldı, USB/hizmet başlatılmadı.

## Sınırlar ve sıradaki iş

Başka bilgisayarda temiz venv/paket indirme ve temiz Flutter derlemesi bu adımda yapılmadı. HTTP sağlığı USB veya firmware kabulü değildir. Başlatıcı protokolü/proje kimliği kaynak dosyaların en son sürümünü bütünüyle parmak izinden doğrulamaz; kod değiştiğinde hizmet kendi terminalinden yeniden başlatılmalı. Uzun süreli bağlantı, gerçek kamera, fiziksel sensör ve tam sistem kabulü donanıma dönüldüğünde yapılacak. Mekanik tahta/kanal/servo yerleşimi ve gerçek model doğruluğu hâlâ açık.

Kullanıcının önceki isteği doğrultusunda kaynak/test/anonim rapor private GitHub'a gönderilecek; ham fotoğraf, günlük, PID, veritabanı veya ayar anahtarı sürüme eklenmeyecek.
