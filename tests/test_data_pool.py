import csv
import json
from pathlib import Path
from collections import defaultdict
import unittest

ROOT=Path(__file__).resolve().parents[1]
POOL=ROOT/'ml'/'data_pool'


@unittest.skipUnless((POOL/'summary.json').exists(),'External pool is not built yet')
class DataPoolTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with (POOL/'all_images.csv').open(encoding='utf-8-sig') as file:
            cls.rows=list(csv.DictReader(file))
        cls.groups=defaultdict(list)
        for row in cls.rows:
            cls.groups[row['group_id']].append(row)

    def test_candidates_have_one_label_and_no_baseline_overlap(self):
        baseline_splits={r['split_group'] for r in self.rows if r['source']=='trashnet'}
        for group in self.groups.values():
            candidates=[r for r in group if r['status']=='new_candidate']
            if candidates:
                self.assertEqual(len(candidates),1)
                self.assertEqual(len({r['target_class'] for r in group}),1)
                self.assertFalse(any(r['source']=='trashnet' for r in group))
        for row in self.rows:
            if row['status']=='new_candidate':
                self.assertNotIn(row['split_group'],baseline_splits)
                self.assertEqual(row['usage'],'research-and-training')
                self.assertEqual(row['role'],'candidate')
                self.assertIn(row['target_class'],['glass','metal','plastic','paper','other'])

    def test_original_baseline_splits_preserved(self):
        with (ROOT/'ml'/'manifest.csv').open(encoding='utf-8') as file:
            originals={r['image_path']:r['split'] for r in csv.DictReader(file)}
        baseline=[r for r in self.rows if r['source']=='trashnet']
        self.assertEqual(len(baseline),len(originals))
        for row in baseline:
            self.assertEqual(row['suggested_split'],originals[row['image_path']])

    def test_counts_and_files(self):
        summary=json.loads((POOL/'summary.json').read_text(encoding='utf-8'))
        self.assertEqual(len(self.rows),summary['collected_classification_images'])
        self.assertEqual(sum(r['status']=='new_candidate' for r in self.rows),summary['new_candidate_images'])
        self.assertTrue(all((ROOT/r['image_path']).is_file() for r in self.rows))

    def test_source_test_reserved_by_scene(self):
        test_groups={r['split_group'] for r in self.rows if r['source']=='warp' and r['original_split']=='test'}
        for row in self.rows:
            if row['status']=='new_candidate' and row['split_group'] in test_groups:
                self.assertEqual(row['suggested_split'],'external_test_reserved')
