import unittest
from pathlib import Path
from uuid import uuid4
from fastapi.testclient import TestClient
from backend.app import create_app

class BackendTests(unittest.TestCase):
    def setUp(self):
        self.app=create_app(':memory:')
        self.client=TestClient(self.app)
        self.headers={'X-Device-Key':'local-demo-key'}
    def tearDown(self):
        self.app.state.store.close()
    def event(self):
        return dict(event_id=str(uuid4()),device_id='btu-simulator',schema_version=1,timestamp=None,
                    source='simulation',category='plastic',score=.9,model_version='test',status='sorted',reason='accepted',target_bin='plastic')
    def test_auth_idempotency_and_conflict(self):
        event=self.event()
        self.assertEqual(self.client.post('/api/v1/events',json=event).status_code,401)
        url='/api/v1/events'
        self.assertTrue(self.client.post(url,json=event,headers=self.headers).json()['created'])
        self.assertTrue(self.client.post(url,json=event,headers=self.headers).json()['duplicate'])
        event['score']=.95
        self.assertEqual(self.client.post(url,json=event,headers=self.headers).status_code,409)
        items=self.client.get('/api/v1/devices/btu-simulator/events',headers=self.headers).json()['items']
        self.assertEqual(len(items),1)
    def test_bad_route_score_and_hardware_in_demo(self):
        event=self.event();event['target_bin']='glass'
        self.assertEqual(self.client.post('/api/v1/events',json=event,headers=self.headers).status_code,422)
        event=self.event();event['score']=True
        self.assertEqual(self.client.post('/api/v1/events',json=event,headers=self.headers).status_code,422)
        event=self.event();event['source']='hardware'
        self.assertEqual(self.client.post('/api/v1/events',json=event,headers=self.headers).status_code,403)
    def telemetry(self):
        return dict(measurement_id=str(uuid4()),device_id='btu-simulator',schema_version=1,timestamp=None,source='simulation',
                    category='glass',sensor_ok=True,distance_cm=10.,fill_pct=80.)
    def test_invalid_latest_does_not_reuse_old_value(self):
        record=self.telemetry()
        self.assertEqual(self.client.post('/api/v1/telemetry',json=record,headers=self.headers).status_code,200)
        record.update(measurement_id=str(uuid4()),sensor_ok=False,distance_cm=None,fill_pct=None)
        self.client.post('/api/v1/telemetry',json=record,headers=self.headers)
        # Equal wall-clock timestamps must still preserve actual arrival order.
        self.app.state.store.db.execute("UPDATE telemetry SET received=(SELECT MAX(received) FROM telemetry)")
        self.app.state.store.db.commit()
        status=self.client.get('/api/v1/devices/btu-simulator/status',headers=self.headers).json()
        self.assertIsNone(status['bins'][0]['fill_pct']);self.assertFalse(status['bins'][0]['sensor_ok'])
        self.assertTrue(status['online'])
    def test_stale_and_cross_device_access(self):
        record=self.telemetry();self.client.post('/api/v1/telemetry',json=record,headers=self.headers)
        self.app.state.store.db.execute("UPDATE telemetry SET received='2020-01-01T00:00:00+00:00'")
        self.app.state.store.db.commit()
        status=self.client.get('/api/v1/devices/btu-simulator/status',headers=self.headers).json()
        self.assertFalse(status['online']);self.assertTrue(status['bins'][0]['stale']);self.assertIsNone(status['bins'][0]['fill_pct'])
        self.assertEqual(self.client.get('/api/v1/devices/another/status',headers=self.headers).status_code,401)
