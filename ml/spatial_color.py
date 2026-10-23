"""Fixed, smooth chromatic flat-field correction for a confirmed neutral target.

This is an approximation in decoded JPEG/sRGB values, not RAW sensor calibration.
The reference must fill the frame with a matte neutral surface. Validation can
reject obvious bad references, but cannot prove that a uniformly coloured target
is neutral. Evaluate a separate neutral capture and coloured objects afterwards.
No scene-dependent white balance, desaturation, or material recolouring is used.
"""
import json

import numpy as np
from PIL import Image


VERSION = 'spatial_chromatic_flat_field_v1'
SPACE = 'jpeg_srgb_approx'
GRID_ROWS = 6
GRID_COLS = 8
GAIN_LIMITS = (0.5, 2.0)
_LUMA = np.array([0.2126, 0.7152, 0.0722], dtype=np.float64)


def _pixels(image):
    if not isinstance(image, Image.Image):
        raise ValueError('A PIL image is required')
    pixels = np.asarray(image.convert('RGB'), dtype=np.float64)
    if pixels.shape[0] < GRID_ROWS * 8 or pixels.shape[1] < GRID_COLS * 8:
        raise ValueError('Reference/image must be at least 64 x 48 pixels')
    return pixels


def _basis(x, y):
    return np.stack([np.ones_like(x), x, y, x * x, x * y, y * y], axis=-1)


def _tiles(pixels):
    height, width = pixels.shape[:2]
    for row in range(GRID_ROWS):
        y0, y1 = row * height // GRID_ROWS, (row + 1) * height // GRID_ROWS
        for col in range(GRID_COLS):
            x0, x1 = col * width // GRID_COLS, (col + 1) * width // GRID_COLS
            x = ((x0 + x1 - 1) / 2) * 2 / (width - 1) - 1
            y = ((y0 + y1 - 1) / 2) * 2 / (height - 1) - 1
            yield row, col, x, y, pixels[y0:y1, x0:x1]


def neutral_metrics(image):
    """Measure chroma of a *known neutral* target; not a colour-quality score.

    Coloured objects naturally score poorly. Values describe median tile colour,
    not material correctness or independent calibration validation.
    """
    pixels = _pixels(image)
    rgb = np.empty((GRID_ROWS, GRID_COLS, 3), dtype=np.float64)
    chroma = np.empty((GRID_ROWS, GRID_COLS, 2), dtype=np.float64)
    for row, col, _, _, tile in _tiles(pixels):
        rgb[row, col] = np.median(tile, axis=(0, 1))
        safe = np.maximum(tile, 1.0)
        chroma[row, col] = np.median(
            np.log(safe[..., [0, 2]] / safe[..., 1, None]), axis=(0, 1))
    absolute = np.abs(chroma)
    return {
        'mean_abs_log_chroma': float(absolute.mean()),
        'p95_abs_log_chroma': float(np.percentile(absolute, 95)),
        'max_abs_log_chroma': float(absolute.max()),
        'median_luma': float(np.median(pixels @ _LUMA)),
        'grid_rgb': rgb.tolist(),
        'grid_chroma': chroma.tolist(),
    }


def _json_settings(settings):
    if settings is None:
        return {}
    if not isinstance(settings, dict):
        raise ValueError('Settings must be a JSON object')
    try:
        return json.loads(json.dumps(settings, allow_nan=False))
    except (TypeError, ValueError) as exc:
        raise ValueError('Settings must contain finite JSON values') from exc


def _fit(design, observed):
    if np.linalg.matrix_rank(design) != 6 or np.linalg.cond(design) > 100:
        raise ValueError('Reference has ill-conditioned spatial coverage')
    weights = np.ones(observed.shape[0], dtype=np.float64)
    coefficients = np.zeros((6, 2), dtype=np.float64)
    for _ in range(8):
        root_weights = np.sqrt(weights)
        coefficients = np.linalg.lstsq(
            design * root_weights[:, None], observed * root_weights[:, None], rcond=None)[0]
        residuals = np.max(np.abs(observed - design @ coefficients), axis=1)
        scale = max(float(np.median(residuals)) * 1.4826, 0.005)
        weights = np.minimum(1.0, (1.5 * scale) / np.maximum(residuals, 1e-9))
    residuals = np.abs(observed - design @ coefficients)
    if float(np.percentile(residuals, 95)) > 0.06 or float(residuals.max()) > 0.12:
        raise ValueError('Reference contains non-neutral regions or abrupt colour changes')
    return coefficients, float(np.sqrt(np.mean(residuals * residuals)))


def _gain_map(width, height, coefficients):
    x, y = np.meshgrid(np.linspace(-1, 1, width), np.linspace(-1, 1, height))
    ratios = _basis(x, y) @ coefficients
    if not np.isfinite(ratios).all() or np.max(np.abs(ratios)) > 3:
        raise ValueError('Profile colour ratios are invalid or excessive')
    response = np.stack([np.exp(ratios[..., 0]), np.ones_like(x),
                         np.exp(ratios[..., 1])], axis=-1)
    # Normalise using the fitted neutral response, keeping its luminance gradient
    # rather than flattening illumination or changing brightness scene by scene.
    gains = (response @ _LUMA)[..., None] / response
    if gains.min() < GAIN_LIMITS[0] or gains.max() > GAIN_LIMITS[1]:
        raise ValueError('Required correction exceeds safe gain limits')
    return gains


def build_profile(image, *, source_id, settings=None):
    """Fit a fixed quadratic log-chroma profile from a full-frame neutral image.

    Illumination brightness may vary smoothly. Black/uncovered edges, clipping,
    textured/mixed-colour regions, and corrections beyond 0.5--2x are rejected.
    The caller must independently confirm the target and subsequently validate
    another capture: fitting the reference itself is not evidence of accuracy.
    """
    if not isinstance(source_id, str) or not source_id.strip():
        raise ValueError('A reference source_id is required')
    pixels = _pixels(image)
    height, width = pixels.shape[:2]
    design, observed = [], []
    grid = np.zeros((GRID_ROWS, GRID_COLS, 2), dtype=np.float64)
    for row, col, x, y, tile in _tiles(pixels):
        luma = tile @ _LUMA
        dark = np.min(tile, axis=-1) < 16
        clipped = np.max(tile, axis=-1) >= 250
        usable = ~dark & ~clipped & (luma >= 40)
        if float(usable.mean()) < 0.9 or np.median(luma) < 50:
            raise ValueError('Reference has dark, clipped, or uncovered tiles')
        if float(clipped.mean()) > 0.02:
            raise ValueError('Reference contains clipped highlights')
        logs = np.log(tile[usable][:, [0, 2]] / tile[usable][:, 1, None])
        median = np.median(logs, axis=0)
        # A surface with a sharp colour boundary or material patch is not a flat
        # neutral reference. Small JPEG noise and gentle gradients are permitted.
        if float(np.percentile(np.abs(logs - median), 95)) > 0.14:
            raise ValueError('Reference has textured or mixed-colour tiles')
        grid[row, col] = median
        design.append(_basis(np.asarray(x), np.asarray(y)))
        observed.append(median)
    if (np.max(np.abs(np.diff(grid, axis=0))) > 0.30 or
            np.max(np.abs(np.diff(grid, axis=1))) > 0.30):
        raise ValueError('Reference contains abrupt spatial colour changes')
    coefficients, fit_rmse = _fit(np.asarray(design), np.asarray(observed))
    gains = _gain_map(width, height, coefficients)
    return {
        'version': VERSION,
        'space': SPACE,
        'width': width,
        'height': height,
        'source_id': source_id,
        'settings': _json_settings(settings),
        'coefficients': {
            'log_r_over_g': coefficients[:, 0].tolist(),
            'log_b_over_g': coefficients[:, 1].tolist(),
        },
        'grid': {'rows': GRID_ROWS, 'cols': GRID_COLS},
        'gain_limits': list(GAIN_LIMITS),
        'gain_range': [float(gains.min()), float(gains.max())],
        'fit_rmse_log_chroma': fit_rmse,
        'reference_metrics': neutral_metrics(image),
        'neutral_target_assumption': 'caller_confirmed_full_frame_neutral_surface',
        'independently_validated': False,
    }


def apply_profile(image, profile, *, settings=None):
    """Apply saved gains unchanged to any scene; optionally require settings match.

    Resolution always must match. Callers using capture settings must pass them
    here to prevent applying a profile after WB/LENC/flip/lens/lighting changes.
    """
    pixels = _pixels(image)
    height, width = pixels.shape[:2]
    if not isinstance(profile, dict) or profile.get('version') != VERSION:
        raise ValueError('Unsupported spatial colour profile')
    if profile.get('space') != SPACE:
        raise ValueError('Unsupported spatial profile colour space')
    if profile.get('width') != width or profile.get('height') != height:
        raise ValueError('Profile/image resolution mismatch')
    stored_settings = _json_settings(profile.get('settings', {}))
    if settings is not None and _json_settings(settings) != stored_settings:
        raise ValueError('Profile/capture settings mismatch')
    try:
        coefficients = np.asarray([
            profile['coefficients']['log_r_over_g'],
            profile['coefficients']['log_b_over_g']], dtype=np.float64).T
    except (KeyError, TypeError, ValueError) as exc:
        raise ValueError('Invalid profile coefficients') from exc
    if coefficients.shape != (6, 2) or not np.isfinite(coefficients).all():
        raise ValueError('Invalid profile coefficients')
    gains = _gain_map(width, height, coefficients)
    corrected = np.clip(np.rint(pixels * gains), 0, 255).astype(np.uint8)
    return Image.fromarray(corrected, 'RGB')
