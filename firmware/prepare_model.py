"""Copy the active, checksummed model into the firmware build inputs."""
from pathlib import Path
import hashlib, json, shutil
ROOT=Path(__file__).resolve().parents[1]
source=ROOT/'ml/artifacts'
target=ROOT/'firmware/include'
target.mkdir(exist_ok=True)
metadata=json.loads((source/'metadata.json').read_text())
shape=metadata['input_shape']
if shape not in ([1,96,96,3],[1,128,128,3]) or metadata['input_dtype']!='int8' or metadata['output_dtype']!='int8':
    raise ValueError('Firmware requires a supported square RGB INT8 model')
if len(metadata['labels'])!=5 or set(metadata['operator_names'])-{'CONV_2D','DEPTHWISE_CONV_2D','PAD','MEAN','FULLY_CONNECTED','SOFTMAX'}:
    raise ValueError('Model labels/operators do not match firmware')
checks=json.loads((source/'checksums.json').read_text())
for name in ('btu_int8.tflite','btu_model.h'):
    if hashlib.sha256((source/name).read_bytes()).hexdigest()!=checks[name]:
        raise ValueError('Model checksum mismatch: '+name)
shutil.copy2(source/'btu_model.h',target/'btu_model.h')
text='#pragma once\nconstexpr const char* MODEL_VERSION='+json.dumps(metadata['model_version'])+';\n'
text+='constexpr const char* MODEL_LABELS[5]={'+','.join(json.dumps(x) for x in metadata['labels'])+'};\n'
text+=f'constexpr int MODEL_INPUT_SIZE={shape[1]};\n'
(target/'model_config.h').write_text(text,encoding='utf-8')
(target/'model_provenance.json').write_text(json.dumps({'model_version':metadata['model_version'],
    'sha256':hashlib.sha256((source/'btu_int8.tflite').read_bytes()).hexdigest(),
    'device_validated':False},indent=2),encoding='utf-8')
for name in ('LICENSE_TrashNet.txt','DATA_ATTRIBUTIONS.txt'):
    if (source/name).exists(): shutil.copy2(source/name,target/name)
print('Model build inputs prepared; hardware validation still required.')
