"""Create an isolated BTU development DB and exercise the actual SQL Server adapter."""
from pathlib import Path
from uuid import uuid4
import json
import pyodbc
from fastapi.testclient import TestClient
from backend.app import create_app

ROOT=Path(__file__).resolve().parents[1]
DATABASE='BTU_Preparation_20261005'

def main():
    driver=next((d for d in pyodbc.drivers() if d=='ODBC Driver 17 for SQL Server'),None)
    if driver is None: raise RuntimeError('Microsoft ODBC Driver 17 not found')
    base=f'DRIVER={{{driver}}};SERVER=localhost\\SQLEXPRESS;Trusted_Connection=yes;'
    master=pyodbc.connect(base+'DATABASE=master;',autocommit=True,timeout=5)
    exists=master.execute('SELECT DB_ID(?)',DATABASE).fetchone()[0]
    if exists is not None:
        # Only reuse a DB marked as created by this project, never an unrelated database.
        check=pyodbc.connect(base+f'DATABASE={DATABASE};',autocommit=True,timeout=5)
        marker=check.execute("SELECT value FROM sys.extended_properties WHERE class=0 AND name='BTUWorkspace'").fetchone()
        check.close()
        if not marker or marker[0]!=str(ROOT): raise RuntimeError('Existing database is not owned by this workspace')
    else:
        master.execute(f'CREATE DATABASE [{DATABASE}]')
    master.close()
    connection=base+f'DATABASE={DATABASE};'
    db=pyodbc.connect(connection,autocommit=True,timeout=5)
    if exists is None:
        db.execute("EXEC sys.sp_addextendedproperty @name=N'BTUWorkspace', @value=?",str(ROOT))
    db.execute((ROOT/'database/api_schema.sql').read_text(encoding='utf-8'))
    db.close()
    app=create_app(connection_string=connection,keys={'btu-sql-test':'sql-test-key-local-only'})
    headers={'X-Device-Key':'sql-test-key-local-only'}
    with TestClient(app) as client:
        event=dict(event_id=str(uuid4()),device_id='btu-sql-test',schema_version=1,source='simulation',timestamp=None,
                   category='plastic',score=.9,model_version='sql-test',status='sorted',reason='accepted',target_bin='plastic')
        assert client.post('/api/v1/events',json=event,headers=headers).json()['created']
        assert client.post('/api/v1/events',json=event,headers=headers).json()['duplicate']
        event['score']=.95
        assert client.post('/api/v1/events',json=event,headers=headers).status_code==409
        measurement=dict(measurement_id=str(uuid4()),device_id='btu-sql-test',schema_version=1,source='simulation',timestamp=None,
                         category='glass',sensor_ok=True,distance_cm=10.,fill_pct=80.)
        assert client.post('/api/v1/telemetry',json=measurement,headers=headers).status_code==200
        measurement.update(measurement_id=str(uuid4()),sensor_ok=False,distance_cm=None,fill_pct=None)
        assert client.post('/api/v1/telemetry',json=measurement,headers=headers).status_code==200
        status=client.get('/api/v1/devices/btu-sql-test/status',headers=headers).json()
        assert status['bins'][0]['fill_pct'] is None and not status['bins'][0]['sensor_ok']
        assert client.get('/api/v1/devices/btu-sql-test/events?limit=1',headers=headers).status_code==200
    (ROOT/'data/mssql_dev_config.json').write_text(json.dumps({'database':DATABASE,'connection_string':connection,
        'authentication':'Windows integrated; no password stored','integration_test':'passed'},indent=2),encoding='utf-8')
    print('SQL Server integration passed: persistence, duplicate, conflict, invalid latest reading, history')

if __name__=='__main__':main()
