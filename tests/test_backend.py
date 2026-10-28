import unittest
from datetime import datetime,timedelta,timezone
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

    def status(self):
        response=self.client.get('/api/v1/devices/btu-simulator/status',headers=self.headers)
        self.assertEqual(response.status_code,200)
        return response.json()

    def test_missing_measurements_are_unknown_not_zero(self):
        status=self.status()
        self.assertFalse(status['online'])
        self.assertEqual(len(status['bins']),5)
        self.assertTrue(all(b['measurement_state']=='missing' and b['fill_pct'] is None and b['valid_for_ms']==0 for b in status['bins']))

    def test_delayed_sample_is_not_freshened_by_new_receipt(self):
        record=self.telemetry();record['timestamp']=(datetime.now(timezone.utc)-timedelta(minutes=5)).isoformat()
        self.client.post('/api/v1/telemetry',json=record,headers=self.headers)
        status=self.status()
        self.assertTrue(status['online'])
        reading=status['bins'][0]
        self.assertEqual(reading['measurement_state'],'stale')
        self.assertEqual(reading['freshness_basis'],'sample_and_receipt')
        self.assertIsNone(reading['fill_pct'])
        self.assertIsNone(reading['distance_cm'])

    def test_bad_device_clock_does_not_make_future_sample_current(self):
        record=self.telemetry();record['timestamp']=(datetime.now(timezone.utc)+timedelta(days=1)).isoformat()
        self.client.post('/api/v1/telemetry',json=record,headers=self.headers)
        reading=self.status()['bins'][0]
        self.assertEqual(reading['measurement_state'],'clock_error')
        self.assertIsNone(reading['fill_pct'])

    def test_recent_event_does_not_revive_old_bin_and_new_measurement_recovers(self):
        record=self.telemetry();self.client.post('/api/v1/telemetry',json=record,headers=self.headers)
        self.app.state.store.db.execute("UPDATE telemetry SET received='2020-01-01T00:00:00+00:00'")
        self.app.state.store.db.commit()
        self.client.post('/api/v1/events',json=self.event(),headers=self.headers)
        status=self.status()
        self.assertTrue(status['online']);self.assertIsNone(status['bins'][0]['fill_pct'])
        record.update(measurement_id=str(uuid4()),fill_pct=42.)
        self.client.post('/api/v1/telemetry',json=record,headers=self.headers)
        reading=self.status()['bins'][0]
        self.assertEqual(reading['measurement_state'],'valid')
        self.assertEqual(reading['fill_pct'],42.)
        self.assertEqual(reading['freshness_basis'],'receipt_only')
        self.assertTrue(0<reading['valid_for_ms']<=15000)

    def test_bin_freshness_is_independent(self):
        record=self.telemetry();self.client.post('/api/v1/telemetry',json=record,headers=self.headers)
        record.update(measurement_id=str(uuid4()),category='metal',sensor_ok=False,fill_pct=None,distance_cm=None)
        self.client.post('/api/v1/telemetry',json=record,headers=self.headers)
        bins=self.status()['bins']
        self.assertEqual(bins[0]['measurement_state'],'valid')
        self.assertEqual(bins[1]['measurement_state'],'invalid')
        self.assertEqual(bins[2]['measurement_state'],'missing')

    def test_duplicate_old_measurement_does_not_refresh_its_age(self):
        record=self.telemetry()
        self.client.post('/api/v1/telemetry',json=record,headers=self.headers)
        self.app.state.store.db.execute("UPDATE telemetry SET received='2020-01-01T00:00:00+00:00'")
        self.app.state.store.db.commit()
        receipt=self.client.post('/api/v1/telemetry',json=record,headers=self.headers).json()
        self.assertTrue(receipt['duplicate'])
        self.assertFalse(self.status()['online'])
        self.assertIsNone(self.status()['bins'][0]['fill_pct'])
