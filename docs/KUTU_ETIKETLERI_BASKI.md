# Renkli kutu etiketleri: A4 üzerinde 16 × 20 cm

## Son ölçü değişikliği

Kullanıcı isteğiyle beş etiket **160 × 200 mm** boyutuna büyütüldü. Yeni PDF: `output/pdf/BTU_Kutu_Etiketleri_A4_16x20cm.pdf`. Aynı kaynakla yukarıdaki üretim betiğinin varsayılan çağrısı artık bu boyutu üretir. Beş A4 sayfası, 160 mm genişlik ve toplam 200 mm etiket yüksekliği PDF'den doğrulandı; tüm sayfalar render edilip kontrol edildi. Eski 12 × 15 cm PDF korundu. Baskı yine %100 gerçek boyutta yapılmalıdır.

## Önceki 12 × 15 cm sürümü

Kullanıcının onayladığı kategoriye özgü simgelerle beş sayfalık baskı PDF'si üretildi. Sıra: Kağıt (mavi), Plastik (sarı), Cam (yeşil), Metal (gri), Diğer (kahverengi). Diğer kategorisinde çöp simgesi bulunur.

- Kaynak görsel: `docs/assets/kutu_etiketleri_renkli_kaynak.png` (üretilmiş tasarım, kişisel fotoğraf değildir).
- Önceki boyutu yeniden üretme: `python scripts/build_bin_label_pdf.py docs/assets/kutu_etiketleri_renkli_kaynak.png --width-mm 120 --height-mm 150 --output output/pdf/BTU_Kutu_Etiketleri_A4_12x15cm.pdf`
- Çıktı: `output/pdf/BTU_Kutu_Etiketleri_A4_12x15cm.pdf`.
- Her sayfa A4 (210 × 297 mm), bitmiş etiket 120 × 150 mm. Piktogramların oranı korunur, başlıklar Türkçe karakter destekli gömülü fontla yazılır.
- Kesim işaretleri etiketin dışında, ölçek kontrol çizgisi 50 mm'dir.
- Yazdırma: A4, renkli, **Gerçek boyut / %100**. Sayfaya sığdırma kapalı olmalıdır. İlk çıktıda kontrol çizgisi cetvelle 5 cm ölçülmelidir.

Doğrulama: kaydedilen PDF tekrar açılarak 5 sayfa, A4 ölçüleri, kategori başlıkları ve 120 mm genişliğinde toplam 150 mm etiket alanı kontrol edildi. Beş sayfa da render edilip görsel incelendi. Gerçek yazıcı çıktısı henüz ölçülmedi. Uygulama, veritabanı ve kart ayarları değiştirilmedi.
