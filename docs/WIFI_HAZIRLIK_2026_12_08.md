# Wi-Fi hazırlığı — 8 Aralık 2026

Kullanıcı iPhone paylaşımına bilgisayarın bağlandığını ve iki kartın USB'de olduğunu bildirdi. Windows aygıt listesinde CH340 COM5 ve CP210x COM8 görüldü; ikinci seri bağlantı açılmadı.

Kullanıcının açık sınırı: yalnız Wi-Fi zemini; önce USB ile tüm akış (8899), en son Wi-Fi geçişi. Motor komutu, servo kalibrasyon değişikliği veya firmware yüklemesi yapılmadı.

`integrations/wifi/wifi.example.json` ve kullanım rehberi eklendi. Kişisel ağ adı görüntüden yerel `data/wifi/preparation.json` dosyasına ön kayıt olarak alındı; Unicode yazımı doğrulanmış sayılmadı. Parola alınmadı. Dosya mevcutsa üzerine yazılmaz. Kişisel ağ bilgileri Git dışında tutuldu.

Doğrulama: iki JSON dosyası parse edildi; geçiş kapalı ve mevcut taşıma USB. Yerel dosyanın `.gitignore` ile hariç kaldığı kontrol edildi. Çalışan servisler bu hazırlık dosyasını henüz kullanmaz. Ağ erişimi, Wi-Fi derlemesi/yüklemesi ve fiziksel kabul testi yapılmadı.

Sonraki iş: USB tam akış kabulü; ardından ağ adının doğrulanması, yerel parola girişi ve iki kart/PC için Wi-Fi taşımasının geliştirilmesi. Bu hazırlık Wi-Fi'nin çalıştığı anlamına gelmez.
