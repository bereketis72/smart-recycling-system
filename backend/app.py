import os, json, hmac
from pathlib import Path
from datetime import datetime, timezone
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, Header, Query
from fastapi.responses import FileResponse
from .models import Event, Telemetry
from .store import Store, Conflict
from .status import bin_status,MAX_AGE_SECONDS

ROOT=Path(__file__).resolve().parents[1]
CATEGORIES=('glass','metal','plastic','paper','other')

def create_app(path=None,keys=None,connection_string=None,demo=True):
    path=path or ROOT/'data/backend.sqlite3'
    if not connection_string: Path(path).parent.mkdir(parents=True,exist_ok=True)
    keys=keys or {'btu-simulator':'local-demo-key'}
    store=Store(path,connection_string)

    @asynccontextmanager
    async def lifespan(app):
        yield
        store.close()

    app=FastAPI(title='BTU cihaz API',version='1.0',lifespan=lifespan)
    app.state.store=store

    def authorize(device,key):
        expected=keys.get(device)
        if not expected or not key or not hmac.compare_digest(expected,key):
            raise HTTPException(401,'Cihaz anahtarı geçersiz')

    def save(kind,record,key):
        authorize(record.device_id,key)
        if demo and record.source!='simulation': raise HTTPException(403,'Demo yalnız simülasyon kayıtlarını kabul eder')
        try: created=store.add(kind,record)
        except Conflict as error: raise HTTPException(409,str(error))
        return {'created':created,'duplicate':not created}

    @app.get('/')
    def dashboard(): return FileResponse(ROOT/'web/dashboard.html')

    @app.get('/health')
    def health(): return {'status':'ok','storage':'mssql' if store.mssql else 'sqlite','mode':'demo' if demo else 'device'}

    @app.get('/monitor-state.js')
    def monitor_state(): return FileResponse(ROOT/'web/monitor_state.js',media_type='text/javascript')

    @app.post('/api/v1/events')
    def event(record:Event,x_device_key:str|None=Header(default=None)):
        return save('events',record,x_device_key)

    @app.post('/api/v1/telemetry')
    def telemetry(record:Telemetry,x_device_key:str|None=Header(default=None)):
        return save('telemetry',record,x_device_key)

    @app.get('/api/v1/devices/{device}/events')
    def events(device:str,limit:int=Query(50,ge=1,le=100),offset:int=Query(0,ge=0),x_device_key:str|None=Header(default=None)):
        authorize(device,x_device_key)
        items=store.list('events',device,limit,offset)
        return {'items':items,'next_offset':offset+len(items) if len(items)==limit else None}

    @app.get('/api/v1/devices/{device}/status')
    def status(device:str,x_device_key:str|None=Header(default=None)):
        authorize(device,x_device_key)
        latest={r['category']:r for r in store.latest_bins(device)}
        last_event=store.list('events',device,1)
        now=datetime.now(timezone.utc)
        bins=[bin_status(category,latest.get(category),now) for category in CATEGORIES]
        received=[r['received_at'] for r in latest.values()]+[r['received_at'] for r in last_event]
        last_seen=max(received) if received else None
        seen_age=(now-datetime.fromisoformat(last_seen)).total_seconds() if last_seen else None
        online=seen_age is not None and 0<=seen_age<=MAX_AGE_SECONDS
        return {'device_id':device,'online':online,'last_seen':last_seen,'bins':bins,'last_event':last_event[0] if last_event else None,
                'mode':'demo' if demo else 'device','full_threshold':90,
                'server_time':now.isoformat(),
                'valid_for_ms':max(0,int((MAX_AGE_SECONDS-seen_age)*1000)) if online else 0}
    return app

def configured_app():
    mode=os.getenv('BTU_MODE','demo')
    if mode not in ('demo','device'): raise ValueError('BTU_MODE must be demo or device')
    raw=os.getenv('BTU_DEVICE_KEYS')
    if mode=='device' and not raw: raise ValueError('Device mode requires BTU_DEVICE_KEYS')
    keys=json.loads(raw) if raw else None
    if keys is not None and (not isinstance(keys,dict) or not keys or any(not isinstance(k,str) or not isinstance(v,str) or len(v)<16 for k,v in keys.items())):
        raise ValueError('Device keys must be nonempty strings of at least 16 characters')
    return create_app(keys=keys,connection_string=os.getenv('BTU_SQLSERVER_CONNECTION'),demo=mode=='demo')
