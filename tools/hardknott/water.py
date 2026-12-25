"""The water of the ride: the tarns from the map, and the rivers and becks that keep it company, drawn nearer to the road so that they are seen (water.json: OpenStreetMap, written once by  python3 tools/hardknott/water.py  from tools/.cache/osm-hardknott)."""
import json, math, os, sys
if __name__ == '__main__': sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hardknott import way
HERE = os.path.dirname(os.path.abspath(__file__)); FILE = os.path.join(HERE, 'water.json')
BRIDGES = [(928, 950, 'Rothay Bridge'), (6340, 6362, 'Colwith Bridge'), (11402, 11420, 'Wrynose Bridge'), (15770, 15788, 'Cockley Beck Bridge'), (21288, 21308, 'Whahouse Bridge')]
# name, the map's names, between which metres of the road, how near it may come (m), how much of its distance is kept
RIVERS = [('River Rothay', ('River Rothay',), 700, 1280, 13, 1.), ('River Brathay', ('River Brathay',), 1300, 4460, 15, .62), ('Colwith Beck', ('River Brathay',), 5900, 7600, 13, .7), ('Brathay Head', ('River Brathay', 'River Brathy'), 9380, 10150, 11, .8), ('Wrynose Beck', ('Wrynose Beck',), 10800, 11600, 10, .6),
          ('River Duddon', ('River Duddon',), 12850, 15950, 11, .5), ('Hardknott Gill', ('Hardknott Gill',), 19980, 20420, 10, .7), ('River Esk', ('River Esk',), 20600, 22850, 14, .6)]


def build():
    import numpy as np
    F = json.load(open(os.path.join(way.ROOT, 'tools/.cache/osm-hardknott/features.json'))); out = {}
    for name, names, a, b, near, keep in RIVERS:
        S = []
        for l in F['lines']:
            t = l['tags']
            if t.get('waterway') not in ('river', 'stream') or t.get('name') not in names: continue
            p = np.array(l['pts']); r, m, sd, _ = way.near(*way.xz(p[:, 0], p[:, 1])); S += [(float(q), float(s * d)) for q, s, d in zip(m, sd, r) if a <= q <= b and d < 260]
        # one place for every 14 m of the road: rivers wander, the eye beside the road only sees how far off they run
        S.sort(); G = {}
        for m, d in S: G.setdefault(int(m // 14), []).append(d)
        M = sorted(G); m = np.array([k * 14 + 7. for k in M]); d = np.array([float(np.median(G[k])) for k in M]); x = np.arange(m[0], m[-1], 7.); y = np.interp(x, m, d); w = np.hanning(9); w /= w.sum(); y = np.convolve(np.pad(y, 4, mode='edge'), w, 'valid')
        br = [(p + q) / 2 for p, q, _ in BRIDGES if x[0] - 60 < (p + q) / 2 < x[-1] + 60]; side = np.sign(y); y = side * (near + np.maximum(0, np.abs(y) - near) * keep) + 2.2 * np.sin(x / 31.) * (1 + np.sin(x / 83.))
        # it changes sides only at its bridge
        if br: c = br[0]; s0 = 1 if np.median(y[x < c - 30]) > 0 else -1; s1 = 1 if (x > c + 30).any() and np.median(y[x > c + 30]) > 0 else -s0; s1 = -s0; t = np.clip((x - c) / 22, -1, 1); y = np.where(x < c, s0, s1) * np.maximum(np.abs(y), near) * np.abs(np.sin(t * math.pi / 2))
        else: s0 = 1 if np.median(y) > 0 else -1; y = s0 * np.maximum(np.abs(y), near)
        far = np.abs(y) > 5.4; parts, run = [], []
        for q, o, f in zip(x, y, far):      # (under its bridge it is not drawn: it runs into the arch on one side and out of it on the other)
            if f: run.append([round(v, 6) for v in way.at(float(q), float(o))])
            elif run: parts.append(run); run = []
        parts.append(run); out[name] = [q for q in parts if len(q) > 3]
        print(name, [len(q) for q in out[name]], int(x[0]), int(x[-1]), 'left' if y[0] < 0 else 'right', 'bridge' if br else '', np.abs(y).min().round(1), np.abs(y).max().round())
    json.dump(out, open(FILE, 'w'), separators=(',', ':'))


def apply(S, api):
    S['terrainBuild'].update(lakes=True, osmWater=True, mapLakes=True, minLakeHa=1.0, lakeClearM=22); S['water'] = {'lakeReachM': 7000}
    W = json.load(open(FILE)); down = lambda P: P if way.ele(way.near(*way.xz(*P[0]))[1].item()) >= way.ele(way.near(*way.xz(*P[-1]))[1].item()) else P[::-1]; o = {'color': '#2d4238', 'bank': '#6f716a', 'riffle': .25, 'wild': .30, 'foam': .05}
    big = {'River Rothay': (11, 2.2), 'River Brathay': (13, 1.9), 'Colwith Beck': (8, 2.0), 'Brathay Head': (5, 1.5), 'Wrynose Beck': (3.4, 1.6), 'River Duddon': (5.5, 1.5), 'Hardknott Gill': (4, 2.0), 'River Esk': (11, 2.2)}
    S['streams'] = [{'name': n + (' ' + 'ab'[i] if len(Q) > 1 else ''), 'path': down(P), 'widthM': big[n][0], 'minRoadM': 0, 'roadKeepM': 5, 'belowRoadM': big[n][1], 'bedM': .9, **o, **({'wild': .55, 'foam': .12} if big[n][0] < 6 else {})} for n, Q in W.items() for i, P in enumerate(Q)]
    from britain import walls; T = walls.kit(S)
    for a, b, n in BRIDGES:
        for sd in ('left', 'right'): T.append({'asset': 'br_archside', 'atM': (a + b) // 2, 'side': sd, 'lat': 4.0 if a < 7630 or a > 23700 else 3.6, 'face': 'away', 'y': round(way.ele((a + b) // 2), 2), 'foot': False, 'scale': 1.0 if n != 'Wrynose Bridge' else .8})


if __name__ == '__main__': build()
