"""Read-only PC-to-ESP32 health test; no serial access, camera capture or motor command."""
import argparse
import ipaddress
import json
from pathlib import Path
from urllib.request import Request,urlopen
from urllib.error import HTTPError
ROOT=Path(__file__).resolve().parents[1]

def check(address,role,key):
    ip=ipaddress.IPv4Address(address)
    if not ip.is_private or ip.is_loopback or ip.is_unspecified or ip.is_multicast:
        raise ValueError('Use the private LAN address reported by this ESP32')
    url='http://'+str(ip)+'/health'
    with urlopen(Request(url,headers={'X-BTU-Key':key}),timeout=5) as response:
        body=json.load(response)
    if body.get('role')!=role or body.get('transport')!='wifi' or body.get('connectivity_only') is not True:
        raise ValueError('Unexpected device identity or health response')
    try:
        with urlopen(url,timeout=5):pass
    except HTTPError as error:
        if error.code!=401:raise ValueError('Unauthenticated request did not return 401') from None
    else:raise ValueError('Endpoint unexpectedly accepted an unauthenticated request')
    return {'role':role,'reachable':True,'authentication_checked':True,'connectivity_only':True}

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--camera-ip',required=True)
    parser.add_argument('--controller-ip',required=True)
    args=parser.parse_args()
    config=json.loads((ROOT/'data/wifi/preparation.json').read_text(encoding='utf-8'))
    results=[check(args.camera_ip,'camera',config['test_key']),check(args.controller_ip,'controller',config['test_key'])]
    for result in results:print(json.dumps(result))
    (ROOT/'data/wifi/last_health_test.json').write_text(json.dumps(results,indent=2)+'\n',encoding='utf-8')

if __name__=='__main__':main()
