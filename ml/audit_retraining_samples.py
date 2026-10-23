"""Create reproducible training-only label review sheets; do not alter labels."""
import csv,json,random
from collections import defaultdict
from PIL import Image,ImageOps,ImageDraw
from .train import ROOT

def main():
    with (ROOT/'ml/retraining_manifest.csv').open(encoding='utf-8') as f:
        rows=[r for r in csv.DictReader(f) if r['split']=='train']
    buckets=defaultdict(list)
    for r in rows:buckets[(r['source'],r['category'])].append(r)
    groups=sorted(buckets.items());rng=random.Random(20261010);selected=[]
    for page in range(2):
        subset=groups[page*10:(page+1)*10]
        sheet=Image.new('RGB',(1000,len(subset)*170),'white');draw=ImageDraw.Draw(sheet)
        for line,((source,category),bucket) in enumerate(subset):
            for col,r in enumerate(rng.sample(bucket,min(4,len(bucket)))):
                with Image.open(ROOT/r['image_path']) as im:
                    tile=ImageOps.contain(ImageOps.exif_transpose(im).convert('RGB'),(240,140))
                    sheet.paste(tile,(col*250,line*170+25))
                draw.text((col*250+3,line*170+4),source+' / '+category,fill='black')
                selected.append(r)
        sheet.save(ROOT/f'ml/retraining_label_audit_{page+1}.jpg')
    (ROOT/'ml/retraining_label_audit_images.json').write_text(json.dumps(selected,indent=2),encoding='utf-8')
    print('Review images:',len(selected))

if __name__=='__main__':main()
