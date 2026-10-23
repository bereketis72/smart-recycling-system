"""Fetch the selected PlatformIO upload tool with checksum verification."""
import json
from scripts.download_build_packages import download, ROOT

for entry in (ROOT / 'data/platformio/.cache/http').iterdir():
    try:
        metadata = json.loads(entry.read_text())
    except (ValueError, UnicodeError):
        continue
    if isinstance(metadata, dict) and metadata.get('name') == 'tool-esptoolpy':
        version = next(v for v in metadata['versions'] if v['name'].startswith('2.40900.'))
        print(download(version['files'][0]), flush=True)
        break
else:
    raise RuntimeError('PlatformIO esptool metadata not found')
