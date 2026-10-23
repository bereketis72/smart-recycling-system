"""Local photo upload demo for the real exported model. Does not control hardware."""
import base64
import binascii
import io
import json
from http.server import HTTPServer, BaseHTTPRequestHandler
from PIL import UnidentifiedImageError, Image
from .predict import Classifier, ROOT
from .decision_bridge import DecisionBridge


class Handler(BaseHTTPRequestHandler):
    classifier=None
    bridge=None

    def reply(self,value,status=200):
        body=json.dumps(value,ensure_ascii=False,allow_nan=False).encode('utf-8')
        self.send_response(status)
        self.send_header('Content-Type','application/json; charset=utf-8')
        self.send_header('Content-Length',str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path=='/':
            body=(ROOT/'web'/'model.html').read_bytes()
            self.send_response(200)
            self.send_header('Content-Type','text/html; charset=utf-8')
            self.send_header('Content-Length',str(len(body)))
            self.end_headers();self.wfile.write(body)
        elif self.path=='/api/model':
            self.reply(self.classifier.metadata)
        elif self.path=='/api/simulation':
            self.reply(self.bridge.controller.snapshot())
        else:
            self.reply({'error':'Adres bulunamadı'},404)

    def do_POST(self):
        if self.path not in ('/api/predict','/api/predict-simulate','/api/clear','/api/bins'):
            self.reply({'error':'Adres bulunamadı'},404);return
        try:
            length=int(self.headers.get('Content-Length','0'))
            if not 0<length<6_000_000:
                raise ValueError('En fazla 4 MB fotoğraf yükle')
            data=json.loads(self.rfile.read(length))
            if not isinstance(data,dict):
                raise ValueError('JSON nesnesi gerekli')
            if self.path=='/api/clear':
                self.bridge.controller.clear_input()
                self.reply(self.bridge.controller.snapshot());return
            if self.path=='/api/bins':
                self.bridge.controller.set_bin(data['category'],data['fill_pct'],data['sensor_ok'])
                self.reply(self.bridge.controller.snapshot());return
            if not isinstance(data,dict) or not isinstance(data.get('image_base64'),str):
                raise ValueError('Fotoğraf gerekli')
            content=base64.b64decode(data['image_base64'],validate=True)
            result=self.classifier.predict(io.BytesIO(content))
            if self.path=='/api/predict-simulate':
                result['simulation']=self.bridge.process(result)
            self.reply(result)
        except (ValueError,TypeError,KeyError,binascii.Error,UnidentifiedImageError,Image.DecompressionBombError,OSError) as error:
            self.reply({'error':'Geçerli JPG/PNG fotoğraf yükle: '+str(error)},400)


if __name__=='__main__':
    print('INT8 model yükleniyor...',flush=True)
    Handler.classifier=Classifier()
    Handler.bridge=DecisionBridge(Handler.classifier.metadata['score_threshold'])
    server=HTTPServer(('127.0.0.1',8766),Handler)
    print('Gerçek model fotoğraf denemesi: http://127.0.0.1:8766 — Ctrl+C ile durdur',flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
