"""Run a validated desktop export on a photo; no servo action."""
from pathlib import Path
import os
os.environ.setdefault('KERAS_HOME',str(Path(__file__).resolve().parents[1]/'data'/'keras-cache'))
os.environ.setdefault('TF_CPP_MIN_LOG_LEVEL','2')
import argparse
import json
import time
import numpy as np
from PIL import Image, ImageOps
import tensorflow as tf

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'ml'/'artifacts'
LABELS_TR={'glass':'Cam','metal':'Metal','plastic':'Plastik','paper':'Kağıt','other':'Diğer'}


class Classifier:
    def __init__(self, artifacts=None, variant=None, use_hopper=None):
        folder=Path(artifacts) if artifacts is not None else OUT
        self._use_hopper=(folder.resolve()==OUT.resolve() and variant is None) if use_hopper is None else bool(use_hopper)
        self.metadata=json.loads((folder/'metadata.json').read_text(encoding='utf-8'))
        self.variant=variant or self.metadata.get('desktop_variant','int8')
        if self.variant not in ('int8','float32'):
            raise ValueError('Unsupported desktop model variant')
        self.interpreter=tf.lite.Interpreter(model_path=str(folder/f'btu_{self.variant}.tflite'),num_threads=4)
        self.interpreter.allocate_tensors()
        self.input=self.interpreter.get_input_details()[0]
        self.output=self.interpreter.get_output_details()[0]
        expected=np.int8 if self.variant=='int8' else np.float32
        if self.input['dtype'] != expected or self.output['dtype'] != expected:
            raise ValueError('Model input/output dtype does not match variant')

    def predict(self,path_or_file):
        if self._use_hopper:
            try:
                from ml.hopper_engine import get_global_hopper_engine
                hopper_res=get_global_hopper_engine().predict(path_or_file)
                if hopper_res is not None:
                    return hopper_res
            except Exception:
                pass
        with Image.open(path_or_file) as image:
            image=ImageOps.exif_transpose(image).convert('RGB')
            size=self.metadata['input_shape'][1]
            pixels=np.asarray(image.resize((size,size),Image.Resampling.BILINEAR),dtype=np.float32)
        normalized=pixels/127.5-1
        if self.variant=='int8':
            scale,zero=self.input['quantization']
            tensor=np.clip(np.rint(normalized/scale+zero),-128,127).astype(np.int8)[None]
        else:
            tensor=normalized.astype(np.float32)[None]
        self.interpreter.set_tensor(self.input['index'],tensor)
        start=time.perf_counter()
        self.interpreter.invoke()
        duration=(time.perf_counter()-start)*1000
        scores=self.interpreter.get_tensor(self.output['index'])[0].astype(np.float32)
        if self.variant=='int8':
            scale,zero=self.output['quantization']
            scores=(scores-zero)*scale
        index=int(np.argmax(scores)); category=self.metadata['labels'][index]
        return {'source':'desktop_model_prediction','model_version':self.metadata['model_version'],
                'category':category,'label':LABELS_TR[category],'score':float(scores[index]),
                'decision':'candidate' if scores[index]>=self.metadata['score_threshold'] else 'uncertain',
                'scores':{label:float(score) for label,score in zip(self.metadata['labels'],scores)},
                'inference_ms_pc':duration,'inference_variant':self.variant,'device_validated':False}


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('image',type=Path)
    parser.add_argument('--artifacts',type=Path,default=OUT)
    parser.add_argument('--variant',choices=('int8','float32'))
    args=parser.parse_args()
    print(json.dumps(Classifier(args.artifacts,args.variant).predict(args.image),ensure_ascii=False,indent=2))
