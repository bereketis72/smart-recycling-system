"""Collect verified PlatformIO images and their upload metadata."""
from pathlib import Path
import hashlib
import json
import re
import shutil

ROOT = Path(__file__).resolve().parents[1]
ENVIRONMENTS = ('controller_dry', 'controller_hardware', 'camera_capture', 'camera_tinyml')


def main():
    destination = ROOT / 'firmware/releases'
    build_log = (ROOT / 'data/firmware_build_release.log').read_text(encoding='utf-8', errors='replace')
    for environment in ENVIRONMENTS:
        if not re.search(r'^' + environment + r'\s+SUCCESS\s+', build_log, re.MULTILINE):
            raise RuntimeError(f'No successful final build recorded: {environment}')
    manifest = {'platform': 'espressif32@6.12.0', 'hardware_tested': False,
                'model': json.loads((ROOT / 'firmware/include/model_provenance.json').read_text()),
                'upload_offsets': {'bootloader.bin': '0x1000', 'partitions.bin': '0x8000',
                                   'boot_app0.bin': '0xe000', 'firmware.bin': '0x10000'},
                'calibration_confirmed': False,
                'network_credentials_configured': (ROOT / 'firmware/include/secrets.h').exists(),
                'environments': {}}
    boot_app = ROOT / 'data/platformio/packages/framework-arduinoespressif32/tools/partitions/boot_app0.bin'
    if not boot_app.is_file():
        raise RuntimeError('Missing boot_app0.bin')
    # Require every output before copying any release.
    for environment in ENVIRONMENTS:
        build = ROOT / 'firmware/.pio/build' / environment
        for name in ('firmware.bin', 'bootloader.bin', 'partitions.bin', 'firmware.elf'):
            if not (build / name).is_file():
                raise RuntimeError(f'Missing build output: {environment}/{name}')
    for environment in ENVIRONMENTS:
        build = ROOT / 'firmware/.pio/build' / environment
        target = destination / environment
        target.mkdir(parents=True, exist_ok=True)
        images = {}
        for name in ('firmware.bin', 'bootloader.bin', 'partitions.bin', 'firmware.elf'):
            data = (build / name).read_bytes()
            shutil.copy2(build / name, target / name)
            images[name] = {'bytes': len(data), 'sha256': hashlib.sha256(data).hexdigest()}
        shutil.copy2(boot_app, target / 'boot_app0.bin')
        data = boot_app.read_bytes()
        images['boot_app0.bin'] = {'bytes': len(data), 'sha256': hashlib.sha256(data).hexdigest()}
        manifest['environments'][environment] = images
    destination.mkdir(parents=True, exist_ok=True)
    shutil.copy2(ROOT / 'data/firmware_build_release.log', destination / 'BUILD_LOG.txt')
    (destination / 'manifest.json').write_text(json.dumps(manifest, indent=2), encoding='utf-8')
    print(json.dumps(manifest, indent=2))


if __name__ == '__main__':
    main()
