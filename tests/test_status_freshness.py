import unittest
from datetime import datetime,timedelta,timezone
from backend.status import bin_status


class FreshnessTests(unittest.TestCase):
    def setUp(self):
        self.now=datetime(2026,10,28,12,tzinfo=timezone.utc)
        self.reading={'sensor_ok':True,'fill_pct':50.,'distance_cm':12.,'source':'simulation',
                      'received_at':self.now.isoformat(),'timestamp':None}

    def test_sample_age_limits_remaining_display_time(self):
        self.reading['timestamp']=(self.now-timedelta(seconds=10)).isoformat()
        result=bin_status('glass',self.reading,self.now)
        self.assertEqual(result['valid_for_ms'],5000)
        self.assertEqual(result['measurement_state'],'valid')

    def test_stale_boundary_never_extends_lifetime(self):
        self.reading['received_at']=(self.now-timedelta(seconds=15)).isoformat()
        self.assertEqual(bin_status('glass',self.reading,self.now)['valid_for_ms'],0)
        result=bin_status('glass',self.reading,self.now+timedelta(milliseconds=1))
        self.assertIsNone(result['fill_pct']);self.assertEqual(result['measurement_state'],'stale')

    def test_impossible_receipt_clock_is_unknown(self):
        self.reading['received_at']=(self.now+timedelta(seconds=1)).isoformat()
        result=bin_status('glass',self.reading,self.now)
        self.assertEqual(result['measurement_state'],'clock_error')
        self.assertIsNone(result['fill_pct'])
