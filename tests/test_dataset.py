import csv
from collections import defaultdict
from pathlib import Path
import unittest

ROOT=Path(__file__).resolve().parents[1]


class DatasetTests(unittest.TestCase):
    def test_visual_groups_do_not_cross_splits(self):
        with (ROOT/'ml'/'manifest.csv').open(encoding='utf-8') as file:
            rows=list(csv.DictReader(file))
        groups=defaultdict(set);hashes=defaultdict(set)
        for row in rows:
            groups[row['group_id']].add(row['split'])
            hashes[row['sha256']].add(row['split'])
            self.assertIn(row['category'],['glass','metal','plastic','paper','other'])
            self.assertTrue((ROOT/row['image_path']).is_file())
        self.assertEqual(len(rows),2527)
        self.assertTrue(all(len(splits)==1 for splits in groups.values()))
        self.assertTrue(all(len(splits)==1 for splits in hashes.values()))
