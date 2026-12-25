#!/usr/bin/env python3
"""[madrid treatment, 24 Dec 2026] The squares and gardens level with the streets round them: the survey's humps and hollows (roofs shaved off, tunnels, the banks of the Paseo) stood as grass slopes behind the pavements and in the garden between the two ways.
Where two streets run beside one place its ground leans from the one's height to the other's. Run once on the built grid:  python3 tools/build_terrain_grid.py madrid && python3 tools/madrid/ground.py"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from citylib.grid_edit import Grid
from madrid import lap
ROOT, NOTE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'tools/madrid/ground.py'
NARROW = [(1960, 2632), (2792, 3488)]      # (the Gran Vía: houses at ten metres)
ease = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))


def level(h, x, z, line, ele, wide):
    """heights h at places x, z → level with the street out to 74 m (26 m on the Gran Vía), then easing back; a kerb's depth lower under the street itself        pure"""
    out = np.array(h, float); near = (x > line[:, 0].min() - 150) & (x < line[:, 0].max() + 150) & (z > line[:, 1].min() - 150) & (z < line[:, 1].max() + 150); idx = np.nonzero(near)[0]
    for a in range(0, len(idx), 20000):
        i = idx[a:a + 20000]; d2 = (x[i, None] - line[None, :, 0]) ** 2 + (z[i, None] - line[None, :, 1]) ** 2; j = d2.argmin(1); r = np.sqrt(d2[np.arange(len(i)), j]); w = 1 / (d2 + 4) ** 2; road = (w * ele[None]).sum(1) / w.sum(1); r0 = np.where(wide[j], 74, 26); r1 = np.where(wide[j], 150, 60)
        k = 1 - ease((r - r0) / (r1 - r0)); want = road - .42 + .56 * ease((r - 17.5) / 3.5); out[i] = out[i] + (want - out[i]) * k
    return out


DISCS = [(325, 186, 4193, 0), (325, 146, 4140, 0), (393, -240, 115, .1)]      # the round floors in the gardens (tools/madrid/life.py): x, z, the metre whose height they take, and how much over it


def discs(h, x, z, M):
    """level ground under each round floor, easing back over 12 m        pure"""
    out = np.array(h, float)
    for a, b, s, up in DISCS: k = 1 - ease((np.hypot(x - a, z - b) - 18.5) / 12); out += (float(M.y(s)) + up - out) * k
    return out


def main():
    G = Grid(os.path.join(ROOT, 'routes/scenes/madrid-terrain.grid.bin.gz')); done = G.H.get('provenance', {}).get('edits', []); assert NOTE + ' discs' not in done, 'already done: start from the built grid'
    M = lap(); s = np.arange(0, M.end, 6.0); line = np.array([M.at(q) for q in s]); ele = np.array([float(M.y(q)) for q in s]); wide = np.array([not any(a <= q < b for a, b in NARROW) for q in s])
    def fn(h, la, lo): la, lo = np.broadcast_to(la, np.shape(h)).ravel(), np.broadcast_to(lo, np.shape(h)).ravel(); o = M.xy(M.la0, M.lo0); from city_lap import city; k = city('madrid').R_; return level(np.array(h, float).ravel(), (lo - M.lo0) * M.kx, (M.la0 - la) * k, line, ele, wide).reshape(np.shape(h))
    if NOTE not in done: G.each(fn); G.save(NOTE); G = Grid(os.path.join(ROOT, 'routes/scenes/madrid-terrain.grid.bin.gz'))
    def fd(h, la, lo): from city_lap import city; k = city('madrid').R_; la, lo = np.broadcast_to(la, np.shape(h)).ravel(), np.broadcast_to(lo, np.shape(h)).ravel(); return discs(np.array(h, float).ravel(), (lo - M.lo0) * M.kx, (M.la0 - la) * k, M).reshape(np.shape(h))
    G.each(fd); G.save(NOTE + ' discs')


if __name__ == '__main__': main()
