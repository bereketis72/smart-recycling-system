import runpy, unittest
from pathlib import Path
class RoleProtocolTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ns = runpy.run_path(str(Path(__file__).parents[1] / 'integrations/servo_roles/buyuk_servo_ekrani.py'), run_name='role_tests')
    def test_wrong_firmware_blocks_motion_before_serial_write(self):
        class Port:
            def write(self, data):
                raise AssertionError('Unexpected serial write')
        c = self.ns['MG995Controller']()
        c.connected, c.ser, c.fw_ready = True, Port(), False
        for command in ['BIN 1', 'SORT 3', 'LIDOPEN', 'LIDCLOSE', 'CONFIG 22 0 500 2400 90 100 3000']:
            self.assertFalse(c.send_command(command)['ok'])
    def test_old_profile_is_not_loaded_for_new_roles(self):
        c = self.ns['MG995Controller']()
        self.assertEqual((c.status['pin'], c.status['lid_pin']), (25, 26))
        self.assertEqual((c.status['lid_closed'], c.status['lid_open']), (90, 90))
        self.assertEqual(self.ns['SETTINGS_FILE'].name, 'gorev_ayarlari_v2.json')
if __name__ == '__main__':
    unittest.main()
