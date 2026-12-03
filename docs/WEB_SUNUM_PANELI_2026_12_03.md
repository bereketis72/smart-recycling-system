# Web sunum paneli — 3 Aralık 2026

Kullanıcı web/veritabanı hazırlığını nihai fiziksel montajdan önce istedi. Mevcut FastAPI ve ilişkisel SQLite/MSSQL depolama katmanı geliştirildi.

## Sonuç

- Responsive Türkçe panel: beş kutu, son sınıflandırma, toplam/ayrıldı/engellendi-hata ve simülasyon/donanım sayıları.
- Parametreli sunucu sorgularıyla malzeme, sonuç ve kaynak filtreleri; toplam sayı ve sayfalama.
- Kimlik doğrulamalı CSV dışa aktarma: filtreler korunur, en yeni 5000 kayıt, formül kaçırma.
- Yalıtılmış sunum cihazına elle örnek çevrim ekleme. Tüm örnekler simülasyon olarak etiketli; donanım modunda örnek uç engellenir.
- Kalıcı yerel sunum veritabanı, seri port açmayan başlatıcı: `python -m scripts.start_presentation`, adres `http://127.0.0.1:8870`.
- Geçersiz veya eski ölçüm boş sayılmaz; önceki istemci TTL koruması korunur. Hiç ölçüm gelmemiş kutu ölçüm bekliyor olarak gösterilir.

## Doğrulama

`python -m unittest -v tests.test_presentation tests.test_backend tests.test_status_freshness`: 16/16 geçti.
`node tests/test_monitor_state.js`: 5/5 geçti. `node --check web/dashboard.js`: geçti.
Yeni testler: yetkilendirme, demo/cihaz izolasyonu, filtreler/sayfalama, özet, CSV/formül kaçırma, SQLite yeniden açıldığında kayıtların korunması, geçersiz sensör, statik dosyalar.
Tarayıcıda başlangıç boş ekranı, başarılı simülasyon çevrimi (beş güncel değer ve arşiv), 15 saniye sonra değerlerin gizlenmesi ve geçersiz sensörün yüzde yerine uyarı göstermesi gözlendi. Masaüstü yerleşim görüntüsü kontrol edildi. Mobil fiziksel cihaz testi yapılmadı.
İlk sandbox test süreci yanıt vermedi; aynı testler yükseltilmiş yerel çalıştırmada tamamlandı.

## Sınırlar ve sonraki iş

Gerçek otomatik kamera→kanal→kapak→veritabanı kabul testi yapılmadı; yeni panel fiziksel hareket başlatmaz. Servo profilleri ve bağlantıları değiştirilmedi.
Bu adım SQLite ile doğrulandı; MSSQL sorgu yolu korunmuş olsa da bu değişiklik için canlı SQL Server doğrulaması henüz yapılmadı.
Sonraki iş fiziksel birleşim ve mevcut telemetri/olay API uçlarına gerçek sistem köprüsünü doğrulamak. Sahte kayıtlar gerçek donanım başarısı olarak sunulmaz.
