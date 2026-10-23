import http.client
import json
import shutil
import tempfile
import threading
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts.start_camera_panel import PanelServer, Trials, ROOT


class CameraPanelTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(dir=ROOT / 'data', prefix='panel_check_')
        self.calibration_path = Path(self.temp.name) / 'active_profile.json'
        self.server = PanelServer(0, 'COM_TEST', Path(self.temp.name),
                                  calibration_path=self.calibration_path)
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join()
        self.temp.cleanup()

    def request(self, method, path, body=None, headers=None):
        c = http.client.HTTPConnection('127.0.0.1', self.server.server_port, timeout=3)
        c.request(method, path, body=json.dumps(body) if body is not None else None,
                  headers=headers or {})
        r = c.getresponse()
        data = r.read()
        code = r.status
        c.close()
        return code, json.loads(data)

    def test_invalid_requests_do_not_capture(self):
        with patch.object(self.server, 'capture') as capture:
            self.assertEqual(self.request('POST', '/capture', {'expected': 'unknown'})[0], 400)
            self.assertEqual(self.request('POST', '/capture', [], {})[0], 400)
            self.assertEqual(self.request('POST', '/capture', {}, {'Origin': 'http://elsewhere'})[0], 403)
            capture.assert_not_called()
        self.assertEqual(self.request('GET', '/image?id=../../secret')[0], 404)

    def test_flash_validation_lock_and_acknowledgement(self):
        from types import SimpleNamespace
        for invalid in ({}, {'enabled':1}, {'enabled':'true'}):
            self.assertEqual(self.request('POST','/flash',invalid)[0],400)
        self.server.lock.acquire()
        try:self.assertEqual(self.request('POST','/flash',{'enabled':True})[0],409)
        finally:self.server.lock.release()
        with patch('scripts.start_camera_panel.subprocess.run',return_value=SimpleNamespace(returncode=0,stdout='BTU_FLASH enabled=1 timeout_ms=15000 error=0\n')) as runner:
            code,data=self.request('POST','/flash',{'enabled':True})
            self.assertEqual(code,200)
            self.assertTrue(data['enabled'])
            self.assertTrue(self.server.flash_active())
            self.assertIn('--control-only',runner.call_args.args[0])
        with patch('scripts.start_camera_panel.subprocess.run',return_value=SimpleNamespace(returncode=1,stdout='',stderr='unsupported')):
            self.assertEqual(self.request('POST','/flash',{'enabled':False})[0],503)
        self.assertTrue(self.server.flash_active())
        self.assertEqual(self.server.trials.recent(),[])
        with patch('scripts.start_camera_panel.subprocess.run',return_value=SimpleNamespace(returncode=0,stdout='BTU_FLASH enabled=0 timeout_ms=0 error=0\n')):
            self.assertEqual(self.request('POST','/flash',{'enabled':False})[0],200)
        self.assertFalse(self.server.flash_active())

    def test_capture_flash_cleanup_also_runs_after_failure(self):
        from scripts.camera_usb_check import capture_flash_cleanup
        from unittest.mock import Mock
        port=Mock()
        port.readline.return_value=b'BTU_FLASH enabled=0 timeout_ms=0 error=0\n'
        with self.assertRaisesRegex(RuntimeError,'capture failed'):
            with capture_flash_cleanup(port,True):
                raise RuntimeError('capture failed')
        port.write.assert_called_once_with(b'FLASH 0\n')

    def test_automatic_flash_is_in_capture_command_and_profile_settings(self):
        from types import SimpleNamespace
        with patch('scripts.start_camera_panel.subprocess.run',return_value=SimpleNamespace(returncode=0,stdout='BTU_STATUS ready=1 pid=0x5640\n')) as runner:
            _,_,settings=self.server.capture_raw('auto-flash-check',flash_capture=True)
        self.assertIn('--flash-capture',runner.call_args.args[0])
        self.assertEqual(settings['flash'],1)
        self.assertEqual(self.request('POST','/capture',{'flash_capture':'yes'})[0],400)

    def test_connection_error_codes_reach_http_and_do_not_save_trials(self):
        from types import SimpleNamespace
        from scripts.camera_errors import MARKER
        for path,body in [('/capture',{}),('/flash',{'enabled':True})]:
            for reason in ['port_busy','device_missing','protocol_mismatch','usb_io']:
                result=SimpleNamespace(returncode=2,stdout='',stderr=MARKER+json.dumps({'code':reason}))
                with patch('scripts.start_camera_panel.subprocess.run',return_value=result):
                    code,data=self.request('POST',path,body)
                self.assertEqual(code,503)
                self.assertEqual(data['error_code'],reason)
                self.assertFalse(self.server.lock.locked())
        self.assertEqual(self.server.trials.recent(),[])

    def test_helper_timeout_is_not_reported_as_firmware_failure(self):
        import subprocess
        with patch('scripts.start_camera_panel.subprocess.run',side_effect=subprocess.TimeoutExpired('helper',80)):
            code,data=self.request('POST','/capture',{})
        self.assertEqual(code,503)
        self.assertEqual(data['error_code'],'capture_timeout')
        self.assertFalse(self.server.lock.locked())

    def test_camera_settings_match_serial_command_and_profile_metadata(self):
        from types import SimpleNamespace
        self.server.wb_mode=0
        self.server.lenc=1
        with patch('scripts.start_camera_panel.subprocess.run',return_value=SimpleNamespace(returncode=0,stdout='BTU_STATUS ready=1 pid=0x5640\n')) as runner:
            _,source,settings=self.server.capture_raw('setting-check')
        command=runner.call_args.args[0]
        self.assertEqual(command[command.index('--mode')+1],'0')
        self.assertEqual(command[command.index('--lenc')+1],'1')
        self.assertEqual(settings['wb_mode'],0)
        self.assertEqual(settings['lenc'],1)
        self.assertEqual(source,'usb_camera')
        self.assertEqual(self.request('GET','/health')[1]['wb_mode'],0)
        self.assertEqual(self.request('GET','/health')[1]['lenc'],1)

    def test_busy_and_failure_do_not_create_success_records(self):
        self.server.lock.acquire()
        try:
            self.assertEqual(self.request('POST', '/capture', {})[0], 409)
        finally:
            self.server.lock.release()
        with patch.object(self.server, 'capture', side_effect=RuntimeError('USB unavailable')):
            code, data = self.request('POST', '/capture', {})
            self.assertEqual(code, 503)
            self.assertEqual(data['error'], 'USB unavailable')
        self.assertFalse(self.server.lock.locked())
        self.assertEqual(self.server.trials.recent(), [])

    def test_capture_keeps_ground_truth_separate_and_records_persist(self):
        image = Path(self.temp.name) / 'fixture.jpg'
        image.write_bytes(b'test fixture')
        self.server.test_image = image
        prediction = {'category': 'plastic', 'score': 0.9, 'model_version': 'test'}
        class Model:
            def predict(model, path):
                self.assertEqual(path.read_bytes(), image.read_bytes())
                return prediction
        self.server.classifier = Model()
        code, data = self.request('POST', '/capture', {'expected': 'glass'})
        self.assertEqual(code, 200)
        self.assertEqual(data['prediction']['category'], 'plastic')
        rows = Trials(Path(self.temp.name)).recent()
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]['expected'], 'glass')
        self.assertEqual(rows[0]['source'], 'test_fixture')
        self.assertEqual(rows[0]['prediction'], prediction)
        self.assertTrue((Path(self.temp.name) / (data['id'] + '.jpg')).exists())

    def test_filter_preserves_original_and_disagreement_stays_uncertain(self):
        from PIL import Image
        image = Path(self.temp.name) / 'fixture.jpg'
        Image.new('RGB', (64, 64), (180, 110, 170)).save(image)
        original = image.read_bytes()
        self.server.test_image = image
        class Model:
            def predict(model, path):
                return {'category': 'metal' if path.suffix == '.png' else 'plastic',
                        'score': 0.99, 'decision': 'candidate'}
        self.server.classifier = Model()
        code, data = self.request('POST', '/capture', {'expected': 'metal', 'color_filter': True})
        self.assertEqual(code, 200)
        self.assertEqual(data['prediction']['decision'], 'uncertain')
        self.assertEqual(data['prediction']['raw_prediction']['category'], 'plastic')
        self.assertEqual((Path(self.temp.name)/(data['id']+'.jpg')).read_bytes(), original)
        self.assertTrue((Path(self.temp.name)/(data['id']+'.filtered.png')).exists())

    def white_capture(self, identifier):
        """A neutral fixture; no serial connection or classifier is required."""
        from PIL import Image
        photo = Path(self.temp.name) / (identifier + '.jpg')
        Image.new('RGB', (160, 120), (180, 165, 175)).save(photo)
        return photo, 'test_fixture', {'sensor_pid': 'fixture', 'wb_mode': 1,
                                       'lenc': 0, 'colorbar': 0,
                                       'orientation': 'native'}

    def calibrate_fixture(self):
        with patch.object(self.server, 'capture_raw', side_effect=self.white_capture) as capture:
            code, data = self.request('POST', '/color-profile/calibrate',
                                      {'confirm_white': True})
        self.assertEqual(code, 200, data)
        self.assertEqual(capture.call_count, 2)
        self.assertNotEqual(data['reference_id'], data['validation_id'])
        self.assertTrue(data['available'])
        self.assertTrue(self.calibration_path.exists())
        return data

    def test_color_profile_is_isolated_and_modes_are_validated_before_capture(self):
        code, data = self.request('GET', '/color-profile')
        self.assertEqual(code, 200)
        self.assertFalse(data['available'])
        with patch.object(self.server, 'capture') as capture:
            for invalid in ('unknown', True, [], {}):
                code, _ = self.request('POST', '/capture', {'color_mode': invalid})
                self.assertEqual(code, 400)
            capture.assert_not_called()

    def test_calibration_requires_white_confirmation_and_respects_capture_lock(self):
        with patch.object(self.server, 'calibrate_color') as calibrate:
            for body in ({}, {'confirm_white': False}, {'confirm_white': 'true'}):
                self.assertEqual(self.request('POST', '/color-profile/calibrate', body)[0], 400)
            self.assertEqual(self.request('POST', '/color-profile/calibrate',
                                         {'confirm_white': True},
                                         {'Origin': 'http://elsewhere'})[0], 403)
            calibrate.assert_not_called()
            self.server.lock.acquire()
            try:
                self.assertEqual(self.request('POST', '/color-profile/calibrate',
                                             {'confirm_white': True})[0], 409)
            finally:
                self.server.lock.release()
            calibrate.assert_not_called()

    def test_calibration_uses_separate_holdout_without_classification_trials(self):
        with patch('ml.predict.Classifier') as classifier:
            metadata = self.calibrate_fixture()
            classifier.assert_not_called()
        self.assertEqual(self.server.trials.recent(), [])
        code, data = self.request('GET', '/color-profile')
        self.assertEqual(code, 200)
        self.assertTrue(data['available'])
        self.assertEqual(data['profile_id'], metadata['profile_id'])
        self.assertIn('validation', data)
        self.assertFalse(self.server.lock.locked())

    def test_failed_recalibration_keeps_previous_active_profile(self):
        from PIL import Image
        previous = self.calibrate_fixture()
        saved = self.calibration_path.read_bytes()
        def dark_capture(identifier):
            photo, source, settings = self.white_capture(identifier)
            Image.new('RGB', (160, 120), (3, 3, 3)).save(photo)
            return photo, source, settings
        with patch.object(self.server, 'capture_raw', side_effect=dark_capture):
            code, _ = self.request('POST', '/color-profile/calibrate',
                                    {'confirm_white': True})
        self.assertEqual(code, 503)
        self.assertEqual(self.calibration_path.read_bytes(), saved)
        self.assertEqual(self.request('GET', '/color-profile')[1]['profile_id'],
                         previous['profile_id'])
        self.assertFalse(self.server.lock.locked())
        self.assertEqual(self.server.trials.recent(), [])

    def test_calibrated_capture_without_profile_does_not_touch_camera(self):
        with patch.object(self.server, 'capture_raw') as capture:
            code, _ = self.request('POST', '/capture', {'color_mode': 'calibrated'})
        self.assertEqual(code, 503)
        capture.assert_not_called()
        self.assertEqual(self.server.trials.recent(), [])

    def test_calibrated_capture_preserves_original_and_disagreement_is_uncertain(self):
        from PIL import Image, ImageDraw
        self.calibrate_fixture()
        fixture = Path(self.temp.name) / 'colored_object.jpg'
        photo = Image.new('RGB', (160, 120), (180, 165, 175))
        ImageDraw.Draw(photo).rectangle((50, 25, 110, 100), fill=(185, 45, 65))
        photo.save(fixture)
        original_bytes = fixture.read_bytes()
        def colored_capture(identifier):
            dest, source, settings = self.white_capture(identifier)
            shutil.copyfile(fixture, dest)
            return dest, source, settings
        class Model:
            def predict(model, path):
                return {'category': 'metal' if path.suffix == '.png' else 'plastic',
                        'score': 0.99, 'decision': 'candidate'}
        self.server.classifier = Model()
        with patch.object(self.server, 'capture_raw', side_effect=colored_capture):
            code, data = self.request('POST', '/capture',
                                      {'expected': 'glass', 'color_mode': 'calibrated'})
        self.assertEqual(code, 200, data)
        prediction = data['prediction']
        self.assertEqual(prediction['decision'], 'uncertain')
        self.assertEqual(prediction['raw_prediction']['category'], 'plastic')
        raw = Path(self.temp.name) / (data['id'] + '.jpg')
        corrected = Path(self.temp.name) / (data['id'] + '.filtered.png')
        self.assertEqual(raw.read_bytes(), original_bytes)
        with Image.open(raw) as untouched, Image.open(corrected) as changed:
            self.assertEqual(changed.size, (160, 120))
            self.assertNotEqual(changed.convert('RGB').tobytes(),
                                untouched.convert('RGB').tobytes())
        rows = self.server.trials.recent()
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]['expected'], 'glass')
        self.assertEqual(rows[0]['prediction']['decision'], 'uncertain')


if __name__ == '__main__':
    unittest.main()
