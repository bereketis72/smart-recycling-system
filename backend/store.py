"""Shared payload persistence: local SQLite and explicitly configured SQL Server."""
from contextlib import closing
import json, sqlite3, threading
from datetime import datetime, timezone

class Conflict(ValueError): pass

class Store:
    def __init__(self,path=None,connection_string=None):
        self.lock=threading.RLock()
        self.mssql=connection_string is not None
        if self.mssql:
            import pyodbc
            conn_str=connection_string
            if 'mars_connection=' not in conn_str.lower():
                conn_str=conn_str.rstrip(';')+';MARS_Connection=yes;'
            self.db=pyodbc.connect(conn_str,autocommit=False,timeout=5)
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
                with closing(self.db.cursor()) as cursor:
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
            with closing(self.db.cursor()) as cursor:
                if self.mssql:
                    rows=cursor.execute(f'SELECT payload,received FROM {table} WHERE device=? ORDER BY seq DESC OFFSET ? ROWS FETCH NEXT ? ROWS ONLY',device,offset,limit).fetchall()
                else:
                    rows=cursor.execute(f'SELECT payload,received FROM {table} WHERE device=? ORDER BY seq DESC LIMIT ? OFFSET ?',(device,limit,offset)).fetchall()
            return [dict(json.loads(row[0]),received_at=row[1]) for row in rows]

    def event_filter(self,device,category=None,status=None,source=None):
        filters=["device=?"]; params=[device]
        for key,value,allowed in (
            ('category',category,('glass','metal','plastic','paper','other')),
            ('status',status,('sorted','blocked','error')),
            ('source',source,('hardware','simulation'))):
            if value is not None:
                if value not in allowed: raise ValueError('invalid event filter')
                expr=f"JSON_VALUE(payload,'$.{key}')" if self.mssql else f"json_extract(payload,'$.{key}')"
                filters.append(expr+'=?');params.append(value)
        return ' AND '.join(filters),params

    def query_events(self,device,limit=50,offset=0,category=None,status=None,source=None):
        where,params=self.event_filter(device,category,status,source)
        table=self.table('events')
        with self.lock:
            with closing(self.db.cursor()) as cursor:
                total=cursor.execute(f'SELECT COUNT(*) FROM {table} WHERE {where}',*params).fetchone()[0] if self.mssql else cursor.execute(f'SELECT COUNT(*) FROM {table} WHERE {where}',params).fetchone()[0]
                query=f'SELECT payload,received FROM {table} WHERE {where} ORDER BY seq DESC'
                if self.mssql:rows=cursor.execute(query+' OFFSET ? ROWS FETCH NEXT ? ROWS ONLY',*(params+[offset,limit])).fetchall()
                else:rows=cursor.execute(query+' LIMIT ? OFFSET ?',params+[limit,offset]).fetchall()
            return [dict(json.loads(row[0]),received_at=row[1]) for row in rows],total

    def event_summary(self,device):
        table=self.table('events')
        category="JSON_VALUE(payload,'$.category')" if self.mssql else "json_extract(payload,'$.category')"
        status="JSON_VALUE(payload,'$.status')" if self.mssql else "json_extract(payload,'$.status')"
        source="JSON_VALUE(payload,'$.source')" if self.mssql else "json_extract(payload,'$.source')"
        with self.lock:
            with closing(self.db.cursor()) as cursor:
                query=f'SELECT {category},{status},{source},COUNT(*) FROM {table} WHERE device=? GROUP BY {category},{status},{source}'
                rows=cursor.execute(query,device).fetchall() if self.mssql else cursor.execute(query,(device,)).fetchall()
        result={'total':0,'sorted':0,'blocked':0,'error':0,'simulation':0,'hardware':0,'categories':{c:0 for c in ('glass','metal','plastic','paper','other')}}
        for cat,state,origin,count in rows:
            result['total']+=count
            if state in ('sorted','blocked','error'):result[state]+=count
            if origin in ('simulation','hardware'):result[origin]+=count
            if cat in result['categories']:result['categories'][cat]+=count
        return result

    def latest_bins(self,device):
        # Rank all history by category, so frequent readings from one bin cannot hide another.
        table=self.table('telemetry')
        category="JSON_VALUE(payload,'$.category')" if self.mssql else "json_extract(payload,'$.category')"
        query=f'SELECT payload,received FROM (SELECT payload,received,ROW_NUMBER() OVER(PARTITION BY {category} ORDER BY seq DESC) AS rn FROM {table} WHERE device=?) ranked WHERE rn=1'
        with self.lock:
            with closing(self.db.cursor()) as cursor:
                rows=cursor.execute(query,device).fetchall() if self.mssql else cursor.execute(query,(device,)).fetchall()
            return [dict(json.loads(row[0]),received_at=row[1]) for row in rows]

    def close(self): self.db.close()
