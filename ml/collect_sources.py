"""Fetch public source metadata and archives. Never executes dataset code."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed
import hashlib
import json
import time
import zipfile
import requests

ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'data'/'external'

SOURCES={
    'warp':{
        'page':'https://www.kaggle.com/datasets/parohod/warp-waste-recycling-plant-dataset',
        'metadata':'https://www.kaggle.com/api/v1/datasets/view/parohod/warp-waste-recycling-plant-dataset',
        'download':'https://www.kaggle.com/api/v1/datasets/download/parohod/warp-waste-recycling-plant-dataset?datasetVersionNumber=3',
        'version':3,'license':'CC0: Public Domain (publisher metadata)','usage':'research-and-training',
        'citation':'Yudin et al. (2024). Hierarchical waste detection with weakly supervised segmentation in images from recycling plants. EAAI 128, 107542.',
        'note':'Use Warp-C classification crops; preserve original train/test and group crop siblings by scene. Warp-D multi-object images are not single-object classification examples.'},
    'realwaste':{
        'page':'https://archive.ics.uci.edu/dataset/908/realwaste',
        'metadata':'https://archive.ics.uci.edu/api/dataset?id=908',
        'download':'https://archive.ics.uci.edu/static/public/908/realwaste.zip',
        'license':'CC BY 4.0','usage':'research-and-training',
        'citation':'Single, S., Iranmanesh, S., & Raad, R. (2023). RealWaste. DOI:10.24432/C5SS4G'},
    'garbage_dataset':{
        'page':'https://www.kaggle.com/datasets/sumn2u/garbage-classification-v2',
        'metadata':'https://www.kaggle.com/api/v1/datasets/view/sumn2u/garbage-classification-v2',
        'download':'https://www.kaggle.com/api/v1/datasets/download/sumn2u/garbage-classification-v2?datasetVersionNumber=12',
        'version':12,'license':'MIT (publisher metadata)','usage':'research-and-training',
        'citation':'Suman Kunwar. Garbage Dataset, Kaggle version 12 (2026-02-23).'},
    'garbage_12':{
        'page':'https://www.kaggle.com/datasets/mostafaabla/garbage-classification',
        'metadata':'https://www.kaggle.com/api/v1/datasets/view/mostafaabla/garbage-classification',
        'download':'https://www.kaggle.com/api/v1/datasets/download/mostafaabla/garbage-classification?datasetVersionNumber=1',
        'version':1,'license':'Open Database; image contents copyright original authors',
        'usage':'academic-research-only-review-before-sharing',
        'citation':'Mostafa Mohamed. Garbage Classification (12 classes), Kaggle version 1.',
        'note':'Publisher says web-scraped images retained by original owners and used for non-profit research. Do not treat images as CC0.'},
}


def collect(name,source):
    folder=DATA/name
    folder.mkdir(parents=True,exist_ok=True)
    metadata=requests.get(source['metadata'],timeout=40)
    metadata.raise_for_status()
    metadata=metadata.json()
    (folder/'source_metadata.json').write_text(json.dumps(metadata,indent=2),encoding='utf-8')
    if 'version' in source:
        print(name,'publisher license:',metadata.get('licenseName'),'version',source['version'],flush=True)
    archive=folder/'archive.zip'
    started=time.time()
    if not archive.exists():
        partial=folder/'archive.zip.part'
        # Restart incomplete downloads; avoid assuming a remote server supports Range.
        with requests.get(source['download'],stream=True,timeout=(30,120)) as response:
            response.raise_for_status()
            total=int(response.headers.get('Content-Length',0))
            count=0; announced=0
            with partial.open('wb') as file:
                for chunk in response.iter_content(1024*1024):
                    file.write(chunk);count+=len(chunk)
                    if count-announced>=50*1024*1024:
                        print(name,'downloaded',round(count/1024**2),'MiB',
                              '/ '+str(round(total/1024**2)) if total else '',flush=True)
                        announced=count
        if not zipfile.is_zipfile(partial):
            raise ValueError('Response is not a ZIP archive; no extraction performed')
        partial.replace(archive)
    with zipfile.ZipFile(archive) as bundle:
        images=[i for i in bundle.infolist() if i.filename.lower().endswith(('.jpg','.jpeg','.png','.webp'))
                and not Path(i.filename).name.startswith('._')]
        inventory=[{'member':i.filename,'bytes':i.file_size} for i in images]
        (folder/'archive_inventory.json').write_text(json.dumps(inventory,indent=2),encoding='utf-8')
    checksum=hashlib.sha256()
    with archive.open('rb') as file:
        for block in iter(lambda:file.read(1024*1024),b''):
            checksum.update(block)
    provenance={**source,'name':name,'downloaded_utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),
        'archive_bytes':archive.stat().st_size,'archive_sha256':checksum.hexdigest(),
        'archive_image_files':len(images),'elapsed_seconds':round(time.time()-started,1)}
    (folder/'provenance.json').write_text(json.dumps(provenance,indent=2),encoding='utf-8')
    (folder/'ATTRIBUTION.txt').write_text(source['citation']+'\n'+source['page']+'\nLicense: '+source['license']+'\nUsage: '+source['usage']+'\n'+source.get('note',''),encoding='utf-8')
    print('DONE',name,json.dumps(provenance),flush=True)
    return provenance


if __name__=='__main__':
    DATA.mkdir(parents=True,exist_ok=True)
    failures={}
    with ThreadPoolExecutor(max_workers=3) as executor:
        futures={executor.submit(collect,name,source):name for name,source in SOURCES.items()}
        for future in as_completed(futures):
            try:
                future.result()
            except Exception as error:
                name=futures[future];failures[name]=str(error)
                print('FAILED',name,str(error),flush=True)
    (DATA/'download_failures.json').write_text(json.dumps(failures,indent=2),encoding='utf-8')
    if failures:
        raise SystemExit(1)
