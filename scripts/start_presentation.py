"""Local presentation panel; no serial ports or hardware commands."""
import argparse
import json
import os
from pathlib import Path
import uvicorn
from backend.app import create_app
from backend.models import Event, Telemetry
from backend.store import Store

ROOT=Path(__file__).resolve().parents[1]

def mssql_connection():
    connection=os.getenv('BTU_SQLSERVER_CONNECTION')
    if not connection:
        config=ROOT/'data/mssql_dev_config.json'
        if not config.exists():
            raise ValueError('MSSQL configuration missing; set BTU_SQLSERVER_CONNECTION or local data/mssql_dev_config.json')
        connection=json.loads(config.read_text(encoding='utf-8'))['connection_string']
    return connection

def import_presentation(path,destination):
    """Copy only explicitly labelled presentation samples; existing IDs are idempotent."""
    if not path.is_file():raise ValueError('Source SQLite file does not exist')
    source=Store(path)
    counts={'events':0,'telemetry':0}
    try:
        # Snapshot and validate before writing. A conflicting destination ID fails visibly.
        records=[]
        for kind,model in [('events',Event),('telemetry',Telemetry)]:
            offset=0
            while True:
                batch=source.list(kind,'btu-presentation',100,offset)
                for body in batch:
                    body.pop('received_at',None)
                    record=model.model_validate(body)
                    if record.source!='simulation':raise ValueError('Presentation import requires simulation records')
                    records.append((kind,record))
                if len(batch)<100:break
                offset+=100
        for kind,record in reversed(records):
            counts[kind]+=int(destination.add(kind,record))
    finally:source.close()
    return counts

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--host',default='127.0.0.1')
    parser.add_argument('--port',type=int,default=8870)
    parser.add_argument('--database',type=Path,default=ROOT/'data/presentation.sqlite3')
    parser.add_argument('--mssql',action='store_true',help='Use explicitly configured project SQL Server; no SQLite fallback')
    parser.add_argument('--device',action='store_true',help='Accept real hardware events and telemetry from 8899 orchestrator')
    parser.add_argument('--import-sqlite',type=Path,help='Copy presentation samples into MSSQL without deleting the source')
    parser.add_argument('--quiet',action='store_true',help='Suppress per-request HTTP access logs')
    args=parser.parse_args()
    if args.import_sqlite and not args.mssql:parser.error('--import-sqlite requires --mssql')
    app=create_app(args.database,connection_string=mssql_connection() if args.mssql else None,demo=not args.device)
    if args.import_sqlite:print('Imported presentation records:',import_presentation(args.import_sqlite,app.state.store),flush=True)
    uvicorn.run(app,host=args.host,port=args.port,access_log=not args.quiet,log_level='warning' if args.quiet else 'info')

if __name__=='__main__':main()
