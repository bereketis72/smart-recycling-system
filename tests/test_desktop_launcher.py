import io
import os
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from scripts import desktop_launcher as launcher
from scripts.service_identity import identity
from scripts.start_mobile import configure_storage
from scripts import start_mobile
from backend.app import create_app
from fastapi.testclient import TestClient
import tempfile
from pathlib import Path


class LauncherTests(unittest.TestCase):
    def test_no_camera_or_multiple_cameras_never_falls_back(self):
        for ports in ([], [SimpleNamespace(device='COM8', vid=0x1a86), SimpleNamespace(device='COM9', vid=0x1a86)]):
            with self.assertRaises(ValueError):
                launcher.camera_port('', ports)

    def test_explicit_camera_must_exist(self):
        ports = [SimpleNamespace(device='COM9', vid=0x1a86)]
        self.assertEqual(launcher.camera_port('com9', ports), 'COM9')
        with self.assertRaises(ValueError):
            launcher.camera_port('COM5', ports)

    def test_fixture_wrong_project_and_old_service_rejected(self):
        expected = {**identity('btu-camera'), 'test_mode': False, 'serial_port': 'COM9'}
        self.assertTrue(launcher.compatible(expected, expected))
        for actual in ({'service': 'btu-camera'}, {**expected, 'test_mode': True},
                       {**expected, 'project_root': 'another-project'},
                       {**expected, 'serial_port': 'COM8'}, None):
            self.assertFalse(launcher.compatible(actual, expected))

    def test_occupied_non_http_port_not_started_or_killed(self):
        with patch.object(launcher, 'urlopen', side_effect=OSError), patch.object(launcher.socket, 'socket') as sock, patch.object(launcher.subprocess, 'Popen') as popen:
            sock.return_value.__enter__.return_value.connect_ex.return_value = 0
            with self.assertRaises(RuntimeError):
                launcher.start_service('x', 'x', 8890, [], identity('x'))
            popen.assert_not_called()

    def test_check_never_contacts_service_or_launches_process(self):
        with patch.object(launcher, 'requirements', return_value=[]), patch.object(launcher, 'probe') as probe, patch.object(launcher.subprocess, 'Popen') as popen, patch.object(launcher.sys, 'argv', ['launcher', '--check']), patch('sys.stdout', new_callable=io.StringIO):
            launcher.main()
            probe.assert_not_called()
            popen.assert_not_called()

    def test_missing_dependency_stops_before_services(self):
        with patch.object(launcher, 'requirements', return_value=['Eksik Python paketi: serial']), patch.object(launcher, 'probe') as probe, patch.object(launcher.sys, 'argv', ['launcher']), patch('sys.stdout', new_callable=io.StringIO):
            with self.assertRaisesRegex(RuntimeError, 'serial'):
                launcher.main()
            probe.assert_not_called()

    def test_sqlite_ignores_inherited_real_database(self):
        with patch.dict(os.environ, {'BTU_SQLSERVER_CONNECTION': 'do-not-connect', 'BTU_MODE': 'device'}):
            configure_storage('sqlite')
            self.assertNotIn('BTU_SQLSERVER_CONNECTION', os.environ)
            self.assertEqual(os.environ['BTU_MODE'], 'demo')

    def test_reuses_only_matching_service_without_spawn(self):
        with patch.object(launcher, 'probe', return_value=True), patch.object(launcher.subprocess, 'Popen') as popen:
            launcher.start_service('x', 'x', 8890, [], identity('x'))
            popen.assert_not_called()

    def test_new_service_keeps_paths_with_spaces_as_arguments(self):
        with tempfile.TemporaryDirectory(prefix='btu launcher ') as folder:
            with patch.object(launcher, 'ROOT', Path(folder)), patch.object(launcher, 'probe', side_effect=[False, False, True]), patch.object(launcher.time, 'sleep'), patch.object(launcher.subprocess, 'Popen') as popen:
                popen.return_value.poll.return_value = None
                popen.return_value.pid = 123
                launcher.start_service('camera', 'scripts.start_camera_panel', 8890, ['--serial', 'COM9'], identity('btu-camera'))
                self.assertEqual(popen.call_args.args[0], [launcher.sys.executable, '-m', 'scripts.start_camera_panel', '--serial', 'COM9'])
                self.assertEqual(popen.call_args.kwargs['cwd'], Path(folder))

    def test_mobile_health_role_and_read_only_api_in_memory(self):
        # No SQL config, USB, service process or persistent database is used.
        app = create_app(':memory:')
        with patch.object(start_mobile, 'configured_app', return_value=app), patch.object(start_mobile.uvicorn, 'run') as run, patch.object(launcher.sys, 'argv', ['mobile', '--storage', 'sqlite']), patch.dict(os.environ, {}, clear=True):
            start_mobile.main()
            with TestClient(run.call_args.args[0]) as client:
                health = client.get('/health').json()
                self.assertTrue(launcher.compatible(health, {**identity('btu-mobile'), 'storage': 'sqlite', 'mode': 'demo'}))
                self.assertEqual(client.get('/mobile/').status_code, 200)
                self.assertEqual(client.post('/api/v1/events', json={}).status_code, 405)


if __name__ == '__main__':
    unittest.main()
