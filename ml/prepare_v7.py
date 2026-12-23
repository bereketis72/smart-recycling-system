"""Expand training only, keeping v5 validation/test groups frozen and deduplicated."""
import argparse
import csv
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
from ml.prepare_retraining import ROOT, QUARANTINE, _decode_digest, read


def expand(base, pool):
    rows=[dict(r) for r in base]
    group_split={}
    for r in rows:
        if r['group_id'] in group_split and group_split[r['group_id']]!=r['split']:
            raise ValueError('Group spans data splits')
        group_split[r['group_id']]=r['split']
    used={r['image_path'] for r in rows}
    for r in sorted(pool,key=lambda x:x['image_path']):
        path=r['image_path'];group=r['split_group']
        if path in used or path in QUARANTINE or group_split.get(group) in ('validation','test'):
            continue
        if r['target_class'] not in ('glass','metal','plastic','paper','other'):
            raise ValueError('Unexpected class')
        rows.append(dict(image_path=path,category=r['target_class'],group_id=group,split='train',source=r['source']))
        used.add(path);group_split[group]='train'
    return rows


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--extra-reviewed',type=Path)
    args=parser.parse_args()
    base=read(ROOT/'ml/retraining_manifest.csv')
    candidates=read(ROOT/'ml/data_pool/training_candidates.csv')
    if args.extra_reviewed:
        candidates+=read(args.extra_reviewed)
    rows=expand(base,candidates)
    hashes=defaultdict(list)
    with ThreadPoolExecutor(8) as pool:
        for i,(digest,error) in enumerate(pool.map(_decode_digest,(r['image_path'] for r in rows))):
            if error:raise ValueError(f'Unreadable image: {rows[i]["image_path"]}')
            hashes[digest].append(i)
    removed=set()
    for indexes in hashes.values():
        train=[i for i in indexes if rows[i]['split']=='train']
        has_holdout=any(rows[i]['split']!='train' for i in indexes)
        conflict=len({rows[i]['category'] for i in indexes})>1
        removed.update(train if has_holdout or conflict else train[1:])
    final=[r for i,r in enumerate(rows) if i not in removed]
    expected=[r for r in base if r['split']!='train']
    assert [r for r in final if r['split']!='train']==expected
    out=ROOT/'data/training_v7'
    out.mkdir(parents=True,exist_ok=True)
    with (out/'manifest.csv').open('w',encoding='utf8',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=['image_path','category','group_id','split','source'])
        writer.writeheader();writer.writerows(final)
    report={'base_counts':dict(Counter(r['split'] for r in base)),
            'counts':dict(Counter(r['split'] for r in final)),
            'by_source_class':{':'.join(k):v for k,v in sorted(Counter((r['split'],r['source'],r['category']) for r in final).items())},
            'exact_duplicate_training_removed':len(removed),'holdouts_unchanged':True,
            'camera_trials_used_for_training':False,
            'limits':['Existing similarity/scene groups retained; physical object independence is not guaranteed.',
                      'Unlabeled camera trials are not assigned material from old predictions.']}
    (out/'audit.json').write_text(json.dumps(report,indent=2),encoding='utf8')
    print(json.dumps(report,indent=2),flush=True)


if __name__=='__main__':main()
