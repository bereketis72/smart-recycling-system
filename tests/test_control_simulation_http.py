"""Isolated loopback tests: no hardware or writes to normal event history."""
import http.client
import json
import tempfile
import threading
import unittest
from http.server import HTTPServer
from pathlib import Path
from unittest.mock import patch
from simulator.controller import Controller
from simulator.server import Handler


class SimulationHttpTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.log=Path(self.tmp.name)/'events.jsonl'
        self.log_patch=patch('simulator.server.LOG',self.log);self.log_patch.start()
        isolated=type('IsolatedHandler',(Handler,),{'controller':Controller(),'log_message':lambda *args:None})
        self.server=HTTPServer(('127.0.0.1',0),isolated)
        self.thread=threading.Thread(target=self.server.serve_forever,daemon=True);self.thread.start()
    def tearDown(self):
        self.server.shutdown();self.server.server_close();self.thread.join()
        self.log_patch.stop();self.tmp.cleanup()
    def post(self,path,body):
        connection=http.client.HTTPConnection('127.0.0.1',self.server.server_port,timeout=3)
        connection.request('POST',path,body=json.dumps(body),headers={'Content-Type':'application/json'})
        response=connection.getresponse();code=response.status;data=json.loads(response.read());connection.close()
        return code,data
    def test_uncertainty_holds_gate_and_duplicate_request_waits_for_clear(self):
        code,event=self.post('/api/simulate',{'category':'glass','score':.99,'prediction_ok':False})
        self.assertEqual(code,200);self.assertEqual(event['reason'],'uncertain_prediction')
        self.assertNotIn('OPEN_GATE',event['trace'])
        self.assertEqual(self.post('/api/simulate',{'category':'metal','score':.99})[1]['reason'],'input_not_clear')
        self.post('/api/clear',{})
        self.assertEqual(self.post('/api/simulate',{'category':'glass','score':.99})[1]['reason'],'accepted')
        rows=[json.loads(line) for line in self.log.read_text(encoding='utf-8').splitlines()]
        self.assertEqual(len(rows),3)
        self.assertTrue(all(row['source']=='simulation' for row in rows))
    def test_invalid_uncertainty_flag_has_no_event_and_does_not_lock_input(self):
        self.assertEqual(self.post('/api/simulate',{'category':'glass','score':.99,'prediction_ok':'false'})[0],400)
        self.assertFalse(self.log.exists())
        self.assertFalse(self.server.RequestHandlerClass.controller.awaiting_clear)
