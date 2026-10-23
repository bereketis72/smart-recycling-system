"""Integration smoke against the running real model photo server."""
import base64
import csv
import json
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
BASE='http://127.0.0.1:8766'
evaluation=json.loads((ROOT/'ml/artifacts/evaluation.json').read_text(encoding='utf-8'))
with (ROOT/evaluation.get('manifest','ml/manifest.csv')).open(encoding='utf-8') as file:
    rows=[r for r in csv.DictReader(file) if r['split']=='test']
with urlopen(BASE,timeout=10) as response:
    assert 'Fotoğraftaki atığı tanı' in response.read().decode('utf-8')
with urlopen(BASE+'/api/model',timeout=10) as response:
    metadata=json.load(response)
assert metadata['input_dtype']=='int8'
index=next(i for i,r in enumerate(rows) if r['category']=='plastic')
photo=(ROOT/rows[index]['image_path']).read_bytes()
def post(data, endpoint='/api/predict'):
    request=Request(BASE+endpoint,data=json.dumps(data).encode(),headers={'Content-Type':'application/json'})
    with urlopen(request,timeout=20) as response:
        return json.load(response)
result=post({'image_base64':base64.b64encode(photo).decode()})
expected=np.load(ROOT/'ml'/'artifacts'/'test_predictions.npz')['int8_scores'][index]
actual=np.array([result['scores'][label] for label in metadata['labels']])
assert np.allclose(expected,actual,atol=1e-6)
assert result['source']=='desktop_model_prediction'
assert result['device_validated'] is False
post({},'/api/clear')
simulation=post({'image_base64':base64.b64encode(photo).decode()},'/api/predict-simulate')['simulation']
assert simulation['source']=='model_simulation'
assert simulation['model_version']==result['model_version']
repeat=post({'image_base64':base64.b64encode(photo).decode()},'/api/predict-simulate')['simulation']
assert repeat['reason']=='input_not_clear'
post({},'/api/clear')
try:
    post({'image_base64':'not valid base64!'})
    raise AssertionError('Bad photo accepted')
except HTTPError as error:
    assert error.code==400
print('Model HTTP OK: photo inference matches exported evaluation; invalid image rejected')
print(json.dumps(result,ensure_ascii=False,indent=2))
