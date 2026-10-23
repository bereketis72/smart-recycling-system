"""Create a data collection report and representative audit contact sheet."""
from pathlib import Path
import csv
import json
from collections import Counter
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from PIL import Image

ROOT=Path(__file__).resolve().parents[1]
POOL=ROOT/'ml'/'data_pool'
summary=json.loads((POOL/'summary.json').read_text(encoding='utf-8'))
with (POOL/'all_images.csv').open(encoding='utf-8-sig') as file:
    rows=list(csv.DictReader(file))
catalog={p.parent.name:json.loads(p.read_text(encoding='utf-8')) for p in (ROOT/'data'/'external').glob('*/provenance.json')}
(ROOT/'ml'/'external_sources.json').write_text(json.dumps(catalog,indent=2),encoding='utf-8')
labels={'glass':'Cam','metal':'Metal','plastic':'Plastik','paper':'Kağıt','other':'Diğer'}
titles={'trashnet':'TrashNet (önceki)','realwaste':'RealWaste','warp':'WaRP-C',
        'garbage_dataset':'Garbage Dataset v12','garbage_12':'GC 12 sınıf'}
candidates=[r for r in rows if r['status']=='new_candidate']
lines=['# Toplanan ek görüntüler — 4 Ekim 2026','',
       f"**{summary['collected_classification_images']:,} sınıflandırma fotoğrafı** envantere alındı; "
       f"bunların {summary['baseline_images']:,} tanesi önceki TrashNet setidir. "
       'Arşivlerdeki yeniden boyutlandırılmış tekrarlar ve WaRP çok nesneli kareleri bu sayıya katılmadı.','',
       f"Kontrollerden sonra **{summary['new_candidate_images']:,} yeni görsel adayı** kaldı. "
       f"Bunların {summary['reserved_source_test_images']:,} tanesi kaynak test grubunda ayrıldı; "
       f"{summary['new_candidate_images']-summary['reserved_source_test_images']:,} tanesi sonraki eğitimin train/validation ayrımına aday. "
       'Bu sayılar otomatik inceleme sonucudur; etiketlerin insan kontrolü tamamlanmadı.','',
       '## Kaynaklar','',
       '| Kaynak | Seçilen fotoğraf | Yeni aday | Lisans / kullanım |',
       '|---|---:|---:|---|']
for source in ['realwaste','warp','garbage_dataset','garbage_12']:
    selected=sum(r['source']==source for r in rows)
    new=sum(r['source']==source for r in candidates)
    provenance=catalog.get(source,{})
    lines.append(f"| [{titles[source]}]({provenance.get('page','')}) | {selected:,} | {new:,} | {provenance.get('license','')} |")
lines+=['','## Beş sınıfa göre yeni adaylar','', '| Sınıf | Yeni görsel adayı |','|---|---:|']
for key,name in labels.items():
    lines.append(f"| {name} | {summary['new_candidates_by_class'].get(key,0):,} |")
lines+=['','## Ayrılanlar','', '| Durum | Görüntü |','|---|---:|']
descriptions={'existing_split':'Önceki sabit veri seti','baseline_overlap':'Önceki sete benzer/kopya',
              'scene_baseline_overlap':'Önceki setle ortak sahne grubu','duplicate_or_similar':'Yeni kaynaklarda tekrar/benzer',
              'label_conflict_review':'Benzer grupta çelişen etiket','scope_review':'Boyut/kullanım kapsamı incelemesi',
              'out_of_scope':'Pil / kapsam dışı','resolution_review':'Çözünürlük incelemesi',
              'research_rights_review':'Fotoğraf hakları: araştırma havuzu','new_candidate':'Yeni aday'}
for status,count in summary['status_counts'].items():
    lines.append(f"| {descriptions.get(status,status)} | {count:,} |")
lines+=['',f"Açılamayan/bozuk fotoğraf: {summary['invalid_images']}. Ayrıntı: `invalid_images.json`.",'',
       '## Dosyaları nasıl kullanacağız?','',
       '- `all_images.csv`: her fotoğrafın yolu, kaynağı, orijinal etiketi, hedef sınıfı, lisansı, hashleri ve durumu.',
       '- `new_candidates.csv`: kaynak tekrarları/çelişkileri ayrılmış yeni adaylar; kaynak testi ayrılmış örnekleri de içerir.',
       '- `training_candidates.csv`: kaynak testi ayrılanlar çıkarılmış, train/validation ayrımı henüz yapılmamış adaylar.',
       '- `review_images.csv`: etiket, kapsam, çözünürlük veya kullanım hakkı incelemesi isteyenler.',
       '- `duplicates.csv`: aynı/benzer görüntü grupları ve ilişkili önceki görüntüler.',
       '- `summary.json`: kesin sayılar ve yöntem.',
       '- `ml/external_sources.json`: resmi kaynaklar, sabit sürümler, arşiv SHA256 ve atıflar.','',
       '**Mevcut model yeniden eğitilmedi.** Önce etiket örneklemi gözden geçirilecek; sonra yeni adaylar '
       '`split_group` üzerinden ayrılıp model eğitilecek. Mevcut test/doğrulama setinin kaynak kopyaları eğitime eklenmeyecek. '
       'WaRP aynı sahne kırpımları tek grupta tutulur; kaynağın test örnekleri korunur.','',
       'Görsel benzerlik denetimi her kopyayı bulmayı veya fiziksel nesnelerin tamamen ayrılmasını garanti etmez. '
       'İnternetten toplanan görüntüler gerçek kamera/hazne kalibrasyonunun yerini tutmaz.','',
       'Kaynak araştırmasının ayrıntıları `docs/EK_VERI_KAYNAKLARI.md` içinde.','']
(POOL/'VERI_RAPORU.md').write_text('\n'.join(lines),encoding='utf-8')
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10})
sources=['realwaste','garbage_dataset','warp']
fig,axes=plt.subplots(3,5,figsize=(15,9))
for r,source in enumerate(sources):
    for c,(key,label) in enumerate(labels.items()):
        axis=axes[r,c]
        selected=next((x for x in candidates if x['source']==source and x['target_class']==key),None)
        if selected:
            with Image.open(ROOT/selected['image_path']) as photo:
                axis.imshow(photo)
        else:
            axis.text(.5,.5,'Bu kaynakta yeni aday yok',ha='center',va='center',transform=axis.transAxes)
        axis.set_title(titles[source]+' · '+label);axis.axis('off')
fig.suptitle('Yeni veri havuzundan örnekler · Her kaynak/sınıfın ilk adayı',fontsize=16)
fig.tight_layout(rect=(0,0,1,.94));fig.savefig(POOL/'source_samples.png',dpi=120);plt.close(fig)
print('Collection report and source audit sheet generated')
