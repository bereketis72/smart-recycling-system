# Ayrı kapak ve kanal ekranları — 29 Kasım 2026

Başlatıcı: BASLAT.cmd veya python servo_siteleri.py. İki site tek süreçte tek seri bağlantıyı paylaşır; başlangıçta USB açılmaz ve otomatik flash yapılmaz.

- http://127.0.0.1:8897/: yalnız MG995 büyük servo kapak kontrolü, GPIO26. Fotoğraftaki düzen: aç-bekle-kapat, yalnız aç/kapat, manuel açı, iki hedef kaydırıcısı, yön değişimi, bekleme, adım gecikmesi, kapalı torku ve pin seçimi.
- http://127.0.0.1:8898/: yalnız SG90 küçük servo kanal kontrolü, GPIO25. Beş kutu hedefleri, manuel açı, kaydetme, hız ve kanal pini.

Yeni firmware kimliği BTU_SERVO_ROLES_V3. Önceki firmware ile hareket engellenir; yeni kaynak derlendi ancak bu işlemde karta yüklenmedi. Yeni sürüm LIDGOTO/LIDCONFIG/LIDCYCLE komutlarıyla kapak ve kanal açı/hız alanlarını ayırır. Kanal ayarı kapak kalibrasyonunu değiştiremez. STOP iki motor sinyalini keser; elektriği kesmez.

Yeni ayarlar yerel gorev_ayarlari_v2.json dosyasına kaydedilir; kapak hız ve kapalı tutma seçimi de korunur. Eski SG90 kapak126/55 profili özgün klasörde korunur; MG995 için ölçülmüş kalibrasyon değildir. Yeni kapak90/90 ve kanal58/74/90/106/122 varsayılanları fiziksel kalibrasyon değildir. Kapak hedefleri eşitken çevrim başlamaz. Anlık açı komut hedefidir, fiziksel geri bildirim değildir. Montaj, yük, güç ve gerçek açı doğrulaması bekler.

Doğrulama: PythonAST, iki HTML içindeki JavaScript syntax, seri erişimi tamamen sahte modülle engellenmiş dört ayrım/komut testi ve ESP32 firmware derlemesi geçti. Her iki sitenin görünümü tarayıcıda doğrulandı. USB açılmadı, motor komutu veya flash gönderilmedi. İlk test başlatma denetimi seri erişim riski gerekçesiyle reddedildi; testlerde serial modülü sahte ve erişim yasak olacak şekilde düzenlenip testler tamamlandı.

Geçici kullanıcı profili MG995_KAPAK_KAYIT_2026_11_29.json: kapalı180°, açık120°, bekleme2s, adım30ms, kapalıtutma açık, P26. Fotoğraftaki değerler ayrı korunur; canlı ayarlar bu kayıt sırasında değiştirilmedi. Bu profil otomatik yüklenmez ve fiziksel kalibrasyon doğrulaması değildir.

## Kapanış sonrası 5 saniye — V4

Kullanıcı kapanış komutundan sonra 5 saniye tutup PWM kesilmesini seçti. BTU_SERVO_ROLES_V4 bunu kartta uygular: kapanma rampası biter, kapalı hedef 5000ms tutulur, ardından yalnız kapak PWM sıfırlanır. STOP beklemeyi de iptal edip iki sinyali keser. CYCLE, CLOSE ve dahili SORT kapanışları aynı yordamı kullanır. Açma ve manuel GOTO sonrasında bu sayaç başlamaz. Mavi tik artık açıkça süresiz tutma istisnasıdır; varsayılan kapalıdır. Önceki fotoğraf profili tarihsel olarak değiştirilmedi.

Açı, açık bekleme ve hız korunur; yalnız yeni davranış için yerel süresiz tutma seçimi kapatıldı. Canlı kullanıcı ayarları bu sırada170/180/2000/5 olarak görüldü; 180/120 fotoğraf profili üzerine uygulanmadı. Kaynak AST/JSsyntax, dört sahte-seri ayrım testi ve firmware derleme geçti. Fiziksel zamanlama/kapak kapanışı denenmedi. Karta V4 yüklenmedi. Mevcut servis üzerinden STOP sonrası web servisi yeniden açıldı; yeni firmware kimliği eski yazılıma yanlış hareket gönderilmesini engeller.

Güncel kullanıcı onaylı profil: **MG995_KAPAK_GUNCEL.json**. Kapalı180°, açık120°, açıkbekleme2s, adım30ms, süresiztutma kapalı; V4 ile kapanışkomutundansonra5s tutup sinyal kesilir. Yerel otomatik kayıt aynı değerlerle geriokunarak doğrulandı. Önceki MG995_KAPAK_KAYIT_2026_11_29.json süresiztutma açık tarihsel profildir; güncel seçim yerine kullanılmamalı. reference_pwm_us=0 fotoğraftaki durdurulmuş durumdur, açı veya bağımsız PWM kalibrasyonu değildir. Motor komutu ve firmware yükleme yapılmadan kaydedildi; fiziksel çevrim kabulü değildir.

Son kullanıcı düzeltmesi: yalnız açık bekleme süresi **3 saniye** (hold_ms=3000). Güncel profil180/120/3000/30, süresiz tutma kapalı, kapanış sonrası5s sinyal kesme. Önceki2s kayıtları tarihseldir. Yan ekranda3.0s ve diğer değerler doğrulandı; bu kayıt sırasında hareket veya yeni seri komut gönderilmedi.

Seri durum düzeltmesi: USB açık ama STATUS yanıtsızsa firmware hazır sayılmaz; eski önbellek komut başarısı olarak dönmez. Yükleme hatası artık sonsuz yükleniyor yazısı bırakmaz. Beş sahte-seri regresyon ve dört ayrısite testi geçti. Fiziksel kart son kontrolde yanıt vermedi; hareket veya tekrar flash yapılmadı. Aynı durumdaki önceki hazır rozeti güvenilir değildi.
