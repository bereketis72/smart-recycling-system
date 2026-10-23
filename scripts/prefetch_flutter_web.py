"""Cache the official web SDK with its Google Storage MD5 verification."""
import base64
import json
import shutil
import zipfile
from urllib.parse import quote

import requests
from scripts.download_build_packages import download, ROOT

sdk = ROOT / 'data/flutter_sdk_sparse'
engine = (sdk / 'bin/cache/engine.stamp').read_text().strip()
object_name = f'flutter/{engine}/flutter-web-sdk.zip'
response = requests.get('https://storage.googleapis.com/storage/v1/b/flutter_infra_release/o/'
                        + quote(object_name, safe=''), timeout=30)
response.raise_for_status()
metadata = response.json()
spec = {'name': 'flutter-web-sdk.zip', 'size': int(metadata['size']),
        'download_url': 'https://storage.googleapis.com/flutter_infra_release/' + object_name,
        'checksum': {'md5': base64.b64decode(metadata['md5Hash']).hex()}}
target = download(spec)
cached = sdk / 'bin/cache/downloads/storage.googleapis.com/flutter_infra_release' / object_name
cached.parent.mkdir(parents=True, exist_ok=True)
shutil.copy2(target, cached)
destination = (sdk / 'bin/cache/flutter_web_sdk').resolve()
with zipfile.ZipFile(target) as archive:
    for member in archive.infolist():
        if not (destination / member.filename).resolve().is_relative_to(destination):
            raise RuntimeError('Unsafe web SDK archive path')
    archive.extractall(destination)
(sdk / 'bin/cache/flutter_web_sdk.stamp').write_text(engine, encoding='utf-8')
(ROOT / 'data/flutter_web_download_provenance.json').write_text(json.dumps(spec, indent=2), encoding='utf-8')
print('Web SDK extracted and provider checksum verified', flush=True)
