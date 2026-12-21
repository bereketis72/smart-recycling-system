# BTU kısa teknik sunum

10 slayt, yaklaşık 7–9 dakika. Sunum öğrencinin anlatımı için kısa, konuşmacı notları teknik sorulara hazırlanmak için ayrıntılıdır.

- [Düzenlenebilir sunum](https://chatgpt.com/space/page_d5657332ee4c8191b1457b5715b3ecdb). Görüntüleyiciden PowerPoint (.pptx) olarak indirilebilir.
- [Okuma ve soru cevap notları](OKUMA_VE_SORU_CEVAP_NOTLARI.md).
- [İncelenebilir slayt içeriği](btu_kisa_sunum.json).

İçerik aktif `database/api_schema.sql`, `database/presentation_views_tr.sql`, `backend/`, `ml/train.py`, model kartı, veri audit kaydı ve 19 Aralık tam akış raporuna dayanır. Ana README ve tarihsel geniş veritabanı taslağındaki eski bilgiler güncel mimari yerine kullanılmadı.

Özellikle korunan ayrımlar:

- Gerçek iki tablo ile Türkçe görünümler ayrı anlatılır. FK bulunmayan JSON kayıt tasarımı için tam 3NF iddiası yoktur. Normalize şema yalnız geliştirme önerisidir.
- Genel test doğruluğu %90,01 ile eşik geçen alt kümenin %97,42 doğruluğu karıştırılmaz.
- Sınıflandırma PC'dedir. Kart yalnız görüntü yakalar; native iOS teslimi veya kart üzerinde TinyML iddiası yoktur.
- Anahtarlı HTTP, TLS şifrelemesi olarak sunulmaz.
- Birim testleri, tarihsel fiziksel doğrulama ve uzun dönem saha kabulü ayrıdır. Sunum hazırlanırken yeni donanım testi veya motor hareketi yapılmadı.

Yerel notları ve çevrimdışı HTML kopyasını yeniden üretmek için:

```powershell
python scripts/build_btu_short_notes.py
```

Çıktılar `output/sunum/` altında oluşur. Slayt oluşturma callback'i `scripts/build_btu_short_presentation.mjs` içindedir ve Artifact Session'ın bağlı `presentation` nesnesiyle çağrılır. Yerel içerik değişikliği buluttaki sunumu kendiliğinden güncellemez.
