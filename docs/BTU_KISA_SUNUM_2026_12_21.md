# BTU kısa teknik sunumu — 21 Aralık 2026

Kullanıcı tamamladığı projeyi öğretim elemanına kısa biçimde sunmak, SDLC, tablolar, normalizasyon, eğitim, veri kaynağı ve teknoloji seçimleriyle ilgili soruları yanıtlayabilmek istedi.

## Sonuç

- 10 slaytlık, yaklaşık 7–9 dakikalık düzenlenebilir [sunum](https://chatgpt.com/space/page_d5657332ee4c8191b1457b5715b3ecdb) kaydedildi.
- Her slaytta anlatım, olası sorular/cevaplar ve yerel teknik kaynaklar konuşmacı notlarına eklendi.
- [Okuma dosyası](sunum/OKUMA_VE_SORU_CEVAP_NOTLARI.md), içerik JSON'u ve yeniden üretim betikleri korundu. Çevrimdışı HTML yerel `output/sunum/` altında oluşturuldu.
- Mevcut uygulama değiştirilmedi. Yeni kart yükleme, motor komutu, fiziksel test veya SQL şema değişikliği yapılmadı.

## Doğrulama

Aktif API şeması ve Türkçe görünümler doğrudan SQL dosyalarından; model verisi ve metrikleri model kartı, audit JSON'u ve eğitim kaynağından; fiziksel bütünleşme kapsamı 19 Aralık raporundan kontrol edildi. 10 slaydın tümü render edilip görsel olarak incelendi. Tüm slaytlarda konuşmacı notları bulunduğu ve toplamın 10 olduğu bağlı sunumdan doğrulandı. Not/HTML üretimi başarıyla çalıştı. PowerPoint uygulamasında dosya açma testi yapılmadı; kullanıcı sunumu görüntüleyiciden PPTX olarak indirebilir.

## Sunumda korunan teknik doğruluk

Aktif iki tablo (`BtuApiEvents`, `BtuApiTelemetry`) ve iki VIEW ayrı anlatılır. JSON olay kayıtları tam 3NF olarak sunulmaz; ayrı cihaz/kutu/kategori tabloları öneri olarak belirtilir. Model PC üzerinde çalışır. Ayrılmış test doğruluğu %90,01 ve eşik geçen alt küme doğruluğu %97,42 kapsamı ayrı verilir. Native iOS, TLS veya uzun dönem saha başarısı doğrulanmış gibi anlatılmaz.

Sıradaki iş: kullanıcı sunumu okuyup prova yapar; gerekirse içerik ve konuşmacı notları aynı sunum üzerinde düzeltilir.
