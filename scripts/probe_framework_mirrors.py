import json,time,requests
from scripts.download_build_packages import ROOT
data=None
for p in (ROOT/'data/platformio/.cache/http').iterdir():
    try: candidate=json.loads(p.read_text())
    except Exception: continue
    if isinstance(candidate,dict) and candidate.get('name')=='framework-arduinoespressif32': data=candidate;break
version=next(v for v in data['versions'] if v['name'].startswith('3.20017.'))
spec=version['files'][0];visited=[];results=[]
for index in range(3):
    r=requests.head(spec['download_url'],params={'bypass':','.join(visited)} if visited else {},allow_redirects=False,timeout=20)
    mirror=r.headers.get('X-PIO-Mirror');url=r.headers.get('Location')
    if not mirror or not url or mirror in visited: break
    if r.headers.get('X-PIO-Content-SHA256')!=spec['checksum']['sha256']: raise ValueError('Mirror hash differs')
    visited.append(mirror);before=time.perf_counter()
    try:
        probe=requests.get(url,headers={'Range':'bytes=0-262143'},timeout=20)
        if probe.status_code!=206 or len(probe.content)!=262144: raise ValueError('Invalid range response')
        seconds=time.perf_counter()-before
    except Exception: seconds=999
    results.append({'mirror':mirror,'url':url,'seconds':seconds})
    print(mirror,seconds,flush=True)
best=min(results,key=lambda x:x['seconds'])
(ROOT/'data/framework_transfer_override.json').write_text(json.dumps(best,indent=2),encoding='utf-8')
print('Selected',best['mirror'],flush=True)
