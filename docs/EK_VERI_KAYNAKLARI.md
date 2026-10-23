# Ek görüntü kaynakları — 4 Ekim 2026

Bu çalışma mevcut eğitim setine ek veri toplar. Model dosyası ve `ml/manifest.csv` değiştirilmez. Yeni fotoğraflarla yeniden eğitim henüz yapılmadı.

## İndirilen kaynaklar

| Kaynak | İçerik ve yararı | Lisans / kullanım |
|---|---|---|
| [RealWaste](https://archive.ics.uci.edu/dataset/908/realwaste) | Gerçek atık sahasında dokuz malzeme sınıfı; beyaz fondan farklı görüntüler | CC BY 4.0; kaynak atfı |
| [Garbage Dataset](https://www.kaggle.com/datasets/sumn2u/garbage-classification-v2) | On sınıf; cam/metal/plastik/kağıt ve ek atıklar. Sürüm 12 sabitlendi | Yayımcı metadata'sı MIT diyor; kaynak kaydı saklandı |
| [WaRP](https://github.com/Cognitive-AI-Systems/WaRP) | Geri dönüşüm tesisinde 28 sınıf. WaRP-C tek nesne kırpımları kullanılır; karanlık ve deforme örnekler sağlar | Resmi Kaggle dağıtımı CC0; makale atfı kaydedildi |
| [Garbage Classification / 12 sınıf](https://www.kaggle.com/datasets/mostafaabla/garbage-classification) | Atık/nesne çeşitliliği yüksek; bazı kaynaklar diğer setlerle ortak | Veritabanı açık; fotoğraf hakları orijinal sahiplerde. Yayımcı kâr amacı gütmeyen araştırma kullanımını belirtiyor. Ayrı araştırma havuzunda tutulur |

Boyut ve sayılar için yayımlanmış tanıtımdan çok indirilen arşiv envanteri esas alınır. Örneğin Garbage Dataset aynı nesneleri `original`, `standardized_256` ve `standardized_384` klasörlerinde sunar. Sadece `original` fotoğrafları yeni örnek olarak ele alınır.

Arşivler, orijinal fotoğraflar, kaynak metadata'sı, sürümler, SHA256 ve atıflar `data/external` içinde. Her veri seti ayrı klasördedir. Veri arşivinden gelen programlar çalıştırılmaz.

## İncelenen diğer kaynaklar

| Kaynak | Bulunan veri | Bu turdaki karar |
|---|---|---|
| [TACO](https://github.com/pedropro/TACO) | 1.500 ortam fotoğrafı ve 4.784 nesne etiketi; 60 kategori | Resmi etiket dosyası indirildi. Etiket dosyasındaki `licenses` listesi boş ve görsel lisans alanları null. Toolkit lisansı fotoğraf lisansı sayılmadı. Fotoğraflar bu turda eğitim havuzuna alınmadı |
| [Merged Waste Classification Dataset](https://data.mendeley.com/datasets/x863v66fv3/1) | 35.168 görüntü; zaten TrashNet/GC/GD/RealWaste birleşimi | Çoğu mevcut kaynakları tekrar eder; dosya API'si 403 erişim yanıtı verdi. Kaynak katalogda kayıtlı, indirildi sayılmadı |
| [Recyclable Waste Image Dataset](https://data.mendeley.com/datasets/h5pxbsdz4m/1) | Yazarın kendi çektiği 1.000 fotoğraf; CC BY 4.0 | Ek özgün veri adayı; bu turda dosya indirmesi doğrulanmadı |
| [NexTech14](https://data.mendeley.com/datasets/p6hgv27jh4/1) | Ayrıntılı atık kategorileri; üst düzey tehlikeli/organik/geri dönüştürülebilir grupları | CC BY-NC 4.0; dosya ve ayrıntılı etiket yapısı bu turda doğrulanmadı |
| [ZeroWaste](https://github.com/dbash/zerowaste) | Konveyörde üst üste nesneler; segmentasyon | CC BY-NC 4.0; tüm kareyi tek malzeme diye etiketlemek uygun değil. Bu tek nesne sınıflandırma turunda indirilmedi |

## Sınıf eşleme

- Glass / green-glass / brown-glass / white-glass → cam.
- Metal / cans → metal.
- Plastic / plastik şişe / deterjan kabı / canister → plastik.
- Paper / cardboard → kağıt.
- Trash / miscellaneous trash / biological / food organics / vegetation → diğer adayı; alt etiket korunur.
- Clothes / shoes / textile trash → kapsam incelemesi. Boyutları ve kullanım senaryosu doğrulanmadan eğitim adayı yapılmaz.
- Battery → kapsam dışı örnek; otomatik olarak diğer sınıfına katılmaz.

WaRP'teki farklı plastik şişe ve cam alt sınıfları resmi taksonomiye göre birleştirilir. Son görüntü etiketleri örneklemle elle kontrol edilmeden kesin doğru sayılmaz.

## Tekrar ve eski değerlendirme setini koruma

1. Bozuk/açılamayan görüntüler ayrı raporlanır; düşük çözünürlüklüler incelemeye ayrılır.
2. Çözülmüş RGB eşitliği ve 64 bit pHash uzaklığı ≤3 ile aynı/benzer görsel grupları oluşturulur. Algoritma her tekrarı bulamayabilir veya farklı görüntüleri birleştirebilir.
3. Mevcut TrashNet görüntülerine benzeyen yeniler `baseline_overlap` olarak ayrılır; mevcut test/doğrulama görüntülerinin başka kaynak kopyaları eğitime eklenmez.
4. Aynı görsel grubu farklı malzeme etiketi taşıyorsa `label_conflict_review` olur.
5. WaRP'te aynı kareden kırpılan nesneler `split_group` ile bir arada tutulur. Kaynağın test grubundaki örnekler ve ilişkili kırpımlar eğitim havuzundan ayrılır.
6. Araştırma hakkı/kapsamı inceleme isteyen kaynaklar ayrı CSV'de tutulur. Genel eğitim havuzuna sessizce katılmaz.

Yeni havuzdaki `unassigned` örneklerin eğitim/doğrulama ayrımı sonraki eğitimde **split_group** üzerinden yapılmalıdır. Dosya bazında rastgele ayırmak tekrar sızıntısına yol açabilir.

## Yeniden üretim

```powershell
python ml/collect_sources.py
python ml/build_data_pool.py
```

İlk komut resmi kaynaklardan sürümü sabitlenmiş arşivleri indirir; mevcut tamamlanmış arşivleri tekrar indirmez. İkinci komut kaynakları ve tekrarları işler. Sonuçlar `ml/data_pool` altında CSV ve JSON dosyalarıdır. İndirme için ağ bağlantısı gerekir.
