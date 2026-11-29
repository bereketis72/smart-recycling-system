# Yeni servo görevleri — 29 Kasım 2026

MG995 büyük servo: kapak, GPIO26. SG90 küçük servo: kanal, GPIO25.
Ekran http://127.0.0.1:8897/; python buyuk_servo_ekrani.py ile açılır.
USB otomatik bağlanmaz, otomatik flash yoktur. Firmware kimliği BTU_SERVO_ROLES_V2; eski firmware ile hareket engellenir. Aynı USB portunu diğer ekranlarda açmayın.

Eski integrations/servo_panel ve integrations/mg995_panel tarihsel kaynak olarak korunur; yeni düzende bu klasör kullanılır. Eski 126/55 profili silinmez ve yeni MG995 kalibrasyonu kabul edilmez. Yeni kapak başlangıcı 90/90, kanal kutuları 58/74/90/106/122 ölçülmemiş taslaktır. Kapak hedefleri eşitken SORT engellenir. Açık/kapalı hedefler arayüzden değiştirilip kaydedilebilir; görev ayarları ayrı gorev_ayarlari_v2.json dosyasına kaydolur.

Kapak hareket sonrası torkla tutulur; STOP iki sinyali de keser, adaptör elektriğini kesmez. Kanal mekanik desteği ve SG90 yük yeterliliği, açı eşlemesi, güç ve gerçek montaj henüz doğrulanmadı. Açılar fiziksel konum geri bildirimi değildir. Yazılım hazırlandı, karta yüklenmedi; fiziksel bağlantının değiştiği henüz bildirilmedi.

Ekran düzeni düzeltmesi: MG995 kapak hedefleri ve aç/kapat/durdur kontrolleri üstte, SG90 kanal kontrolleri altta. Tarayıcıda görünüm doğrulandı; hareket/yükleme yapılmadı.
