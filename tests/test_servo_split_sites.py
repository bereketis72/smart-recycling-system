import runpy, unittest, sys, types
from pathlib import Path
from unittest.mock import patch
class SplitSiteTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  fake=types.ModuleType('serial');fake.Serial=lambda *a,**k: (_ for _ in ()).throw(AssertionError('Serial access forbidden in tests'))
  serialtools=types.ModuleType('serial.tools');ports=types.ModuleType('serial.tools.list_ports');ports.comports=lambda:[];serialtools.list_ports=ports
  with patch.dict(sys.modules,{'serial':fake,'serial.tools':serialtools,'serial.tools.list_ports':ports}):
   cls.ns=runpy.run_path(str(Path(__file__).parents[1]/'integrations/servo_roles/servo_siteleri.py'),run_name='split_test')
 def test_lid_commands_target_lid(self):
  t=self.ns['translate'];self.assertEqual(t('GOTO 100','lid'),'LIDGOTO 100');self.assertEqual(t('CONFIG 100 70 3000 20 1','lid'),'LIDCONFIG 100 70 3000 20 1');self.assertEqual(t('CYCLE','lid'),'LIDCYCLE')
  with self.assertRaises(ValueError):t('BIN 1','lid')
 def test_channel_cannot_operate_lid(self):
  t=self.ns['translate'];self.assertEqual(t('GOTO 100','chute'),'GOTO 100')
  with self.assertRaises(ValueError):t('LIDOPEN','chute')
  with self.assertRaises(ValueError):t('CONFIG 20 0 500 2400 126 55 3000','chute')
 def test_lid_status_is_independent_of_channel(self):
  st=self.ns['lid_status']({'pin':25,'angle':122,'pulse_us':1700,'lid_pin':26,'lid_angle':70,'lid_pulse_us':1200,'lid_closed':100,'lid_open':70,'lid_step_ms':25});self.assertEqual((st['pin'],st['angle'],st['pulse_us'],st['step_ms']),(26,70,1200,25))
 def test_sites_have_separate_controls(self):
  root=Path(__file__).parents[1]/'integrations/servo_roles';lid=(root/'kapak.html').read_text(encoding='utf-8');channel=(root/'kanal.html').read_text(encoding='utf-8')
  self.assertIn('id="closedAngle"',lid);self.assertNotIn('id="radarCanvas"',lid);self.assertIn('id="radarCanvas"',channel);self.assertNotIn('MG995 kapağı aç',channel)
if __name__=='__main__':unittest.main()
