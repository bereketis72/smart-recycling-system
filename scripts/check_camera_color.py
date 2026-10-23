"""Compare experimental filtering on existing user-labeled camera trials."""
import json
import sqlite3
from pathlib import Path
from PIL import Image
from ml.color_filter import correct_color
from ml.predict import Classifier

ROOT = Path(__file__).resolve().parents[1]
folder = ROOT / 'data/camera_trials'
out = ROOT / 'data/color_filter_check'
out.mkdir(exist_ok=True)
with sqlite3.connect(folder / 'trials.sqlite3') as c:
    rows = c.execute('SELECT id,expected FROM trials WHERE expected IS NOT NULL').fetchall()
model = Classifier()
results = []
for identifier, expected in rows:
    photo = folder / (identifier + '.jpg')
    with Image.open(photo) as image:
        corrected = correct_color(image)
        corrected.save(out / (identifier + '.png'))
    raw = model.predict(photo)
    filtered = model.predict(out / (identifier + '.png'))
    with Image.open(photo) as image:
        correct_color(image,'strong').save(out / (identifier + '.strong.png'))
    strong = model.predict(out / (identifier + '.strong.png'))
    results.append(dict(id=identifier,expected=expected,raw=raw,filtered=filtered,strong=strong))
report = dict(label_source='user_selected_unverified',count=len(results),
    raw_matches=sum(x['raw']['category']==x['expected'] for x in results),
    filtered_matches=sum(x['filtered']['category']==x['expected'] for x in results),
    strong_matches=sum(x['strong']['category']==x['expected'] for x in results),
    note='Diagnostic only: repeated objects, no independent test set; no training performed.',results=results)
(out / 'comparison.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({k:v for k,v in report.items() if k!='results'}))
