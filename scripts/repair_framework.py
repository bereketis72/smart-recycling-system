"""Restore missing files from the SHA256-verified official framework archive."""
from pathlib import Path
import hashlib
import shutil
import tarfile

ROOT = Path(__file__).resolve().parents[1]
archive = ROOT / 'data/downloads/framework-arduinoespressif32-3.20017.241212+sha.dcc1105b.tar.gz'
expected = '7dbcfb86f9dfd5ecf6c881ed8226239d9ef63f27e1e1a2ddd87a87762e2ffbc9'
if hashlib.sha256(archive.read_bytes()).hexdigest() != expected:
    raise RuntimeError('Framework checksum mismatch')
destination = (ROOT / 'data/platformio/packages/framework-arduinoespressif32').resolve()
restored = 0
with tarfile.open(archive) as bundle:
    for member in bundle:
        if not member.isfile():
            continue
        target = (destination / member.name).resolve()
        if not target.is_relative_to(destination):
            raise RuntimeError('Unsafe archive member')
        if target.is_file() and target.stat().st_size == member.size:
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        with bundle.extractfile(member) as source, target.open('wb') as output:
            shutil.copyfileobj(source, output)
        restored += 1
print(f'Restored {restored} missing/incomplete framework files')
