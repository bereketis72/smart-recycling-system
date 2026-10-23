"""Hardware-free device sends telemetry and controller events to the real API."""
import argparse, json, time
from uuid import uuid4
from urllib.request import Request, urlopen
from .controller import Controller

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--url',default='http://127.0.0.1:8767')
    parser.add_argument('--key',default='local-demo-key');parser.add_argument('--cycles',type=int,default=1)
    args=parser.parse_args()
    def post(endpoint,data):
        req=Request(args.url+'/api/v1/'+endpoint,data=json.dumps(data).encode(),headers={'Content-Type':'application/json','X-Device-Key':args.key})
        with urlopen(req,timeout=5) as response: return json.load(response)
    control=Controller()
    categories=list(control.bins)
    for cycle in range(args.cycles):
        for i,category in enumerate(categories):
            fill=[20,40,55,95,0][i];valid=category!='other'
            control.set_bin(category,fill,valid)
            post('telemetry',dict(schema_version=1,measurement_id=str(uuid4()),device_id='btu-simulator',timestamp=None,
                 source='simulation',category=category,sensor_ok=valid,distance_cm=30-25*fill/100 if valid else None,fill_pct=float(fill) if valid else None))
            control.clear_input();event=control.process(category,.95)
            event.pop('trace');event.pop('bins');event['timestamp']=None;event['device_id']='btu-simulator'
            first=post('events',event);retry=post('events',event)
            assert first['created'] and retry['duplicate']
        print('Demo cycle',cycle+1,'OK: accepted, full and invalid-sensor events; retries deduplicated',flush=True)
        if cycle+1<args.cycles: time.sleep(5)

if __name__=='__main__': main()
