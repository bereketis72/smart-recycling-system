# Test planı

## Donanımsız otomatik kontroller

`python -m unittest discover -s tests -v`

Beş sınıfın hedefi; konumlandırmadan önce kapak açılmaması; kapak kapanmadan başlangıca dönülmemesi; düşük skor, kamera hatası, dolu bölme ve geçersiz sensörde kapak açılmaması; giriş boşalmadan ikinci çevrimin başlamaması; sayı doğrulama ve mesafe kalibrasyonu.

Simülatör fiziksel gecikme, motor sıkışması veya gerçek model doğruluğunu test etmez.

## Panel senaryoları

| İşlem | Beklenen sonuç |
|---|---|
| Plastik, skor 0,95, boş/geçerli bölme | Plastik hedef; konum → aç → kapat → başlangıç |
| Yeni atık demeden tekrar çalıştır | `input_not_clear`; kapak açılmaz |
| Giriş boş, skor 0,50 | `low_score`; kapak açılmaz |
| Skor yüksek, model kararı belirsiz veya filtreler uyuşmuyor | Karar köprüsünde `uncertain_prediction`; kapak açılmaz |
| Giriş boş, kamera kapalı | `camera_timeout`; kapak açılmaz |
| Hedef doluluk %95 | `bin_full`; kapak açılmaz |
| Hedef sensörü geçersiz | `sensor_invalid`; kapak açılmaz |
| Sunucu yeniden başlat | Olay geçmişi korunur; demo bölmeleri sıfırlanır |

## Donanım doğrulaması — yapılmadı

1. Güç hatlarında polarite, boşta ve motor yükü altında gerilim; resetsiz çalışma.
2. Echo seviye uyarlamasının her GPIO girişinde ölçümü; tek sensör ve çoklu sensörde yankı karışması.
3. Her bölme için boş/dolu kalibrasyonu; yankı yokken boş sanmama; ölçüm güncelliği.
4. Her servo önce yüksüz, sonra mekanik yükle; kapak/kanal uç noktaları ve sıkışma davranışı.
5. Kamera/model/iletişim birlikte bellek ve süre ölçümü; eski/bozuk UART mesajında hareket etmeme.
6. Dolu veya belirsiz nesneyi kullanıcı çıkardıktan sonra tekrar hazır hale gelme.
7. Girişte nesne uzun süre kalınca aynı nesneyi tekrar bırakmama. Başarılı bırakma ardından giriş boş fakat kanal sıkışmış olabilir; ek sensör yoksa bunun otomatik doğrulandığı iddia edilmeyecek.
8. Ağ kaybında yerel karar; tekrar gönderimde aynı `event_id` için çift kayıt üretmeme.
9. Ayrı test nesneleriyle hedef bölmeye düşme sayısı / kabul edilen çevrim sayısı; reddedilenleri ayrı raporlama.

Donanım testi kayıt sütunları: tarih, firmware/model sürümü, nesne kimliği, beklenen sınıf, tahmin, skor, hedef, gerçek düşülen bölme, süre, hata, not.

## 28 Ekim donanımsız kontrol doğrulaması

Kontrol, karar köprüsü, protokol ve izole HTTP için21test; PC üzerinde C++ kontrol çekirdeği senaryoları geçti. Yüksek skorlu belirsiz tahminin engellenmesi eklendi. Kanal hareketi sırasında eski/geçersiz sensör verisi ve erken giriş boş sinyali C++ testlerinde sınandı. Gerçek cihaz kabulü değildir. [Değişiklikler ve kapsam](KONTROL_AKISI_2026_10_28.md).
