# BTU genişletilmiş veri deneyi

Model: `btu-mixed-mnv1-96-prototype-v2`. Tarih: 5 Ekim 2026.

8.157 eğitim, 3.089 doğrulama ve 3.104 test görüntüsü. Yeni veri grupları kaynak/sınıf katmanlarıyla ayrıldı. Eski TrashNet bölümleri korunmuştur.

Eğitimde her yeni kaynak/sınıf için en çok 500 görüntü ve ters sınıf sıklığı ağırlıkları kullanıldı. Pil, kıyafet, ayakkabı ve hakları kısıtlı kaynak eğitim dışında tutuldu.

| Aynı değerlendirme grubu | Eski INT8 doğruluk | Yeni INT8 doğruluk | Yeni makro F1 |
|---|---:|---:|---:|
| validation:all | 46.20% | 64.75% | 0.632 |
| validation:garbage_dataset | 44.19% | 71.92% | 0.700 |
| validation:realwaste | 37.91% | 65.09% | 0.620 |
| validation:trashnet | 70.75% | 64.35% | 0.532 |
| validation:warp | 44.69% | 59.86% | 0.364 |
| test:all | 45.62% | 66.40% | 0.645 |
| test:garbage_dataset | 41.35% | 72.39% | 0.700 |
| test:realwaste | 33.97% | 66.03% | 0.634 |
| test:trashnet | 71.66% | 65.78% | 0.546 |
| test:warp | 46.61% | 62.73% | 0.371 |

Model boyutu: 307,376 bayt. Test float doğruluğu: 67.56%; INT8: 66.40%.

0,80 skor eşiğinde test kapsamı 17.94%; kabul edilen alt kümede doğruluk 90.84%. Bu değer tüm testin doğruluğu veya garantili olasılık değildir.

| Sınıf | Test INT8 precision | Recall | F1 |
|---|---:|---:|---:|
| glass | 0.517 | 0.672 | 0.584 |
| metal | 0.436 | 0.647 | 0.521 |
| plastic | 0.806 | 0.632 | 0.709 |
| paper | 0.659 | 0.728 | 0.692 |
| other | 0.761 | 0.682 | 0.719 |

## Kullanım kararı

Yeni model doğrulama INT8 doğruluğu ve makro F1 ölçütlerinin ikisinde de eski modeli karşıladığı için fotoğraf demosuna alındı.

Test sonuçları sürüm seçimi için kullanılmadı. Eski TrashNet testi önceki geliştirmelerde görüldü; kaynak bazında yeni testler ayrıca raporlanmıştır.

## Sınırlar

42 görüntünün örnek etiket incelemesi yapıldı; tüm veriler elle doğrulanmadı. Diğer sınıfı karışık atık ve organik görüntüler içerir; bilinmeyen nesne algılayıcısı değildir. Görsel benzerlik grupları fiziksel nesne bağımsızlığını garanti etmez.

ESP32-CAM bellek, hız, operatör uyumluluğu ve gerçek hazne görüntüleri henüz doğrulanmadı. Fotoğraf analizi ve kapı hareketleri bilgisayarda simülasyondur.

Kaynak lisansları ve atıflar `data/external/*/ATTRIBUTION.txt`, `ml/external_sources.json` ve `docs/EK_VERI_KAYNAKLARI.md` içinde kayıtlıdır. RealWaste CC BY 4.0; diğer kaynakların yayıncı beyanları veri raporundadır.
