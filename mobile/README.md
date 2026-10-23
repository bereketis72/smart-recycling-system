# Flutter takip uygulaması

Kullanım hedefi Windows bilgisayar + iPhone; Mac yok. Flutter telefon arayüzünün web sürümü derlendi. Kod analizi temiz, iki API testi ve 390 × 844 ekran boyutundaki widget testi geçti. iOS proje dosyaları hazır fakat native iOS derlemesi/yüklemesi yapılmadı.

Bu klasörde doğrulama/yeniden derleme:

```powershell
flutter pub get
flutter analyze
flutter test
flutter build web --release --base-href /mobile/ --no-web-resources-cdn --no-wasm-dry-run
```

Proje içindeki SDK `data/flutter_sdk_sparse/bin/flutter.bat`, pub önbelleği `data/pub_cache` altındadır. Paket `mobile/build/web` içinde; arayüz ve API aynı origin'den sunulur. Tarayıcıda sunucu adresi otomatik olarak açılan adresin origin'i olur. API anahtarı yalnız oturum belleğinde tutulur.

## Windows'ta önizleme

Proje kökünde `python -m scripts.start_mobile` çalıştırılır. Önizleme: `http://127.0.0.1:8768/mobile/`. Sunucu yalnız bilgisayardan erişilir; telefon takip servisi POST isteklerini 405 ile reddeder. Yerel demo cihazı `btu-simulator`, anahtarı `local-demo-key` olur. Ana API ve MSSQL kayıtlarıyla aynı veriler okunur.

## iPhone erişimi

Henüz açılmadı. İlk LAN başlatması otomatik onay incelemesince reddedildi; geniş ağ erişimi ve zayıf demo anahtarı risk olarak belirtildi. Sunucu daha sonra yalnız okumaya sınırlandı; LAN için ayrı, en az 32 karakterlik `BTU_PHONE_KEY` şartı eklendi. Ağ erişimi kullanıcı onayını bekliyor. Demo anahtarıyla LAN başlatılamaz.

Onay sonrası bilgisayar ve iPhone aynı Wi-Fi ağında olmalı. Sunucu `--host 0.0.0.0 --port 8768` ile, ayrı güçlü `BTU_PHONE_KEY` ve gerekirse `BTU_PHONE_DEVICE` ortam değişkenleriyle başlatılır. iPhone Safari'de bilgisayarın yerel IP adresi ve `/mobile/` yolu açılır, ayrı telefon anahtarı girilir. Safari'de “Ana Ekrana Ekle” seçeneğiyle kısayol oluşturulabilir. Bilgisayar/sunucu açık kalmalıdır. Fiziksel iPhone/Safari testi henüz yapılmadı; tarayıcı önizlemesi ve widget testi Safari testi yerine geçmez.

## Native iOS

`ios/` proje iskeleti ve yerel ağ izin açıklaması hazır. Native paket için macOS + Xcode gerekir; bu Windows bilgisayarda IPA üretilmedi. Mac erişimi olursa platform derlemesi, imzalama ve gerçek iPhone testi ayrıca yapılacak.

Kaynaklar: [Flutter iOS kurulumu](https://docs.flutter.dev/platform-integration/ios/setup), [Apple ana ekrana web uygulaması ekleme](https://support.apple.com/guide/iphone/iphea86e5236/ios).
