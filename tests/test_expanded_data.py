import unittest, csv
from pathlib import Path
from collections import defaultdict, Counter

ROOT=Path(__file__).resolve().parents[1]

class ExpandedSplitTests(unittest.TestCase):
    def test_holdouts_and_restrictions(self):
        with (ROOT/'ml/expanded_manifest.csv').open(encoding='utf-8') as f:
            rows=list(csv.DictReader(f))
        groups=defaultdict(set)
        paths=set()
        for r in rows:
            groups[r['group_id']].add(r['split'])
            self.assertNotIn(r['image_path'],paths); paths.add(r['image_path'])
            self.assertNotEqual(r['source'],'garbage_12')
        self.assertTrue(all(len(v)==1 for v in groups.values()))
        counts=Counter((r['source'],r['category']) for r in rows if r['split']=='train' and r['source']!='trashnet')
        self.assertTrue(all(n<=500 for n in counts.values()))
        with (ROOT/'ml/manifest.csv').open(encoding='utf-8') as f:
            original={r['image_path']:r['split'] for r in csv.DictReader(f)}
        self.assertEqual(original,{r['image_path']:r['split'] for r in rows if r['source']=='trashnet'})

@unittest.skipUnless((ROOT/'ml/retraining_manifest.csv').exists(),'Retraining data not prepared')
class RetrainingSplitTests(unittest.TestCase):
    def test_frozen_holdouts_and_camera_exclusion(self):
        def read(name):
            with (ROOT/'ml'/name).open(encoding='utf-8-sig') as f:
                return list(csv.DictReader(f))
        previous=read('expanded_manifest.csv');current=read('retraining_manifest.csv')
        self.assertEqual([r for r in previous if r['split']!='train'],
                         [r for r in current if r['split']!='train'])
        groups=defaultdict(set);paths=set()
        for r in current:
            self.assertIn(r['category'],['glass','metal','plastic','paper','other'])
            self.assertNotIn(r['image_path'],paths);paths.add(r['image_path'])
            self.assertFalse(r['image_path'].startswith('data/camera_test/'))
            self.assertNotEqual(r['source'],'garbage_12')
            groups[r['group_id']].add(r['split'])
        self.assertTrue(all(len(s)==1 for s in groups.values()))
        pool=read('data_pool/training_candidates.csv')
        allowed={r['image_path'] for r in pool}
        old_paths={r['image_path'] for r in previous}
        self.assertTrue(paths-old_paths<=allowed)
