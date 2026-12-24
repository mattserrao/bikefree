"""[tokyo treatment, 24 Dec 2026] The two big moments (owner, 24 Dec: "Petals and bullet train") and the small finds: a gust through the cherries at km 3.5, a bullet train over the street as you come to the arches; a cat at the police box, a heron at the moat."""
import math, random
import numpy as np
from . import C, M
from .squares import Room

PLATE = 6.08; BRG = 15.4; O = M.off(782, 0)      # the railway: its way over the street, and where it crosses (tools/japan_scenes.py)
def mouths(S, side, pad=5):
    """where streets leave on that side, and the crossings: no tree there"""
    sd = -1 if side == 'left' else 1; return [(q['s'] - q['hw'] - pad, q['s'] + q['hw'] + pad) for q in S['avenue']['streets'] if q['side'] == sd] + [(c - 5, c + 5) for c in S['avenue']['crossings']]


def rail(d, o=0): a = math.radians(BRG); return M.ll(O[0] + d * math.sin(a) + o * math.cos(a), O[1] - d * math.cos(a) + o * math.sin(a))


def apply(S, api):
    S['streetPeople']['kerbM'] = .4
    for q in S['street']['items']:
        if q['asset'] == 'meihi': q['rot'] = -90      # the stone looks at the rider: its photographer stood in the middle of the road
    global O; O = np.array(M.xy(*next((p['lat'], p['lon']) for p in S['place'] if p['asset'] == 'jp_gado')), float)      # (the bridge as it stands)
    T = S['street']; CB = S['cityBlocks']; fix = lambda q: [round(float(v), 6) for v in q]
    # ---- the bullet train takes the second track: it comes down the line as you ride up to the bridge, and passes over the street before you are under it
    CB['trains'] = CB['trains'][:1]; T.setdefault('movers', []).append({'kind': 'line', 'path': [fix(rail(d, 2.4)) for d in (352, 120, -8, -118)], 'y': 9.5, 'cars': ['tk_shin_nose', *['tk_shin_mid'] * 6, 'tk_shin_tail'], 'gapM': 25.1, 'trainM': 200.8, 'speed': 21, 'meet': {'atM': 742, 'fromM': 480, 'pathM': 352}})
    k = next(p for p in S['place'] if p['asset'] == 'jp_koka'); S['place'] += [{**k, **dict(zip(('lat', 'lon'), fix(rail(d * 24))))} for d in range(10, 15)]      # (its arches go on to the station)
    # ---- framed prints over the bridge's yellow panes
    for s in (-1, 1):
        for j in range(3):
            la, lo = rail(s * 8.02, -(-5.5 + 1.8 + j * 3.4)); x, z = M.xy(la, lo); a = math.radians(BRG); n = (-s * math.sin(a), s * math.cos(a)); T['items'].append({'asset': 'tk_print', 'atM': 782, 'side': 'left', 'lat': 0, 'r': .1, 'xz': [round(float(x), 2), round(float(z), 2)], 'yaw': round(math.degrees(math.atan2(-n[0], -n[1])), 1), 'y': 2.9 + 1.95, 'foot': False, 'scale': 1.06})
    # ---- the gust
    S['petals']['storm'] = {'fromM': 3380, 'toM': 3780, 'count': 6000, 'wind': 6.5, 'from': 'left', 'base': .42}
    # ---- a spring evening's crowd: navy, grey, beige and white, a red scarf here and there; the walkers' own kind of person near by
    S['raceDay'].update(ownLook=True, mild=True, tops=['#2c3b60', '#4a505a', '#e9e6de', '#34506b', '#1f2c46', '#8f9aa8', '#f2efe8', '#7a2f36', '#3f5a6b', '#4d4038', '#b3262e', '#5f6b52', '#a9b7c6', '#1b1d21', '#d9a3b0', '#6d7480']); S['streetPeople']['smooth'] = True
    # (a stretch of people whose length divides by six metres shows nobody: js/engine/route-race.js)
    for q in S['raceDay']['crowd']:
        for k in range(8):
            if (min(q['toM'], 7454) - q['fromM']) % 6 and all((min(q['toM'], 7454) - a) % 6 for a in (q['fromM'],)): break
            q['toM'] -= 1
    # ---- umbrellas over some of them: the shower has only just passed
    R = random.Random(77); n = 0
    for q in S['raceDay']['crowd']:
        for sd in (-1, 1):
            m = q['fromM'] + 4 + 5 * R.random()
            while m < q['toM'] - 3: T['items'].append({'asset': f'tk_kasa{n % 5}', 'atM': round(m, 1), 'side': 'left' if sd < 0 else 'right', 'lat': round(5.05 + .75 * R.random(), 2), 'r': .1, 'foot': False, 'rot': R.randrange(360)}); n += 1; m += 7 + 9 * R.random()
    # ---- lanterns across Ginza's last straight and past the line: the spring festival, and the finish
    for i, m in enumerate([140, 176, 212, 248, 284]): T['items'].append({'asset': f'tk_lanterns{i % 3}', 'atM': m, 'side': 'right', 'lat': 0, 'r': .1, 'foot': False, 'face': 'along', 'keep': True})
    for i, m in enumerate([*range(7206, 7450, 24), 12, 36]):      # (before the clock: along the kerbs, so that nothing hangs in front of it)
        for sd in ('left', 'right'): T['items'].append({'asset': f'tk_lanterns{i % 3}', 'atM': m, 'side': sd, 'lat': 10.4, 'r': .1, 'foot': False, 'keep': True})
    # ---- the plate over the bridge's two blank panes; no banner for the end of the sprint: it read "finish" 500 m too soon
    for s in (-1, 1):
        la, lo = rail(6.4, s * 5.98); x, z = M.xy(la, lo); a = math.radians(BRG); f = (math.cos(a) * s, math.sin(a) * s); T['items'].append({'asset': 'tk_plate', 'atM': 782, 'side': 'left', 'lat': 0, 'r': .1, 'xz': [round(float(x), 2), round(float(z), 2)], 'yaw': round(math.degrees(math.atan2(-f[0], -f[1])), 1), 'y': 2.9 + PLATE, 'foot': False})
    S['noGantryM'] = [6968]
    # ---- cherries on the far banks, where the moat ended in bare grass
    G = Room(S)
    for a, b, e in ((4090, 4500, 26), (4640, 5440, 36), (5560, 5740, 28)):
        for m in range(a, b, e):
            wet = [l for l in range(14, 170, 2) if any(C.inside(*M.off(m, -l), w) for w in G.W)]
            if wet and wet[-1] < 160: S['sakura']['rows'].append({'fromM': m, 'toM': m + 2, 'side': 'left', 'lateralM': wet[-1] + 9, 'everyM': 12, 'jitterM': 0, 'scale': 1.1})
    # ---- the single cherries one by one, and every street tree: none in a street's mouth, none on a crossing
    out = []
    for q in S['sakura']['rows']:
        if q['everyM'] != 52: out.append(q); continue
        m, no = q['fromM'], mouths(S, q['side'], 7)
        while m < q['toM']:
            if any(a < m < b for a, b in no): m += 4; continue
            out.append({**q, 'fromM': round(m, 1), 'toM': round(m + 2, 1), 'everyM': 12}); m += 52
    S['sakura']['rows'] = out; clear = []
    for q in S['avenue']['streets']:
        w = np.array(q['way']); d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(w, axis=0).T))]); A, B = [np.array([np.interp(t, d, w[:, i]) for i in (0, 1)]) for t in (4, min(70, d[-1]))]; u = (B - A) / np.hypot(*(B - A)); n = np.array([-u[1], u[0]]) * (q['hw'] + 3); clear.append([fix(M.ll(*p)) for p in (A + n, B + n, B - n, A - n)])
    for q in S['treeRows']:
        if 'ring' in q: continue
        near = [c for c, s in zip(clear, S['avenue']['streets']) if q['fromM'] - 70 < s['s'] < q['toM'] + 70]
        if near: q['clear'] = [*q.get('clear', []), *near]
    # ---- small finds
    T['items'] += [{'asset': 'tk_cat', 'atM': 818.5, 'side': 'left', 'lat': 9.6, 'r': .3, 'scale': 1.8}, {'asset': 'tk_cat', 'atM': 5903, 'side': 'left', 'lat': 9.0, 'r': .3, 'scale': 1.8}, {'asset': 'tk_heron', 'atM': 2412, 'side': 'left', 'lat': 9.6, 'r': .3, 'scale': 2.0, 'rot': 25}, {'asset': 'tk_heron', 'atM': 4246, 'side': 'left', 'lat': 8.6, 'r': .3, 'scale': 2.0, 'rot': -30}]
