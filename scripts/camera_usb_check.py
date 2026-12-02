"""Read status and one framed JPEG from the standalone USB camera firmware."""
import argparse
import json
import sys
import io
import time
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
_PIO_TOOLS = ROOT / 'data/pio_tools'
if _PIO_TOOLS.exists() and str(_PIO_TOOLS) not in sys.path:
    sys.path.insert(0, str(_PIO_TOOLS))
import serial
from contextlib import contextmanager
from scripts.camera_errors import CameraConnectionError, MARKER

def read_ack(port,prefix):
    deadline=time.monotonic()+3
    while time.monotonic()<deadline:
        line=port.readline()
        if line.startswith(prefix):
            print(line.decode(errors='replace').strip(),flush=True)
            if b'error=0' not in line.split():raise CameraConnectionError('protocol_mismatch')
            return line
        if line.startswith(b'BTU_ERROR'):raise CameraConnectionError('protocol_mismatch')
    raise CameraConnectionError('protocol_mismatch')

@contextmanager
def capture_flash_cleanup(port, enabled):
    original_error=False
    try:
        yield
    except BaseException:
        original_error=True
        raise
    finally:
        if (enabled() if callable(enabled) else enabled):
            try:
                port.write(b'FLASH 0\n')
                deadline=time.monotonic()+3
                while time.monotonic()<deadline:
                    line=port.readline()
                    if line.startswith(b'BTU_FLASH enabled=0 ') and b'error=0' in line:
                        print(line.decode(errors='replace').strip(),flush=True)
                        break
                else:raise CameraConnectionError('flash_off_unconfirmed')
            except Exception as exc:
                if not original_error:raise CameraConnectionError('flash_off_unconfirmed') from exc
                print('BTU_HOST_WARNING flash_off_unconfirmed',file=sys.stderr,flush=True)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--port', default='COM5')
    parser.add_argument('--mode', type=int, choices=range(5))
    parser.add_argument('--lenc', type=int, choices=(0,1))
    parser.add_argument('--bars', type=int, choices=(0,1))
    parser.add_argument('--flash', type=int, choices=(0,1))
    parser.add_argument('--control-only', action='store_true')
    parser.add_argument('--flash-capture', action='store_true', help='Turn flash on for capture and always request off before closing USB')
    parser.add_argument('--output', default='data/camera_test/first_capture.jpg')
    args = parser.parse_args()
    port = serial.Serial()
    port.port = args.port
    port.baudrate = 115200
    port.timeout = 1
    port.write_timeout = 3
    port.dtr = False
    port.rts = False
    try:port.open()
    except serial.SerialException as exc:
        detail=str(exc)
        if 'PermissionError' in detail or 'Access is denied' in detail:
            raise CameraConnectionError('port_busy',args.port) from exc
        if 'FileNotFoundError' in detail or 'cannot find' in detail.lower():
            raise CameraConnectionError('device_missing',args.port) from exc
        raise CameraConnectionError('usb_io',args.port) from exc
    if args.flash_capture:args.flash=1
    flash_state={'requested':False}
    with port, capture_flash_cleanup(port,lambda:args.flash_capture and flash_state['requested']):
        time.sleep(2)
        port.reset_input_buffer()
        port.write(b'STATUS\n')
        deadline = time.monotonic()+10
        while time.monotonic()<deadline:
            line = port.readline()
            if line:
                print(line.decode('utf-8', errors='replace').strip(), flush=True)
            if line.startswith(b'BTU_STATUS'):
                if b'ready=1' not in line.split():
                    raise CameraConnectionError('camera_not_ready',args.port)
                break
        else:
            raise CameraConnectionError('status_timeout',args.port)
        if args.flash is not None:
            flash_state['requested']=args.flash==1
            port.write(f'FLASH {args.flash}\n'.encode())
            line=read_ack(port,b'BTU_FLASH ')
            if f'enabled={args.flash}'.encode() not in line.split():
                raise CameraConnectionError('protocol_mismatch',args.port)
        if args.control_only:
            return
        if args.mode is not None:
            port.write(f'WB {args.mode}\n'.encode())
            read_ack(port,b'BTU_WB ')
        for name,value in (('LENC',args.lenc),('BARS',args.bars)):
            if value is not None:
                port.write(f'{name} {value}\n'.encode())
                read_ack(port,b'BTU_CONFIG ')
        port.write(b'CAPTURE\n')
        deadline=time.monotonic()+10
        while time.monotonic()<deadline:
            line=port.readline()
            if line.startswith(b'BTU_ERROR'):
                raise CameraConnectionError('camera_not_ready',args.port)
            if line.startswith(b'BTU_JPEG '):
                try:
                    _,size,width,height=line.split()
                    size=int(size)
                    if not (0<int(width)<=4096 and 0<int(height)<=4096):raise ValueError()
                except ValueError as exc:raise CameraConnectionError('invalid_image',args.port) from exc
                if not 4<=size<=300000:
                    raise CameraConnectionError('invalid_image',args.port)
                data=bytearray()
                deadline=time.monotonic()+35
                while len(data)<size and time.monotonic()<deadline:
                    data.extend(port.read(size-len(data)))
                if len(data)!=size or not data.startswith(b'\xff\xd8') or not data.endswith(b'\xff\xd9'):
                    raise CameraConnectionError('invalid_image',args.port)
                from PIL import Image,UnidentifiedImageError
                try:
                    with Image.open(io.BytesIO(data)) as photo:
                        if photo.format!='JPEG' or photo.size!=(int(width),int(height)):
                            raise ValueError('JPEG dimensions disagree with header')
                        photo.load()
                except (OSError,ValueError,UnidentifiedImageError) as exc:
                    raise CameraConnectionError('invalid_image',args.port) from exc
                dest=ROOT/args.output
                dest.parent.mkdir(parents=True,exist_ok=True)
                dest.write_bytes(data)
                print(f'JPEG saved: {dest}; {width.decode()}x{height.decode()}; {size} bytes')
                return
        raise CameraConnectionError('capture_timeout',args.port)

if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')
    try:main()
    except (CameraConnectionError,serial.SerialException,OSError) as exc:
        error=exc if isinstance(exc,CameraConnectionError) else CameraConnectionError('usb_io')
        print(MARKER+json.dumps({'code':error.code,'message':str(error)},ensure_ascii=False),file=sys.stderr,flush=True)
        sys.exit(2)
