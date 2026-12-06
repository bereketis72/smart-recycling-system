# Otomatik tanıma, kanal yönlendirme ve kapak ayırma analiz paneli — 6 Aralık 2026

## Fiziksel gözlem ve ön doğrulama
- `MG995` hazne kapağının açılıp geri kapanırken zorlanmasının, `5V 5A` adaptöre rağmen uç uca eklenen ince Dupont uzatma kablolarındaki gerilim düşümünden kaynaklandığı kullanıcı tarafından tespit edildi.
- Hazne içi `31 mm` `5V/3W` beyaz halka LED (üzerinde dahili SMD dirençli) ve 3 bacaklı `IC-180W` anahtar bağlantıları netleştirildikten sonra kullanıcı; kamera (`8890`), `SG90` döner kanal (`8898`, `[30°, 60°, 90°, 120°, 150°]`, `GPIO25`) ve `MG995` hazne kapağını (`8897`, `180° → 135°`, `3000 ms` açık bekleme, `50 ms` adım, `GPIO26`) adım adım deneyerek çalıştığını doğruladı.

## Yapılan yazılım geliştirmesi (`http://127.0.0.1:8899/`)
Kullanıcı isteğiyle tek tuşla **Kamera Çek & Tanı → İlgili Kutuya Kanal Döndür → Kapak Aç-Bekle-Kapat** akışını yürüten ve analiz sonuçlarını canlı gösteren ayrı bir site (`integrations/auto_sort/`) hazırlandı:

- **Kesin kutu eşlemesi:**
  - **Kutu 1:** `paper` (Kağıt)
  - **Kutu 2:** `plastic` (Plastik)
  - **Kutu 3:** `glass` (Cam)
  - **Kutu 4:** `metal` (Metal)
  - **Kutu 5:** `other` (Diğer)
- **Seri port çatışmasız mimari:** Mevcut `8890` (`COM5`) ve `8897/8898` (`COM8`) servislerine ikinci bir seri bağlantı açılmaz; orkestratör yerel HTTP üzerinden sıralı çalışır.
- **Güvenlik kilidi:** `SG90` kanal hedef kutuya hizalanmadan (`BIN <1..5>`, `wait_complete=true` başarılı dönmeden) veya `STOP` verildiğinde `MG995` kapak kesinlikle açılmaz. `CP210x` geçici port kopmalarına karşı tek tık `COM8 Bağla` ve işlem öncesi otomatik yeniden bağlanma desteği eklendi.
- **Canlı analiz ekranı (`analiz.html`):** Çekilen son fotoğraf, `v5` INT8 modelinin 5 sınıf olasılık çubukları, çıkarım süresi (`ms`), 3 adımlı canlı zaman çizelgesi, 5 kutu sayaç kartları, motorsuz yalnız-analiz kipi ve yerel SQLite geçmiş tablosu (`data/auto_sort_runs/runs.sqlite3`, Git kapsamı dışında).

## Doğrulama ve sıradaki iş
- `python -m unittest -v tests.test_auto_sort` (`4/4` geçti: kutu eşlemesi, 5 sınıf sıralı akışı, kanal hatasında kapak kilidi, motorsuz analiz kipi) ve `node --check` JavaScript sözdizimi kontrolü geçti.
- `http://127.0.0.1:8899/` yerel sunucusu başlatıldı ve tarayıcıda doğrulandı (`Kamera COM5 · 8890` hazır; `COM8` takıldığında tek tuşla tam çevrime hazır).
- **Sıradaki adım:** Kullanıcının `8899` ekranından gerçek atık nesneleriyle tek tuş otomatik ayırma denemelerini yapması, ardından `6× HC-SR04` sensörleri ve `8870` MSSQL sunum paneliyle birleştirilmesi.
