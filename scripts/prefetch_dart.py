from pathlib import Path
import requests, json, base64, zipfile
from urllib.parse import quote
from scripts.download_build_packages import download,ROOT
sdk=ROOT/'data/flutter_sdk_sparse'
engine=(sdk/'bin/cache/engine.stamp').read_text().strip()
object_name=f'flutter/{engine}/dart-sdk-windows-x64.zip'
response=requests.get('https://storage.googleapis.com/storage/v1/b/flutter_infra_release/o/'+quote(object_name,safe=''),timeout=30)
response.raise_for_status();metadata=response.json()
spec={'name':'dart-sdk-windows-x64.zip','size':int(metadata['size']),
      'download_url':'https://storage.googleapis.com/flutter_infra_release/'+object_name,
      'checksum':{'md5':base64.b64decode(metadata['md5Hash']).hex()}}
target=download(spec)
cache=sdk/'bin/cache'
with zipfile.ZipFile(target) as archive:
    for member in archive.infolist():
        dest=(cache/member.filename).resolve()
        if not dest.is_relative_to(cache.resolve()): raise ValueError('Unsafe archive path')
    archive.extractall(cache)
(cache/'engine-dart-sdk.stamp').write_text(engine,encoding='utf-8')
(ROOT/'data/dart_download_provenance.json').write_text(json.dumps({'engine':engine,'source':spec['download_url'],
      'provider_md5':spec['checksum']['md5'],'size':spec['size']},indent=2),encoding='utf-8')
print('Dart SDK extracted and provider checksum verified',flush=True)
