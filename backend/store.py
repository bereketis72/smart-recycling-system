"""Shared payload persistence: local SQLite and explicitly configured SQL Server."""
import json, sqlite3, threading
from datetime import datetime, timezone

class Conflict(ValueError): pass

class Store:
    def __init__(self,path=None,connection_string=None):
        self.lock=threading.RLock()
        self.mssql=connection_string is not None
        if self.mssql:
            import pyodbc
            self.db=pyodbc.connect(connection_string,autocommit=False,timeout=5)
            # Schema is installed separately; never apply DDL to an existing server automatically.
        else:
            self.db=sqlite3.connect(str(path),check_same_thread=False)
            self.db.execute('PRAGMA journal_mode=WAL')
            for kind in ('events','telemetry'):
                self.db.execute(f'CREATE TABLE IF NOT EXISTS {kind} (id TEXT PRIMARY KEY, device TEXT NOT NULL, received TEXT NOT NULL, payload TEXT NOT NULL, seq INTEGER NOT NULL)')
                columns=[r[1] for r in self.db.execute(f'PRAGMA table_info({kind})')]
                if 'seq' not in columns:
                    self.db.execute(f'ALTER TABLE {kind} ADD COLUMN seq INTEGER NOT NULL DEFAULT 0')
                    self.db.execute(f'UPDATE {kind} SET seq=rowid')
                self.db.execute(f'CREATE INDEX IF NOT EXISTS ix_{kind}_device ON {kind}(device,received)')
            self.db.commit()

    def table(self,kind):
        if kind not in ('events','telemetry'): raise ValueError('invalid table')
        return 'dbo.BtuApi'+('Events' if kind=='events' else 'Telemetry') if self.mssql else kind

    def add(self,kind,record):
        body=record.model_dump(mode='json')
        identity=body['event_id' if kind=='events' else 'measurement_id']
        payload=json.dumps(body,sort_keys=True,separators=(',',':'),allow_nan=False)
        table=self.table(kind)
        with self.lock:
            try:
                hint=' WITH (UPDLOCK,HOLDLOCK)' if self.mssql else ''
                if not self.mssql: self.db.execute('BEGIN IMMEDIATE')
                cursor=self.db.cursor()
                row=cursor.execute(f'SELECT payload FROM {table}{hint} WHERE id=?',identity).fetchone() if self.mssql else cursor.execute(f'SELECT payload FROM {table} WHERE id=?',(identity,)).fetchone()
                if row:
                    if row[0]!=payload: raise Conflict('same ID with different contents')
                    self.db.commit();return False
                received=datetime.now(timezone.utc).isoformat()
                params=(identity,body['device_id'],received,payload)
                if self.mssql: cursor.execute(f'INSERT INTO {table} (id,device,received,payload) VALUES (?,?,?,?)',*params)
                else: cursor.execute(f'INSERT INTO {table} (id,device,received,payload,seq) VALUES (?,?,?,?,(SELECT COALESCE(MAX(seq),0)+1 FROM {table}))',params)
                self.db.commit();return True
            except Exception:
                self.db.rollback();raise

    def list(self,kind,device,limit=100,offset=0):
        table=self.table(kind)
        with self.lock:
            cursor=self.db.cursor()
            if self.mssql:
                rows=cursor.execute(f'SELECT payload,received FROM {table} WHERE device=? ORDER BY seq DESC OFFSET ? ROWS FETCH NEXT ? ROWS ONLY',device,offset,limit).fetchall()
            else:
                rows=cursor.execute(f'SELECT payload,received FROM {table} WHERE device=? ORDER BY seq DESC LIMIT ? OFFSET ?',(device,limit,offset)).fetchall()
            return [dict(json.loads(row[0]),received_at=row[1]) for row in rows]

    def latest_bins(self,device):
        # Rank all history by category, so frequent readings from one bin cannot hide another.
        table=self.table('telemetry')
        category="JSON_VALUE(payload,'$.category')" if self.mssql else "json_extract(payload,'$.category')"
        query=f'SELECT payload,received FROM (SELECT payload,received,ROW_NUMBER() OVER(PARTITION BY {category} ORDER BY seq DESC) AS rn FROM {table} WHERE device=?) ranked WHERE rn=1'
        with self.lock:
            cursor=self.db.cursor()
            rows=cursor.execute(query,device).fetchall() if self.mssql else cursor.execute(query,(device,)).fetchall()
            return [dict(json.loads(row[0]),received_at=row[1]) for row in rows]

    def close(self): self.db.close()
