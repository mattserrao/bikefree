"""A slow noise over a model's points, from a few sines in several directions: −1…1."""
import numpy as np


def mottle(p, seed):
    r = np.random.default_rng(int(seed) + 77); o = 0
    for k in range(6): d = r.normal(size=3); d /= np.linalg.norm(d); o = o + np.sin(p @ d * (1.2 + k * .8) + r.uniform(0, 6.28)) / (1 + k * .5)
    return o / 2.4
