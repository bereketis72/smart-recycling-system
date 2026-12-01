"""Compare the INT8 retrain on frozen holdouts; camera frames are diagnostics only."""
import csv
import json
import argparse
import numpy as np
from .train import ROOT, LABELS, evaluate
from .compare_models import scores_for
from .predict import Classifier

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--artifacts',default='ml/artifacts_retrained_v3')
    parser.add_argument('--baseline')
    args=parser.parse_args()
    new=ROOT/args.artifacts
    baseline=ROOT/args.baseline if args.baseline else ROOT/'ml/artifacts'
    with (ROOT/'ml/retraining_manifest.csv').open(encoding='utf-8') as f:
        rows=[r for r in csv.DictReader(f) if r['split']!='train']
    with (ROOT/'ml/expanded_manifest.csv').open(encoding='utf-8') as f:
        old_rows=[r for r in csv.DictReader(f) if r['split']!='train']
    if rows!=old_rows:
        raise ValueError('Holdout rows/order changed; cached baseline cannot be used')
    y=np.array([LABELS.index(r['category']) for r in rows])
    cache_file=baseline/'expanded_holdout_predictions.npz'
    if cache_file.exists():
        cached=np.load(cache_file)
        if not np.array_equal(cached['true'],y):raise ValueError('Cached baseline labels mismatch')
        base_scores=cached['scores']
    else:
        base_scores=scores_for(baseline/'btu_int8.tflite',rows)
    new_scores=scores_for(new/'btu_int8.tflite',rows)
    result={}
    for name,scores in [('current',base_scores),('retrained',new_scores)]:
        result[name]={}
        for split in ['validation','test']:
            for source in ['all']+sorted(set(r['source'] for r in rows)):
                idx=[i for i,r in enumerate(rows) if r['split']==split and (source=='all' or r['source']==source)]
                if idx:result[name][split+':'+source]=evaluate(y[idx],scores[idx])
    old=result['current']['validation:all']; candidate=result['retrained']['validation:all']
    result['promotion']={'eligible':candidate['accuracy']>=old['accuracy'] and
        candidate['classification_report']['macro avg']['f1-score']>=old['classification_report']['macro avg']['f1-score'] and
        candidate['classification_report']['plastic']['f1-score']>=old['classification_report']['plastic']['f1-score'],
        'criterion':'Frozen validation INT8 accuracy, macro F1, plastic F1 must each meet baseline. Test/camera diagnostic not promotion criteria.'}
    images=['model_plastic_trial.jpg','model_plastic_clean_trial.jpg','model_plastic_full_trial.jpg','model_plastic_retry.jpg']
    classifiers={'current':Classifier(baseline),'retrained':Classifier(new)}
    result['camera_diagnostics']={name:{image:classifier.predict(ROOT/'data/camera_test'/image) for image in images} for name,classifier in classifiers.items()}
    result['camera_limit']='Four frames of one already observed bottle: not independent test accuracy; none used for fitting.'
    (new/'comparison.json').write_text(json.dumps(result,indent=2,ensure_ascii=False),encoding='utf-8')
    print(json.dumps({'validation':{name:{'accuracy':result[name]['validation:all']['accuracy'],
        'macro_f1':result[name]['validation:all']['classification_report']['macro avg']['f1-score'],
        'plastic_f1':result[name]['validation:all']['classification_report']['plastic']['f1-score']} for name in classifiers},
        'promotion':result['promotion'],'camera':result['camera_diagnostics']},ensure_ascii=False,indent=2),flush=True)

if __name__=='__main__':main()
