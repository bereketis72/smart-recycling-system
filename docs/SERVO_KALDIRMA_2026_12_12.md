# Servo kaldırma — 12 Aralık 2026

Kullanıcı küçük ve büyük servoya ait her şeyin kaldırılmasını iki kez açıkça istedi.

## Tamamlanan kapsam

- `integrations/servo_panel`, `integrations/mg995_panel`, `integrations/servo_roles`: kaynaklar, HTML paneller, yerel ayarlar, firmware, başlatıcılar ve klasör içi derleme çıktıları kaldırıldı.
- Üç servo özel test dosyası kaldırıldı.
- Eski servo sunucuları ve otomatik akış servisi durduruldu. İlk pasif yükleme COM8 meşgul hatası verdi; ikinci eski servo sahibi ayrıca doğrulanıp durduruldu. Tekrar yükleme başarılı, esptool hash kontrolü geçti.
- Kontrol kartına `idle_reset` yüklendi. Seri sorgu `BTU_IDLE_RESET motion=disabled` yanıtını doğruladı. Kartta artık servo veya sensör/ağ işlevi yok; bilgisayardaki bağımsız sensör kaynakları korunuyor. Kamera kartına yükleme yapılmadı.
- Ortak 8899 kaynaklarından motor ağ çağrıları ve hareket yürütmesi çıkarıldı; motor çalıştırma istekleri reddedilir. Kamera çekim/model analizi, görüntü proxy’si, sensör yorumlama ve arşiv kodu korunur. Önceki servise bağımlı sensör ölçümü artık kullanılamaz; bağımsız sensör altyapısı ayrıca korunmuştur.
- 23 Python testi geçti: motorsuz kamera analizi/malzeme eşlemesi, kaldırılmış hareket akışının reddi, Wi-Fi yardımcıları, backend ve veri tazeliği. Motorsuz analiz testi yalnız kamera servisine POST gönderildiğini doğrular.
- MSSQL ve kamera kayıtları silinmedi. Git geçmişi yeniden yazılmadı.

## Açık engel: geniş tarihsel silme

Otomatik onay denetimi; ortak otomatik ayırma testini, geçmiş akış kayıtlarını, proje raporlarını/görsellerini ve firmware yedeklerini geri döndürülemez toplu silme kapsamını açıkça yetkilendirilmemiş sayarak reddetti. Ayrıca tüm 8899 dosyasını basit durum sayfasıyla değiştirmeyi kamera/sensör kaybı riski nedeniyle reddetti. Bu işlemler uygulanmadı ve dolaylı yoldan aşılmadı. Bunun yerine yalnız doğrudan servo modülleri silindi ve ortak kodda dar kapsamlı motor kaldırma yapıldı.

Geçmiş raporlar, görseller, `data/auto_sort_runs` ve klasör dışındaki yerel servo/flash yedekleri duruyor. Bunların kalıcı kaldırılması için kullanıcıdan bu somut kapsamı açıkça onaylaması istenecek. Başarısız fiziksel testler başarılı olarak yeniden etiketlenmedi.
