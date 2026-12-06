"""Separate MG995 lid and SG90 chute sites; a single shared USB owner."""
import json
import runpy
import threading
from pathlib import Path
from http.server import ThreadingHTTPServer

BASE = Path(__file__).resolve().parent
core = runpy.run_path(str(BASE / 'buyuk_servo_ekrani.py'), run_name='servo_shared_core')
controller = core['controller']

def lid_status(status):
    return dict(status, pin=status.get('lid_pin',26), angle=status.get('lid_angle',90),
                pulse_us=status.get('lid_pulse_us',0), closed_angle=status.get('lid_closed',90),
                open_angle=status.get('lid_open',90), hold_ms=status.get('lid_hold_ms',3000),
                step_ms=status.get('lid_step_ms',20), hold_close=status.get('lid_hold_close',False))

def translate(command, role):
    parts=command.strip().split()
    if not parts: raise ValueError('Boş komut')
    name=parts[0].upper()
    if role=='lid':
        if name in ('OPEN','CLOSE','CYCLE'): return {'OPEN':'LIDOPEN','CLOSE':'LIDCLOSE','CYCLE':'LIDCYCLE'}[name]
        if name=='CONFIG' and len(parts)==6: return 'LIDCONFIG '+' '.join(str(int(x)) for x in parts[1:])
        if name=='GOTO' and len(parts)==2: return 'LIDGOTO '+str(int(parts[1]))
        if name=='PIN' and len(parts)==2: return f"PINS {controller.status['pin']} {int(parts[1])}"
        if name in ('STATUS','STOP') and len(parts)==1: return name
    else:
        if name in ('BIN','SORT','GOTO','SAVEBIN','SETBINS','CONFIG','PINS','SWEEP','STATUS','STOP','MEASURE','MEASURESET'):
            # Channel configuration may never overwrite lid calibration.
            if name=='CONFIG':
                if len(parts)!=5: raise ValueError('Kanal ayarı dört değer bekler')
            if name=='PINS': return f"PINS {int(parts[1])} {controller.status['lid_pin']}"
            return ' '.join([name]+[str(int(x)) for x in parts[1:]])
    raise ValueError('Bu sayfada bu motor komutu kullanılamaz')

class SplitHandler(core['RequestHandler']):
    role='lid'
    def _send_json(self, payload, status=200):
        if self.role=='lid' and isinstance(payload,dict) and 'status' in payload:
            payload=dict(payload,status=lid_status(payload['status']))
        super()._send_json(payload,status)
    def do_GET(self):
        if self.path=='/' or self.path.startswith('/index'):
            body=(BASE / ('kapak.html' if self.role=='lid' else 'kanal.html')).read_bytes()
            self.send_response(200);self.send_header('Content-Type','text/html; charset=utf-8')
            self.send_header('Content-Length',str(len(body)));self.end_headers();self.wfile.write(body)
        else: super().do_GET()
    def do_POST(self):
        if self.path!='/api/command': return super().do_POST()
        try:
            payload=json.loads(self.rfile.read(int(self.headers.get('Content-Length','0'))))
            command=translate(payload.get('cmd','STATUS'),self.role)
            self._send_json(controller.send_command(command,wait_complete=bool(payload.get('wait_complete',False))))
        except (ValueError,KeyError,IndexError) as exc:
            self._send_json({'ok':False,'error':str(exc)},400)

class ChuteHandler(SplitHandler):
    role='chute'

def main():
    lid=ThreadingHTTPServer(('127.0.0.1',8897),SplitHandler)
    chute=ThreadingHTTPServer(('127.0.0.1',8898),ChuteHandler)
    threading.Thread(target=chute.serve_forever,daemon=True).start()
    try: lid.serve_forever()
    finally:
        chute.shutdown();controller.disconnect()

if __name__=='__main__': main()
