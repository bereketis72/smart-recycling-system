"""Freeze group holdouts and a source-balanced training subset before fitting."""
from pathlib import Path
import csv, json, random
from collections import Counter, defaultdict
from PIL import Image, ImageOps, ImageDraw
from sklearn.model_selection import StratifiedGroupKFold

ROOT = Path(__file__).resolve().parents[1]

def main():
    rng = random.Random(42)
    with (ROOT/'ml/data_pool/training_candidates.csv').open(encoding='utf-8-sig') as f:
        rows = list(csv.DictReader(f))
    strata = [r['source'] + ':' + r['target_class'] for r in rows]
    groups = [r['split_group'] for r in rows]
    folds = list(StratifiedGroupKFold(7, shuffle=True, random_state=42).split(rows, strata, groups))
    test = set(folds[0][1]); val = set(folds[1][1])
    buckets = defaultdict(list)
    for i, r in enumerate(rows):
        r['split'] = 'test' if i in test else 'validation' if i in val else 'train'
        buckets[(r['split'], r['source'], r['target_class'])].append(r)
    selected = []
    for (split, source, category), bucket in sorted(buckets.items()):
        rng.shuffle(bucket)
        # Limit dominant source/class combinations only in training. Holdouts remain complete.
        selected.extend(bucket[:500] if split == 'train' else bucket)
    with (ROOT/'ml/manifest.csv').open(encoding='utf-8') as f:
        old = list(csv.DictReader(f))
    output = [dict(image_path=r['image_path'], category=r['category'], group_id='baseline:'+r['group_id'],
                   split=r['split'], source='trashnet') for r in old]
    output += [dict(image_path=r['image_path'], category=r['target_class'], group_id=r['split_group'],
                    split=r['split'], source=r['source']) for r in selected]
    with (ROOT/'ml/expanded_manifest.csv').open('w',newline='',encoding='utf-8') as f:
        writer=csv.DictWriter(f,fieldnames=['image_path','category','group_id','split','source'])
        writer.writeheader(); writer.writerows(output)
    counts=Counter((r['split'],r['source'],r['category']) for r in output)
    report={'seed':42,'training_cap_per_source_class':500,'counts':{':'.join(k):v for k,v in sorted(counts.items())},
            'limitations':['Visual groups do not establish physical object identity.',
                           'Source labels are inherited; sample review is not exhaustive.',
                           'Warp publisher test images remain excluded from this manifest.']}
    (ROOT/'ml/data_pool/expanded_split.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    # Fixed random sample contact sheet: all source/class pairs, three images each.
    audit = Image.new('RGB',(900, len(set(r['source'] for r in selected))*5*145),'white')
    draw=ImageDraw.Draw(audit); samples=[]
    for line, ((source,category), bucket) in enumerate(sorted(
            {(s,c):[r for r in selected if r['source']==s and r['target_class']==c]
             for s,c in set((r['source'],r['target_class']) for r in selected)}.items())):
        for col,r in enumerate(rng.sample(bucket,min(3,len(bucket)))):
            with Image.open(ROOT/r['image_path']) as im:
                im=ImageOps.contain(ImageOps.exif_transpose(im).convert('RGB'),(220,115))
                audit.paste(im,(col*300,line*145+25))
            draw.text((col*300,line*145),f'{source} / {category}',fill='black')
            samples.append(r['image_path'])
    audit.save(ROOT/'ml/data_pool/label_audit.jpg')
    (ROOT/'ml/data_pool/label_audit_images.json').write_text(json.dumps(samples,indent=2),encoding='utf-8')
    print(json.dumps({'counts':dict(Counter(r['split'] for r in output)),'images':len(output)}))

if __name__=='__main__': main()
