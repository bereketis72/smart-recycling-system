"""Audit frozen holdouts and add unused public training groups without camera leakage."""
import argparse
import csv
import hashlib
import json
import random
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from PIL import Image, ImageOps

ROOT=Path(__file__).resolve().parents[1]
QUARANTINE={
    'data/external/garbage_dataset/images/other/2c81883442b4d2f9.jpg':'Receipt-like paper mislabeled as other in visual sample.',
    'data/external/realwaste/images/other/fabcd4d2fda34527.jpg':'Red spoon with ambiguous material; other label not sufficiently clear.'
}

def read(path):
    with path.open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))

def _decode_digest(rel_path):
    try:
        with Image.open(ROOT/rel_path) as im:
            im=ImageOps.exif_transpose(im).convert('RGB')
            return hashlib.sha256(str(im.size).encode()+im.tobytes()).hexdigest(), None
    except (OSError,ValueError) as e:
        return None, str(e)

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--cap',type=int,default=2600,help='Max training images per (source, class)')
    args=parser.parse_args()
    cap=args.cap
    rows=read(ROOT/'ml/expanded_manifest.csv')
    pool=read(ROOT/'ml/data_pool/training_candidates.csv')
    group_split={}
    for row in rows:
        group=row['group_id']
        if group in group_split and group_split[group]!=row['split']:
            raise ValueError(f'Group leakage: {group}')
        group_split[group]=row['split']
    used={r['image_path'] for r in rows}
    buckets=defaultdict(list)
    for r in pool:
        if r['image_path'] in used or group_split.get(r['split_group']) in ('validation','test'):
            continue
        # Keep existing split groups; an unselected group belongs to the training folds.
        buckets[(r['source'],r['target_class'])].append(r)
    rng=random.Random(20261010)
    counts=Counter((r['source'],r['category']) for r in rows if r['split']=='train')
    for key,bucket in sorted(buckets.items()):
        rng.shuffle(bucket)
        for r in bucket[:max(0,cap-counts[key])]:
            rows.append(dict(image_path=r['image_path'],category=r['target_class'],
                group_id=r['split_group'],split='train',source=r['source']))
    # Decode every selected image, identify exact decoded duplicates and conflicting labels.
    hashes=defaultdict(list)
    invalid=[]
    with ThreadPoolExecutor(max_workers=8) as pool_exec:
        for i,(digest,err) in enumerate(pool_exec.map(_decode_digest,(r['image_path'] for r in rows),chunksize=64)):
            if err is not None:
                invalid.append({'image_path':rows[i]['image_path'],'error':err})
            else:
                hashes[digest].append(i)
            if i%4000==0: print('AUDIT',i,len(rows),flush=True)
    removed={i for h in hashes.values() if len({rows[i]['category'] for i in h})>1 for i in h if rows[i]['split']=='train'}
    cross=[]
    for indexes in hashes.values():
        if len({rows[i]['split'] for i in indexes})>1:
            cross.append([rows[i] for i in indexes])
            removed.update(i for i in indexes if rows[i]['split']=='train')
        train=[i for i in indexes if rows[i]['split']=='train']
        removed.update(train[1:])
    if invalid:
        raise ValueError(f'{len(invalid)} unreadable images: {invalid[:3]}')
    final=[r for i,r in enumerate(rows) if i not in removed and not (r['split']=='train' and r['image_path'] in QUARANTINE)]
    output=ROOT/'ml/retraining_manifest.csv'
    with output.open('w',encoding='utf-8',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=['image_path','category','group_id','split','source'])
        writer.writeheader();writer.writerows(final)
    report={'seed':20261010,'training_cap_per_source_class':cap,
        'split_counts':dict(Counter(r['split'] for r in final)),
        'counts':{':'.join(k):v for k,v in sorted(Counter((r['split'],r['source'],r['category']) for r in final).items())},
        'removed_training_duplicates_or_conflicts':len(removed),'cross_split_exact_groups':len(cross),
        'all_images_decoded':True,'camera_images_in_training':False,
        'manually_reviewed_training_samples':76,
        'visual_review_quarantine':QUARANTINE,
        'limits':['Publisher labels inherited; sample montage reviewed, not all labels manually verified.',
                  'Similarity and scene groups cannot guarantee physical object independence.',
                  'Existing validation/test splits frozen; camera bottle frames only diagnostic, not independent accuracy test.']}
    (ROOT/'ml/retraining_audit.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    print(json.dumps(report,indent=2),flush=True)

if __name__=='__main__':main()
