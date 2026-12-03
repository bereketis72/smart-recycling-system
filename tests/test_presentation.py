import tempfile
import unittest
from pathlib import Path
from fastapi.testclient import TestClient
from backend.app import create_app

class PresentationTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.path=Path(self.tmp.name)/'test.sqlite3'
        self.app=create_app(self.path)
        self.client=TestClient(self.app)
        self.base='/api/v1/devices/btu-presentation'
        self.h={'X-Device-Key':'local-presentation-demo'}
    def tearDown(self):
        self.app.state.store.close();self.tmp.cleanup()
    def seed(self,scenario='accepted'):
        r=self.client.post(self.base+'/demo',headers=self.h,json={'category':'plastic','scenario':scenario})
        self.assertEqual(r.status_code,200);return r.json()
    def test_summary_filters_export_and_persistence(self):
        self.seed();self.seed('low_score')
        summary=self.client.get(self.base+'/summary',headers=self.h).json()
        self.assertEqual((summary['total'],summary['sorted'],summary['blocked'],summary['simulation']),(2,1,1,2))
        filtered=self.client.get(self.base+'/events?result=blocked&category=plastic',headers=self.h).json()
        self.assertEqual(filtered['total'],1);self.assertIsNone(filtered['items'][0]['target_bin'])
        page=self.client.get(self.base+'/events?limit=1',headers=self.h).json()
        self.assertEqual(page['next_offset'],1)
        csv=self.client.get(self.base+'/events.csv?result=sorted',headers=self.h)
        self.assertEqual(csv.headers['x-export-rows'],'1');self.assertIn('simulation',csv.text)
        self.app.state.store.close();self.app=create_app(self.path);self.client=TestClient(self.app)
        self.assertEqual(self.client.get(self.base+'/summary',headers=self.h).json()['total'],2)
    def test_invalid_sensor_and_demo_isolation(self):
        self.seed('sensor_invalid')
        status=self.client.get(self.base+'/status',headers=self.h).json()
        b=next(b for b in status['bins'] if b['category']=='plastic')
        self.assertIsNone(b['fill_pct']);self.assertFalse(b['sensor_ok'])
        self.assertEqual(self.client.get(self.base+'/summary').status_code,401)
        self.assertEqual(self.client.post('/api/v1/devices/btu-simulator/demo',headers={'X-Device-Key':'local-demo-key'},json={}).status_code,403)
        app=create_app(':memory:',demo=False)
        try:
            self.assertEqual(TestClient(app).post(self.base+'/demo',headers=self.h,json={}).status_code,403)
        finally:app.state.store.close()
    def test_csv_formula_escape_and_input_validation(self):
        e=self.seed()['event'];e['event_id']='00000000-0000-4000-8000-000000000001';e['model_version']='=SUM(1)'
        self.assertEqual(self.client.post('/api/v1/events',json=e,headers=self.h).status_code,200)
        self.assertIn("'=SUM(1)",self.client.get(self.base+'/events.csv',headers=self.h).text)
        self.assertEqual(self.client.get(self.base+'/events?category=invalid',headers=self.h).status_code,422)
        for path in ['/','/dashboard.js','/dashboard.css','/monitor-state.js']:
            self.assertEqual(self.client.get(path).status_code,200)

    def test_presentation_import_is_idempotent_and_preserves_timestamp(self):
        from scripts.start_presentation import import_presentation
        from backend.store import Store
        event=self.seed()['event']
        destination=Store(':memory:')
        try:
            self.assertEqual(import_presentation(self.path,destination),{'events':1,'telemetry':5})
            self.assertEqual(import_presentation(self.path,destination),{'events':0,'telemetry':0})
            self.assertEqual(destination.list('events','btu-presentation')[0]['timestamp'],event['timestamp'])
            self.assertEqual(destination.list('events','btu-simulator'),[])
        finally:destination.close()
