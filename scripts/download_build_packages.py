"""Verified ranged package downloads to avoid stalled long-lived transfers."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed
import requests, json, hashlib, time, threading

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'data/downloads';OUT.mkdir(exist_ok=True)

def download(spec):
    target=OUT/spec['name']
    algorithm='sha256' if 'sha256' in spec['checksum'] else 'md5'
    expected=spec['checksum'][algorithm]
    if target.exists() and hashlib.new(algorithm,target.read_bytes()).hexdigest()==expected:
        return target
    parts=OUT/(spec['name']+'.parts');parts.mkdir(exist_ok=True)
    size=spec['size'];block=256*1024
    local=threading.local()
    download_url=spec['download_url']
    for cache_entry in (ROOT/'data/platformio/.cache/http').iterdir():
        try: redirect=json.loads(cache_entry.read_text())
        except Exception: continue
        if isinstance(redirect,dict) and redirect.get('Location','').endswith('/'+spec['name']):
            download_url=redirect['Location'];break
    if spec['name'].startswith('framework-arduinoespressif32') and (ROOT/'data/framework_transfer_override.json').exists():
        download_url=json.loads((ROOT/'data/framework_transfer_override.json').read_text())['url']
    def fetch(start):
        end=min(size-1,start+block-1);part=parts/str(start)
        if part.exists() and part.stat().st_size==end-start+1: return part
        for attempt in range(4):
            try:
                if not hasattr(local,'session'): local.session=requests.Session()
                with local.session.get(download_url,headers={'Range':f'bytes={start}-{end}','Accept-Encoding':'identity'},timeout=(10,30)) as response:
                    if response.status_code!=206 or not response.headers.get('Content-Range','').startswith(f'bytes {start}-{end}/'):
                        raise ValueError('Server did not honor the requested byte range')
                    body=response.content
                    if len(body)!=end-start+1: raise ValueError('Truncated range')
                    part.write_bytes(body);return part
            except Exception:
                if attempt==3: raise
                time.sleep(attempt+1)
    starts=list(range(0,size,block))
    with ThreadPoolExecutor(max_workers=24) as pool:
        futures=[pool.submit(fetch,start) for start in starts]
        for count,future in enumerate(as_completed(futures),1):
            future.result()
            if count%20==0 or count==len(starts): print(spec['name'],count,'/',len(starts),flush=True)
    temp=target.with_suffix(target.suffix+'.partial')
    digest=hashlib.new(algorithm)
    with temp.open('wb') as output:
        for start in starts:
            chunk=(parts/str(start)).read_bytes();output.write(chunk);digest.update(chunk)
    if digest.hexdigest()!=expected: raise ValueError('Package checksum mismatch')
    temp.replace(target)
    print('VERIFIED',target.name,flush=True)
    return target

def main():
    specs=[]
    for path in (ROOT/'data/platformio/.cache/http').iterdir():
        try: data=json.loads(path.read_text())
        except Exception: continue
        if isinstance(data,dict) and data.get('name')=='toolchain-xtensa-esp32':
            version=next(v for v in data['versions'] if v['name']=='8.4.0+2021r2-patch5')
            specs.append(next(f for f in version['files'] if 'windows_amd64' in f['name']))
    response=requests.get('https://pypi.org/pypi/ziglang/0.13.0/json',timeout=20);response.raise_for_status()
    wheel=next(f for f in response.json()['urls'] if f['filename'].endswith('win_amd64.whl'))
    specs.append({'name':wheel['filename'],'size':wheel['size'],'download_url':wheel['url'],'checksum':wheel['digests']})
    (OUT/'package_specs.json').write_text(json.dumps(specs,indent=2),encoding='utf-8')
    for spec in specs:
        target=download(spec)
        if spec['name'].startswith('toolchain'):
            cache=ROOT/'data/platformio/.cache/downloads'
            name=hashlib.sha1((spec['download_url']+spec['checksum']['sha256']).encode()).hexdigest()
            import shutil
            shutil.copy2(target,cache/name)
            print('PlatformIO cache populated',name,flush=True)

if __name__=='__main__': main()
