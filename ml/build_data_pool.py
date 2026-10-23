"""Inventory and deduplicate research images without changing the trained model/splits."""
from pathlib import Path
from collections import Counter, defaultdict
import csv
import hashlib
import io
import json
import zipfile
import argparse
import time
import numpy as np
from PIL import Image, ImageOps, UnidentifiedImageError
from scipy.fft import dctn

ROOT=Path(__file__).resolve().parents[1]
EXTERNAL=ROOT/'data'/'external'
OUTPUT=ROOT/'ml'/'data_pool'
TARGETS={'glass':'glass','brown-glass':'glass','green-glass':'glass','white-glass':'glass',
         'metal':'metal','plastic':'plastic','paper':'paper','cardboard':'paper',
         'trash':'other','miscellaneous trash':'other','food organics':'other',
         'biological':'other','vegetation':'other','textile trash':'other','clothes':'other','shoes':'other',
         'battery':'out_of_scope'}
REVIEW={'textile trash','clothes','shoes'}


class BKTree:
    def __init__(self):
        self.root=None

    def add(self,key,index):
        if self.root is None:
            self.root=(key,[index],{});return
        node=self.root
        while True:
            distance=(key^node[0]).bit_count()
            if distance==0:
                node[1].append(index);return
            if distance not in node[2]:
                node[2][distance]=(key,[index],{});return
            node=node[2][distance]

    def search(self,key,radius=3):
        if self.root is None:
            return []
        found=[];stack=[self.root]
        while stack:
            node=stack.pop();distance=(key^node[0]).bit_count()
            if distance<=radius:
                found.extend(node[1])
            stack.extend(child for edge,child in node[2].items() if distance-radius<=edge<=distance+radius)
        return found


def inspect(content):
    with Image.open(io.BytesIO(content)) as opened:
        image=ImageOps.exif_transpose(opened).convert('RGB')
        width,height=image.size
        small=np.asarray(image.convert('L').resize((32,32),Image.Resampling.BILINEAR),dtype=float)
        coefficients=dctn(small,type=2,norm='ortho')[:8,:8]
        bits=coefficients>np.median(coefficients.flatten()[1:])
        phash=int.from_bytes(np.packbits(bits.flatten()).tobytes(),'big')
        decoded=hashlib.sha256(f'{width}x{height}:'.encode()+image.tobytes()).hexdigest()
    return width,height,phash,decoded


def mapped(source,member):
    path=Path(member)
    label=path.parent.name.lower()
    scene='';split=''
    if source=='garbage_dataset' and not member.startswith('original/'):
        return None
    if source=='warp':
        if 'Warp-C/' not in member or not any(s in member for s in ('train_crops/','test_crops/')):
            return None
        split='test' if 'test_crops/' in member else 'train'
        scene=path.stem.rsplit('_',1)[0]
        if label.startswith('glass-'):
            target='glass'
        elif label.startswith('bottle-') or label.startswith('detergent') or 'canister' in member.lower():
            target='plastic'
        elif 'cardboard' in member.lower():
            target='paper'
        elif 'cans' in member.lower():
            target='metal'
        else:
            return None
    else:
        target=TARGETS.get(label)
        if target is None:
            return None
    role='out_of_scope' if target=='out_of_scope' else 'scope_review' if label in REVIEW else 'candidate'
    return label,target,role,scene,split


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--wait-for-downloads',action='store_true')
    args=parser.parse_args()
    if args.wait_for_downloads:
        deadline=time.monotonic()+1200
        names=['realwaste','warp','garbage_dataset','garbage_12']
        print('Waiting for complete official source archives...',flush=True)
        while not all((EXTERNAL/name/'provenance.json').exists() for name in names):
            if time.monotonic()>deadline:
                raise TimeoutError('Source downloads not complete; no pool written')
            time.sleep(10)
    OUTPUT.mkdir(parents=True,exist_ok=True)
    with (ROOT/'ml'/'manifest.csv').open(encoding='utf-8') as file:
        baseline=list(csv.DictReader(file))
    rows=[];hashes=[];decoded_hashes=[];errors=[];source_counts={};skipped={}
    for original in baseline:
        path=ROOT/original['image_path'];content=path.read_bytes()
        width,height,phash,decoded=inspect(content)
        rows.append({'source':'trashnet','image_path':original['image_path'],
            'original_label':original['original_class'],'target_class':original['category'],
            'role':'baseline','status':'existing_split','group_id':'','split_group':'','related_to':'',
            'sha256':hashlib.sha256(content).hexdigest(),'perceptual_hash':f'{phash:016x}',
            'width':width,'height':height,'license':'MIT','usage':'research-and-training',
            'original_split':original['split'],'suggested_split':original['split'],'scene_id':''})
        hashes.append(phash);decoded_hashes.append(decoded)
    for source in ['realwaste','warp','garbage_dataset','garbage_12']:
        folder=EXTERNAL/source;archive=folder/'archive.zip'
        if not archive.exists():
            skipped[source]='archive missing';continue
        provenance=json.loads((folder/'provenance.json').read_text(encoding='utf-8'))
        cache=folder/'inspection_cache.json'
        if cache.exists():
            stored=json.loads(cache.read_text(encoding='utf-8'))
            if stored.get('archive_sha256')==provenance['archive_sha256'] and stored.get('cache_version')==1:
                rows.extend(stored['rows']);hashes.extend(stored['hashes']);decoded_hashes.extend(stored['decoded_hashes'])
                errors.extend(stored['errors']);source_counts[source]=stored['counts']
                print('CACHED SOURCE',source,len(stored['rows']),flush=True)
                continue
        start_index=len(rows);error_index=len(errors)
        counts=Counter();counts['archive_files']=provenance['archive_image_files']
        with zipfile.ZipFile(archive) as bundle:
            for info in bundle.infolist():
                member=info.filename
                if not member.lower().endswith(('.jpg','.jpeg','.png','.webp')) or Path(member).name.startswith('._'):
                    continue
                mapping=mapped(source,member)
                if mapping is None:
                    counts['skipped_variant_or_nonclassification']+=1;continue
                label,target,role,scene,split=mapping
                try:
                    content=bundle.read(info)
                    width,height,phash,decoded=inspect(content)
                except (OSError,ValueError,UnidentifiedImageError) as error:
                    errors.append({'source':source,'member':member,'error':str(error)});continue
                if min(width,height)<32:
                    role='resolution_review'
                name=hashlib.sha256(member.encode()).hexdigest()[:16]+Path(member).suffix.lower()
                # Only images are written. Never extract scripts or archive-supplied paths.
                destination=folder/'images'/target/name
                destination.parent.mkdir(parents=True,exist_ok=True)
                if not destination.exists():
                    destination.write_bytes(content)
                rows.append({'source':source,'image_path':destination.relative_to(ROOT).as_posix(),
                    'original_label':label,'target_class':target,'role':role,'status':'pending','group_id':'',
                    'split_group':'','related_to':'','sha256':hashlib.sha256(content).hexdigest(),
                    'perceptual_hash':f'{phash:016x}','width':width,'height':height,
                    'license':provenance['license'],'usage':provenance['usage'],
                    'original_split':split,'suggested_split':'unassigned','scene_id':scene})
                hashes.append(phash);decoded_hashes.append(decoded);counts['selected_images']+=1
                if counts['selected_images']%2000==0:
                    print(source,'decoded',counts['selected_images'],flush=True)
        source_counts[source]=dict(counts)
        cache.write_text(json.dumps({'cache_version':1,'archive_sha256':provenance['archive_sha256'],
            'rows':rows[start_index:],'hashes':hashes[start_index:],'decoded_hashes':decoded_hashes[start_index:],
            'errors':errors[error_index:],'counts':dict(counts)}),encoding='utf-8')
        print('SOURCE',source,dict(counts),flush=True)
    parent=list(range(len(rows)))
    def find(index):
        while parent[index]!=index:
            parent[index]=parent[parent[index]];index=parent[index]
        return index
    def union(a,b):
        a,b=find(a),find(b)
        if a!=b:
            parent[max(a,b)]=min(a,b)
    tree=BKTree();exact={}
    for index,(phash,decoded) in enumerate(zip(hashes,decoded_hashes)):
        if decoded in exact:
            union(index,exact[decoded])
        else:
            exact[decoded]=index
        for previous in tree.search(phash,3):
            union(index,previous)
        tree.add(phash,index)
        if index%5000==0:
            print('DEDUP',index,'/',len(rows),flush=True)
    groups=defaultdict(list)
    for index in range(len(rows)):
        groups[find(index)].append(index)
    duplicate_records=[]
    for root,indexes in groups.items():
        old=[i for i in indexes if rows[i]['source']=='trashnet']
        targets={rows[i]['target_class'] for i in indexes}
        representative=min(indexes)
        for index in indexes:
            row=rows[index];row['group_id']=f'visual-{root:06d}'
            if row['source']=='trashnet':
                continue
            if old:
                row['status']='baseline_overlap'
                splits={rows[i]['original_split'] for i in old}
                row['suggested_split']=next(iter(splits)) if len(splits)==1 else 'split_conflict_review'
                row['related_to']=rows[old[0]]['image_path']
            elif len(targets)>1:
                row['status']='label_conflict_review'
            elif index!=representative:
                row['status']='duplicate_or_similar'
                row['related_to']=rows[representative]['image_path']
            elif row['role']!='candidate':
                row['status']=row['role']
            elif row['usage']!='research-and-training':
                row['status']='research_rights_review'
            else:
                row['status']='new_candidate'
                if row['source']=='warp' and row['original_split']=='test':
                    row['suggested_split']='external_test_reserved'
            if len(indexes)>1:
                duplicate_records.append({'image_path':row['image_path'],'group_id':row['group_id'],
                                          'status':row['status'],'related_to':row['related_to']})
    # All crops from the same source scene must remain together at a future split.
    # This is separate from visual groups: different materials in one scene are not label conflicts.
    scene_first={}
    for index,row in enumerate(rows):
        if row['scene_id']:
            key=row['source']+':'+row['scene_id']
            if key in scene_first:
                union(index,scene_first[key])
            else:
                scene_first[key]=index
    for index,row in enumerate(rows):
        row['split_group']=f'split-{find(index):06d}'
    split_groups=defaultdict(list)
    for index,row in enumerate(rows):
        split_groups[row['split_group']].append(index)
    for indexes in split_groups.values():
        old=[i for i in indexes if rows[i]['source']=='trashnet']
        has_source_test=any(rows[i]['source']=='warp' and rows[i]['original_split']=='test' for i in indexes)
        for index in indexes:
            row=rows[index]
            if row['status']!='new_candidate':
                continue
            if old:
                row['status']='scene_baseline_overlap'
                row['related_to']=rows[old[0]]['image_path']
                splits={rows[i]['original_split'] for i in old}
                row['suggested_split']=next(iter(splits)) if len(splits)==1 else 'split_conflict_review'
            elif has_source_test:
                row['suggested_split']='external_test_reserved'
    def write_csv(path,records):
        if not records:
            return
        with path.open('w',newline='',encoding='utf-8-sig') as file:
            writer=csv.DictWriter(file,fieldnames=list(records[0]));writer.writeheader();writer.writerows(records)
    write_csv(OUTPUT/'all_images.csv',rows)
    candidates=[r for r in rows if r['status']=='new_candidate']
    write_csv(OUTPUT/'new_candidates.csv',candidates)
    write_csv(OUTPUT/'training_candidates.csv',[r for r in candidates if r['suggested_split']!='external_test_reserved'])
    write_csv(OUTPUT/'review_images.csv',[r for r in rows if 'review' in r['status']])
    write_csv(OUTPUT/'duplicates.csv',duplicate_records)
    summary={'collected_classification_images':len(rows),'baseline_images':len(baseline),
        'new_candidate_images':len(candidates),'new_candidates_by_class':dict(Counter(r['target_class'] for r in candidates)),
        'reserved_source_test_images':sum(r['suggested_split']=='external_test_reserved' for r in candidates),
        'new_candidates_by_source':dict(Counter(r['source'] for r in candidates)),
        'status_counts':dict(Counter(r['status'] for r in rows)),
        'visual_group_count':len(groups),'split_group_count':len({r['split_group'] for r in rows}),
        'sources':source_counts,'skipped_sources':skipped,'invalid_images':len(errors),
        'method':'Decoded RGB duplicate + 64bit pHash Hamming <=3 (transitive); source scene groups kept together.',
        'limits':'Similarity grouping can miss repeats or merge different examples; labels need manual sampling. New splits unassigned. Existing manifest and model are unchanged.'}
    (OUTPUT/'summary.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
    (OUTPUT/'invalid_images.json').write_text(json.dumps(errors,indent=2),encoding='utf-8')
    print('SUMMARY',json.dumps(summary,indent=2),flush=True)


if __name__=='__main__':
    main()
