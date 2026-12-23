"""Compare a candidate against preserved v5 on user-confirmed diagnostic objects."""
import argparse
from collections import Counter
import json
from pathlib import Path
import sqlite3
from ml.predict import Classifier

ROOT=Path(__file__).resolve().parents[1]


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--candidate',type=Path,required=True)
    parser.add_argument('--candidate-variant',choices=('int8','float32'),default='int8')
    args=parser.parse_args()
    # Object groups deliberately never enter this run's training/validation folds.
    labeled=json.loads((ROOT/'data/camera_review/labeled_inventory.json').read_text())
    samples=[dict(path=r['path'],category='plastic',group='user_red_cap_pet')
             for r in labeled if r['index'] in range(52,61)]
    samples += [dict(path=r['path'],category='metal',group='user_crushed_can')
                for r in labeled if r['index']==49]
    samples += [dict(path=f'data/camera_trials/{i}.jpg',category=c,group=g) for i,c,g in [
        ('9c1c1bb6-a278-48a8-8390-57f2a61fb113','plastic','user_red_cap_pet'),
        ('3bcf449c-f2d5-45db-bd48-db4798bf3464','metal','user_crushed_can')]]
    blank_ids=['9e1b777f-5f66-48b3-a0e6-e635f872e190','3b59fb0f-97a2-46d6-8669-41686d121841',
               '40e66eb7-9b2f-492c-ad21-f3ce212714bf','64f76a5c-2940-4d92-ad35-027c275fd10e']
    models={'v5':Classifier(ROOT/'ml/artifacts_retrained_v5'),'candidate':Classifier(args.candidate,variant=args.candidate_variant)}
    report={'scope':'diagnostic only, two confirmed physical object groups, not five-class field accuracy',
            'material_confirmation':'User 2026-12-24: red-cap bottle plastic, crushed can metal',
            'training_use':'No camera_trials images in v7 training/validation manifest',
            'candidate_variant':args.candidate_variant,'objects':[], 'empty_frames':[]}
    for row in samples:
        result={**row,'predictions':{}}
        for name,model in models.items():
            p=model.predict(ROOT/row['path'])
            result['predictions'][name]={k:p[k] for k in ('category','score','decision')}
        report['objects'].append(result)
    for ident in blank_ids:
        result={'id':ident,'predictions':{}}
        for name,model in models.items():
            p=model.predict(ROOT/f'data/camera_trials/{ident}.jpg')
            result['predictions'][name]={k:p[k] for k in ('category','score','decision')}
        report['empty_frames'].append(result)
    report['summary']={}
    for name in models:
        good=sum(r['predictions'][name]['category']==r['category'] for r in report['objects'])
        accepted=[r for r in report['objects'] if r['predictions'][name]['decision']=='candidate']
        report['summary'][name]={'correct':good,'total':len(samples),
            'accepted':len(accepted),'wrong_accepted':sum(r['predictions'][name]['category']!=r['category'] for r in accepted),
            'empty_false_accepts':sum(r['predictions'][name]['decision']=='candidate' for r in report['empty_frames'])}
    suffix='' if args.candidate_variant=='int8' else '_float32'
    target=ROOT/f'data/training_v7/hopper_comparison{suffix}.json'
    target.write_text(json.dumps(report,indent=2),encoding='utf8')
    print(json.dumps(report['summary'],indent=2))


if __name__=='__main__':main()
