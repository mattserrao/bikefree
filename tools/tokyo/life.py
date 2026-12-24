"""[tokyo treatment, 24 Dec 2026] The two big moments (owner, 24 Dec: "Petals and bullet train") and the small finds: a gust through the cherries at km 3.5, a bullet train over the street as you come to the arches; a cat at the police box, a heron at the moat."""
import math
from . import M, spot

BRG = 15.4; O = M.off(782, 0)      # the railway: its way over the street, and where it crosses (tools/japan_scenes.py)
def rail(d, o=0): a = math.radians(BRG); return M.ll(O[0] + d * math.sin(a) + o * math.cos(a), O[1] - d * math.cos(a) + o * math.sin(a))


def apply(S, api):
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
    # ---- small finds
    T['items'] += [{'asset': 'tk_cat', 'atM': 818.5, 'side': 'left', 'lat': 11.2, 'r': .3, 'scale': 1.5}, {'asset': 'tk_cat', 'atM': 5903, 'side': 'left', 'lat': 9.4, 'r': .3, 'scale': 1.5}, {'asset': 'tk_heron', 'atM': 2412, 'side': 'left', 'lat': 9.6, 'r': .3, 'scale': 1.35, 'rot': 25}, {'asset': 'tk_heron', 'atM': 4246, 'side': 'left', 'lat': 8.6, 'r': .3, 'scale': 1.35, 'rot': -30}]
