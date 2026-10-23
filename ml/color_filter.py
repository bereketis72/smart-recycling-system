"""Bounded gray-world white balance; experimental, no material recoloring rules."""
import numpy as np
from PIL import Image


def correct_color(image, strength='mild'):
    if strength not in ('mild', 'strong'):
        raise ValueError('Unknown color filter strength')
    pixels = np.asarray(image.convert('RGB'), dtype=np.float32)
    brightness = pixels.mean(axis=2)
    usable = (brightness > 25) & (brightness < 230)
    if usable.sum() < 32:
        return image.convert('RGB').copy()
    means = pixels[usable].mean(axis=0)
    limits = (0.55, 1.8) if strength == 'strong' else (0.75, 1.35)
    gains = np.clip(means.mean() / np.maximum(means, 1), *limits)
    # A mild saturation reduction limits casts without discarding all color.
    balanced = pixels * gains
    gray = balanced.mean(axis=2, keepdims=True)
    saturation = 0.45 if strength == 'strong' else 0.85
    corrected = gray + saturation * (balanced - gray)
    return Image.fromarray(np.clip(np.rint(corrected), 0, 255).astype(np.uint8))
