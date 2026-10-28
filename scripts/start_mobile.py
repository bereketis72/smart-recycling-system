"""Serve the Flutter phone interface and API from the same local origin."""
import argparse
import json
import os
import socket
import ipaddress
from pathlib import Path

import uvicorn
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse
from backend.app import configured_app
from scripts.service_identity import identity

ROOT = Path(__file__).resolve().parents[1]


def configure_storage(storage):
    """Local SQLite launch must not inherit a real database connection."""
    if storage == 'sqlite':
        os.environ.pop('BTU_SQLSERVER_CONNECTION', None)
        os.environ['BTU_MODE'] = 'demo'
    else:
        config = ROOT / 'data/mssql_dev_config.json'
        if config.exists() and not os.getenv('BTU_SQLSERVER_CONNECTION'):
            os.environ['BTU_SQLSERVER_CONNECTION'] = json.loads(config.read_text(encoding='utf-8'))['connection_string']
        if not os.getenv('BTU_SQLSERVER_CONNECTION'):
            raise SystemExit('MSSQL bağlantısı yapılandırılmadı; docs/KURULUM.md dosyasını izle.')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--host', default='127.0.0.1')
    parser.add_argument('--port', type=int, default=8768)
    parser.add_argument('--storage', choices=('sqlite','mssql'), default='sqlite')
    args = parser.parse_args()
    build = ROOT / 'mobile/build/web'
    if not (build / 'index.html').is_file():
        raise SystemExit('Önce mobile klasöründe flutter build web --base-href /mobile/ çalıştırın.')
    configure_storage(args.storage)
    loopback = args.host == 'localhost' or ipaddress.ip_address(args.host).is_loopback
    if not loopback:
        phone_key = os.getenv('BTU_PHONE_KEY', '')
        if len(phone_key) < 32 or phone_key == 'local-demo-key':
            raise SystemExit('Yerel ağ erişimi için en az 32 karakterlik ayrı BTU_PHONE_KEY gerekli.')
        device = os.getenv('BTU_PHONE_DEVICE', 'btu-simulator')
        os.environ['BTU_DEVICE_KEYS'] = json.dumps({device: phone_key})
    app = configured_app()
    for route in app.routes:
        if getattr(route, 'path', None) == '/health':
            app.routes.remove(route)
            break
    @app.get('/health')
    def health():
        return {**identity('btu-mobile'), 'status': 'ok', 'storage': args.storage,
                'mode': os.getenv('BTU_MODE', 'demo')}
    @app.middleware('http')
    async def read_only_phone(request, call_next):
        if request.method not in ('GET', 'HEAD'):
            return JSONResponse({'detail': 'Telefon takip sunucusu yalnız okuma sağlar'}, status_code=405)
        return await call_next(request)
    app.mount('/mobile', StaticFiles(directory=build, html=True), name='mobile')
    print(f'BTU telefon arayüzü: http://127.0.0.1:{args.port}/mobile/', flush=True)
    if args.host == '0.0.0.0':
        for address in sorted(set(socket.gethostbyname_ex(socket.gethostname())[2])):
            if not address.startswith('127.'):
                print(f'Aynı ağdaki iPhone için: http://{address}:{args.port}/mobile/', flush=True)
    uvicorn.run(app, host=args.host, port=args.port)


if __name__ == '__main__':
    main()
