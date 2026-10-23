"""Start the real API and dashboard, using verified local MSSQL when configured."""
import os, json
from pathlib import Path
import uvicorn
from backend.app import configured_app
ROOT=Path(__file__).resolve().parents[1]
config=ROOT/'data/mssql_dev_config.json'
if config.exists() and not os.getenv('BTU_SQLSERVER_CONNECTION'):
    data=json.loads(config.read_text(encoding='utf-8'))
    os.environ['BTU_SQLSERVER_CONNECTION']=data['connection_string']
print('BTU takip ekranı: http://127.0.0.1:8767',flush=True)
uvicorn.run(configured_app(),host='127.0.0.1',port=8767)
