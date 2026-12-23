"""Inventory and download a CC BY 4.0 waste dataset; never execute dataset code."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import requests

ROOT=Path(__file__).resolve().parents[1]
FOLDER=ROOT/'data/external/recyclable_alves'
PAGE='https://data.mendeley.com/datasets/h5pxbsdz4m/1'
BASE='https://data.mendeley.com/public-api/datasets/h5pxbsdz4m'


def inventory():
    folders=requests.get(BASE+'/folders/1',timeout=30)
    folders.raise_for_status()
    folders=folders.json()
    def list_folder(d):
        r=requests.get(BASE+'/files',params={'folder_id':d['id'],'version':1,'$start':0,'$limit':1000},
                       headers={'Accept':'application/vnd.mendeley-public-dataset.1+json'},timeout=30)
        r.raise_for_status()
        return [{**x,'folder_label':d['name'],'scene':d['parent_id']} for x in r.json()]
    cats=[d for d in folders if d['name'] in ('Plastic','Glass','Metal','Paper','Cardboard')]
    with ThreadPoolExecutor(4) as pool:
        files=[x for group in pool.map(list_folder,cats) for x in group]
    (FOLDER/'file_inventory.json').write_text(json.dumps(files,indent=2),encoding='utf8')
    return files


def fetch(item):
    dest=FOLDER/'images'/item['folder_label'].lower()/(item['id']+'.jpg')
    dest.parent.mkdir(parents=True,exist_ok=True)
    expected=item['content_details']['sha256_hash']
    if not dest.exists():
        r=requests.get(item['content_details']['download_url'],timeout=90)
        r.raise_for_status()
        if hashlib.sha256(r.content).hexdigest()!=expected:raise ValueError('Download checksum mismatch')
        partial=dest.with_suffix('.partial')
        partial.write_bytes(r.content);partial.replace(dest)
    if hashlib.sha256(dest.read_bytes()).hexdigest()!=expected:raise ValueError('Existing download mismatch')
    return {'image_path':dest.relative_to(ROOT).as_posix(),'publisher_label':item['folder_label'],
            'publisher_filename':item['filename'],'scene':item['scene'],'sha256':expected}


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--per-folder',type=int,default=3)
    args=parser.parse_args()
    FOLDER.mkdir(parents=True,exist_ok=True)
    files=inventory()
    selected=[]
    counts={}
    for row in files:
        key=(row['folder_id'],row['folder_label'])
        if counts.get(key,0)<args.per_folder:
            selected.append(row);counts[key]=counts.get(key,0)+1
    with ThreadPoolExecutor(6) as pool:downloaded=list(pool.map(fetch,selected))
    (FOLDER/'downloaded_samples.json').write_text(json.dumps(downloaded,indent=2),encoding='utf8')
    provenance={'page':PAGE,'doi':'10.17632/h5pxbsdz4m.1','author':'João Alves','license':'CC BY 4.0',
                'inventory_count':len(files),'downloaded_count':len(downloaded),
                'inventory_bytes':sum(x['size'] for x in files),'review_status':'not_yet_approved_for_training'}
    (FOLDER/'provenance.json').write_text(json.dumps(provenance,ensure_ascii=False,indent=2),encoding='utf8')
    print(json.dumps(provenance,ensure_ascii=True),flush=True)


if __name__=='__main__':main()
