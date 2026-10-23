# Bütünleşik kontrol — 5 Ekim 2026

Sonuç: bilgisayardaki model → kontrol simülasyonu → HTTP API → gerçek MSSQL → Flutter ekranı akışı geçti. Fiziksel kartlar ve iPhone üzerinde test yapılmadı.

## Doğrulananlar

- Aktif INT8 model iki gerçek veri görüntüsünde çalıştırıldı; sonuçlar kayıtlı değerlendirme vektörleriyle eşleşti. Skorlar 0,996 ve 0,223 idi.
- Yüksek skorlu sonuçta yönlendirme kapak açılmasından önce geldi ve tek açma komutu oluştu. Giriş boşalmadan ikinci çevrim engellendi.
- Düşük skor, dolu bölme, geçersiz sensör ve kamera zaman aşımında kapak açma komutu oluşmadı.
- Ayrı test cihazına ait sekiz olay MSSQL'e yazıldı. Karar, sebep ve model sürümü korundu; mevcut demo kayıtları değiştirilmedi.
- Aynı olayın tekrar gönderimi yeni satır oluşturmadı. Aynı kimlikle farklı içerik 409 ile reddedildi.
- Gerçek yerel sunucu durduruldu ve yeniden açıldı. Kaydedilmiş olaylar korundu; PC göndericisindeki bekleyen olay yeniden gönderilebildi.
- Kayıt tamamlandıktan sonra yanıt kaybı 503 ile taklit edildi. Tekrar gönderimde ikinci kayıt oluşmadı.
- Geçersiz son ölçüm eski doluluğu göstermedi. 16 saniye sessizlikten sonra cihaz çevrimdışı oldu ve eski ölçümler gizlendi.
- Flutter tarayıcı ekranında bağlantı kesintisi hata olarak gösterildi; sunucu yeniden açıldığında otomatik sorgulama toparlandı ve sekiz olay doğru karar/sebeplerle göründü.
- Flutter'ın üç testi geçti. 390 × 844 ekran testinde yetkisiz yanıt sonrası önceki doluluk ve olay geçmişi temizlendi. Yerel C++ firmware güvenlik testleri tekrar geçti.

## Kapsam ve kalanlar

Bu prova ESP32'nin Wi-Fi kuyruğunu çalıştırmaz: tekrar gönderim PC test göndericisiyle doğrulandı. Firmware kuyrukları RAM'dedir, kapasitesi sınırlıdır ve cihaz yeniden başlatıldığında bekleyen kayıtlar kaybolabilir. Kesintisiz teslim garantisi yoktur.

Modelin gerçek kamera görüntüsü, ESP32-CAM RAM/hız, sensör ölçümleri, servo açıları ve fiziksel hareketler malzemeler geldikten sonra doğrulanmalıdır. Gerçek iPhone/Safari testi ve yerel ağ erişimi henüz tamamlanmadı. Bu test yalnız bilgisayarın loopback adresinde çalıştı.

Tekrarlanabilir kontrol: `python -m scripts.check_system`. Sonuçlar `data/system_check.json` ve `data/system_check.log` içinde. MSSQL bağlantı yapılandırması gerekir. Test her çalışmada ayrı cihaz kimliği kullanır; veritabanında denetim kayıtları bırakır. Görsel ekran doğrulaması ayrı elle yapılır.

## Gerçek telefon doğrulaması — 6 Ekim 2026

Gerçek iPhone/Safari erişimi kullanıcı ekran görüntüleriyle doğrulandı. Simülasyon geçmişi görüntülendi; Wi-Fi kesintisinde 5 saniyelik zaman aşımı sonrası eski veriler temizlendi. Wi-Fi açıldıktan sonra kullanıcı yeniden bağlantıyı doğruladı. Önceki bölümdeki iPhone testi bekliyor kaydı artık bu kapsamda tamamlandı. Fiziksel cihaz testi yapılmadı.
