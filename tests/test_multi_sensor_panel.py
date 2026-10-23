import io
import time
import unittest
from unittest.mock import patch
from scripts.start_sensor_panel import Monitor


class MultiSensorPanelTests(unittest.TestCase):
    def setUp(self):
        with patch('scripts.start_sensor_panel.Path.mkdir'), patch('scripts.start_sensor_panel.Path.open', return_value=io.StringIO()):
            self.monitor = Monitor()
        self.monitor.connected = True

    def test_bins_are_independent_and_loss_is_unknown(self):
        for _ in range(3):
            for i in range(1, 6):
                cm = 3.4 if i == 4 else 24.5
                self.monitor.receive(f'BIN {i} distance_cm={cm} echo_us=100 valid=1')
        state = self.monitor.snapshot()
        self.assertEqual(state['mode'], 'multi')
        self.assertEqual([b['warning'] for b in state['bins']], [False, False, False, True, False])
        self.monitor.receive('BIN 4 timeout: no echo')
        self.assertIsNone(self.monitor.snapshot()['bins'][3]['fill_pct'])
        self.assertFalse(self.monitor.snapshot()['bins'][0]['warning'])
        self.monitor.bins[1]['latest']['received'] = time.monotonic()-4
        self.assertIsNone(self.monitor.snapshot()['bins'][0]['cm'])
        self.monitor.connected = False
        self.assertTrue(all(b['warning'] is None for b in self.monitor.snapshot()['bins']))

    def test_unknown_id_ignored_and_trial_resets_all(self):
        self.monitor.receive('BIN 6 timeout: no echo')
        self.assertFalse(self.monitor.multi)
        self.monitor.receive('BIN 1 distance_cm=4.1 echo_us=100 valid=1')
        self.assertEqual(self.monitor.snapshot()['bins'][0]['cm'], 4.1)
        self.monitor.begin_trial(24)
        self.assertTrue(all(b['cm'] is None for b in self.monitor.snapshot()['bins']))
