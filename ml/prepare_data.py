"""Download official TrashNet distribution, group similar images, write fixed splits."""
from pathlib import Path
import csv
import hashlib
import json
from collections import Counter
from datetime import datetime, timezone
import zipfile
import requests
import numpy as np
from PIL import Image
from sklearn.model_selection import StratifiedGroupKFold

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data' / 'trashnet'
MAPPING = {'glass':'glass', 'metal':'metal', 'plastic':'plastic', 'paper':'paper',
           'cardboard':'paper', 'trash':'other'}
REVISION = '94cd17ebfd6702bf62281d3c89f22ff649815b46'
ARCHIVE_SHA256 = 'c060e8abfe5d6de0578ca15be1ed8ad0794a865d333c3473d53d1d9ad6e38b8c'


def download(url, target):
    if target.exists():
        return
    temporary = target.with_suffix(target.suffix + '.part')
    with requests.get(url, stream=True, timeout=(20, 120)) as response:
        response.raise_for_status()
        with temporary.open('wb') as file:
            for chunk in response.iter_content(1024 * 1024):
                file.write(chunk)
    temporary.replace(target)


def main():
    DATA.mkdir(parents=True, exist_ok=True)
    revision = REVISION
    url = f'https://huggingface.co/datasets/garythung/trashnet/resolve/{revision}/dataset-resized.zip'
    archive = DATA / 'dataset-resized.zip'
    download(url, archive)
    if hashlib.sha256(archive.read_bytes()).hexdigest() != ARCHIVE_SHA256:
        raise ValueError('Archive checksum does not match pinned official dataset')
    download('https://raw.githubusercontent.com/garythung/trashnet/master/LICENSE', DATA / 'LICENSE.txt')
    raw = DATA / 'raw'
    raw.mkdir(exist_ok=True)
    with zipfile.ZipFile(archive) as bundle:
        for info in bundle.infolist():
            if info.is_dir() or not info.filename.lower().endswith(('.jpg','.jpeg','.png')):
                continue
            # Construct our own flat destination: no archive paths are executed/extracted.
            path = Path(info.filename)
            original_class = path.parent.name
            if original_class not in MAPPING or path.name.startswith('._'):
                continue
            folder = raw / original_class
            folder.mkdir(exist_ok=True)
            (folder / path.name).write_bytes(bundle.read(info))
    files = sorted(raw.glob('*/*.jpg'))
    if len(files) != 2527:
        raise ValueError(f'Unexpected dataset size: {len(files)}')
    rows, hashes, digests = [], [], []
    for file in files:
        with Image.open(file) as image:
            rgb = image.convert('RGB')
            small = np.asarray(rgb.convert('L').resize((9,8), Image.Resampling.BILINEAR))
            bits = (small[:,1:] > small[:,:-1]).flatten()
            hashes.append(int.from_bytes(np.packbits(bits).tobytes(), 'big'))
            digests.append(hashlib.sha256(rgb.tobytes()).hexdigest())
        rows.append({'image_path':file.relative_to(ROOT).as_posix(),
                     'category':MAPPING[file.parent.name], 'original_class':file.parent.name})
    parent = list(range(len(rows)))
    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i
    links = 0
    for i in range(len(rows)):
        for j in range(i):
            if digests[i] == digests[j] or (hashes[i] ^ hashes[j]).bit_count() <= 4:
                a,b = find(i), find(j)
                if a != b:
                    parent[a] = b
                    links += 1
    groups = np.array([find(i) for i in range(len(rows))])
    labels = np.array([r['category'] for r in rows])
    splitter = StratifiedGroupKFold(n_splits=7, shuffle=True, random_state=42)
    fold = np.empty(len(rows), dtype=int)
    for k, (_, indexes) in enumerate(splitter.split(np.zeros(len(rows)), labels, groups)):
        fold[indexes] = k
    for i,row in enumerate(rows):
        row['group_id'] = f'visual-{groups[i]:04d}'
        row['split'] = 'test' if fold[i] == 0 else 'validation' if fold[i] == 1 else 'train'
        row['sha256'] = hashlib.sha256((ROOT / row['image_path']).read_bytes()).hexdigest()
    manifest = ROOT / 'ml' / 'manifest.csv'
    with manifest.open('w', newline='', encoding='utf-8') as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    provenance = {
        'dataset':'TrashNet', 'authors':['Gary Thung','Mindy Yang'],
        'source':'https://github.com/garythung/trashnet', 'download_url':url,
        'revision':revision, 'downloaded_at':datetime.now(timezone.utc).isoformat(),
        'license':'MIT', 'archive_sha256':hashlib.sha256(archive.read_bytes()).hexdigest(),
        'images':len(rows), 'mapping':MAPPING,
        'split_counts':{s:dict(Counter(r['category'] for r in rows if r['split']==s))
                        for s in ['train','validation','test']},
        'similarity_group_count':len(set(groups)), 'similarity_links':links,
        'split_method':'7-fold stratified group split, fold0=test, fold1=validation, others=train; seed42',
        'group_method':'decoded RGB exact duplicate or dHash Hamming distance <=4; transitive groups',
        'limitations':'No physical object IDs. Visual grouping cannot guarantee unseen-object separation. Public-data results only.',
    }
    (ROOT / 'ml' / 'dataset_provenance.json').write_text(json.dumps(provenance, indent=2), encoding='utf-8')
    print(json.dumps(provenance, indent=2), flush=True)


if __name__ == '__main__':
    main()
