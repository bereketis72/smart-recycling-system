"""Generate a private build header from local Wi-Fi preparation; never prints secrets."""
import argparse
import json
import secrets
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

def render_credentials(config):
    network=config['network']
    ssid=network.get('ssid','');password=network.get('password','');key=config.get('test_key','')
    if not isinstance(ssid,str) or not 1<=len(ssid.encode('utf-8'))<=32:raise ValueError('SSID must be 1..32 UTF-8 bytes')
    if not isinstance(password,str) or not 8<=len(password.encode('utf-8'))<=63:raise ValueError('Wi-Fi password must be 8..63 UTF-8 bytes')
    if not isinstance(key,str) or len(key)<32 or not key.isascii() or not key.isalnum():raise ValueError('Test key must be at least 32 ASCII letters/digits')
    values={'BTU_WIFI_TEST_SSID':ssid,'BTU_WIFI_TEST_PASSWORD':password,'BTU_WIFI_TEST_KEY':key}
    return '#pragma once\n'+''.join('constexpr const char* '+k+'='+json.dumps(v,ensure_ascii=False)+';\n' for k,v in values.items())

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--config',type=Path,default=ROOT/'data/wifi/preparation.json')
    args=parser.parse_args()
    config=json.loads(args.config.read_text(encoding='utf-8'))
    if not config.get('test_key'):config['test_key']=secrets.token_hex(24)
    header=render_credentials(config)
    args.config.write_text(json.dumps(config,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    (ROOT/'firmware/shared/wifi_credentials.h').write_text(header,encoding='utf-8')
    print('Private Wi-Fi header prepared. No flashing or motor commands performed.')

if __name__=='__main__':main()
