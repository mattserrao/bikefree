"""Smooth noise over the land in metres, for the scripts that shape a route's baked ground (Paine's and Hunza's were the same, number for number). Another thing than kitlib/mesh.py's noise, which roughens a model."""
import numpy as np


def noise(x, y, cell, seed):
    """smooth noise, −1 to 1, by the metre: the same in the coarse grid and the fine        pure"""
    i, j = np.floor(x / cell), np.floor(y / cell); u, v = x / cell - i, y / cell - j; u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
    def h(a, b): n = (a.astype(np.int64) * 374761393 + b.astype(np.int64) * 668265263 + seed * 1442695041) & 0x7fffffff; n = ((n ^ (n >> 13)) * 1274126177) & 0x7fffffff; return ((n ^ (n >> 16)) & 0xffff) / 32767.5 - 1
    return (h(i, j) * (1 - u) + h(i + 1, j) * u) * (1 - v) + (h(i, j + 1) * (1 - u) + h(i + 1, j + 1) * u) * v
