from pathlib import Path
import json,hashlib,shutil
from scripts.download_build_packages import download,ROOT
cache=ROOT/'data/platformio/.cache/http'
spec=None
for p in cache.iterdir():
    try: data=json.loads(p.read_text())
    except Exception: continue
    if isinstance(data,dict) and data.get('name')=='framework-arduinoespressif32':
        version=next(v for v in data['versions'] if v['name'].startswith('3.20017.'))
        spec=version['files'][0];break
if spec is None: raise RuntimeError('Framework metadata has not been fetched')
target=download(spec)
urls=[spec['download_url']]
for p in cache.iterdir():
    try: data=json.loads(p.read_text())
    except Exception: continue
    if isinstance(data,dict) and data.get('Location','').endswith('/'+spec['name']): urls.append(data['Location'])
for url in urls:
    name=hashlib.sha1((url+spec['checksum']['sha256']).encode()).hexdigest()
    shutil.copy2(target,ROOT/'data/platformio/.cache/downloads'/name)
print('Framework cache populated and checksum verified')
