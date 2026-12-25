#!/usr/bin/env python3
"""[tichka treatment, 24 Dec 2026] The land of the Tizi n'Tichka shaped by hand, in the baked ground: banks beside the road that lean back calmly instead of standing in folds, level places under the villages, stalls and tea houses,
steps for the fields below the road, the edge let down where the road looks over its own bends, a wide shelf at the pass, and one massif ahead of the finish (the owner's choice: in life the great peak lies behind the rider there).
The coarse land that phones draw far off gets the same massif.
Run once after tools/build_terrain_grid.py tichka and tools/relief.py tichka (it refuses a second time):   python3 tools/tichka/ground.py"""
import base64, json, math, os, sys
import numpy as np
from scipy import ndimage
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from citylib.grid_edit import Grid
from hunza.ground import noise
from tichka import Road
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); PATH = os.path.join(ROOT, 'routes/scenes/tichka-terrain.grid.bin.gz'); FAR = os.path.join(ROOT, 'routes/scenes/tichka-far.json'); NOTE = 'tools/tichka/ground.py'
S = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
W = Road()
from tichka.places import BENCHES, ROCK, STEPS, OPEN, RAISED      # where things stand: one list for the ground and for the scripts that build on it
PEAK = (137, 4700, 3480, 1500)      # from the finish: which way (compass), how far, how high, how broad its shoulders


def bank(r, soft):
    """how far above the road the hillside may stand, r metres from its middle: a calm slope of about 32 degrees, steeper farther back"""
    return np.interp(r, [0, 7, 11, 28, 70, 160, 320], [0, .35, 2.2, 11.5, 40, 112, 260]) * soft


def massif(x, y):
    """a broad mountain with three tops and long arms: height over the sea there, or very low"""
    ex, ey = W.pos(W.end); a = math.radians(PEAK[0]); cx, cy = ex + math.sin(a) * PEAK[1], ey + math.cos(a) * PEAK[1]; out = np.full(np.shape(x), -1e4)
    u = (x - cx) * math.cos(a) - (y - cy) * math.sin(a); v = (x - cx) * math.sin(a) + (y - cy) * math.cos(a)      # (u to the right as the rider sees it, v away from him)
    rid = lambda c, k: 1 - np.abs(noise(x + 60 * noise(x, y, 260, 40 + k), y + 60 * noise(x, y, 260, 50 + k), c, k)) * 2      # (sharp crests between rounded hollows)
    wob = 210 * rid(900, 31) + 120 * rid(430, 32) + 55 * rid(210, 33) - 120
    for du, dv, top, wide, sl in ((0, 0, PEAK[2], 1., .84), (-1050, 260, PEAK[2] - 250, .9, .80), (940, 340, PEAK[2] - 160, .95, .82), (1950, 700, PEAK[2] - 380, 1.2, .66), (-2000, 640, PEAK[2] - 470, 1.2, .64)):
        th = np.arctan2(v - dv, u - du); r = np.hypot((u - du) / wide, v - dv); arm = 1 + .26 * np.cos(3 * th + du * .01) + .14 * np.cos(5 * th + 1.3 + du * .02); q = r * arm; out = np.maximum(out, top - sl * (np.sqrt(q * q + 30 ** 2) - 30) * (1 - .34 * S(500, 2600, q)) + wob * S(0, 420, q))
    return out


def shape(h, la, lo):
    r, m, side, road = W.near(la, lo); x, y = W.xy(la, lo); out = h.copy(); d0 = out
    # ---- the massif ahead of the finish, blended into the hills before it
    ex, ey = W.pos(W.end); dist = np.hypot(x - ex, y - ey); top = massif(x, y); k = S(1500, 2700, dist) * S(250, 1100, r); soft = 60.; g = np.clip(.5 + (top - out) / (2 * soft), 0, 1); mix = out * (1 - g) + top * g + soft * g * (1 - g); out = out + (mix - out) * k
    # ---- the banks: a calm slope over the road, uneven along it; where rock is cut (ROCK) it may stand steeper
    rock = np.zeros(np.shape(r))
    for a, b, sd in ROCK: rock = np.maximum(rock, S(a - 25, a + 20, m) * S(b + 25, b - 20, m) * (side == (1 if sd == 'right' else -1)))
    uneven = 1 + .26 * noise(x, y, 95, 3) + .12 * noise(x, y, 38, 4); cap = road + bank(r, uneven) * (1 + .75 * rock); k = S(340, 190, r); t = 3 + .10 * r; over = out - cap; low = np.where(over > t, cap + t * .5 + .16 * (over - t), np.where(over > -t, out - (over + t) ** 2 / (4 * t), out)); out = out + (low - out) * k
    # ---- and no sheer drop from the road's own edge
    fall = road - np.interp(r, [0, 6.5, 12, 30, 80, 200], [0, .5, 4.2, 18, 60, 175]); out = out + (np.maximum(out, fall) - out) * S(200, 90, r)
    for a, b, sd, r0, drop, slope, reach in OPEN:      # where a view is wanted, the edge falls away at once
        k = S(a - 40, a + 20, m) * S(b + 40, b - 20, m) * S(reach + 60, reach, r) * S(r0 - 2, r0 + 2, r) * (side == (1 if sd == 'right' else -1)); plane = road - drop - slope * np.maximum(r - r0, 0); out = out + (np.minimum(out, plane) - out) * k
    # ---- fields in broad steps below the road, down to the stream
    for a, b, sd, r0, r1, drop, slope in STEPS:
        k = S(a - 50, a + 30, m) * S(b + 50, b - 30, m) * S(r1 + 45, r1, r) * S(r0 - 3, r0 + 5, r) * (side == (1 if sd == 'right' else -1)); plane = road - drop - slope * (r - r0) + .5 * noise(x, y, 60, 9); out = out + (np.clip(out, plane - 2.5, plane + .8) - out) * k
    # ---- and terraces over it
    for a, b, up in RAISED: k = S(a - 14, a + 6, m) * S(b + 14, b - 6, m) * S(40, 25, r) * S(3.6, 5, r) * (side > 0); out = out + (road + up * S(5, 11, r) + .03 * np.maximum(r - 11, 0) - out) * k
    # ---- level places
    for a, b, sd, r1, up in BENCHES:
        e = 24 if b - a > 60 else 12; soft = 16 if r1 < 30 else 34; k = S(a - e, a + 2, m) * S(b + e, b - 2, m) * S(r1 + soft, r1, r) * S(2.6, 4.4, r) * (side == (1 if sd == 'right' else -1)); out = out + (road + up - out) * k
    return out


_G = {}
def ground_at(x, y):
    """the baked ground's height at a place (metres east and north), the fine grid where there is one"""
    if not _G:
        G = _G['g'] = Grid(PATH); _G['at'] = {b: k for k, b in enumerate(G.H['fine']['blocks'])}
    G = _G['g']; H, F = G.H, G.H['fine']; la, lo = W.ll(x, y); j = float((H['north'] - la) / (H['north'] - H['south']) * (F['ny'] - 1)); i = float((lo - H['west']) / (H['east'] - H['west']) * (F['nx'] - 1)); B = F['block']; k = _G['at'].get(int(j) // B * F['bnx'] + int(i) // B)
    a, y0, x0 = (G.fine[k], j % B, i % B) if k is not None else (G.coarse, j / H['coarse']['step'], i / H['coarse']['step']); return float(ndimage.map_coordinates(a, [[y0], [x0]], order=1, mode='nearest')[0])


def main():
    G = Grid(PATH); assert NOTE not in G.H.get('provenance', {}).get('edits', []), 'already shaped: run tools/relief.py tichka first'
    G.each(lambda h, la, lo: shape(np.asarray(h, float), *(np.broadcast_to(q, np.shape(h)) for q in (la, lo)))); G.save(NOTE)
    d = json.load(open(FAR))
    if NOTE in d.get('edits', []): return print('the far land has its massif already (git checkout origin/main -- its file to shape it anew)')
    n = d['n']; h = np.frombuffer(base64.b64decode(d['h']), '<i2').reshape(n, n).astype(float) + d['base']; q = (np.arange(n) - (n - 1) / 2) * d['cellM']; X, Z = np.meshgrid(q, q); la = d['center'][0] - Z / 110540; lo = d['center'][1] + X / (111320 * math.cos(math.radians(d['center'][0])))
    x, y = W.xy(la, lo); ex, ey = W.pos(W.end); r = W.near(la, lo)[0]; k = S(1500, 2700, np.hypot(x - ex, y - ey)) * S(250, 1100, r); h = np.where(k > 0, np.maximum(h, h + (np.maximum(h, massif(x, y)) - h) * k), h)
    d['h'] = base64.b64encode(np.clip(np.round(h - d['base']), 0, 32767).astype('<i2').tobytes()).decode(); d.setdefault('edits', []).append(NOTE); json.dump(d, open(FAR, 'w'), separators=(',', ':'))


if __name__ == '__main__': main()
