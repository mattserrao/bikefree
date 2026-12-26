"""The corrie: the sculpted rock of both walls (rock_kit.py), Skye in the same file, the four hairpins held up by pale coped walls, fallen rock along the ramp and over the moor (stones.json, laid where the ground carries them, after ground.py, by
python3 tools/bealach/corrie.py)."""
import json, os, random, sys
if __name__ == '__main__': sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from bealach import plan as P, way
FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'stones.json')
# rock cut beside the wheels: from, to, side, how high, how thick its beds, how far between its joints
CUTS = ((5090, 5200, 'right', 4.0, .8, 1.9), (5700, 5830, 'right', 4.6, .9, 2.2), (6480, 6590, 'right', 4.2, .7, 1.8), (7180, 7300, 'right', 5.0, .9, 2.4), (7560, 7760, 'right', 6.4, 1.1, 2.8), (7900, 8090, 'right', 7.6, 1.2, 3.0), (8180, 8440, 'right', 8.4, 1.25, 3.2), (8960, 9130, 'right', 6.0, 1.0, 2.6), (9250, 9400, 'right', 6.6, 1.1, 2.6), (12060, 12190, 'left', 4.4, .9, 2.2), (15850, 15950, 'left', 3.6, .8, 2.0))
CRAG = {'be_craga': (5.5, 3.5), 'be_cragb': (8., 4.8), 'be_cragc': (3.8, 2.8), 'be_cragd': (11., 6.5)}      # half their length and depth


def build():
    from citylib.grid_edit import Grid
    from bealach import ground as G
    import numpy as np
    L = G.Land(Grid(G.PATH)); R = random.Random(77); out = []; hs = [(m, sd) for _, m, sd, _ in P.HOUSES]
    def lies(m, sd, l, half, deep):      # how much the ground rises and falls under it, along and across
        g = 1 if sd == 'right' else -1; q = np.array([way.plan(m + u, g * (l + v)) for u in (-half, 0, half) for v in (-deep, 0, deep)]); h = L.at(*q.T); return float(np.ptp(h))
    def free(m, sd, l, need): return way.near(*way.plan(m, l if sd == 'right' else -l))[0] > need and not any(p - 12 < m < q + 12 and s_ == sd for p, q, s_, *_ in CUTS) and not any(abs(m - h) < 26 and sd == s_ for h, s_ in hs)
    DEER = lambda m, sd: sd == 'left' and 12640 < m < 13980      # (the red deer run here)
    def rock(m, sd, o, s):
        if not DEER(m, sd) and free(m, sd, o, 5.4 + 1.7 * s) and lies(m, sd, o, 1.3 * s, 1.1 * s) < .75 * s: out.append(['be_rock' + 'abc'[R.randrange(3)], round(m, 1), sd, round(o, 1), R.randrange(360), round(s, 2)])
    def crag(m, sd, l, k, s):
        if any(abs(m - b) < 34 for b in (1312, 1826, 4737, 15454)): return      # (none at the bridges)
        a, b = CRAG[k]
        if not DEER(m, sd) and free(m, sd, l, b * s + 5.2) and lies(m, sd, l, a * s * .8, b * s * .6) < 1.15 * b * s: out.append([k, round(m, 1), sd, round(l, 1), round(R.uniform(-14, 14), 1), round(s, 2)])
    for i, m in enumerate(range(5040, 9440, 96)):
        m += R.randrange(-26, 26); sd = 'right' if m > 6500 or i % 3 else 'left'; k = 'be_crag' + 'abcd'[R.randrange(4)]; s = R.uniform(1.0, 1.5); crag(m, sd, CRAG[k][1] * s + R.uniform(5.6, 10), k, s)
        for _ in range(R.randrange(5, 11)): s = R.uniform(.5, 1.9) if m > 6800 else R.uniform(.45, 1.2); rock(m + R.uniform(-34, 34), sd, 5.6 + 1.9 * s + R.uniform(0, 14), s)
    for m in range(10500, 12700, 22): sd = R.choice(('left', 'right')); s = R.uniform(.5, 1.5); rock(m + R.uniform(-9, 9), sd, 5.6 + 1.9 * s + R.uniform(0, 16), s)      # (the plateau: stony on both sides)
    for m in range(10480, 17100, 56):
        for sd in ('left', 'right'):
            if R.random() < .8: s = R.uniform(.4, 1.25); rock(m + R.uniform(-28, 28), sd, R.uniform(7.5, 34), s)
        if R.random() < .42: k = 'be_crag' + 'abcd'[R.randrange(4)]; s = R.uniform(.8, 1.2); crag(m, R.choice(('left', 'right')), CRAG[k][1] * s + R.uniform(5.6, 12), k, s)
    crag(13130, 'right', 13, 'be_cragd', 1.15); crag(14420, 'left', 13, 'be_cragb', 1.2); crag(10980, 'right', 14, 'be_cragb', 1.1); crag(300, 'right', 40, 'be_cragb', 1.0)
    # where a wall runs out, red blocks close it into the hillside
    for p, q, g in P.LEGS:
        for m, w in ((p + 17, 1), (q - 17, -1)):
            sd = 'left' if g < 0 else 'right'
            for u, o, k, s in ((0, 8.4, 'be_rocka', 1.7), (3.4 * w, 10.2, 'be_rockb', 1.35), (-3.2 * w, 10.6, 'be_rockc', 1.2), (6.0 * w, 9.0, 'be_cragc', .9), (13.5 * w, 9.4, 'be_cragc', 1.1), (21 * w, 9.2, 'be_craga', .8)):
                if way.near(*way.plan(m + u, o if g > 0 else -o))[0] > 7.6: out.append([k, round(m + u, 1), sd, o, R.randrange(360) if 'rock' in k else R.randrange(-14, 14), s])
    out = [q for q in out if not (q[2] == 'left' and abs(q[1] - P.STONES[0]) < 46)]
    json.dump(out, open(FILE, 'w'), separators=(',', ':')); print(len(out), 'stones', sum('crag' in q[0] for q in out), 'crags')


def settle():
    """after the scene script: a stone that hangs over the slope is let down into it, one the slope has swallowed is taken away (the app's own ground: tools/polish/world.mjs)"""
    import math, subprocess, tempfile
    import numpy as np
    sys.path.insert(0, os.path.join(way.ROOT, 'tools/polish')); from models import Kit
    tmp = os.path.join(tempfile.mkdtemp(), 'w.json'); subprocess.run(['node', os.path.join(way.ROOT, 'tools/polish/world.mjs'), 'bealach', tmp], check=True, capture_output=True)
    W = json.load(open(tmp)); H = np.fromfile(tmp.replace('.json', '.bin'), np.float32).reshape(W['nz'], W['nx']); K = Kit(os.path.join(way.ROOT, 'models/bealach/rocks.json')); size = {}; st = json.load(open(FILE)); out = []; down = gone = 0
    def h(x, z): u, v = (x - W['x0']) / W['c'], (z - W['z0']) / W['c']; i, j = int(u), int(v); a, b = u - i, v - j; return float((H[j, i] * (1 - a) + H[j, i + 1] * a) * (1 - b) + (H[j + 1, i] * (1 - a) + H[j + 1, i + 1] * a) * b)
    mine = [g for g in W['PL'] if g['asset'].startswith(('be_rock', 'be_crag')) and 'tall' not in g['asset']]; assert len(mine) == len(st), (len(mine), len(st))
    for g, q in zip(mine, st):
        assert g['asset'] == q[0]
        if q[0] not in size: p, _ = K.load(q[0], False); size[q[0]] = (p.min(0), p.max(0))
        lo, hi = size[q[0]]; s = q[5]; t = math.radians(g.get('rot') or 0); C = [h(g['x'] + s * (u * math.cos(t) + v * math.sin(t)), g['z'] + s * (-u * math.sin(t) + v * math.cos(t))) - g['ground'] - lo[1] * s for u in (lo[0], hi[0]) for v in (lo[2], hi[2])]
        tall = (hi[1] - lo[1]) * s; low = max(0, -min(C) - .25)
        if (sorted(C)[2] + low) > .62 * tall: gone += 1; continue
        if low > .05: q = [*q[:6], round(-low, 2)]; down += 1
        out.append(q)
    json.dump(out, open(FILE, 'w'), separators=(',', ':')); print(len(out), 'stones stay,', down, 'let down,', gone, 'taken away')


def apply(S, api):
    L = lambda x, z: [round(float(v), 6) for v in way.latlon(x, z)]
    S['sculptedRock'] = {'file': 'models/bealach/rock.bin.gz', 'nearM': 230, 'farM': 800, 'reachM': 4200, 'phone': {'_vrachosbeds': .3, '_skye': .6}}
    S['place'] = [q for q in S['place'] if q['asset'] not in ('gb_buttress', 'gb_grid', 'gb_kerb', 'gb_snowpole', 'gb_passing', 'gb_boat', 'gb_phone', 'gb_toposcope')]
    c, s_ = L(2860, 1139), L(-14090, -300); S['sights'] = [{'name': 'Sgùrr a’ Chaorachain', 'lat': c[0], 'lon': c[1], 'topM': 588, 'wideM': 1100}, {'name': 'Skye', 'lat': s_[0], 'lon': s_[1], 'topM': 1010, 'wideM': 8000, 'minDeg': 3}]
    a, b = P.STACK; wall = {'color': '#86705f', 'cope': '#a4937f', 'offM': 5.0, 'parapetM': .5, 'leanM': .20, 'maxM': 9, 'pierM': 0, 'minDropM': .7, 'verge': '#62602f', 'earth': True, 'turf': True, 'coursesM': .38, 'nearM': 4.6, 'closeM': 16, 'edgeM': 1.9}
    S['terraceWalls'] = [{'fromM': p - (4 if i else 0), 'toM': q + (4 if i < len(P.LEGS) - 1 else 0), 'side': 'left' if sd < 0 else 'right', **wall} for i, (p, q, sd) in enumerate(P.LEGS)]
    marks = [a - 7, *P.TIPS, b + 7]; S['groundMesh'] = {**S['groundMesh'], 'fineCells': 48, 'easeM': [5.4, 13], 'abreast': True, 'terraces': [[p + 7, q - 7] for p, q in zip(marks, marks[1:]) if q - p > 24], 'wallFeet': True}
    S['hairpinWalls'] = {'minDropM': 1.2, 'parapetM': .10, 'color': '#8d8074', 'courses': True, 'skip': [[a - 60, b + 60]]}
    # ---- where the ramp is cut into the hill the sandstone stands beside the wheels
    S['rockCuts'] = [{'fromM': p, 'toM': q, 'side': sd, 'footM': 5.0, 'maxM': h, 'minM': 1.2, 'backM': 9, 'bedM': bed, 'jointM': jo, 'deepM': 1.1, 'plain': True, 'color': '#604a3e', 'color2': '#846753', 'wet': .22, 'phone': .15, 'seed': i} for i, (p, q, sd, h, bed, jo) in enumerate(CUTS)]
    # fourteen standing stones on the moor, with Skye behind them
    import math
    for i in range(12): a = math.tau * i / 12 + .1; S['place'].append({'asset': 'be_rocktall' + 'abcab'[i % 5], 'atM': round(P.STONES[0] + 12.5 * math.cos(a), 1), 'side': 'left', 'lateralM': round(P.STONES[1] + 12.5 * math.sin(a), 1), 'facing': 'road', 'turn': round(math.degrees(a) + 90 + (-8, 5, 12)[i % 3]), 'scale': (1.0, 1.15, .92, 1.08)[i % 4], 'clearM': 0, 'pinned': True})
    for m, l, t, s in ((P.STONES[0] - 34, 9.5, 20, 1.25), (P.STONES[0] - 3, P.STONES[1], 80, .8)): S['place'].append({'asset': 'be_rocktallc', 'atM': m, 'side': 'left', 'lateralM': l, 'facing': 'road', 'turn': t, 'scale': s, 'clearM': 0, 'pinned': True})
    for m, sd, l, s in ((15448.5, 'right', 8.2, 1.25), (15460.5, 'right', 8.6, 1.35), (15447, 'left', 8.6, 1.2), (15461, 'left', 8.4, 1.3)): S['place'].append({'asset': 'be_rocktallb', 'atM': m, 'side': sd, 'lateralM': l, 'facing': 'road', 'turn': 80, 'scale': [2.2 * s, .8 * s, 3 * s], 'clearM': 0, 'pinned': True})      # (the burn's mouth at the bridge)
    S['qcAccept'] = [{'check': c, 'fromM': p, 'toM': q, 'why': 'the hairpins stand on walls five metres from the middle of the road (scene "terraceWalls"): the land drops straight behind them; looked at from the ride and from above, 26 Dec 2026'} for p, q in ((9440, 9620), (10290, 10420)) for c in ('road-floating', 'verge-step', 'mesh-coarse')]
    S['kits'].append('models/bealach/rocks.json')
    if os.path.exists(FILE): S['place'] += [{'asset': k, 'atM': m, 'side': sd, 'lateralM': l, 'facing': 'road', 'turn': rot, 'scale': sc, 'clearM': 0, 'pinned': True, **({'y': more[0]} if more else {})} for k, m, sd, l, rot, sc, *more in json.load(open(FILE))]


if __name__ == '__main__': settle() if 'settle' in sys.argv else build()
