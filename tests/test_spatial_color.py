import copy
import json
import unittest

import numpy as np
from PIL import Image

from ml.spatial_color import apply_profile, build_profile, neutral_metrics


class SpatialColourTests(unittest.TestCase):
    """Known spatial casts, independent scenes, and unsafe-reference rejection."""
    width, height = 160, 120
    settings = {'pid': '0x5640', 'wb_mode': 1, 'lenc': 0, 'vflip': 0}

    def setUp(self):
        self.x, self.y = np.meshgrid(np.linspace(-1, 1, self.width),
                                     np.linspace(-1, 1, self.height))
        r = 0.06 - 0.24 * self.x + 0.04 * self.y ** 2
        b = 0.10 - 0.19 * self.x + 0.02 * self.x * self.y
        response = np.stack([np.exp(r), np.ones_like(r), np.exp(b)], axis=-1)
        # A camera cast that preserves neutral-target luminance. Its opposite
        # pink/green sides cannot be solved by one global WB triplet.
        self.response = response / (response @ [0.2126, 0.7152, 0.0722])[..., None]
        reference_luma = 145 + 25 * self.x + 12 * self.y
        self.reference = self.image(reference_luma[..., None] * self.response)
        self.profile = build_profile(self.reference, source_id='neutral-reference',
                                     settings=self.settings)

    @staticmethod
    def image(array):
        return Image.fromarray(np.clip(np.rint(array), 0, 255).astype(np.uint8), 'RGB')

    def test_independent_neutral_capture_loses_cast_preserving_illumination(self):
        # Different brightness and gradient from calibration, rather than fitting
        # and re-evaluating the same white reference.
        luminance = 172 - 18 * self.x + 15 * self.y + 5 * self.x * self.y
        heldout = self.image(luminance[..., None] * self.response)
        before = neutral_metrics(heldout)
        corrected = apply_profile(heldout, json.loads(json.dumps(self.profile)),
                                  settings=self.settings)
        after = neutral_metrics(corrected)
        self.assertLess(after['mean_abs_log_chroma'], before['mean_abs_log_chroma'] * 0.06)
        self.assertLess(after['p95_abs_log_chroma'], 0.015)
        measured = np.asarray(corrected).mean(axis=-1)
        self.assertLess(np.abs(measured - luminance).mean(), 1.2)
        self.assertGreater(float(measured.max() - measured.min()), 45)
        self.assertFalse(self.profile['independently_validated'])

    def test_fixed_profile_preserves_red_and_blue_objects_at_multiple_positions(self):
        ideal = np.full((self.height, self.width, 3), 145., dtype=np.float64)
        patches = []
        for start in (8, 62, 116):
            for top, colour in ((15, [150, 35, 25]), (70, [25, 40, 160])):
                ideal[top:top + 25, start:start + 25] = colour
                patches.append((top, start, np.array(colour)))
        cast_scene = self.image(ideal * self.response)
        corrected = np.asarray(apply_profile(cast_scene, self.profile), dtype=float)
        for top, left, colour in patches:
            actual = np.median(corrected[top:top + 25, left:left + 25], axis=(0, 1))
            self.assertLess(np.max(np.abs(actual - colour)), 2.0)
            self.assertGreater(float(actual.max() - actual.min()), 100)
        self.assertGreater(np.abs(np.asarray(cast_scene) - ideal).mean(), 4)

    def test_rejects_dark_uncovered_edge_clipping_and_colour_boundary(self):
        candidates = []
        edge = np.asarray(self.reference).copy()
        edge[:, -15:] = [5, 8, 5]
        candidates.append(edge)
        clipped = np.asarray(self.reference).copy()
        clipped[:20, :20] = 255
        candidates.append(clipped)
        split = np.full((self.height, self.width, 3), 150, dtype=np.uint8)
        split[:, :self.width // 2] = [200, 100, 170]
        candidates.append(split)
        for array in candidates:
            with self.subTest(kind=str(array[0, -1])):
                with self.assertRaises(ValueError):
                    build_profile(self.image(array), source_id='bad')

    def test_rejects_excessive_gains_and_bad_source(self):
        with self.assertRaises(ValueError):
            build_profile(Image.new('RGB', (160, 120), (220, 35, 200)), source_id='bad')
        with self.assertRaises(ValueError):
            build_profile(self.reference, source_id='')
        with self.assertRaises(ValueError):
            build_profile(Image.new('RGB', (8, 8), (150, 150, 150)), source_id='tiny')

    def test_resolution_and_settings_mismatch_fail_instead_of_reusing_profile(self):
        with self.assertRaisesRegex(ValueError, 'resolution'):
            apply_profile(self.reference.resize((80, 60)), self.profile)
        changed = dict(self.settings, wb_mode=0)
        with self.assertRaisesRegex(ValueError, 'settings'):
            apply_profile(self.reference, self.profile, settings=changed)
        with self.assertRaisesRegex(ValueError, 'settings'):
            apply_profile(self.reference, self.profile, settings={})

    def test_invalid_profile_cannot_generate_unbounded_or_nonfinite_correction(self):
        for value in (float('nan'), 8.0):
            profile = copy.deepcopy(self.profile)
            profile['coefficients']['log_r_over_g'][0] = value
            with self.assertRaises(ValueError):
                apply_profile(self.reference, profile)
        profile = copy.deepcopy(self.profile)
        profile['coefficients']['log_b_over_g'] = [0.0]
        with self.assertRaises(ValueError):
            apply_profile(self.reference, profile)


if __name__ == '__main__':
    unittest.main()
