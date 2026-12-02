# SG90 küçük servo kanal mekanizması ve 5 kutu yönlendirme doğrulaması — 2 Aralık 2026

## Yapılan çalışma
- Kullanıcı küçük `SG90` kanal servosunun sabitleme ve kanal döndürme mekanizmasını kurdu (`GPIO25`, `COM8`, `BTU_SERVO_ROLES_V4`).
- Montaj referansı olarak dikey `30×30 mm` menteşe (kanal yükünü taşıyan pivot), alt kaygan fotoblok kızak, zemine sabit kablo bağlı `SG90` yuvası ve `1.5 mm` çelik itme-çekme teli şemaları hazırlandı (`docs/images/sg90_3d_montaj_2026_12_02.jpg`, `docs/images/sg90_kanal_teknik_sema_2026_12_02.png`).
- `http://127.0.0.1:8898/` ekranı üzerinden `Kutu 1..5` hedefleri (`[58°, 74°, 90°, 106°, 122°]`, `step_ms=22`, `hold_pos=false` — hedefe varınca `550 ms` sonra PWM kesme) art arda çoklu geçişlerle (`1→2→3→4→5`, `5→4→3→2→1`, `1↔5` tam uçtan uca geçişler dahil 20+ komut) çalıştırıldı ve kullanıcı tarafından **"kanal tamam"** olarak onaylandı.
- Güncel kanal profili `integrations/servo_roles/SG90_KANAL_GUNCEL.json` dosyasına kaydedildi.

## Gözlenen teknik notlar ve sınırlar
- Uzun bekleme/USB yeniden takma sonrasında seri tanıtıcıda iki kez `WriteFile failed (PermissionError 13)` görüldü; `Bağlan / Yenile` ile `COM8` bağlantısı ve 5 kutu açıları sorunsuz geri yüklendi.
- Bu aşama yüksüz/tek başına kanal yönlendirme doğrulamasıdır; üstteki `MG995` kapaklı hazneyle birleşik atık bırakma ve 5 kutuya fiziksel nesne düşüş kabulü bir sonraki adımda (`Hazne ve kanal birleşimi`) doğrulanacaktır.
