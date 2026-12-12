# 12 Aralık notu

Kontrol kartının servo modülü kaldırıldı; `controller_wifi_connectivity` ortamı artık yok. Kart pasif yazılımda; bu kartın Wi-Fi servisi kapalı. Kamera Wi-Fi kaynağı korunur. Aşağıdaki iki kart testi tarihsel kayıttır.

# Wi-Fi geçişi — pasif hazırlık

İlk pasif hazırlıktan sonra kullanıcının açık isteğiyle aşağıdaki bağlantı testi sürümleri eklendi. Yerel sunum/servo servisleri hazırlık JSON dosyasını otomatik okumaz; Wi-Fi firmware için özel başlık ayrıca üretilir. Tam akışın Wi-Fi taşıma adaptörü henüz uygulanmadı. `enabled=false` bir plan alanıdır, mevcut motor servisleri için güvenlik kilidi değildir.

## Kullanıcının belirlediği sıra

1. Şimdi yalnız ağ hazırlığı; motor ayarlarına ve mevcut kart yazılımlarına dokunulmaz.
2. USB üzerinden tüm akış `http://127.0.0.1:8899/` ile doğrulanır.
3. En son Wi-Fi firmware/PC taşıma desteği geliştirilir, derlenir ve ayrı adımlarda denenir.

## Yerel yapılandırma

Örnek `wifi.example.json`; kişisel ağ adı, parola ve cihaz adresleri yalnız `data/wifi/preparation.json` içinde tutulur. `data/` Git dışında kalır. Dosya varsa hazırlık yeniden çalıştırılırken üzerine yazılmamalıdır.

İki kartın USB kimliği Windows aygıt listesinden COM5 (CH340 kamera) ve COM8 (CP210x kontrol) olarak görüldü. Bu, firmware veya Wi-Fi bağlantı testi değildir. Portlar değişebilir.

SSID görüntüden aktarılırsa Türkçe harfler, apostrof ve boşlukların tam yazımı yüklemeden önce doğrulanır. Şifre ilk pasif hazırlıkta alınmamıştı; bağlantı testi sırasında kullanıcıdan alındı ve yalnız yerel dosyaya girildi. Günlük veya Git'e yazılmaz.

## Geçişte doğrulanacaklar

- iPhone paylaşımı için 2,4 GHz uyumluluğu ve aynı ağa bağlantı.
- Bilgisayar ile iki kart arasında gerçekten erişim; internetin çalışması yerel erişim kanıtı değildir.
- DHCP adreslerinin yeniden bağlantıda değişmesi; sabit IP varsayılmaz.
- Kamera görüntüsünün PC'deki modele ulaşması ve zaman aşımı yönetimi.
- Kontrol bağlantısında kimlik doğrulama, komut-sonuç eşleştirmesi, tekrar komutların davranışı, STOP ve kopma halinde hareket politikası.
- USB'den Wi-Fi'ye geçişin ayrıca seçilmesi; iki taşımanın eşzamanlı hareket üretmemesi.
- USB veri kablosu çıkarılsa da kartların uygun elektrik beslemesinin sürmesi.

`127.0.0.1` yalnız bilgisayarın kendi adresidir. ESP32 tarafına bilgisayar adresi olarak yazılmaz. Gerekirse LAN dinleme ve Windows güvenlik duvarı kapsamı daha sonra yalnız gereken arayüz/portlar için ele alınır; bugün değiştirilmedi.


## Bağlantı testi yazılımları — 8 Aralık

Ayrı PlatformIO ortamları: `firmware` içinde `camera_wifi_connectivity`, `integrations/servo_roles/firmware` içinde `controller_wifi_connectivity`.
Normal USB ortamlarında Wi-Fi kodu etkin değildir. Test ortamları mevcut USB kamera/servo komutlarını korur; ağda motor veya görüntü uçları sunmaz. Ağ sağlık sunucusu yalnız `GET /health`, `X-BTU-Key` ile doğrulanır; anahtarsız istek 401, diğer adresler 404. İnternet üzerinden yayınlamak için tasarlanmamıştır.

Yerel ağ bilgilerini tamamladıktan sonra `python -m scripts.prepare_wifi_test` özel, Git dışındaki `firmware/shared/wifi_credentials.h` dosyasını üretir. Gerçek SSID/parola ve rastgele test anahtarı derlenmiş firmware içinde bulunur; bu nedenle `.pio`, flash yedekleri ve cihazdan alınan binary dosyalar paylaşılmaz. Anahtar da yalnız yerelde kalır.

USB STATUS yanıtı kontrol kartında `wifi_connected`/`wifi_ip`, kamerada `BTU_WIFI connected=... ip=...` verir. İkinci seri bağlantı açılmamalı; varsa mevcut port sahibi kullanılmalı veya bilinçli olarak durdurulmalıdır.

Adresler öğrenilince `python -m scripts.check_wifi_health --camera-ip <LAN_IP> --controller-ip <LAN_IP>` bilgisayardan kimlik doğrulamalı sağlık sorgusu ve anahtarsız 401 kontrolünü yapar; hiçbir hareket veya fotoğraf komutu göndermez.

Bu ilk test tam Wi-Fi otomasyonu değildir. Kamera aktarımı ve motor komutlarının Wi-Fi taşıması sonraki geliştirmedir. Wi-Fi sunucusu mevcut bloklayan USB hareket/capture işlemleri boyunca gecikebilir; bu testte hareket yapılmaz. Tam sistem kabulünden önce zamanlama ve kopma davranışı ayrıca ele alınır.

Bağlantı testi iki gerçek kart ve iPhone ağıyla 8 Aralıkta doğrulandı: [rapor](../../docs/WIFI_BAGLANTI_TESTI_2026_12_08.md). İlk pasif hazırlık notları tarihsel aşamadır.
