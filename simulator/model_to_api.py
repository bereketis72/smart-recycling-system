"""Photo → real INT8 model → safety simulation → production-shaped API record."""
import argparse, json
from urllib.request import Request, urlopen
from ml.predict import Classifier
from ml.decision_bridge import DecisionBridge

def main():
    parser=argparse.ArgumentParser();parser.add_argument('image');parser.add_argument('--url',default='http://127.0.0.1:8767')
    parser.add_argument('--key',default='local-demo-key');args=parser.parse_args()
    classifier=Classifier();prediction=classifier.predict(args.image)
    bridge=DecisionBridge(classifier.metadata['score_threshold'])
    event=bridge.process(prediction)
    event={k:v for k,v in event.items() if k not in ('bins','trace','device_validated')}
    event['source']='simulation';event['device_id']='btu-simulator'
    req=Request(args.url+'/api/v1/events',data=json.dumps(event).encode(),headers={'Content-Type':'application/json','X-Device-Key':args.key})
    with urlopen(req,timeout=5) as response: receipt=json.load(response)
    print(json.dumps({'prediction':prediction,'event':event,'receipt':receipt},ensure_ascii=False,indent=2))

if __name__=='__main__':main()
