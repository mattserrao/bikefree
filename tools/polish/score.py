#!/usr/bin/env python3
"""The route scorecard, the part that needs no pictures: what is along every country route, against Côte des Brumes (the
owner's quality bar, 17 Dec 2026). Writes tools/polish/data/score.json, and the photo spots to tools/polish/spots.json.

  python3 tools/polish/score.py                 every route
  python3 tools/polish/score.py dades siena     just these (printed; nothing written)
  python3 tools/polish/score.py --new-spots     also pick the photo spots again (they stay put otherwise, so that a
                                                photo after a polish pass shows the same place as the one before)

Measures, each from a 50 m step along the ride and what stands within 150 m of it:
  full       share of the ride with something to see; `longest`: its longest empty stretch (m)
  fresh      share of the ride where something not seen in the last 3 km turned up within the last 600 m
  landmarks  one-off sights per 10 km; `landmarkGap`: the longest stretch between two (m)
  textured   of the buildings near the road, by the size of their faces, the share drawn with a surface texture (not flat colour)
  looks      different kinds of building
  life       share of the ride with people, animals, boats… (the race-day crowd left out)
  moving     share of the ride with something that moves or grazes (herds, boats, trains, visitors). Its target is set by hand
             (MOVING): Côte des Brumes' own moving things are partly in its code, where this can't count them
A measure's score is its value against the median of Côte des Brumes' rides: 100 = as good as Côte des Brumes (and no more).
These say how much there is, not whether it is beautiful: photo_stats.py and the owner's ratings judge the look.
"""
import json, os, sys
import numpy as np
from scipy.spatial import cKDTree
import things as W

R, HERE = W.R, W.HERE
STEP, NEAR, MEMORY, FRESH = 50, 150, 3000, 600
KEYS = ('full', 'fresh', 'landmarks', 'textured', 'looks', 'life', 'moving')
MOVING = .15


CROWD = ('crowd', 'lv_crowd:left', 'lv_crowd:right', 'lv_crowd:center', 'lv_kerbrume:crowds')
size = lambda b: b[4] if len(b) > 4 else W.HOUSE


def gaps(mask, tgt):
    """[(start m, length m)] of the stretches where mask is False."""
    out, k = [], 0
    while k < len(mask):
        if mask[k]: k += 1; continue
        j = k
        while j + 1 < len(mask) and not mask[j + 1]: j += 1
        out.append((float(tgt[k]), float(tgt[j] - tgt[k] + STEP))); k = j + 1
    return out


def measure(x, y, dist, th):
    tgt = np.arange(0, dist[-1], STEP); px, py = np.interp(tgt, dist, x), np.interp(tgt, dist, y)
    if not th: th = [(1e9, 1e9, '-', 'F')]
    P = np.array([(a, b) for a, b, *_ in th]); near = cKDTree(P).query_ball_point(np.c_[px, py], NEAR)
    kinds = [{th[i][2] for i in n} for n in near]
    has = lambda f: np.array([any(f in th[i][3] for i in n) for n in near])
    seen = np.array([any('F' not in th[i][3] for i in n) for n in near])
    # something new: a kind not in sight at any step of the 3 km before
    last, events = {}, []
    for k, ks in enumerate(kinds):
        if any(tgt[k] - last.get(q, -1e9) > MEMORY for q in ks): events.append(tgt[k])
        for q in ks: last[q] = tgt[k]
    ev = np.array(events or [-1e9]); i = np.searchsorted(ev, tgt, 'right') - 1
    fresh = np.where(i >= 0, tgt - ev[np.maximum(i, 0)], 1e9) <= FRESH
    L = has('L'); lg = gaps(L, tgt); ng = len([1 for k in range(len(L)) if L[k] and (k == 0 or not L[k - 1])])
    eg = gaps(seen, tgt); sg = gaps(fresh, tgt)
    idx = {i for n in near for i in n}; B = [th[i] for i in idx if 'B' in th[i][3]]
    km = dist[-1] / 1000
    top = {}
    for i in idx:
        if not {'F', 'B'} & set(th[i][3]) and th[i][2] != 'crowd': top[th[i][2]] = top.get(th[i][2], 0) + 1
    return dict(km=round(km, 1), full=float(seen.mean()), longest=max([g[1] for g in eg], default=0), fresh=float(fresh.mean()), stale=max([g[1] for g in sg], default=0),
                landmarks=ng / km * 10, landmarkGap=max([g[1] for g in lg], default=0), buildings=len(B), textured=(sum(size(b) for b in B if 'T' in b[3]) / sum(map(size, B))) if B else None,
                looks=len({b[2] for b in B}), life=float(np.array([any('A' in th[i][3] and th[i][2] not in CROWD for i in n) for n in near]).mean()), moving=float(has('M').mean()),
                emptyAt=[g for g in sorted(eg, key=lambda g: -g[1]) if g[1] >= 800][:3], staleAt=[g for g in sorted(sg, key=lambda g: -g[1]) if g[1] >= 800][:3],
                landmarkAt=[float(tgt[k]) for k in range(len(L)) if L[k] and (k == 0 or not L[k - 1])])


def scored(m, target):
    s = {k: None if m[k] is None else round(min(100, 100 * m[k] / target[k])) if target[k] else 100 for k in KEYS}
    have = [v for v in s.values() if v is not None]
    return s, round(sum(have) / len(have))


def pick_spots(m, total, n=9):
    """The photo spots (m) of a route: the start, the finish, the emptiest and the stalest stretch's middle, sights a little
    before they are reached, then the widest gaps between spots until there are n. Each { atM, why }."""
    S = [(60, 'start'), (max(60, total - 180), 'finish')]
    free = lambda s: 60 <= s <= total - 100 and all(abs(s - a) > max(250, total / 40) for a, _ in S)
    for lst, why in ((m['emptyAt'], 'emptiest stretch'), (m['staleAt'], 'longest without anything new')):
        for a, l in lst[:1]:
            if free(a + l / 2): S.append((a + l / 2, why))
    for a in [m['landmarkAt'][i] for i in np.linspace(0, len(m['landmarkAt']) - 1, 3).round().astype(int)] if m['landmarkAt'] else []:
        if free(a + 70): S.append((a + 70, 'a sight'))
    while len(S) < n:
        q = sorted(a for a, _ in S); w, a = max((q[i + 1] - q[i], q[i]) for i in range(len(q) - 1))
        S.append((a + w / 2, 'between'))
    return [{'atM': round(a / 10) * 10, 'why': w} for a, w in sorted(S)]


def main():
    ids = [a for a in sys.argv[1:] if not a.startswith('-')]; redo = '--new-spots' in sys.argv
    th, rides = W.brumes(); B = []
    for p, x, y, d in rides: B.append(dict(id=p['id'], name=p['name'], **measure(x, y, d, th)))
    target = {k: float(np.median([b[k] for b in B if b[k] is not None])) for k in KEYS}
    target['looks'], target['moving'] = max(target['looks'], 6), MOVING
    print('target (the median of Côte des Brumes’ rides):', {k: round(v, 2) for k, v in target.items()})
    rows = []
    for r in W.catalog_routes():
        if r.get('cuts'): continue      # (a highlights route is drawn in its long lap's world: that one is scored)
        if ids and r['id'] not in ids: continue
        scene, x, y, d, t = W.route_things(r['id']); m = measure(x, y, d, t); s, total = scored(m, target)
        rows.append(dict(id=r['id'], name=r['name'], place=scene.get('region') or r.get('park', ''), kits=scene.get('kits', []), score=s, data=total, **m))
    rows.sort(key=lambda r: r['data'])
    print(f"{'route':16}{'all':>5}" + ''.join(f'{k:>11}' for k in KEYS) + '   empty km  same km')
    for r in rows: print(f"{r['id']:16}{r['data']:5}" + ''.join(f"{'–' if r['score'][k] is None else r['score'][k]:>11}" for k in KEYS) + f"{r['longest'] / 1000:9.1f}{r['stale'] / 1000:9.1f}")
    if ids: return
    for b in B: b['score'], b['data'] = scored(b, target)
    os.makedirs(os.path.join(HERE, 'data'), exist_ok=True)
    json.dump(dict(target=target, brumes=B, routes=rows), open(os.path.join(HERE, 'data/score.json'), 'w'), indent=1, ensure_ascii=False)
    sp = os.path.join(HERE, 'spots.json'); S = json.load(open(sp)) if os.path.exists(sp) and not redo else {}
    for r in rows: S.setdefault(r['id'], pick_spots(r, r['km'] * 1000))
    json.dump(dict(sorted(S.items())), open(sp, 'w'), indent=0, ensure_ascii=False)
    print(f"{len(rows)} routes, {sum(map(len, S.values()))} photo spots")


if __name__ == '__main__': main()
