"""[haleakala treatment, 24 Dec 2026] Haleakalā's own parts, called for its scene at the end of main() in tools/iconic_scenes.py, in metres ridden: each file has apply(S, api).
The land: land.py (cones, the lava flow, the places of all), ground.py (shapes the baked ground), paint.py (the crater's colours); the models: kit.py. template.json: the scene Teide, Masca and Timanfaya were made from."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RODE = 6371000 / 6378137      # (the app measures a ride on an earth of 6,371 km and lays it out on one of 6,378 km)


def way():
    """The road in metres as the rider counts them: at(m, right) → (lat, lon), near(lat, lon) → (off, along, side, height)."""
    from sea_slope import Way
    w = Way('haleakala'); at, ele, head, near = w.at, w.ele, w.head, w.near
    w.at = lambda m, right=0.: at(m / RODE, right); w.ele = lambda m: ele(m / RODE); w.head = lambda m: head(m / RODE)
    def n(la, lo): r, m, s, h = near(la, lo); return r, m * RODE, s, h
    w.near = n; w.end = w.total * RODE; return w


def apply(S, api):
    import importlib
    for part in ('lower', 'upper', 'rim', 'air'):
        importlib.import_module(f'haleakala.{part}').apply(S, api)
    S['place'] = [p for p in S['place'] if settle(p, api['level'])]; near = {}
    for p in S['place']:      # (no two of the small things in one another)
        if p.get('atM') and p['asset'] in SMALL: near.setdefault(p['side'], []).append(p)
    for L in near.values():
        L.sort(key=lambda p: p['atM'])
        for a, b in zip(L, L[1:]):
            if math.hypot(a['atM'] - b['atM'], a['lateralM'] - b['lateralM']) < 1.0 * (SMALL[a['asset']] * a.get('scale', 1) + SMALL[b['asset']] * b.get('scale', 1)) and a in S['place']: S['place'].remove(a)
    return S


SMALL = {'ha_silver': .9, 'ha_silverb': 1., 'hk_bloom': 1.4, 'hk_rock': 2.2, 'hk_rockb': 2.2, 'hk_nene': 1.6, 'ha_bench': 1., 'ha_watch': 1.6, 'ha_aid': 2., 'ha_car': 2., 'ha_carb': 2., 'ha_suv': 2.2, 'ha_suvb': 2.2, 'ha_bus': 4.}
def settle(p, level, W=[]):
    """Nothing small stands with a foot in the air: a little along, a little out, or not at all."""
    if not p.get('atM') or p['asset'] not in SMALL: return True
    W or W.append(way()); turn = lambda m: abs((W[0].head(m + 22) - W[0].head(m - 22) + 180) % 360 - 180)
    r = SMALL[p['asset']] * p.get('scale', 1); least = min(p['lateralM'], 7.2 + r * .5) if p['asset'][:2] == 'ha' and p['asset'][3:6] != 'sil' else 6.9 + r * .7
    best = min((level(p['atM'] + a, p['side'], p['lateralM'] + o, r) + .003 * abs(a) + (9 if turn(p['atM'] + a) > 38 else 0) + .03 * abs(o), p['atM'] + a, p['lateralM'] + o) for a in (0, 4, -4, 9, -9, 15, -15, 24, -24, 36, -36) for o in (0, 1.5, 3, 5, -1.5, -3) if p['lateralM'] + o >= least) if p['lateralM'] + 5 >= least else None
    if best is None or best[0] > (.42 if r < 1.7 else .5 + .22 * r): return False
    p['atM'], p['lateralM'] = round(best[1], 1), round(best[2], 1); p.update({'y': -round(min(.3, best[0] * .6), 2)} if 'silver' in p['asset'] or p['asset'] == 'hk_bloom' else {}); return True      # (plants sit a hand deep in the cinder, their low side too)
