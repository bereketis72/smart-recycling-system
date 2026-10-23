# Parçalar gelmeden tamamlanacak işler

Malzeme seçimi tamamlandı; sipariş verildi. Önceki **Btu** sohbetindeki kararlar esas alınır: ESP-WROOM-32 kontrol kartı, ESP32-CAM kamera, MG995 yönlendirme, SG90 kapak, altı HC-SR04, Mervesan MRW-2505 5 V/5 A adaptör, IC-180W kalıcı anahtar, 1 kΩ ve 2 kΩ dirençler. Yeni malzeme seçimi hazırlık işlerinin ön koşulu değildir.

| İş | Çıktı / kabul ölçütü | Durum |
|---|---|---|
| Görüntü modeli | INT8 dosyası, aynı veri üzerinde eski/yeni karşılaştırması, model kartı | Hazır; cihaz testi bekliyor |
| Kontrol mantığı | Dolu/geçersiz hedef, düşük skor ve kamera hatasında kapak kapalı | Bilgisayarda testli |
| Kamera–kontrol mesajlaşması | Sınırlı tampon, olay kimliği, zaman aşımı, tekrar yanıt engeli | Referans kod ve testler hazır |
| Kontrol firmware'i | C++ durum makinesi, sırayla sensör okuma, servo sürücüsü, kart derlemesi | İki sürüm derlendi; fiziksel kalibrasyon bekliyor |
| Kamera firmware'i | Capture, aynı ön işleme, INT8 çıkarım, olay kimliğiyle yanıt, kart derlemesi | Capture ve TinyML derlendi; cihaz testi bekliyor |
| Sunucu | FastAPI olay/telemetri uçları, doğrulama, tekrar olay engeli, MSSQL erişimi | Gerçek hazırlık MSSQL veritabanıyla testli |
| Arayüz | Cihaz durumu, beş doluluk, olay geçmişi, geçersiz/eski veri göstergesi | API bağlantısı ve kesintiden toparlanma testli |
| Uçtan uca prova | Model sonucu, karar, olay kaydı, arayüz; kesinti/tekrar senaryoları | Bilgisayarda geçti; fiziksel kart provası bekliyor |
| Montaj paketi | Pin/güç çizimi, yükleme sırası, sensör/servo/kamera tekil testleri, kalibrasyon kaydı | MONTAJ_VE_YUKLEME.md hazır; fiziksel ölçüm bekliyor |
| Telefon takip arayüzü | Flutter analiz/test, iPhone tarayıcısı için web paketi | Analiz/test/derleme ve gerçek iPhone/Safari erişim-kesinti-toparlanma testi geçti |

Çalışma sırası: mesajlaşma → kontrol firmware'i → kamera firmware'i → backend → arayüz → uçtan uca prova → montaj paketi. Model üzerinde iyileştirme bu akışın yanında sürdürülebilir; aynı verilerle tekrar eğitim ana işleri geciktirmemeli.

Pin atamaları, servo açıları, hareket süreleri ve sensör mesafeleri ayrı yapılandırmada tutulacak. Kodun ve iletişimin hazırlanması bunların fiziksel ölçümünü beklemeyecek. Taslak değerler ölçülmüş değer gibi gösterilmeyecek.

Parçalar geldiğinde kalan işler: teslim edilen kartın pinlerini bağlantı taslağıyla karşılaştırma, güç/gerilim ölçümü, sensör ve servo tekil testleri, açı/mesafe kalibrasyonu, kamerayla gerçek veri toplama, modelin cihaz RAM/hız testi ve bütünleşik mekanik deneme. Bunlar malzemeleri yeniden seçmek değildir.

Hazır sayılma kuralı: kod yazılmış, uygun ortamda derlenmiş veya çalıştırılmış, ilgili hata senaryoları test edilmiş ve yükleme/kullanım adımları kayıtlı olacak. Yazılmamış veya cihazda denenmemiş bölüm açıkça belirtilecek.
