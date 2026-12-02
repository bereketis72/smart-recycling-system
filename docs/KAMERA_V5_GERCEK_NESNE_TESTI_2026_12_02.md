# Gerçek ESP32-CAM ile v5 model nesne denemeleri — 2 Aralık 2026

## Kurulum ve yöntem
- Kamera kartı: `ESP32-CAM` (`OV5640`, `pid=0x5640`) + `ESP32-CAM-MB` (`USB-SERIAL CH340`, `COM5`), `wb_mode=1`, `lenc=0`, otomatik çekim flaşı açık, renk profili kapalı (`raw`).
- Hizmet: `python -m scripts.start_camera_panel --serial COM5` (`http://127.0.0.1:8890/`). `scripts/camera_usb_check.py` içine `data/pio_tools` yol desteği eklendi.
- Etkin model: `btu-mixed-mnv1-192-retrained-v5` (`192×192` RGB INT8, geçici kabul eşiği `0.80`).
- Ham JPEG görüntüleri ve SQLite kayıtları yerel `data/camera_trials/` klasöründedir; kişisel veya ham görüntüler GitHub'a eklenmez.

## Denenen gerçek nesneler ve sonuçlar

| Saat (UTC) | Kayıt (kısa kimlik) | Koyulan gerçek nesne | Seçilen etiket | `v5` 1. sınıf | `v5` skor | Karar (`0.80`) | Not |
|---|---|---|---|---|---:|---|---|
| 13:18:11 | `b143aa4d` | Plastik su şişesi (yandan, üstü kesik) | `plastic` | `plastic` | `%75,8` | `uncertain` | Eski `v4` aynı karede `%69,9` plastik / `%27,3` cam verdi |
| 13:19:55 – 13:20:18 | `a32c0221`, `4e45b8b6` | A4 kâğıt üzerinde 2 küçük vida/somun | `metal` | `paper` | `%51,6`–`%56,6` | `uncertain` | Kadrajın `%95`'i beyaz kâğıt, vidalar çok yakın/bulanık; geri dönüşüm veri seti kapsamı dışı |
| 13:21:36 – 13:22:47 | `fab60528` .. `718934b3` (7 kare) | Plastik su şişesi (üstten beyaz zemin) | `plastic` | `plastic` (`7/7`) | `%43,4`–**`%80,5`** (son kare `%79,7`) | `6c3dde40` `candidate`, diğerleri `uncertain` | Tüm çekimlerde 1. sınıf doğru (`plastic`) |
| 13:27:12 – 13:27:42 | `aedb1a5e`, `947491d4` | Karton ilaç kutusu | ilkinde `plastic` (menüde kalmış), ikincisinde `paper` | `paper` (`2/2`) | `%41,0`–`%43,4` | `uncertain` | Her iki çekimde 1. sınıf doğru (`paper`) |
| 13:28:28 – 13:28:39 | `820b1879`, `8658bd62` | Metal kordonlu kol saati | `paper` / `metal` | `paper` | `%48,4` / `%38,3` | `uncertain` | Geri dönüşüm atığı değil; düşük skorla belirsiz kaldı |
| 13:29:12 | `51b8a197` | Siyah metal kutu | `metal` | `metal` | `%53,5` | `uncertain` | 1. sınıf doğru (`metal`) |
| 13:30:00 | `1d8d6462` | Buruşturulmuş peçete / kâğıt topu | `paper` | `paper` | `%59,4` | `uncertain` | 1. sınıf doğru (`paper`) |
| 13:34:44 | `1d55b91c` | Cam kavanoz (hafif hareket bulanıklığı) | `paper` (menüde önceki seçim kalmış) | `glass` | `%61,7` | `uncertain` | 1. sınıf doğru (`glass`) |
| 13:34:56 | `5efa836c` | Cam kavanoz (net çekim) | `glass` | `glass` | **`%94,5`** | **`candidate`** | Metal `%0,4`, Plastik `%3,1`; eski `v4` aynı karede `%64,1` (`uncertain`) verdi |

## Değerlendirme ve sınırlar
- Test edilen **5 gerçek geri dönüşüm nesnesinin tamamında** (plastik su şişesi, cam kavanoz, siyah metal kutu, buruşturulmuş kâğıt, karton ilaç kutusu) `v5` modeli **1. sırada doğru malzemeyi** tahmin etti; özellikle cam kavanozda `%94,5` (`metal: %0,4`) ile önceki cam→metal karışması bu örnekte görülmedi.
- OV5640 dahili flaşı altında görüntünün sol tarafında pembe pus ve sağ/üst kenarlarda karanlık bölge sürdüğü için kağıt ve siyah metal kutu skorları `0.80` geçici eşiğinin altında (`%43–%59`) kaldı; ayrıca `v5` modelinde `0.05` etiket yumuşatma kullanılmıştır.
- Bu masa üstü elle tutulan ön denemedir; nihai kabul, hazne içine sabit kamera + `5V/3W` beyaz LED aydınlatması kurulduktan sonra sabit mesafede ve kalibre edilmiş kabul eşiğiyle doğrulanacaktır.
