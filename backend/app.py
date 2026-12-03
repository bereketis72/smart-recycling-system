import os, json, hmac, csv, io
from uuid import uuid4
from typing import Literal
from pathlib import Path
from datetime import datetime, timezone
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, Header, Query
from fastapi.responses import FileResponse, Response
from .models import Event, Telemetry, DemoScenario, Category
from .store import Store, Conflict
from .status import bin_status,MAX_AGE_SECONDS

ROOT=Path(__file__).resolve().parents[1]
CATEGORIES=('glass','metal','plastic','paper','other')

def create_app(path=None,keys=None,connection_string=None,demo=True):
    path=path or ROOT/'data/backend.sqlite3'
    if not connection_string: Path(path).parent.mkdir(parents=True,exist_ok=True)
    keys=keys or {'btu-simulator':'local-demo-key','btu-presentation':'local-presentation-demo'}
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

    @app.get('/dashboard.js')
    def dashboard_script(): return FileResponse(ROOT/'web/dashboard.js',media_type='text/javascript')

    @app.get('/dashboard.css')
    def dashboard_style(): return FileResponse(ROOT/'web/dashboard.css',media_type='text/css')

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
    def events(device:str,limit:int=Query(50,ge=1,le=100),offset:int=Query(0,ge=0),
               category:Category|None=None,result:Literal['sorted','blocked','error']|None=None,
               source:Literal['simulation','hardware']|None=None,x_device_key:str|None=Header(default=None)):
        authorize(device,x_device_key)
        items,total=store.query_events(device,limit,offset,category,result,source)
        return {'items':items,'total':total,'next_offset':offset+len(items) if offset+len(items)<total else None}

    @app.get('/api/v1/devices/{device}/summary')
    def summary(device:str,x_device_key:str|None=Header(default=None)):
        authorize(device,x_device_key)
        return dict(store.event_summary(device),mode='demo' if demo else 'device')

    @app.get('/api/v1/devices/{device}/events.csv')
    def export_events(device:str,category:Category|None=None,result:Literal['sorted','blocked','error']|None=None,
                      source:Literal['simulation','hardware']|None=None,x_device_key:str|None=Header(default=None)):
        authorize(device,x_device_key)
        items,total=store.query_events(device,5000,0,category,result,source)
        output=io.StringIO();writer=csv.writer(output)
        fields=('event_id','received_at','category','score','status','reason','source','model_version','target_bin')
        writer.writerow(fields)
        for item in items:
            values=[]
            for field in fields:
                value=item.get(field)
                value='' if value is None else str(value)
                if value.lstrip().startswith(('=','+','-','@')):value="'"+value
                values.append(value)
            writer.writerow(values)
        return Response(content='\ufeff'+output.getvalue(),media_type='text/csv; charset=utf-8',headers={
            'Content-Disposition':'attachment; filename="btu-events.csv"','X-Export-Total':str(total),'X-Export-Rows':str(len(items))})

    @app.post('/api/v1/devices/{device}/demo')
    def demo_scenario(device:str,scenario:DemoScenario,x_device_key:str|None=Header(default=None)):
        authorize(device,x_device_key)
        if not demo:raise HTTPException(403,'Örnek çevrim yalnız demo modunda kullanılabilir')
        if device!='btu-presentation':raise HTTPException(403,'Örnekler yalnız btu-presentation cihazına yazılır')
        fills=dict(zip(CATEGORIES,(18.,32.,46.,27.,12.)))
        cat=scenario.category;reason=scenario.scenario
        if reason=='bin_full':fills[cat]=95.
        if reason=='accepted':fills[cat]=min(fills[cat]+8.,85.)
        now=datetime.now(timezone.utc)
        for category in CATEGORIES:
            invalid=reason=='sensor_invalid' and category==cat
            reading=Telemetry(measurement_id=uuid4(),device_id=device,source='simulation',timestamp=now,category=category,
                sensor_ok=not invalid,distance_cm=None if invalid else round(24.*(1-fills[category]/100),2),
                fill_pct=None if invalid else fills[category])
            store.add('telemetry',reading)
        record=Event(event_id=uuid4(),device_id=device,source='simulation',timestamp=now,
            category=None if reason=='camera_timeout' else cat,score=None if reason=='camera_timeout' else .55 if reason=='low_score' else .94,
            model_version='presentation-demo-v1',status='sorted' if reason=='accepted' else 'blocked',reason=reason,
            target_bin=cat if reason=='accepted' else None)
        store.add('events',record)
        return {'created':True,'event':record.model_dump(mode='json'),'source':'simulation','notice':'Örnek veri; donanım hareketi yok.'}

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
