# Ayrı kapak ve kanal ekranları — 29 Kasım 2026

Başlatıcı: BASLAT.cmd veya python servo_siteleri.py. İki site tek süreçte tek seri bağlantıyı paylaşır; başlangıçta USB açılmaz ve otomatik flash yapılmaz.

- http://127.0.0.1:8897/: yalnız MG995 büyük servo kapak kontrolü, GPIO26. Fotoğraftaki düzen: aç-bekle-kapat, yalnız aç/kapat, manuel açı, iki hedef kaydırıcısı, yön değişimi, bekleme, adım gecikmesi, kapalı torku ve pin seçimi.
- http://127.0.0.1:8898/: yalnız SG90 küçük servo kanal kontrolü, GPIO25. Beş kutu hedefleri, manuel açı, kaydetme, hız ve kanal pini.

Yeni firmware kimliği BTU_SERVO_ROLES_V3. Önceki firmware ile hareket engellenir; yeni kaynak derlendi ancak bu işlemde karta yüklenmedi. Yeni sürüm LIDGOTO/LIDCONFIG/LIDCYCLE komutlarıyla kapak ve kanal açı/hız alanlarını ayırır. Kanal ayarı kapak kalibrasyonunu değiştiremez. STOP iki motor sinyalini keser; elektriği kesmez.

Yeni ayarlar yerel gorev_ayarlari_v2.json dosyasına kaydedilir; kapak hız ve kapalı tutma seçimi de korunur. Eski SG90 kapak126/55 profili özgün klasörde korunur; MG995 için ölçülmüş kalibrasyon değildir. Yeni kapak90/90 ve kanal58/74/90/106/122 varsayılanları fiziksel kalibrasyon değildir. Kapak hedefleri eşitken çevrim başlamaz. Anlık açı komut hedefidir, fiziksel geri bildirim değildir. Montaj, yük, güç ve gerçek açı doğrulaması bekler.

Doğrulama: PythonAST, iki HTML içindeki JavaScript syntax, seri erişimi tamamen sahte modülle engellenmiş dört ayrım/komut testi ve ESP32 firmware derlemesi geçti. Her iki sitenin görünümü tarayıcıda doğrulandı. USB açılmadı, motor komutu veya flash gönderilmedi. İlk test başlatma denetimi seri erişim riski gerekçesiyle reddedildi; testlerde serial modülü sahte ve erişim yasak olacak şekilde düzenlenip testler tamamlandı.

Geçici kullanıcı profili MG995_KAPAK_KAYIT_2026_11_29.json: kapalı180°, açık120°, bekleme2s, adım30ms, kapalıtutma açık, P26. Fotoğraftaki değerler ayrı korunur; canlı ayarlar bu kayıt sırasında değiştirilmedi. Bu profil otomatik yüklenmez ve fiziksel kalibrasyon doğrulaması değildir.
