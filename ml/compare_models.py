"""Compare both exports on the same frozen holdouts, including source breakdowns."""
import csv, json
from pathlib import Path
import numpy as np
import tensorflow as tf
from .train import ROOT, LABELS, preprocess, evaluate

def scores_for(path, rows):
    interpreter=tf.lite.Interpreter(model_path=str(path),num_threads=4)
    interpreter.allocate_tensors()
    inp=interpreter.get_input_details()[0]; out=interpreter.get_output_details()[0]
    scale,zero=inp['quantization']; oscale,ozero=out['quantization']
    scores=[]
    for i,row in enumerate(rows):
        x=preprocess(ROOT/row['image_path'],int(inp['shape'][1]))
        interpreter.set_tensor(inp['index'],np.clip(np.rint(x/scale+zero),-128,127).astype(np.int8)[None])
        interpreter.invoke()
        scores.append((interpreter.get_tensor(out['index'])[0].astype(np.float32)-ozero)*oscale)
        if i%1000==0: print(path.parent.name,i,flush=True)
    return np.array(scores)

def main():
    with (ROOT/'ml/expanded_manifest.csv').open(encoding='utf-8') as f:
        rows=[r for r in csv.DictReader(f) if r['split']!='train']
    y=np.array([LABELS.index(r['category']) for r in rows])
    report={}
    for name,folder in [('previous','artifacts_v1'),('expanded','artifacts_expanded_v1')]:
        scores=scores_for(ROOT/'ml'/folder/'btu_int8.tflite',rows)
        report[name]={}
        for split in ['validation','test']:
            for source in ['all']+sorted(set(r['source'] for r in rows)):
                indexes=[i for i,r in enumerate(rows) if r['split']==split and (source=='all' or r['source']==source)]
                if indexes: report[name][split+':'+source]=evaluate(y[indexes],scores[indexes])
        np.savez_compressed(ROOT/'ml/artifacts_expanded_v1'/f'{name}_holdout_predictions.npz',scores=scores,true=y)
    old=report['previous']['validation:all']; new=report['expanded']['validation:all']
    report['promotion']={'eligible':new['accuracy']>=old['accuracy'] and
                        new['classification_report']['macro avg']['f1-score']>=old['classification_report']['macro avg']['f1-score'],
                        'criterion':'Validation INT8 accuracy and macro F1 must both equal or exceed previous model; test is descriptive only.'}
    (ROOT/'ml/artifacts_expanded_v1/comparison.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    print(json.dumps({n:{s:{'accuracy':r['accuracy'],'macro_f1':r['classification_report']['macro avg']['f1-score']} for s,r in v.items()} for n,v in report.items() if n!='promotion'},indent=2))
    print('PROMOTION',report['promotion'])

if __name__=='__main__': main()
