# Takip ekranı ve veri akışı

## 28 Ekim 2026 kapsamı

Kullanıcı ikinci donanımsız yazılım adımını istedi: bağlantı kesilmesi, ölçüm kaybı, eski veri ve toparlanma. Gerçek USB, sensör, motor veya MSSQL bağlantısı kullanılmadı. Backend testleri bellek SQLite, Flutter testleri sahte HTTP istemcisi, görsel önizleme yalnız bellekte üretilen ve simülasyon işaretli verilerle çalıştı. Kalıcı çalışan gerçek hizmetlere dokunulmadı.

## Bulunan açıklar

- Backend yalnız sunucuya alınma zamanına bakıyordu; eski bir cihaz ölçümü gecikmeli gelirse güncel gibi sunulabiliyordu.
- Flutter ve HTML takip ekranlarında eski olayları açmak otomatik sorgulamayı durduruyordu. Kullanıcı geçmişe bakarken son yüzde sınırsız süre kalabiliyordu.
- HTML bağlantı hatasında olay geçmişi/sayfalama durumunu, Flutter sayfalama hatasında eski durum ve geçmişi tamamen temizlemiyordu.
- İstemci, yeni yanıt geciktiğinde ölçümün sunucuda hesaplanmış ömrünü kendi başına sona erdirmiyordu. Geçersiz sunucu yanıtındaki tipler Flutter görünümünde hata çıkarabiliyordu.

## Yapılan değişiklikler

`backend/status.py` ölçümün kendi timestamp alanı varsa hem örnek hem alınma yaşını kullanır; daha eski olan sınırlar. Alınmadan sonraki örnek zamanı veya gelecek alınma zamanı tutarsız saat sayılır; yüzde gösterilmez. Timestamp yoksa geriye uyumluluk için alınma zamanına bakılır ve `freshness_basis=receipt_only` açıkça belirtilir. Cihaz saati/örnek yaşı bilinmiyorsa kuyrukta geçirilen süre bununla kanıtlanamaz; gerçek cihaz veri kabulünde hâlâ doğrulanmalıdır.

Durum yanıtına `measurement_state` alanıyla missing/invalid/stale/clock_error/valid, kalan `valid_for_ms`, `sampled_at`, `distance_cm` ve sunucu zamanı eklendi. Geçersiz/eski okumada yüzde ve mesafe null kalır. Bir bölmenin güncel verisi veya yeni bir olay diğer bölmenin eski ölçümünü diriltmez. Yinelenen ölçüm kimliğinin yeniden gönderimi alınma zamanını yenilemez. Eşikler değiştirilmedi;15 saniye veri yaşı ve demo yüzde90 dolu eşiği mevcut ayarlardır, fiziksel doluluk kalibrasyonu değildir. Veritabanı şeması değişmedi.

`mobile/lib/monitor_state.dart` ve `web/monitor_state.js`, her ölçümün kalan ömrünü istemcide de kontrol eder. Sunucu yanıtı gelmese bile eski yüzde gizlenir. Ağ ve geçmiş isteğinin bekleme süresi de ömre dahildir; süre istek başından sayılarak muhafazakâr davranılır. Doğru sıfır değeri0% olarak, eksik değer “Ölçüm yok” olarak gösterilir; sensör hatası ve eski ölçüm açıklamaları ayrıdır. Bozuk/eski veri içinde sayı varsa bile gösterim katmanı bunu güvenilir saymaz.

Eski olaylara bakarken durum sorgusu5 saniyede bir sürer, geçmiş sayfaları korunur. İstemci yerel güncellik gösterimini1 saniyede bir yeniler. Normal sorgu veya sayfalama hatasında durum/geçmiş/sayfalama temizlenir; sonraki başarılı sorgu yeni veriyle toparlar. HTML HTTP isteği5 saniye zaman aşımı kullanır. Flutter geçersiz durum/geçmiş tiplerini reddeder ve ilk hatayı bekleyen diğer istekten önce gösterir. Dolu kutu, belirsiz tahmin, sensör/kamera hatası gibi olay nedenleri Türkçe sunulur; hata durumlu olaylar “Hata” olarak ayrılır.

## Doğrulama ve gerçek sonuç

- İlk9 backend testi ve5 Node durum testi başarılı. Son sınır/tekrar gönderim eklemeleriyle10 backend +3 saf güncellik testi ve önceki21 kontrol/protokol/izole HTTP testi birlikte **34 test,1,304 saniye** geçti.
- Web durum mantığının **5 Node testi** geçti; dashboard JavaScript sözdizimi kontrolü geçti.
- Flutter **10 test** geçti: API doğrulama, yerel süre dolması, boş/hatalı/eski ayrımı, geçmiş açıkken güncelleme, sayfalama yetki hatası sonrası temizleme ve otomatik toparlanma. İlk çalışmada yerel süre/toparlanma testi başarısızdı; sonraki geçerli kontrol ölçümünün ömrü15 saniye olacak şekilde test verisi düzeltildi, hem tekil hem tüm mobil testler yeniden geçti. Hata kaydı başarı gibi değiştirilmedi.
- Flutter analizinde sorun bulunmadı. Web derlemesi başarılı; son küçük istemci değişikliği sonrası derleme yeniden çalıştırıldı. Derleme çıktıları `mobile/build/web` altında yerel kalır, Git'e eklenmez.
- İlk backend test süreci sandbox içinde takıldı; yalnız komut satırı doğrulanan test süreci durduruldu. İzinli,30 saniye yığın teşhisli tekrar hızlıca başarılı oldu; gerçek hizmet veya kullanıcı süreci kapatılmadı.
- Geçici localhost8894 önizlemesi, yalnız bellekte ve `source=simulation` verilerle açıldı. Tarayıcıda dolu95%, geçerli0%, sensör hatası, eski örnek ve eksik örnek ayrı gösterildi; belirsiz olay nedeni Türkçe görüldü. Ekran görüntüsü özel yerel `data/monitor_review_20261028.png` içinde, kaynak deposuna alınmaz. Önizleme işi bitince kapatılacak; gerçek telefon/ağ/ESP32 kabulü değildir.

## Kalanlar

Son durum: geçici önizleme sekmesi ve yalnız bu işe aitPID18860 sunucusu kapatıldı. Son kaynaklardan ikinci web derlemesi41,7 saniyede başarılı oldu; son Flutter testleri10/10 geçti. Yalnız kaynak/test/rapor dosyaları private GitHub'a gönderilecek; geçici sunucu, ekran görüntüsü ve derleme çıktısı hariç kalır.

Gerçek cihazın timestamp alanı yoksa yalnız sunucuya alınma zamanı bilinir; cihaz kuyruk gecikmesi için son sözleşme ve donanım kontrolü gerekir. Cihaz saati tutarsızsa ölçüm saklanır ama güncel yüzde gösterilmez. Yeni istemci eski API ile çalışırken15 saniyelik muhafazakâr yerel ömür varsayar; tam kalan ömür yeni API alanlarıyla sağlanır. Gerçek iPhone, Wi-Fi kesintisi, sensör telemetrisi ve cihaz saati bu değişikliklerle yeniden donanımda denenmedi. Kamera tanıması ve mekanik montaj tamamlandı sayılmaz.
