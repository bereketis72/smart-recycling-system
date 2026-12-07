import unittest
from scripts.prepare_wifi_test import render_credentials

class WifiPreparationTests(unittest.TestCase):
    def config(self):return {'network':{'ssid':'Test ağ','password':'quote"\\test'},'test_key':'a'*48}
    def test_escape_and_unicode(self):
        header=render_credentials(self.config())
        self.assertIn('Test ağ',header)
        self.assertIn('quote\\"',header)
        self.assertIn('BTU_WIFI_TEST_KEY',header)
    def test_reject_missing_credentials(self):
        for field,value in [('ssid',''),('ssid','ü'*17),('password','')]:
            config=self.config();config['network'][field]=value
            with self.assertRaises(ValueError):render_credentials(config)
    def test_reject_header_key(self):
        config=self.config();config['test_key']='x'*40+'\n'
        with self.assertRaises(ValueError):render_credentials(config)

    def test_health_probe_checks_identity_and_authentication(self):
        from scripts.check_wifi_health import check
        from unittest.mock import patch
        from urllib.error import HTTPError
        import io
        class Response(io.BytesIO):
            def __enter__(self):return self
            def __exit__(self,*args):self.close()
        responses=[Response(b'{"role":"camera","transport":"wifi","connectivity_only":true}'),HTTPError('http://local/health',401,'unauthorized',{},None)]
        with patch('scripts.check_wifi_health.urlopen',side_effect=responses) as request:
            self.assertTrue(check('192.168.1.2','camera','key')['authentication_checked'])
            self.assertEqual(request.call_args_list[0].args[0].get_method(),'GET')
    def test_health_probe_rejects_remote_or_wrong_identity(self):
        from scripts.check_wifi_health import check
        from unittest.mock import patch
        import io
        with self.assertRaises(ValueError):check('8.8.8.8','camera','key')
        with patch('scripts.check_wifi_health.urlopen',return_value=io.BytesIO(b'{"role":"controller"}')):
            with self.assertRaises(ValueError):check('192.168.1.2','camera','key')
