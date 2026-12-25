#!/usr/bin/env python3
"""[wuling treatment, 24 Dec 2026] The land shaped by hand, in the baked ground: banks beside the road laid back to grassy slopes, rock only at the cuts; a spur over the old tunnel; level places for the village, the lodge and the stops;
the hillside of rhododendrons; the ground south-west of the pass let down, so that the finish looks over the cloud; peaks standing in it. The far land the phones draw gets the same, and the land cover: bare ridges, no plots.
Run once on the built grid (it refuses a second time):   git checkout origin/main -- routes/scenes/wuling-terrain.grid.bin.gz routes/scenes/wuling-far.json routes/scenes/wuling-places.bin.gz && python3 tools/wuling/ground.py && python3 tools/drop_houses.py wuling"""
import base64, json, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from citylib.grid_edit import Grid
from wuling.land import CUTS, FALLS, FAN, LOOK, PADS, PASS, TEA, SHIMEN, S, TUNNEL, noise, peaks, ridged
from wuling.way import ROOT, WAY as W
F = lambda q: os.path.join(ROOT, 'routes/scenes', q); GRID, FAR, PLACES, NOTE = F('wuling-terrain.grid.bin.gz'), F('wuling-far.json'), F('wuling-places.bin.gz'), 'tools/wuling/ground.py'


def wide(h, x, y, r):
    """What the far land gets too: the ground south-west of the pass, low hills sunk under the cloud, the peaks, a sharper crest on the ridge to the east. r: metres off the road."""
    ox, oy = W.xy(PASS); d = np.hypot(x - ox, y - oy); b = np.degrees(np.arctan2(x - ox, y - oy)) % 360
    h = h - 420 * S(1500, 2700, r) * S(3000, 2620, h)      # (so that what is left stands out of the white as peaks)
    ex, ey = W.xy(W.END); de = np.hypot(x - ex, y - ey); be = np.degrees(np.arctan2(x - ex, y - ey)) % 360; k = np.maximum(S(FAN[0] - 12, FAN[0] + 6, b) * S(FAN[1] + 62, FAN[1] - 9, b) * S(30, 120, d) * S(4600, 3400, d), S(196, 210, be) * S(338, 286, be) * S(12, 40, de) * S(340, 220, de))
    cap = W.ele(PASS) - 4 - .20 * d - 60 * (noise(x, y, 420, 31) - .5) * S(120, 600, d); cap = np.where(de < 340, np.minimum(cap + 6, W.ele(W.END) - 1.5 - .19 * np.maximum(de - 26, 0)), cap); h = h - np.maximum(0, h - cap) * k
    a = np.abs((be - 306 + 180) % 360 - 180); lay = W.ele(W.END) + .5 + (.50 + .12 * (noise(x, y, 60, 33) - .5)) * np.maximum(de - 27, 0) + 3 * (noise(x, y, 26, 34) - .5) * S(30, 60, de); h = h - np.maximum(0, h - lay) * S(84, 62, a) * S(420, 230, de)      # (the hill right of the terrace: a slope that flowers stand on, no slab)
    h = np.maximum(h, peaks(x, y)); east = S(1500, 2500, r) * S(3060, 3380, h) * (x > ox); return h + east * (190 * (ridged(x, y, 720, 41) - .55) + 90 * (ridged(x, y, 260, 42) - .55))


def near(h, x, y, r, m, lat, road):
    """Beside the road."""
    s = np.sign(lat); up = np.zeros(h.shape); n = noise(x, y, 34, 5) - .5; n2 = noise(x, y, 12, 6) - .5
    # the banks: no steeper than grass stands, a little uneven; rock where the road was blasted through
    cap = road - .15 + .18 * np.clip(r - 5.5, 0, 1.6) + (.60 + .22 * n) * np.maximum(r - 7.1, 0) + 1.6 * n2 * S(9, 20, r)
    cut = np.zeros(h.shape); high = np.zeros(h.shape)
    for a, b, sd, H in CUTS: k = S(a - 22, a + 14, m) * S(b + 22, b - 14, m) * (s == sd); cut = np.maximum(cut, k); high = np.maximum(high, k * H)
    wall = road + .2 + np.minimum(2.6 * np.maximum(r - 7.6, 0), high) + (.62 + .2 * n) * np.maximum(r - 7.6 - high / 2.6, 0); cap = cap + (np.maximum(wall, cap) - cap) * cut; tun = S(TUNNEL[0] + 6, TUNNEL[0] + 18, m) * S(TUNNEL[1] - 6, TUNNEL[1] - 18, m); far = S(5030, 5090, m) * S(5350, 5290, m) * (s > 0); k = np.maximum(S(150, 60, r), S(330, 170, r) * far) * (1 - tun) * (r > 5.5)
    for a, sd in FALLS: q = S(34, 20, np.abs(m - a)) * (s == sd); bowl = road - .3 + np.minimum(2.4 * np.maximum(r - 13.5, 0), 17) + .55 * np.maximum(r - 21, 0); cap = cap + (np.maximum(bowl, 0 * cap) - cap) * q; h = np.where((q > .5) & (r > 13.5) & (r < 60), np.maximum(h, np.minimum(bowl, h + 9)), h)
    q = np.maximum(S(3768, 3780, m) * S(TUNNEL[0] + 14, TUNNEL[0] + 8, m), S(TUNNEL[1] - 14, TUNNEL[1] - 8, m) * S(3956, 3946, m)); cap = cap + (np.minimum(cap, road - .2 + .62 * np.maximum(r - 12, 0)) - cap) * q      # (level up to the walls before the tunnel)
    h = h - np.maximum(0, h - cap) * k
    foot = road - .5 - (.72 + .2 * n) * np.maximum(r - 6.8, 0); h = h + np.maximum(0, foot - h) * S(70, 26, r) * (r > 5.5) * (1 - tun)
    # Mount Shimen's flank, from the verge up to its top in one slope
    on = S(SHIMEN[0], SHIMEN[0] + 60, m) * S(SHIMEN[1], SHIMEN[1] - 60, m) * (s < 0) * S(260, 170, r); lay = road + .2 + (.47 + .10 * (noise(x, y, 60, 7) - .5)) * np.maximum(r - 7.5, 0) + 1.2 * (noise(x, y, 23, 8) - .5) * S(9, 22, r); h = h + (lay - h) * on * S(6, 9, r) * S(150, 70, r)
    # the spur the tunnel goes through
    i = W.i(sum(TUNNEL) / 2); dx, dy = x - W.q[i, 0], y - W.q[i, 1]; a = dx * W.d[i, 0] + dy * W.d[i, 1]; b = dx * W.d[i, 1] - dy * W.d[i, 0]; L = (TUNNEL[1] - TUNNEL[0]) / 2; d = np.sqrt((np.maximum(0, np.abs(a) - L * .60) / (L * .24)) ** 2 + (np.maximum(0, -b - 7) / 36) ** 2 + (np.maximum(0, b - 40) / 30) ** 2)
    top = W.ele(sum(TUNNEL) / 2) + 15.5 + .28 * np.clip(b, -20, 60) + 3 * (noise(x, y, 24, 9) - .5); h = np.maximum(h, h + (top - h) * S(1, .22, d))
    # level places
    for m0, l0, ha, hb, lift in PADS:
        k = S(ha + 9, ha, np.abs(m - m0)) * np.where(np.abs(lat) > abs(l0), S(hb + 10, hb, np.abs(lat - l0)), S(hb + 4, hb, np.abs(lat - l0))) * (s == np.sign(l0)) * (r > 5.2); h = h + (road + lift - .2 * S(8.5, 6.5, r) - h) * k
    # the pass itself: nothing between the rider and the view on his left
    k = S(13820, 13900, m) * (s < 0) * S(6, 11, r) * S(420, 200, r); open_ = road - .3 - .16 * np.maximum(r - 24, 0); h = h - np.maximum(0, h - open_) * k
    # the place at the end of the road, where the stone and the deck stand
    ex, ey = W.xy(W.END); a = math.radians(LOOK[0]); d = np.hypot(x - ex - math.sin(a) * LOOK[1], y - ey - math.cos(a) * LOOK[1]); return h + (W.ele(W.END) - .1 - h) * S(LOOK[2] + 9, LOOK[2], d) * ((r > 5) | ((x - ex) * W.d[-1, 0] + (y - ey) * W.d[-1, 1] > 1))


def shape(h, la, lo):
    la, lo = np.broadcast_to(la, h.shape), np.broadcast_to(lo, h.shape); x, y = W.local(la, lo); r, m, lat, road = W.near(la, lo); h = wide(np.array(h, float), x, y, r); return np.where(r < 430, near(h, x, y, r, m, lat, np.asarray(road).reshape(h.shape)), h)


def cover(G):
    """The land cover: no plots where the map says built, no wood above the treeline (its floor is darker)."""
    from far_cover import read, write
    magic, H, body = read(PLACES); L = H['landcover']; o, n = L['h']['$bin']; C = np.frombuffer(body, np.uint8, n, o).copy().reshape(L['ny'], L['nx']); K = H['landcoverClasses']; j, i = np.mgrid[0:L['ny'], 0:L['nx']]; la = L['north'] - (j + .5) * L['cellM'] / L['mlat']; lo = L['west'] + (i + .5) * L['cellM'] / L['mlon']
    g = G.H; c = G.coarse; from scipy import ndimage as nd
    h = nd.map_coordinates(c, [(g['north'] - la) / (g['north'] - g['south']) * (c.shape[0] - 1), (lo - g['west']) / (g['east'] - g['west']) * (c.shape[1] - 1)], order=1, mode='nearest'); x, y = W.local(la, lo); print(K, [int((C == q).sum()) for q in range(len(K))])
    wood = [q for q, k in enumerate(K) if k in ('conifer', 'forest', 'broadleaf', 'mixed', 'wood')]; meadow = K.index('meadow'); top = 2950 + 70 * (noise(x, y, 260, 51) - .5); k = np.isin(C, wood) & (h > top); b = C == K.index('built'); C[k | b] = meadow; r, m, lat, _ = W.near(la, lo); f = np.zeros(C.shape, bool)
    for m0, m1, l0, l1 in TEA: f |= (m > m0) & (m < m1) & (lat > l0) & (lat < l1) & (r > 5)
    C[f] = K.index('orchard'); C[~f & (C == K.index('orchard'))] = meadow; out = bytearray(body); out[o:o + n] = C.tobytes(); write(PLACES, magic, H, bytes(out), NOTE); print(int(k.sum()), 'cells of wood above the treeline,', int(b.sum()), 'built')


def far():
    d = json.load(open(FAR)); n = d['n']; h = np.frombuffer(base64.b64decode(d['h']), '<i2').reshape(n, n).astype(float) + d['base']; q = (np.arange(n) - (n - 1) / 2) * d['cellM']; X, Z = np.meshgrid(q, q); la = d['center'][0] - Z / 110540; lo = d['center'][1] + X / (111320 * math.cos(math.radians(d['center'][0]))); x, y = W.local(la, lo)
    out = wide(h, x, y, W.near(la, lo)[0]); d['h'] = base64.b64encode(np.clip(np.round(out - d['base']), 0, 32767).astype('<i2').tobytes()).decode(); d.setdefault('edits', []).append(NOTE); json.dump(d, open(FAR, 'w'), separators=(',', ':'))


if __name__ == '__main__':
    G = Grid(GRID); assert NOTE not in G.H.get('provenance', {}).get('edits', []), 'already shaped: check the three files out first'
    G.each(shape); G.save(NOTE); far(); cover(G)
