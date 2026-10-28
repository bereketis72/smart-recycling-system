# Veri sözleşmesi — taslak v1

## 28 Ekim takip durumu güncellemesi

Üretim biçimli API uygulanmış durumda; aşağıdaki eski “henüz uygulanmadı” başlığı tarihsel taslağı anlatır. Güncel status yanıtında bölme başına measurement_state, valid_for_ms, sampled_at, distance_cm ve freshness_basis; cihaz için server_time ve valid_for_ms bulunur. Kendi timestamp'i olan eski örnek, yeni alınma zamanıyla güncel sayılmaz; timestamp yoksa receipt_only kullanılır, kuyruk yaşı biliniyor denmez. Geçersiz/eski verinin fill_pct/distance_cm alanları null kalır. İstemci kalan ömrü ağ beklemesini de sayarak tüketir. [Doğrulama ve uyumluluk](TAKIP_VERI_AKISI_2026_10_28.md).

Kategori kodları: `glass`, `metal`, `plastic`, `paper`, `other`. Ekrandaki adlar: cam, metal, plastik, kağıt, diğer. **Belirsiz sonuç `other` değildir**; düşük skor çevrimi engeller. Skor bir model çıktısıdır, doğruluk yüzdesi değildir.

## Kamera ↔ kontrol kartı

Önerilen başlangıç: satır sonuyla biten UTF-8 JSON, UART. Seri hız ve pinler kartlar geldikten sonra belirlenir. Maksimum mesaj boyutu, okuma süresi ve buffer sınırı firmware'de uygulanacak. Örnekler gerçek veri değildir.

Kontrol kartının isteği:
```json
{"type":"classify_request","schema_version":1,"event_id":"f8f4f18b-6289-4cf8-ac3b-952ef5d3f5dc"}
```

Kamera yanıtı:
```json
{"type":"prediction","schema_version":1,"event_id":"f8f4f18b-6289-4cf8-ac3b-952ef5d3f5dc","category":"plastic","score":0.92,"model_version":"candidate-int8-v1","inference_ms":420}
```

`inference_ms` burada örnek sayıdır. Yanlış olay kimliği, eski yanıt, NaN/skor aralık hatası, bilinmeyen kategori ve zaman aşımında kapak açılmayacak. Kamera aynı isteğin tekrarında fiziksel çevrim başlatamaz; kontrol kartı her olay için yalnız bir bırakma yapar.

## Üretim sunucusu için hedef API — henüz uygulanmadı

| Uç | Görev |
|---|---|
| `POST /api/v1/events` | Bir çevrim sonucu; UUID ile tekrar gönderim ayıklanır |
| `POST /api/v1/telemetry` | Beş doluluk ölçümü ve sensör geçerliliği |
| `GET /api/v1/devices/{id}/status` | Son durum + son ölçüm zamanı |
| `GET /api/v1/devices/{id}/events` | Sayfalı olay geçmişi |

Cihaz anahtarı HTTP başlığında olacak; depoya gerçek sır yazılmayacak. İlk entegrasyon yerel ağda. Uzaktan yayın ayrıca yapılandırılacak. İzleme arayüzüne servo çalıştırma komutu eklenmedi.

Olay alanları: `schema_version`, `event_id`, `device_id`, `timestamp`, `source`, `category`, `score`, `model_version`, `status`, `reason`, `target_bin`. Gerçek kayıtta `source=hardware`; simülasyonda `source=simulation`. Cihaz saati geçerli değilse timestamp null ve sunucunun `received_at` değeri ayrı tutulur.

Doluluk ölçümü: `measurement_id`, `device_id`, `timestamp`, `category`, `distance_cm`, `fill_pct`, `sensor_ok`. Geçersiz ölçümde mesafe/doluluk null; önceki değer anlık ölçüm olarak gösterilmez. Her bölmenin kalibrasyonu ayrı saklanacak:

`doluluk = 100 × (boş_mesafesi − ölçülen_mesafe) / (boş_mesafesi − dolu_mesafesi)`

Geçerli değerler %0–100'e kırpılır. Ölçüm yok veya yankı hatası varsa hedef bölmeye bırakma engellenir. Eşik ve eski ölçüm süresi fiziksel testte belirlenir.

## Mevcut yerel simülatör API'si

- `GET /api/status`, `GET /api/events`
- `POST /api/simulate`: `{"category":"plastic","score":0.95,"camera_ok":true}`
- `POST /api/bins`: `{"category":"plastic","fill_pct":95,"sensor_ok":true}`
- `POST /api/clear`: `{}`

Bunlar yalnız localhost demo içindir; üretim cihaz API'si, ağ üzerinden cihaz kabulü ve kimlik doğrulama sağlamaz. `/api/clear` paneldeki giriş boş düğmesidir; gerçek firmware'de kararlı sensör okumasıyla uygulanacak.

## Çalıştırılabilir mesajlaşma referansı

`firmware/protocol.py`: satır sonu hariç en fazla 512 bayt JSON; taşan çerçeve sonraki satır sonuna kadar atılır. Başlangıç yanıt süresi 5.000 ms taslaktır. `camera_error` yanıtı `capture_failed`, `inference_failed` veya `not_ready` nedeni taşır. Her yanıt kanonik UUID ile eşlenir; geçerli yanıt yalnız bir kez tüketilir. Monotonik saat kullanılır; C++ aktarımında millis taşması ayrıca test edilecek. Altı iletişim testiyle parçalı mesaj, bozuk UTF-8, tampon taşması, tekrar anahtar, geçersiz skor, yanlış olay, tekrar yanıt ve zaman aşımı doğrulandı.
