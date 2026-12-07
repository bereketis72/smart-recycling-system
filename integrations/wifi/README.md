# Wi-Fi geçişi — pasif hazırlık

Bu klasör yalnız gelecekteki geçişin yapılandırma örneğini içerir. Hiçbir çalışan servis bu dosyayı okumaz; Wi-Fi firmware veya taşıma adaptörü bu adımda uygulanmadı. `enabled=false` bir plan alanıdır, mevcut motor servisleri için güvenlik kilidi değildir.

## Kullanıcının belirlediği sıra

1. Şimdi yalnız ağ hazırlığı; motor ayarlarına ve mevcut kart yazılımlarına dokunulmaz.
2. USB üzerinden tüm akış `http://127.0.0.1:8899/` ile doğrulanır.
3. En son Wi-Fi firmware/PC taşıma desteği geliştirilir, derlenir ve ayrı adımlarda denenir.

## Yerel yapılandırma

Örnek `wifi.example.json`; kişisel ağ adı, parola ve cihaz adresleri yalnız `data/wifi/preparation.json` içinde tutulur. `data/` Git dışında kalır. Dosya varsa hazırlık yeniden çalıştırılırken üzerine yazılmamalıdır.

İki kartın USB kimliği Windows aygıt listesinden COM5 (CH340 kamera) ve COM8 (CP210x kontrol) olarak görüldü. Bu, firmware veya Wi-Fi bağlantı testi değildir. Portlar değişebilir.

SSID görüntüden aktarılırsa Türkçe harfler, apostrof ve boşlukların tam yazımı yüklemeden önce doğrulanır. Şifre henüz alınmadı; sonraki adımda yerel dosyaya girilecek, günlük veya Git'e yazılmayacak.

## Geçişte doğrulanacaklar

- iPhone paylaşımı için 2,4 GHz uyumluluğu ve aynı ağa bağlantı.
- Bilgisayar ile iki kart arasında gerçekten erişim; internetin çalışması yerel erişim kanıtı değildir.
- DHCP adreslerinin yeniden bağlantıda değişmesi; sabit IP varsayılmaz.
- Kamera görüntüsünün PC'deki modele ulaşması ve zaman aşımı yönetimi.
- Kontrol bağlantısında kimlik doğrulama, komut-sonuç eşleştirmesi, tekrar komutların davranışı, STOP ve kopma halinde hareket politikası.
- USB'den Wi-Fi'ye geçişin ayrıca seçilmesi; iki taşımanın eşzamanlı hareket üretmemesi.
- USB veri kablosu çıkarılsa da kartların uygun elektrik beslemesinin sürmesi.

`127.0.0.1` yalnız bilgisayarın kendi adresidir. ESP32 tarafına bilgisayar adresi olarak yazılmaz. Gerekirse LAN dinleme ve Windows güvenlik duvarı kapsamı daha sonra yalnız gereken arayüz/portlar için ele alınır; bugün değiştirilmedi.
