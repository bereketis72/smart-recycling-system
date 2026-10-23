# Toplanan ek görüntüler — 4 Ekim 2026

**45,427 sınıflandırma fotoğrafı** envantere alındı; bunların 2,527 tanesi önceki TrashNet setidir. Arşivlerdeki yeniden boyutlandırılmış tekrarlar ve WaRP çok nesneli kareleri bu sayıya katılmadı.

Kontrollerden sonra **20,658 yeni görsel adayı** kaldı. Bunların 1,551 tanesi kaynak test grubunda ayrıldı; 19,107 tanesi sonraki eğitimin train/validation ayrımına aday. Bu sayılar otomatik inceleme sonucudur; etiketlerin insan kontrolü tamamlanmadı.

## Kaynaklar

| Kaynak | Seçilen fotoğraf | Yeni aday | Lisans / kullanım |
|---|---:|---:|---|
| [RealWaste](https://archive.ics.uci.edu/dataset/908/realwaste) | 4,752 | 4,431 | CC BY 4.0 |
| [WaRP-C](https://www.kaggle.com/datasets/parohod/warp-waste-recycling-plant-dataset) | 10,374 | 10,318 | CC0: Public Domain (publisher metadata) |
| [Garbage Dataset v12](https://www.kaggle.com/datasets/sumn2u/garbage-classification-v2) | 12,259 | 5,909 | MIT (publisher metadata) |
| [GC 12 sınıf](https://www.kaggle.com/datasets/mostafaabla/garbage-classification) | 15,515 | 0 | Open Database; image contents copyright original authors |

## Beş sınıfa göre yeni adaylar

| Sınıf | Yeni görsel adayı |
|---|---:|
| Cam | 2,296 |
| Metal | 1,978 |
| Plastik | 10,380 |
| Kağıt | 3,562 |
| Diğer | 2,442 |

## Ayrılanlar

| Durum | Görüntü |
|---|---:|
| Önceki sabit veri seti | 2,527 |
| Yeni aday | 20,658 |
| Yeni kaynaklarda tekrar/benzer | 6,631 |
| Boyut/kullanım kapsamı incelemesi | 7,600 |
| Pil / kapsam dışı | 937 |
| Önceki sete benzer/kopya | 4,609 |
| Benzer grupta çelişen etiket | 22 |
| Fotoğraf hakları: araştırma havuzu | 2,443 |

Açılamayan/bozuk fotoğraf: 0. Ayrıntı: `invalid_images.json`.

## Dosyaları nasıl kullanacağız?

- `all_images.csv`: her fotoğrafın yolu, kaynağı, orijinal etiketi, hedef sınıfı, lisansı, hashleri ve durumu.
- `new_candidates.csv`: kaynak tekrarları/çelişkileri ayrılmış yeni adaylar; kaynak testi ayrılmış örnekleri de içerir.
- `training_candidates.csv`: kaynak testi ayrılanlar çıkarılmış, train/validation ayrımı henüz yapılmamış adaylar.
- `review_images.csv`: etiket, kapsam, çözünürlük veya kullanım hakkı incelemesi isteyenler.
- `duplicates.csv`: aynı/benzer görüntü grupları ve ilişkili önceki görüntüler.
- `summary.json`: kesin sayılar ve yöntem.
- `ml/external_sources.json`: resmi kaynaklar, sabit sürümler, arşiv SHA256 ve atıflar.

**Mevcut model yeniden eğitilmedi.** Önce etiket örneklemi gözden geçirilecek; sonra yeni adaylar `split_group` üzerinden ayrılıp model eğitilecek. Mevcut test/doğrulama setinin kaynak kopyaları eğitime eklenmeyecek. WaRP aynı sahne kırpımları tek grupta tutulur; kaynağın test örnekleri korunur.

Görsel benzerlik denetimi her kopyayı bulmayı veya fiziksel nesnelerin tamamen ayrılmasını garanti etmez. İnternetten toplanan görüntüler gerçek kamera/hazne kalibrasyonunun yerini tutmaz.

Kaynak araştırmasının ayrıntıları `docs/EK_VERI_KAYNAKLARI.md` içinde.
