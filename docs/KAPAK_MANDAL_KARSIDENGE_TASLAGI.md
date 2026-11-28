# Mandal ve karşı ağırlıkla alt kapak — taslak

**28 Kasım kullanıcı yönlendirmesi:** Kullanıcı yeni motor/parça siparişi istemiyor; mevcut motorun kapağı nesne gelmeden ve nesne üzerindeyken kapalı tutmasını, kamera okuması ve kanal yönelmesinden sonra kapağı yalnız gerektiği kadar açmasını, nesne eğimli kanala geçince geri kapatmasını istiyor. Aşağıdaki mandal/karşı ağırlık seçeneği uygulanacak karar olarak kabul edilmez. İstenen doğrudan servo tutma prensibi için SG90'ın gerçek yük torku ve kapalı konumda kontrol sinyalinin sürdürülmesi değerlendirilmelidir. Mevcut masa denemesi çevrim sonunda STOP ile sinyali keser; sürekli kapalı tutma işlevi henüz uygulanmış değildir. Küçük açılma ve gerçek kanal açıklığı fiziksel olarak doğrulanmadı.

Kapalı hazneye nesne konduğunda yükün sürekli SG90 milinde kalmaması için alternatif bir mekanizma önerisidir. Mevcut 20 × 35 cm kapak ve kısa kenardaki iki menteşe esas alınır. İlave parçalar üretilmiş, satın alınmış veya monte edilmiş sayılmaz.

## Görevlerin ayrılması

- Kapağın serbest kenarındaki mandal, ayrı sabit mesnet ve dayamaya oturur. Kapalı durumdaki yük bu desteklere aktarılır; servo mili ana yük taşıyıcı değildir. Haznenin köpük yüzeyi tek başına taşıyıcı kabul edilmez.
- SG90 yalnız mandalı serbest bırakıp tekrar kilitler. Kapağa doğrudan bağlı değildir. Mevcut kahverengi plakanın SG90 uyumu henüz ölçülmedi; plaka tek başına mandalın yük desteği değildir.
- Kapağa rijit bağlı kol menteşenin arkasına uzanır. Karşı ağırlık bu kolun dış ucundadır; kol sabit duvara ikinci bir noktadan bağlanmaz. Kapak aşağı inerken arka kol ve ağırlık yükselir.
- Nesne düştükten sonra karşı ağırlık aşağı iner ve boş kapağı kapatır. Kapak oturduktan sonra mandal kilitlenir. Arka kolun uzunluğu, ağırlık, mafsallar ve bağlantı delikleri henüz belirlenmedi.

## Doğrulanacak koşullar

Boş kapak sürtünmeyi yenerek kapanabilmeli; en hafif hedef nesne üzerindeyken mandal açıldığında kapak aşağı inebilmelidir. Bu iki koşulun aynı anda sağlandığı henüz ölçülmedi. Mandal yük altındayken SG90'ın sürtünmeyi yenip kilidi açabildiği de denenmelidir. Sabit dayama yükü taşırken mandalı açmayı engellememelidir.

Arka kol, duvar/taşıyıcı ve kanal ile çarpışmamalı; karşı ağırlığın yükseldiği ve kapağın aşağı taradığı hacim açık olmalıdır. Nesne geçmeden kapağın geri gelmesi, sıkışma ve kapak kapalı konuma oturmadan mandalın dönmesi ayrıca ele alınmalıdır. Animasyondaki zamanlar kapanma sensörü veya fiziksel güvence değildir.

## Gösterim

[Animasyon kaynağı](visuals/karsi-agirlik-mandal.fragment.html) yalnız açıklama içindir. Oynatma/duraklatma ve zaman çizgisiyle nesnenin beklemesi, mandalın açılması, kapağın inmesi, nesnenin düşmesi, karşı ağırlıkla geri kapanma ve yeniden kilitleme gösterilir. Cihaz/USB/ağ çağrısı yoktur; mevcut servo panelini veya firmware'i değiştirmez. Duvar yüksekliği, destekler, ağırlık boyutu ve hareketler temsilidir; kesim şablonu veya dinamik kuvvet simülasyonu değildir.

[Hazne, kanal ve beş kutuyla birleşik animasyon](visuals/hazne-kanal-karsidenge.fragment.html), fotoğraflardaki U kanal biçimini ve beş kutuluk genel yerleşimi aynı sahnede gösterir. Kapak kanalın yüksek girişinin üzerindedir; kapağın aşağı taradığı hacmin altında açıklık bırakılır. Nesne kanala düşer ve örnek orta kutuya kayar. Bu gösterim fiziksel kutu etiketi, kanal dönüş kalibrasyonu veya MG995 taşıyıcı tasarımı belirlemez. Kanal bu gösterimde sabittir; otomatik yönlendirme uygulanmış sayılmaz.

Birleşik sahnede kanalın yüksekliği, boyu, eğimi, taşıyıcılar, kutu aralıkları ve arka kol boyu temsilidir. Modelde 0–90° kapak taraması ile kanalın üst kenarları arasında pozitif boşluk sayısal olarak kontrol edildi; bu yalnız çizim geometrisidir, gerçek parçalar için çarpışma testi veya ölçü onayı değildir. Gerçek montajın yerleşim ve açıklıkları ölçülmeden kesim/yapıştırma yapılmaz. Kişisel referans fotoğrafları kaynak deposuna dahil edilmez.

Doğrulama: Her iki animasyonun JavaScript sözdizimi, 320/736 px çizim yolları, altı aşama, oynatma/zaman çizgisi ve sonlu koordinatlar sahte çizim bağlamında kontrol edildi. Gerçek tarayıcı piksel görünümü ve fiziksel denge/yük/kilit testi doğrulanmadı. Önceki doğrudan servo-kapak aç/kapat paneli bu mandal senaryosunun kontrol yazılımı sayılmaz.
