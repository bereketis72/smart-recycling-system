import json, runpy, sys, types, unittest
from pathlib import Path
from unittest.mock import patch
class SerialStatusTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  fake=types.ModuleType('serial');fake.Serial=lambda *a,**k: (_ for _ in ()).throw(AssertionError('Real serial forbidden'))
  st=types.ModuleType('serial.tools');ports=types.ModuleType('serial.tools.list_ports');ports.comports=lambda:[];st.list_ports=ports
  with patch.dict(sys.modules,{'serial':fake,'serial.tools':st,'serial.tools.list_ports':ports}):
   cls.ns=runpy.run_path(str(Path(__file__).parents[1]/'integrations/servo_roles/buyuk_servo_ekrani.py'),run_name='status_test')
 def controller(self, lines=()):
  class Port:
   def __init__(self):self.lines=list(lines)
   def reset_input_buffer(self):pass
   def flush(self):pass
   def write(self,data):pass
   def readline(self):return self.lines.pop(0) if self.lines else b''
  c=self.ns['MG995Controller']();c.ser=Port();c.connected=True;c.fw_ready=True;c.status['state']='ESP32 YUKLENIYOR';return c
 def test_silent_status_clears_old_ready(self):
  c=self.controller()
  with patch('time.time',side_effect=range(100)):c._query_status_locked()
  self.assertFalse(c.fw_ready);self.assertEqual(c.status['state'],'KARTTAN YANIT ALINAMADI')
 def test_silent_command_is_not_success(self):
  c=self.controller();r=c.send_command('STATUS');self.assertFalse(r['ok']);self.assertFalse(c.fw_ready)
 def test_fresh_status_is_accepted(self):
  c=self.controller([(json.dumps({'type':'status','fw':'BTU_SERVO_ROLES_V4','state':'HAZIR'})+'\n').encode()]);c._query_status_locked();self.assertTrue(c.fw_ready);self.assertEqual(c.status['state'],'HAZIR')
 def test_failed_upload_never_stays_uploading(self):
  c=self.controller();c.connect=lambda port:None;c._finish_upload('FAKE','upload failed');self.assertTrue(c.status['state'].startswith('YUKLEME BASARISIZ'));self.assertEqual(c.last_error,'upload failed')
 def test_flash_success_without_reply_not_ready(self):
  c=self.controller();c.fw_ready=False;c.connect=lambda port:None;c._finish_upload('FAKE','');self.assertIn('DOGRULANMADI',c.status['state'])
if __name__=='__main__':unittest.main()
