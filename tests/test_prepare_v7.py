import unittest
from ml.prepare_v7 import expand


class ExpandTrainingTests(unittest.TestCase):
    def test_holdout_groups_and_duplicate_paths_are_never_added_to_training(self):
        base=[dict(image_path='test.jpg',category='plastic',group_id='same-object',split='test',source='a'),
              dict(image_path='train.jpg',category='metal',group_id='training',split='train',source='a')]
        pool=[dict(image_path='different-view.jpg',target_class='plastic',split_group='same-object',source='b'),
              dict(image_path='train.jpg',target_class='metal',split_group='training',source='a'),
              dict(image_path='new.jpg',target_class='paper',split_group='new',source='b')]
        rows=expand(base,pool)
        self.assertEqual([r['image_path'] for r in rows],['test.jpg','train.jpg','new.jpg'])
        self.assertEqual(rows[0]['split'],'test')
        self.assertEqual(rows[-1]['split'],'train')

    def test_existing_cross_split_group_is_rejected(self):
        rows=[dict(image_path='a',category='glass',group_id='x',split='train',source='a'),
              dict(image_path='b',category='glass',group_id='x',split='validation',source='a')]
        with self.assertRaises(ValueError):expand(rows,[])


if __name__=='__main__':unittest.main()
