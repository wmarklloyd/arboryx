"""Grid-aware cleanup primitives for isolated high-resolution studies.

These functions accept a grid step in font units and do not modify the normal
font builder. They intentionally cover cleanup only, not glyph transforms.
"""
import numpy as np
from scipy.ndimage import binary_closing, binary_dilation, distance_transform_edt, find_objects, label


def cleanup(field, step, radius=3.0, hole_area=400.0):
    if step <= 0:
        raise ValueError('step must be positive')
    ink = field < 0
    if not ink.any():
        return field
    labels, n = label(~ink)
    new = ink.copy()
    if n > 1:
        sizes = np.bincount(labels.ravel())
        edge = set(np.unique(np.concatenate((labels[0], labels[-1], labels[:, 0], labels[:, -1]))))
        for k in range(1, n + 1):
            if k not in edge and sizes[k] * step * step < hole_area:
                new |= labels == k
    components, _ = label(new)
    pixels = int(np.ceil(radius / step))
    yy, xx = np.mgrid[-pixels:pixels + 1, -pixels:pixels + 1]
    disc = (xx * step) ** 2 + (yy * step) ** 2 <= radius ** 2
    closed = new.copy()
    for k, sl in enumerate(find_objects(components), 1):
        if sl is None:
            continue
        y0, y1 = max(sl[0].start - pixels - 2, 0), sl[0].stop + pixels + 2
        x0, x1 = max(sl[1].start - pixels - 2, 0), sl[1].stop + pixels + 2
        part = components[y0:y1, x0:x1] == k
        pad = pixels + 2
        c = binary_closing(np.pad(part, pad), structure=disc)[pad:-pad, pad:-pad]
        closed[y0:y1, x0:x1] |= c
    changed = closed & ~ink
    if not changed.any():
        return field
    distance = np.where(closed, -distance_transform_edt(closed), distance_transform_edt(~closed))
    distance = (distance - np.sign(distance) * .5) * step
    near = binary_dilation(changed, iterations=max(1, round(4 / step)))
    result = field.copy()
    result[near] = distance[near]
    return result
