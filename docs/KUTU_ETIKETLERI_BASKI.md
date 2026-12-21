# Renkli kutu etiketleri: A4 üzerinde 12 × 15 cm

Kullanıcının onayladığı kategoriye özgü simgelerle beş sayfalık baskı PDF'si üretildi. Sıra: Kağıt (mavi), Plastik (sarı), Cam (yeşil), Metal (gri), Diğer (kahverengi). Diğer kategorisinde çöp simgesi bulunur.

- Kaynak görsel: `docs/assets/kutu_etiketleri_renkli_kaynak.png` (üretilmiş tasarım, kişisel fotoğraf değildir).
- Üretim: `python scripts/build_bin_label_pdf.py docs/assets/kutu_etiketleri_renkli_kaynak.png`
- Çıktı: `output/pdf/BTU_Kutu_Etiketleri_A4_12x15cm.pdf`.
- Her sayfa A4 (210 × 297 mm), bitmiş etiket 120 × 150 mm. Piktogramların oranı korunur, başlıklar Türkçe karakter destekli gömülü fontla yazılır.
- Kesim işaretleri etiketin dışında, ölçek kontrol çizgisi 50 mm'dir.
- Yazdırma: A4, renkli, **Gerçek boyut / %100**. Sayfaya sığdırma kapalı olmalıdır. İlk çıktıda kontrol çizgisi cetvelle 5 cm ölçülmelidir.

Doğrulama: kaydedilen PDF tekrar açılarak 5 sayfa, A4 ölçüleri, kategori başlıkları ve 120 mm genişliğinde toplam 150 mm etiket alanı kontrol edildi. Beş sayfa da render edilip görsel incelendi. Gerçek yazıcı çıktısı henüz ölçülmedi. Uygulama, veritabanı ve kart ayarları değiştirilmedi.
