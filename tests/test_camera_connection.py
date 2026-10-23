"""Offline fault injection; never opens a real USB device."""
import io
import itertools
import json
import tempfile
import unittest
from contextlib import redirect_stdout,redirect_stderr
from pathlib import Path
from unittest.mock import patch,Mock
import serial
from scripts import camera_usb_check as usb
from scripts.camera_errors import CameraConnectionError,from_helper,MARKER


class FakePort:
    def __init__(self,status=b'BTU_STATUS ready=1 pid=0x5640\n',flash=b'BTU_FLASH enabled=1 error=0\n',header=None,data=None):
        if data is None:
            from PIL import Image
            buffer=io.BytesIO();Image.new('RGB',(640,480),'white').save(buffer,format='JPEG');data=buffer.getvalue()
        self.status=status;self.flash=flash;self.header=header;self.data=data
        self.lines=[];self.writes=[];self.closed=False
    def open(self):pass
    def __enter__(self):return self
    def __exit__(self,*args):self.closed=True
    def reset_input_buffer(self):pass
    def write(self,command):
        self.writes.append(command)
        if command==b'STATUS\n':self.lines.append(self.status)
        elif command==b'FLASH 1\n':self.lines.append(self.flash)
        elif command==b'FLASH 0\n':self.lines.append(b'BTU_FLASH enabled=0 error=0\n')
        elif command.startswith(b'WB '):self.lines.extend([b'boot noise\n',b'BTU_ISP lenc=0\n',b'BTU_WB error=0\n'])
        elif command.startswith((b'LENC ',b'BARS ')):self.lines.append(b'BTU_CONFIG error=0\n')
        elif command==b'CAPTURE\n':self.lines.append(self.header if self.header is not None else f'BTU_JPEG {len(self.data)} 640 480\n'.encode())
    def readline(self):return self.lines.pop(0) if self.lines else b''
    def read(self,count):
        data=self.data[:count];self.data=self.data[count:];return data


class CameraConnectionTests(unittest.TestCase):
    def run_helper(self,port,arguments):
        tick=itertools.count()
        with patch.object(usb.serial,'Serial',return_value=port),patch.object(usb.sys,'argv',['camera_usb_check']+arguments),patch.object(usb.time,'sleep'),patch.object(usb.time,'monotonic',side_effect=lambda:next(tick)*.1),redirect_stdout(io.StringIO()),redirect_stderr(io.StringIO()):
            usb.main()

    def test_busy_and_missing_ports_have_different_actions(self):
        for detail,code in [("PermissionError(13, 'Access is denied')",'port_busy'),('FileNotFoundError(2)','device_missing')]:
            port=FakePort();port.open=Mock(side_effect=serial.SerialException(detail))
            with self.assertRaises(CameraConnectionError) as error:self.run_helper(port,['--flash-capture'])
            self.assertEqual(error.exception.code,code)
            self.assertEqual(port.writes,[])

    def test_missing_status_does_not_send_flash_or_reset(self):
        port=FakePort(status=b'')
        with self.assertRaises(CameraConnectionError) as error:self.run_helper(port,['--flash-capture'])
        self.assertEqual(error.exception.code,'status_timeout')
        self.assertEqual(port.writes,[b'STATUS\n'])
        self.assertTrue(port.closed)

    def test_changed_flash_protocol_stops_before_capture(self):
        port=FakePort(flash=b'BTU_FLASH auto=1 error=0\n')
        with self.assertRaises(CameraConnectionError) as error:self.run_helper(port,['--flash-capture'])
        self.assertEqual(error.exception.code,'protocol_mismatch')
        self.assertNotIn(b'CAPTURE\n',port.writes)
        self.assertEqual(port.writes[-1],b'FLASH 0\n')

    def test_usb_disconnect_and_cleanup_failure_preserve_first_error(self):
        port=Mock();port.write.side_effect=serial.SerialException('disconnected')
        with redirect_stderr(io.StringIO()),self.assertRaisesRegex(CameraConnectionError,'başlatılamamış'):
            with usb.capture_flash_cleanup(port,True):raise CameraConnectionError('camera_not_ready')

    def test_broken_frame_is_not_saved_and_flash_is_closed(self):
        for header,data in [(b'BTU_JPEG bad 640 480\n',b''),(b'BTU_JPEG 8 640 480\n',b'\xff\xd8x'),(None,b'\xff\xd8junk\xff\xd9')]:
            port=FakePort(header=header,data=data)
            with tempfile.TemporaryDirectory() as tmp:
                dest=Path(tmp)/'bad.jpg'
                with self.assertRaises(CameraConnectionError) as error:self.run_helper(port,['--flash-capture','--output',str(dest)])
                self.assertEqual(error.exception.code,'invalid_image')
                self.assertFalse(dest.exists())
            self.assertEqual(port.writes[-1],b'FLASH 0\n')

    def test_success_tolerates_status_noise_then_closes_flash_and_port(self):
        port=FakePort()
        with tempfile.TemporaryDirectory() as tmp:
            dest=Path(tmp)/'ok.jpg'
            self.run_helper(port,['--flash-capture','--mode','1','--lenc','0','--output',str(dest)])
            self.assertTrue(dest.exists())
        self.assertEqual(port.writes[-1],b'FLASH 0\n')
        self.assertTrue(port.closed)
        self.assertEqual(port.write_timeout,3)

    def test_structured_failure_reaches_panel(self):
        error=from_helper('',MARKER+json.dumps({'code':'protocol_mismatch'}),'COM_TEST')
        self.assertEqual(error.code,'protocol_mismatch')
        self.assertIn('uyumlu değil',str(error))


if __name__=='__main__':unittest.main()
