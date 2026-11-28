# Yeni servo uygulaması ve seçilen hedefler

Kullanıcının sağladığı ayrı servo klasörünün kaynak kaydıdır. Eski kaldırılan servo paneli değildir. Onaylanan hedefler AYARLAR.json içinde: kapalı126°,açık55°,bekleme3000ms,adım20ms,kapalıtutma açık,GPIO26.

Python ve firmware kaynak varsayılanları bu hedeflerle kaydedildi. Motor hareketi veya yeniden yükleme yapılmadı. Kullanıcı istediği ayarları bulduğunu bildirdi; video incelemesi bekleniyor. Dereceler komut hedefleridir; ölçülmüş kapak açısı veya sistem kabulü değildir.

Dosya varsayılanları sonraki firmware yüklemesinde kullanılır. Karttaki mevcut yazılım ayarları RAM'dedir; güç kesildiğinde kaynak değişikliği kendiliğinden karta aktarılmaz. AYARLAR.json kayıt belgesidir; mevcut uygulama bu JSON'u otomatik okumaz.

Özgün uygulamanın seri kilidi/STOP gecikmesi, başlangıç açısı varsayımı ve otomatik yükleme davranışı incelemede bildirildi; bu kayıt bu sorunların düzeltildiği anlamına gelmez. Modül importu seri bağlantı açar, doğrudan çalıştırma tanınmayan firmware'de otomatik yükleme başlatabilir. Kaynak incelemesi için import ederek çalıştırma.

## Kullanıcının montaj videosu

8,9s videonun12kontrolkaresinde boş kapak kapalı konumdan açılıyor, birkaç saniye açık bekliyor ve ters yönde başlangıçtaki kapalı görünüme dönüyor. Temel masa denemesi görsel olarak doğrulandı.126°/55°/3s/20ms/tutma açık kaydedilmiş kullanıcı profilidir; videonun aynı anda bu değerlerle çalıştığı bağımsız ölçülmedi. Gerçek açı, nesne yükü, nihai çalışma yönelimi ve bütünleşik sistem kabulü henüz doğrulanmadı. Sürekli dönüşlü motor varsayımı kesin tanı değildir. Video incelenirken motor komutu gönderilmedi; kişisel video depoya eklenmedi.
