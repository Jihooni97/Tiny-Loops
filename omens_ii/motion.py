"""Interpolation primitives for the OMENS II renderers, independent of editor plugins."""
import numpy as np


def create_gradient_background(width, height, top, bottom):
    weight = np.arange(height)[:, None] / height
    scanlines = (1 - weight) * top + weight * bottom
    return np.broadcast_to(scanlines.astype('uint8')[:, None, :], (height, width, 3))


def calculate_arc_motion(start, end, height, t):
    x, y = start
    return x + (end[0] - x) * t, y + (end[1] - y) * t - 4 * height * t * (1 - t)


def interpolate(start, end, t, curve):
    if curve == 'ease_in_out':
        weight = 2*t*t if t < 0.5 else 1 - 2*(1 - t)**2
    elif curve == 'ease_in':
        weight = t*t
    elif curve == 'ease_out':
        weight = t * (2 - t)
    elif curve == 'back_out':
        d = t - 1
        weight = 1 + 2.70158*d**3 + 1.70158*d**2
    elif curve == 'linear':
        weight = t
    else:
        raise ValueError(curve)
    return start + (end - start) * weight
