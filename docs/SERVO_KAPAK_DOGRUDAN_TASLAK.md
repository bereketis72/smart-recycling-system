# Gerçek haznede doğrudan servo bağlantısı — yerleşim önerisi

28 Kasım fotoğraflarındaki dört tam duvarlı, üstü açık beyaz hazne; iki menteşe; uzun hareketli kapak ve kapağın ucundaki iki yan kanat esas alınır. Kullanıcı yeni motor veya parça siparişi istemiyor. Buradaki yerleşim gerçek tamamlanmış montaj değildir.

## Bağlantının görevi

- SG90 gövdesi sol yan duvarın dışındaki sabit ve takviyeli bir taşıyıcıya bağlanır. Gövde kapakla dönmez. Kahverengi plakanın uyumu gerçek parçada kontrol edilmelidir.
- Servo çıkış mili ile iki menteşenin pim ekseni aynı doğruya getirilir. Yalnız fotoğraftaki yatay hizanın eşit olması yeterli değildir; üç boyutta eş eksenlilik gerekir.
- Beyaz kolun merkez vidası servo çıkışındadır. Kolun merkez dışındaki deliği, kapağa rijit bağlı küçük bir bağlantı parçasına bağlanır. Böylece beyaz kol ve kapak aynı eksende birlikte döner; kol kapağa yalnız dayanmaz.
- Küçük bağlantı ve güçlendirme artan malzemeden değerlendirilebilir; hangi parçanın kullanıldığı, ölçüsü, delik yeri ve boşlukları henüz belirlenmedi. İnce köpük yüzey tek başına dayanıklı bağlantı kabul edilmez. Eksen veya açıklık sağlanmazsa zorlayarak monte edilmez.

İstenen sıra: nesne gelmeden kapalı tutma; nesne üzerindeyken kapalı tutma; kamera okuması ve kanal yönelmesi sonrası az açma; nesnenin eğimli kanala geçmesi; ters dönüşle geri kapatma ve kapalı tutma. SG90'ın gerçek yükü tutma ve geri kaldırma yeterliliği henüz doğrulanmadı. Mevcut servo paneli çevrim sonunda STOP ile sinyali keser; animasyon bu yazılımı değiştirmez veya sürekli tutmayı etkinleştirmez.

## Animasyon

[Açıklama kaynağı](visuals/gercek-hazne-servo-baglanti.fragment.html): genel görünümde dört duvar, iki menteşe, kapak yan kanatları ve U kanal; yakın görünümde sol dış servo, ortak eksen, beyaz kol ve önerilen bağlantı gösterilir. Yakında duvarın küçük bölümü şeffaf/kırpılmıştır; gerçek duvarı kesme talimatı değildir. Hareket tek oynatımlıdır; zaman çizgisi ve bakış seçimi vardır. Cihaz, USB veya ağ çağrısı yapılmaz.

20 × 35 cm kapak kaydı korunur; duvar yüksekliği/derinliği, kanal, bağlantı ve taşıyıcı boyutları temsilidir. Çizimde küçük bir açılma gösterilmesi gerekli gerçek açının belirlendiği anlamına gelmez. Fotoğrafların kendisi depoya eklenmez.

Doğrulama: JavaScript sözdizimi, 320/736 px çizim yolları, iki bakış, altı aşama, oynatma/zaman çizgisi ve sonlu koordinatlar sahte çizim bağlamında geçti. Tarayıcı piksel görünümü, gerçek bağlantı uyumu, yük ve fiziksel hareket testi yapılmadı. Önceki mandal/karşı ağırlık görselleri bu doğrudan tutma isteğinin seçilmiş çözümü değildir.
