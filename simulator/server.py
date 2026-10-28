"""Yerel simülasyon sunucusu. Gerçek cihaz API'si değildir."""
import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from .controller import Controller

ROOT = Path(__file__).resolve().parents[1]
LOG = ROOT / "data" / "events.jsonl"


class Handler(BaseHTTPRequestHandler):
    controller = Controller()

    def reply(self, data, status=200):
        body = json.dumps(data, ensure_ascii=False, allow_nan=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/":
            body = (ROOT / "web" / "index.html").read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        elif self.path == "/api/status":
            self.reply(self.controller.snapshot())
        elif self.path == "/api/events":
            events = []
            if LOG.exists():
                for line in LOG.read_text(encoding="utf-8").splitlines():
                    try:
                        events.append(json.loads(line))
                    except json.JSONDecodeError:
                        continue
            self.reply(events[-100:][::-1])
        else:
            self.reply({"error": "Adres bulunamadı"}, 404)

    def do_POST(self):
        if self.path not in ("/api/simulate", "/api/bins", "/api/clear"):
            self.reply({"error": "Adres bulunamadı"}, 404)
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not 0 < length <= 8192:
                raise ValueError("İstek boyutu geçersiz")
            data = json.loads(self.rfile.read(length))
            if not isinstance(data, dict):
                raise ValueError("JSON nesnesi gerekli")
            if self.path == "/api/simulate":
                result = self.controller.process(data["category"], data["score"], data.get("camera_ok", True),
                                                 prediction_ok=data.get("prediction_ok", True))
                LOG.parent.mkdir(exist_ok=True)
                with LOG.open("a", encoding="utf-8") as file:
                    file.write(json.dumps(result, ensure_ascii=False, allow_nan=False) + "\n")
            elif self.path == "/api/bins":
                self.controller.set_bin(data["category"], data["fill_pct"], data["sensor_ok"])
                result = self.controller.snapshot()
            else:
                self.controller.clear_input()
                result = self.controller.snapshot()
            self.reply(result)
        except (ValueError, KeyError, TypeError) as error:
            self.reply({"error": str(error)}, 400)
        except OSError:
            self.reply({"error": "Yerel kayıt dosyasına yazılamadı"}, 500)


if __name__ == "__main__":
    server = HTTPServer(("127.0.0.1", 8765), Handler)
    print("BTU simülasyonu: http://127.0.0.1:8765 — durdur: Ctrl+C", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
