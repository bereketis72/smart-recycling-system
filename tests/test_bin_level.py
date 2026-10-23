import unittest
from scripts.bin_level import BinLevel


class BinLevelTests(unittest.TestCase):
    def test_empty_percentage_and_exact_boundary(self):
        level = BinLevel()
        level.update(24.7, 0)
        self.assertEqual(level.snapshot(24.7, 0)['fill_pct'], 0)
        for t in (1, 2, 3):
            level.update(4.1, t)
        self.assertFalse(level.snapshot(4.1, 3)['warning'])
        for t in (4, 5):
            level.update(4, t)
            self.assertFalse(level.snapshot(4, t)['warning'])
        level.update(4, 6)
        self.assertTrue(level.snapshot(4, 6)['warning'])
        self.assertEqual(level.snapshot(4, 6)['fill_pct'], 83.3)

    def test_loss_and_stale_are_unknown_and_break_confirmation(self):
        for bad in (None, float('nan'), float('inf'), 0, 1.9, 401):
            level = BinLevel()
            for t in (0, 1, 2):
                level.update(3.4, t)
            level.update(bad, 3)
            self.assertEqual(level.snapshot(bad, 3)['level_status'], 'unknown')
            self.assertIsNone(level.snapshot(bad, 3)['fill_pct'])
            level.update(3.4, 4)
            self.assertFalse(level.snapshot(3.4, 4)['warning'])
        self.assertIsNone(level.snapshot(3.4, 8)['warning'])
        level.update(3.4, 8)
        self.assertFalse(level.snapshot(3.4, 8)['warning'])

    def test_spike_clearing_and_independent_bins(self):
        bins = [BinLevel() for _ in range(5)]
        for t in (0, 1, 2):
            for i, level in enumerate(bins):
                level.update(3.4 if i == 3 else 24, t)
        self.assertEqual([b.warning for b in bins], [False, False, False, True, False])
        bins[3].update(4.3, 3)
        self.assertTrue(bins[3].warning)
        bins[3].update(3.4, 4)
        for t in (5, 6, 7):
            bins[3].update(24.7, t)
        self.assertFalse(bins[3].warning)


if __name__ == '__main__':
    unittest.main()
