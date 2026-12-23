"""Local USB capture, desktop inference and separate durable camera trial records."""
import argparse,hashlib,json,re,shutil,sqlite3,subprocess,sys,threading,time,uuid
from datetime import datetime,timezone
from contextlib import closing
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit,parse_qs
from urllib.request import Request,urlopen
from scripts.camera_errors import CameraConnectionError,from_helper
from scripts.service_identity import identity
ROOT=Path(__file__).resolve().parents[1]
LABELS={'glass':'Cam','metal':'Metal','plastic':'Plastik','paper':'Kağıt','other':'Diğer'}

class CalibrationError(RuntimeError):
    def __init__(self,message,reference_id):
        super().__init__(message)
        self.reference_id=reference_id

class Trials:
    def __init__(self,folder):
        self.folder=Path(folder).resolve()
        if not self.folder.is_relative_to(ROOT):raise ValueError('Records must stay in workspace')
        self.folder.mkdir(parents=True,exist_ok=True);self.db=self.folder/'trials.sqlite3'
        with closing(sqlite3.connect(self.db)) as c, c:
            c.execute('CREATE TABLE IF NOT EXISTS trials (id TEXT PRIMARY KEY, recorded_at TEXT NOT NULL, expected TEXT, source TEXT NOT NULL, prediction TEXT NOT NULL)')
    def save(self,identifier,expected,source,prediction):
        with closing(sqlite3.connect(self.db)) as c, c:
            c.execute('INSERT INTO trials VALUES (?,?,?,?,?)',(identifier,datetime.now(timezone.utc).isoformat(),expected,source,json.dumps(prediction,ensure_ascii=False)))
    def recent(self):
        with closing(sqlite3.connect(self.db)) as c:
            rows=c.execute('SELECT id,recorded_at,expected,source,prediction FROM trials ORDER BY recorded_at DESC LIMIT 30').fetchall()
        return [dict(id=r[0],recorded_at=r[1],expected=r[2],source=r[3],prediction=json.loads(r[4])) for r in rows]

class PanelServer(ThreadingHTTPServer):
    def __init__(self,port,serial_port,store,test_image=None,calibration_path=None,wb_mode=1,lenc=0,auto_ch340=False,wifi_ip=None,wifi_key=None,artifacts=None):
        if type(wb_mode) is not int or wb_mode not in range(5) or type(lenc) is not int or lenc not in (0,1):
            raise ValueError('Invalid camera WB/LENC configuration')
        self.wb_mode=wb_mode;self.lenc=lenc;self.auto_ch340=bool(auto_ch340)
        self.wifi_ip=wifi_ip.strip() if wifi_ip else None
        self.wifi_key=wifi_key
        if self.wifi_ip and not self.wifi_key:
            prep=ROOT/'data/wifi/preparation.json'
            if prep.is_file():
                self.wifi_key=json.loads(prep.read_text(encoding='utf-8')).get('test_key')
        self.serial_port=serial_port;self.trials=Trials(store);self.test_image=test_image
        self.lock=threading.Lock();self.classifier=None
        self.artifacts=Path(artifacts).resolve() if artifacts is not None else None
        if self.artifacts is not None and not self.artifacts.is_relative_to(ROOT):
            raise ValueError('Candidate model must stay in workspace')
        self.flash_until=0
        self.calibration_path=Path(calibration_path) if calibration_path is not None else ROOT/'data/camera_calibration/active_profile.json'
        if not self.calibration_path.resolve().is_relative_to(ROOT):raise ValueError('Calibration must stay in workspace')
        super().__init__(('127.0.0.1',port),Handler)

    def load_profile(self):
        from ml.spatial_color import VERSION
        try:
            profile=json.loads(self.calibration_path.read_text(encoding='utf-8'))
            if profile.get('version')!=VERSION or not profile.get('independently_validated'):
                return None
            return profile
        except (OSError,ValueError,AttributeError):return None

    def profile_info(self):
        profile=self.load_profile()
        if profile is None:return {'available':False}
        return {key:profile.get(key) for key in ('profile_id','validation','reference_id','validation_id','created_at')}|{'available':True}

    def flash_active(self):
        return time.monotonic()<self.flash_until

    def resolve_serial_port(self):
        if self.wifi_ip and not self.test_image:
            return f'Wi-Fi ({self.wifi_ip})'
        if not self.auto_ch340 or self.test_image:
            return self.serial_port
        try:
            pio_tools = ROOT / 'data/pio_tools'
            if pio_tools.exists() and str(pio_tools) not in sys.path:
                sys.path.insert(0, str(pio_tools))
            import serial.tools.list_ports as lp
            ports = list(lp.comports())
            if any(p.device.upper() == str(self.serial_port).upper() for p in ports):
                return self.serial_port
            ch340 = [p.device for p in ports if 'CH340' in (p.description or '').upper()]
            if len(ch340) == 1:
                self.serial_port = ch340[0]
        except Exception:
            pass
        return self.serial_port

    def set_flash(self,enabled):
        if self.wifi_ip and not self.test_image:
            req=Request(f'http://{self.wifi_ip}/flash?enabled={int(enabled)}',data=b'{}',headers={'X-BTU-Key':self.wifi_key or '','Content-Type':'application/json'},method='POST')
            try:
                with urlopen(req,timeout=10) as r:r.read()
            except Exception as exc:raise CameraConnectionError('capture_timeout',self.wifi_ip) from exc
            self.flash_until=time.monotonic()+15 if enabled else 0
            return {'enabled':enabled,'timeout_seconds':15 if enabled else 0,'test_mode':False,'transport':'wifi'}
        port_name = self.resolve_serial_port()
        if not self.test_image:
            try:result=subprocess.run([sys.executable,'-m','scripts.camera_usb_check','--port',port_name,'--flash',str(int(enabled)),'--control-only'],cwd=ROOT,capture_output=True,text=True,encoding='utf-8',errors='replace',timeout=20)
            except subprocess.TimeoutExpired as exc:raise CameraConnectionError('capture_timeout',port_name) from exc
            if result.returncode or f'BTU_FLASH enabled={int(enabled)}' not in result.stdout:
                print(result.stdout+result.stderr,flush=True)
                raise from_helper(result.stdout,result.stderr,port_name) if result.returncode else CameraConnectionError('protocol_mismatch',port_name)
        self.flash_until=time.monotonic()+15 if enabled else 0
        return {'enabled':enabled,'timeout_seconds':15 if enabled else 0,'test_mode':bool(self.test_image)}

    def capture_raw(self,identifier,flash_capture=False):
        port_name = self.resolve_serial_port()
        flash=int(flash_capture or self.flash_active())
        dest=self.trials.folder/(identifier+'.jpg')
        if self.test_image:
            shutil.copyfile(self.test_image,dest);source='test_fixture'
            settings={'sensor_pid':'fixture','wb_mode':self.wb_mode,'lenc':self.lenc,'colorbar':0,'orientation':'native','flash':flash}
        elif self.wifi_ip:
            url=f'http://{self.wifi_ip}/capture?flash={int(flash_capture or flash)}&wb_mode={self.wb_mode}&lenc={self.lenc}'
            req=Request(url,headers={'X-BTU-Key':self.wifi_key or ''},method='GET')
            try:
                with urlopen(req,timeout=20) as resp:
                    jpeg_bytes=resp.read()
                    pid=(resp.headers.get('X-Sensor-Pid') or '0x5640').lower()
            except Exception as exc:
                raise CameraConnectionError('capture_timeout',f'Wi-Fi:{self.wifi_ip}') from exc
            if len(jpeg_bytes)<200 or not jpeg_bytes.startswith(b'\xff\xd8'):
                raise RuntimeError('Wi-Fi kameradan geçerli JPEG alınamadı.')
            dest.write_bytes(jpeg_bytes)
            source='wifi_camera'
            settings={'sensor_pid':pid,'wb_mode':self.wb_mode,'lenc':self.lenc,'colorbar':0,'orientation':'native','flash':flash}
        else:
            command=[sys.executable,'-m','scripts.camera_usb_check','--port',port_name,'--mode',str(self.wb_mode),'--lenc',str(self.lenc),'--bars','0','--flash',str(flash),'--output',str(dest)]
            if flash_capture:command.append('--flash-capture')
            try:result=subprocess.run(command,cwd=ROOT,capture_output=True,text=True,encoding='utf-8',errors='replace',timeout=80)
            except subprocess.TimeoutExpired as exc:raise CameraConnectionError('capture_timeout',port_name) from exc
            if result.returncode:
                print(result.stdout+result.stderr,flush=True)
                raise from_helper(result.stdout,result.stderr,port_name)
            source='usb_camera'
            sensor=re.search(r'pid=(0x[0-9a-fA-F]+)',result.stdout)
            settings={'sensor_pid':sensor.group(1).lower() if sensor else 'unknown','wb_mode':self.wb_mode,'lenc':self.lenc,'colorbar':0,'orientation':'native','flash':flash}
        return dest,source,settings

    def calibrate_color(self):
        if self.flash_active():raise RuntimeError('Beyaz referans ayarı için önce flaşı kapat.')
        from PIL import Image
        from ml.spatial_color import build_profile,apply_profile,neutral_metrics
        identifier,validation_id=str(uuid.uuid4()),str(uuid.uuid4())
        reference,source,settings=self.capture_raw(identifier)
        if settings.get('sensor_pid')=='unknown':raise RuntimeError('Kamera kimliği okunamadı; renk profili kaydedilmedi.')
        try:
            with Image.open(reference) as image:
                profile=build_profile(image,source_id=identifier,settings=settings)
            validation,validation_source,validation_settings=self.capture_raw(validation_id)
            if source!=validation_source:raise ValueError('Reference source changed')
            with Image.open(validation) as image:
                before=neutral_metrics(image)
                corrected=apply_profile(image,profile,settings=validation_settings)
                after=neutral_metrics(corrected)
            raw_error=before['mean_abs_log_chroma'];corrected_error=after['mean_abs_log_chroma']
            ratio=corrected_error/max(raw_error,0.005)
            if corrected_error>0.035 or after['p95_abs_log_chroma']>0.09 or (raw_error>0.04 and ratio>0.55):
                raise ValueError('Independent white check did not improve enough')
        except ValueError as exc:
            print('Calibration rejected: '+str(exc),flush=True)
            raise CalibrationError('Beyaz referans uygun değil. Görüntüde koyu, desenli veya keskin renk geçişli alanlar var; kâğıt tüm görüntüyü doldurmalı ve gölgede kalmamalı. Önceki profil korundu.',identifier) from exc
        corrected.save(self.trials.folder/(validation_id+'.filtered.png'))
        profile.update(profile_id=str(uuid.uuid4()),reference_id=identifier,validation_id=validation_id,
                       created_at=datetime.now(timezone.utc).isoformat(),independently_validated=True,
                       validation={'before':before,'after':after,'improvement_percent':round(100*(1-ratio),2),
                                   'scope':'separate_neutral_frame_only','colored_objects_validated':False},
                       reference_sha256=hashlib.sha256(reference.read_bytes()).hexdigest())
        self.calibration_path.parent.mkdir(parents=True,exist_ok=True)
        # Keep previous revisions; replace the active file only after validation.
        archive=self.calibration_path.parent/(profile['profile_id']+'.json')
        encoded=json.dumps(profile,ensure_ascii=False,allow_nan=False,indent=2)
        archive.write_text(encoded,encoding='utf-8')
        temporary=self.calibration_path.with_suffix('.tmp')
        temporary.write_text(encoded,encoding='utf-8');temporary.replace(self.calibration_path)
        return self.profile_info()

    def capture(self,expected,color_filter=False,color_filter_strength='mild',color_mode=None,flash_capture=False):
        from PIL import Image
        mode=color_mode or ('gray_world' if color_filter else 'raw')
        profile=self.load_profile() if mode=='calibrated' else None
        if mode=='calibrated' and profile is None:
            raise RuntimeError('Önce beyaz referansla renk kalibrasyonu yap. Geçerli profil yok.')
        identifier=str(uuid.uuid4());start=time.monotonic()
        if flash_capture:
            try:dest,source,settings=self.capture_raw(identifier,flash_capture=True)
            finally:self.flash_until=0
        else:dest,source,settings=self.capture_raw(identifier)
        if self.classifier is None:
            from ml.predict import Classifier
            self.classifier=Classifier(artifacts=self.artifacts) if self.artifacts is not None else Classifier()
        prediction=self.classifier.predict(dest)
        prediction['capture_flash']=bool(settings.get('flash',0))
        if mode!='raw':
            filtered=self.trials.folder/(identifier+'.filtered.png')
            with Image.open(dest) as photo:
                if mode=='calibrated':
                    from ml.spatial_color import apply_profile
                    try:corrected=apply_profile(photo,profile,settings=settings)
                    except ValueError as exc:raise RuntimeError('Kamera ayarı/profil uyuşmuyor; yeniden renk kalibrasyonu gerekli.') from exc
                else:
                    from ml.color_filter import correct_color
                    corrected=correct_color(photo,color_filter_strength)
                corrected.save(filtered)
            original=prediction
            prediction=self.classifier.predict(filtered)
            prediction['color_filter']=profile['version'] if mode=='calibrated' else 'bounded_gray_world_v1'
            prediction['color_filter_strength']=color_filter_strength
            prediction['color_mode']=mode
            if profile:prediction['color_profile_id']=profile['profile_id']
            prediction['raw_prediction']=original
            if prediction['category']!=original['category']:
                prediction['decision']='uncertain'
                prediction['filter_disagreement']=True
        prediction['capture_flash']=bool(settings.get('flash',0))
        prediction['camera_settings']=settings
        self.trials.save(identifier,expected,source,prediction)
        return dict(id=identifier,seconds=round(time.monotonic()-start,1),prediction=prediction,source=source)

class Handler(BaseHTTPRequestHandler):
    def respond(self,code,data,kind='application/json; charset=utf-8'):
        if not isinstance(data,bytes):data=json.dumps(data,ensure_ascii=False,allow_nan=False).encode()
        self.send_response(code);self.send_header('Content-Type',kind);self.send_header('Cache-Control','no-store')
        self.send_header('Content-Length',str(len(data)));self.end_headers();self.wfile.write(data)
    def do_GET(self):
        url=urlsplit(self.path)
        if url.path=='/':return self.respond(200,(ROOT/'web/camera.html').read_bytes(),'text/html; charset=utf-8')
        if url.path=='/history':return self.respond(200,self.server.trials.recent())
        if url.path=='/health':return self.respond(200,{**identity('btu-camera'),'serial_port':self.server.resolve_serial_port(),'test_mode':bool(self.server.test_image),'wb_mode':self.server.wb_mode,'lenc':self.server.lenc})
        if url.path=='/color-profile':return self.respond(200,self.server.profile_info())
        if url.path=='/image':
            try:
                identifier=str(uuid.UUID(parse_qs(url.query).get('id',[''])[0]))
                filtered=parse_qs(url.query).get('filtered',['0'])[0]=='1'
                suffix='.filtered.png' if filtered else '.jpg'
                return self.respond(200,(self.server.trials.folder/(identifier+suffix)).read_bytes(),'image/png' if filtered else 'image/jpeg')
            except (ValueError,OSError):pass
        self.respond(404,{'error':'Kayıt bulunamadı.'})
    def do_POST(self):
        if self.path not in ('/capture','/color-profile/calibrate','/flash'):return self.respond(404,{'error':'Adres bulunamadı.'})
        origin=self.headers.get('Origin')
        if origin and origin!=f'http://127.0.0.1:{self.server.server_port}':return self.respond(403,{'error':'Geçersiz kaynak.'})
        try:
            size=int(self.headers.get('Content-Length','0'))
            if not 0<size<=4096:raise ValueError()
            body=json.loads(self.rfile.read(size))
            if not isinstance(body,dict):raise ValueError()
            if self.path=='/flash' and type(body.get('enabled')) is not bool:raise ValueError()
            flash_capture=body.get('flash_capture',False)
            if type(flash_capture) is not bool:raise ValueError()
            if self.path=='/color-profile/calibrate':
                if body.get('confirm_white') is not True:raise ValueError()
            expected=body.get('expected')
            if expected is not None and expected not in LABELS:raise ValueError()
            color_filter=body.get('color_filter',False)
            if not isinstance(color_filter,bool):raise ValueError()
            strength=body.get('color_filter_strength','mild')
            if strength not in ('mild','strong'):raise ValueError()
            mode=body.get('color_mode')
            if mode is not None and mode not in ('raw','calibrated','gray_world'):raise ValueError()
        except (ValueError,AttributeError,TypeError):return self.respond(400,{'error':'Geçerli bir malzeme seç.'})
        if not self.server.lock.acquire(blocking=False):return self.respond(409,{'error':'Başka bir çekim sürüyor.'})
        resp_code=200;resp_body=None
        try:
            if self.path=='/flash':
                resp_body=self.server.set_flash(body['enabled'])
            elif self.path=='/color-profile/calibrate':
                resp_body=self.server.calibrate_color()
            else:
                if mode is None and 'color_filter' not in body:
                    mode='calibrated' if self.server.load_profile() else 'raw'
                resp_body=self.server.capture(expected,color_filter=color_filter,color_filter_strength=strength,color_mode=mode,flash_capture=flash_capture)
        except CameraConnectionError as e:resp_code,resp_body=503,{'error':str(e),'error_code':e.code}
        except subprocess.TimeoutExpired:resp_code,resp_body=504,{'error':'Çekim zaman aşımına uğradı.'}
        except CalibrationError as e:resp_code,resp_body=503,{'error':str(e),'reference_id':e.reference_id}
        except Exception as e:
            print(repr(e),flush=True)
            resp_code,resp_body=503,{'error':str(e) if isinstance(e,RuntimeError) else 'Fotoğraf analizi tamamlanamadı. Sunucu kaydını kontrol et.'}
        finally:self.server.lock.release()
        self.respond(resp_code,resp_body)

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--port',type=int,default=8890)
    parser.add_argument('--serial',default='COM5');parser.add_argument('--store',type=Path,default=ROOT/'data/camera_trials')
    parser.add_argument('--test-image',type=Path)
    parser.add_argument('--artifacts',type=Path,help='Explicit candidate model folder; does not replace active artifacts')
    parser.add_argument('--wb-mode',type=int,choices=range(5),default=1)
    parser.add_argument('--lenc',type=int,choices=(0,1),default=0)
    parser.add_argument('--auto-ch340',action='store_true')
    parser.add_argument('--wifi-ip',default=None,help='Use Wi-Fi ESP32-CAM IP instead of USB serial')
    args=parser.parse_args()
    server=PanelServer(args.port,args.serial,args.store,args.test_image,wb_mode=args.wb_mode,lenc=args.lenc,auto_ch340=args.auto_ch340,wifi_ip=args.wifi_ip,artifacts=args.artifacts)
    print(f'BTU Kamera: http://127.0.0.1:{server.server_port}',flush=True)
    try:server.serve_forever()
    except KeyboardInterrupt:pass
    finally:server.server_close()
if __name__=='__main__':main()
