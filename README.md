# 12 Aralık 2026 — Motor kontrolü kaldırıldı

Kullanıcı isteğiyle küçük/büyük servo modülleri, panelleri, ayarları ve özel testleri kaldırıldı. Kontrol kartı pasif yazılımda. 8899 yalnız motorsuz kamera analizini ve geçmişi korur; motor işlemleri reddedilir. Kamera kartı ve MSSQL korunur. Eski motor kayıtları güncel işlev sayılmamalıdır. [Kapsam ve kalan silme onayı](docs/SERVO_KALDIRMA_2026_12_12.md).

# BTU — Akıllı Geri Dönüşüm Kutusu

Bu klasör projenin ana çalışma alanıdır. İlk hazırlık: 4 Ekim 2026.

## Servo bölümü sıfırlandı — 28 Kasım 2026

Kullanıcının isteğiyle eski servo ekranı, hareket yazılımı, açı ayarları, testler ve montaj görselleri kaldırıldı. Servo bölümüne sıfırdan başlanacak. Ana kontrol yazılımında fiziksel motor sürüşü ve otomatik ayırma kapalıdır. [Sıfırlama durumu](docs/MOTOR_SIFIRLAMA_2026_11_28.md).

## Güncel durum — 28 Ekim 2026

**Prototip geliştirme aşamasında.** Parça testleri yapıldı; gerçek nesneyi tanıyıp doğru kutuya gönderen tam fiziksel çevrim henüz doğrulanmadı.

- Güncel başlangıç noktası: [proje günlüğü ve açık işler](docs/PROJE_GUNLUGU.md).
- Beş sensörün ortak devrede kısa ölçüm ve bağımsız uyarı kontrolleri tamamlandı. Devre sonradan söküldü; nihai montaj ve bütünleşik fiziksel kabul bekliyor. [Sensör devam kaydı](docs/SENSORLER_DEVAM_NOTU.md).
- Kamera panelinde otomatik çekim flaşı mevcut. Renk ve gerçek nesne tanıma sorunları açık. Donanımsız bağlantı hata testleri geçti; gerçek USB kabulü bekliyor. [Son kamera incelemesi](docs/KAMERA_BAGLANTI_INCELEME_2026_10_23.md).
- Geliştirme deposu şu an private: `bereketis72/btu-projesi`. Herkese açılması daha sonra ayrıca yapılacak. Yerel ham görüntüler, veritabanları, anahtarlar, araç kurulumları ve eğitim ara çıktıları Git dışında tutulur.
- Canlı mesafe ekranı: `SENSOR_EKRANI.cmd` → http://127.0.0.1:8891/ . [Kullanım ve doğrulama](docs/CANLI_SENSOR_EKRANI.md).
- PC/kamera ekranlarını açma: `BTU_BASLAT.cmd`. [Son yazılım hazırlığı ve sınırlar](docs/YAZILIM_HAZIRLIK_2026_10_12.md).
- Güncel [PC kurulum ve başlatma rehberi](docs/KURULUM.md): Python 3.12 seçimi, `-Check` ile USB olmadan ön kontrol, açık hizmet kimliği denetimi ve varsayılan SQLite/demo takibi. MSSQL ayrıca seçilir; başka bilgisayarda temiz kurulum henüz doğrulanmadı.
- Aktif PC modeli: **btu-mixed-mnv1-192-retrained-v5**, 192×192 RGB INT8, 3.781.600 bayt. Ayrılmış 3.104 görüntülük veri testinde doğruluk **%90,01** (0,80 eşiğinde kabul edilenlerde %97,42); gerçek kamera/hazne içi doğrulaması ayrıca yapılacaktır. [Aktif model kartı](ml/artifacts/MODEL_KARTI.md), [2 Aralık yeniden eğitim raporu](docs/YENIDEN_EGITIM_2026_12_02.md).
- Kamera sensörü fiziksel kontrolde **OV5640**, kontrol kartı NodeMCU ESP-32S olarak görüldü. [Donanım denemeleri](docs/KUTU_SENSOR_DENEMESI_2026_10_15.md).
- Sonraki çalışmalar için kayıt kuralları: [AGENTS.md](AGENTS.md). Proje sonundaki aktarım: [GitHub hazırlığı](docs/GITHUB_HAZIRLIK.md).

> Aşağıdaki ilk hazırlık metni tarihsel başlangıç aşamasını anlatır. Eski model sayıları ve “henüz yapılmadı” ifadeleri için yukarıdaki güncel raporlar esas alınmalıdır. Ayrı çalışan ekranlar, yazılım entegrasyonu ve fiziksel son kabul aynı aşama değildir.

Hedef: **cam, metal, plastik, kağıt ve diğer** atıklarını tek tek sınıflandırıp beş sabit bölmeye yönlendirmek; doluluk ve işlem kayıtlarını takip etmek.

## Şimdi çalıştır

PowerShell'i bu klasörde aç:

```powershell
python -m unittest discover -s tests -v
python -m simulator.server
```

Tarayıcıda **http://127.0.0.1:8765** adresini aç. Panelden bir sınıf ve model skoru seçerek çevrimi dene; dolu bölme, sensör hatası ve kamera zaman aşımı senaryolarını çalıştır. Durdurmak için Ctrl+C.

Bu sürüm yalnızca Python standart kütüphanesini kullanır; paket kurulumu gerekmez. Gerçek kamera görüntüsü analiz etmez, fiziksel motor hareketi yapmaz. Tüm değerler **simülasyon** olarak işaretlidir. Hareket adımları anlık mantık simülasyonudur; mekanik süreler ölçülmedi.

## Tarihsel model deneyi — 5 Ekim 2026 (güncel sürüm değil)

Aktif model TrashNet ve üç yeni kaynakla eğitildi. Tam INT8 sürüm **307.376 bayt**. Aynı genişletilmiş 3.104 görüntülük testte eski model **%45,6**, yeni model **%66,4** doğruluk sağladı. 0,80 eşiğinde görüntülerin **%17,9**'u kabul edildi; bu alt kümenin doğruluğu **%90,8**. ESP32-CAM üzerinde doğrulanmadı. Eski TrashNet testinde doğruluk %71,7’den %65,8’e düştü; kaynaklar arasındaki fark model kartında açıkça gösterilir.

```powershell
python -m ml.photo_server
```

**http://127.0.0.1:8766** adresinde JPG/PNG yükleyip gerçek modeli bilgisayarda dene. Fotoğraf ekranındaki ayırma simülasyonu seçeneği model tahminini güvenlik mantığına aktarır. Her nesneden sonra Giriş boşaldı düğmesiyle simülasyonu temizle. Fotoğraf ekranının bölme durumları ayrı bir yerel oturumdur; motor çalıştırmaz. Mevcut bilgisayardaki TensorFlow kurulumu kullanıldı; başka bilgisayarda gerekli sürümler `ml/requirements-training.txt` içinde.

Model dosyası: `ml/artifacts/btu_int8.tflite`. Kameraya aktarım için byte dizisi: `ml/artifacts/btu_model.h`. Sonuçlar ve sınırlar: `ml/artifacts/MODEL_KARTI.md`. Orijinal V2 denemesi `ml/artifacts_v2`, seçilen V1 eğitim çıktısı `ml/artifacts_v1` altında saklandı; aktif dosyalar `ml/artifacts` içinde.

## Ek görüntü havuzu

RealWaste, Garbage Dataset, WaRP ve 12 sınıflı Garbage Classification kaynaklarından ek fotoğraflar toplandı. Kaynak/lisans bilgileri `docs/EK_VERI_KAYNAKLARI.md`; temizleme sayıları `ml/data_pool/VERI_RAPORU.md` içinde.

`ml/data_pool/training_candidates.csv` temiz aday havuzudur. 5 Ekim deneyinde `ml/expanded_manifest.csv` ile 8.157 eğitim, 3.089 doğrulama ve 3.104 test görüntüsü ayrıldı. Eğitimde her yeni kaynak/sınıf en çok 500 görüntüyle sınırlandı; diğer görüntüler havuzda korunur. Aynı veya benzer görüntüler ve aynı sahne kırpımları **split_group** üzerinden ayrılmalıdır. Kaynak test örnekleri korunur. Araştırma/kapsam/etiket incelemesi isteyen görseller ayrı listelerde tutulur. Genişletilmiş deneyin çıktısı `ml/artifacts_expanded_v1` içindedir; doğrulama karşılaştırması `comparison.json`, değerlendirme kartı `MODEL_KARTI.md` içinde tutulur. Örnek etiket incelemesi `ml/data_pool/label_audit_review.json` dosyasındadır.

## Dosyalar

- `docs/HAZIRLIK_PLANI.md`: parçalar gelmeden yapılacak işler ve montaj sırası.
- `docs/MIMARI_VE_DONANIM.md`: kart görevleri, güç ve bağlantı hazırlığı.
- `docs/VERI_SOZLESMESI.md`: kamera–kontrol kartı ve sunucu veri biçimi.
- `docs/MODEL_VE_VERI.md`: TinyML eğitim ve değerlendirme planı.
- `docs/TEST_PLANI.md`: yazılım ve donanım kabul senaryoları.
- `simulator/`: çalıştırılabilir kontrol mantığı ve yerel panel.
- `database/schema.sql`: MSSQL tablo taslağı; henüz sunucuya uygulanmadı.
- `firmware/README.md`: gömülü yazılımın uygulama sırası ve bekleyen doğrulamalar.
- `references/`: önceki Btu konuşmasında üretilen öneri ve görseller.

## Durum ve sınırlar

Kontrol mantığı ve panel hazır. Üretim backend'i **FastAPI + MSSQL**, nihai arayüz **Flutter** olarak önceki öneride yer alıyor; buradaki standart kütüphaneli sunucu donanımsız geliştirme aracıdır. Kalıcı simülasyon kayıtları `data/events.jsonl` içinde tutulur; geçmiş panelde görünür. Yeniden başlatınca bölmelerin demo dolulukları sıfırlanır.

İlk TinyML adayı eğitildi ve bilgisayarda INT8 çıkarımı doğrulandı. Önceki önerideki cihaz üzerinde, internetsiz sınıflandırma hedefini koruyoruz; bunun ESP32-CAM üzerinde bellek/hız testiyle doğrulanması gerekiyor. Bilgisayarda sınıflandırma demosu hedef mimarinin tamamlandığı anlamına gelmez.

Servo açıları, sensör eşikleri, skor eşiği ve doluluk kalibrasyonu fiziksel testte ayarlanacak. Kesin kart modeli/pinleri görülmeden yüklemeye hazır firmware veya kesin bağlantı çizimi kabul edilmeyecek.

## Genişletilmiş deneyi tekrar çalıştır

```powershell
python -m ml.prepare_expanded
python -m ml.train --architecture v1 --manifest ml/expanded_manifest.csv --output ml/artifacts_expanded_v1 --model-version btu-mixed-mnv1-96-prototype-v2 --fine-epochs 8
python -m ml.compare_models
python -m ml.finish_expanded
```

Son komut doğrulama kriterleri karşılanırsa aktif modeli değiştirir ve eski dosyaları `ml/artifacts_before_expanded` içinde saklar. Model değişince fotoğraf sunucusunu yeniden başlat. Test sonuçları sürüm seçimi için kullanılmaz.
