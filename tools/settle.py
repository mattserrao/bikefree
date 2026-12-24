#!/usr/bin/env python3
"""Set a scene's placed models on the ground properly, without a photo. [region toolbox, 18 Dec 2026]

    python3 tools/settle.py paine            about 10 s: solves, keeps the moves in tools/sources/settle/paine.json, writes the scene again
    python3 tools/settle.py paine --dry      only counts
    python3 tools/settle.py paine --clear    forgets them

A scene script says WHAT stands near WHICH metre; this finds the exact spot. For every model beside the road (atM, side, lateralM; nothing pinned, at
its own height or hung in the air) it looks along the road (up to 120 m; 8 m in a town), farther out (up to 14 m) and on the other side for ground that
is level under the whole footprint, off the road, clear of map houses and of the models already set; the nearest good spot wins. A piece of a run (a fence,
a hedge, a lamp: more than 60 of one model) never moves: it goes where something stands in it or where the ground is too steep for it.
Walls and fences that stand on a steep edge on purpose: name them in KEEP_RUNS. A spot of which the script is certain: put(…, keep=True) (the mark is taken out of the scene).
The scripts apply the moves themselves (italy_scenes.main), offline; an entry whose metre the script changes is simply no longer moved: run this again.
"""
import glob, json, math, os, re, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); DIR = os.path.join(HERE, 'sources', 'settle')

KEEP_RUNS = re.compile(r'(klipmuur|takegaki|vigna|wingerd|bejuco|helecho|vine|ivy|fern|wehrstein|paracarr|bollard|guard|borne|mojon|reflector|marker|parapet|pretil|snokant|stange|snowpole|brøyte|broyte|marcador|saku|tuft|tussock|briar|scrub|heather|gorse|broom|flax|grass|flower|shrub|bush|ampeli|danbata|maiz|quinua|crop|mur|vegg|wall|toichos|tapia|klip|lamp|rail|lampione|farol|lykt|laterne|lantern|lantaarn|neve|snow|schnee|bank|kerb|block|bale|silver|sword|geroell|scree|rebe|vigne|cabra|goat|sau|sheep|oveja|cerca|hedge|seto|tind|muur|reling|rockkrans|graniet|palmrock|villa)')      # (dry-stone walls on the drop side, bamboo fences, vines: never left out)
CAR = re.compile(r'(auto|coche|car|camper|camioneta|ute|bus|bakkie|taxi|moto|kombi|truck|camion)\d*$')


def keys(place):
    """One name per placed model: what the script wrote, and which of its equals it is."""
    n = {}
    for q in place:
        k = f"{q['asset']}|{q.get('atM')}|{q.get('side')}|{q.get('lateralM')}"; n[k] = n.get(k, 0) + 1; yield k if n[k] == 1 else f'{k}#{n[k]}'


def apply(rid, S):
    """The scene with the kept moves (called by every scene script's main)."""
    f = os.path.join(DIR, f'{rid}.json'); P = S.get('place')
    if not P: return S
    M = {} if os.environ.get('BIKEFREE_RAW') or not os.path.exists(f) else json.load(open(f)); out = []
    for k, q in zip(list(keys(P)), P):
        if not os.environ.get('BIKEFREE_RAW'): q = {a: b for a, b in q.items() if a != 'keep'}
        if k in M:
            if M[k] is None: continue
            q = {**q, 'atM': M[k][0], 'side': M[k][1], 'lateralM': M[k][2]}
        out.append(q)
    S['place'] = out; return S


def outline(sh):
    """Points round a footprint (its corners, the middle, and every 4 m along its sides)."""
    a, b, c, d = sh[:4]; n, k = max(2, int((b - a) / 4)), max(2, int((d - c) / 4)); return [(a + (b - a) * i / n, v) for i in range(n + 1) for v in (c, d)] + [(u, c + (d - c) * j / k) for j in range(k + 1) for u in (a, b)] + [((a + b) / 2, (c + d) / 2)]


def solve(rid):
    import numpy as np
    sys.path.insert(0, os.path.join(HERE, 'polish')); from models import Kit
    tmp = os.path.join(tempfile.mkdtemp(), 'w.json'); subprocess.run(['node', os.path.join(HERE, 'polish', 'world.mjs'), rid, tmp], check=True, capture_output=True, text=True)
    W = json.load(open(tmp)); H = np.fromfile(tmp.replace('.json', '.bin'), np.float32).reshape(W['nz'], W['nx']); R = W['pts']; D = W['dist']; place = json.load(open(os.path.join(ROOT, 'routes', 'scenes', f'{rid}.json')))
    town = [z for z in (place.get('andenes') or {}).get('zones', [])]; fans = [(c['fromM'], c['toM']) for c in (place.get('raceDay') or {}).get('crowd', [])]; place = place['place']; assert len(place) == len(W['PL']), 'the scene and the world differ'
    K = [Kit(os.path.join(ROOT, f)) for f in W['assets'] if os.path.exists(os.path.join(ROOT, f)) and 'positionScale' in open(os.path.join(ROOT, f)).read(400000)]; seen = {}
    def shape(a):
        if a not in seen:
            k = next((k for k in K if a in k.A), None); seen[a] = None
            if k: p, _ = k.load(a, False); low = p[p[:, 1] < p[:, 1].min() + 3]; seen[a] = (float(low[:, 0].min()), float(low[:, 0].max()), float(low[:, 2].min()), float(low[:, 2].max()), float(p[:, 1].max()))
        return seen[a]
    def h(x, z):
        u, v = (x - W['x0']) / W['c'], (z - W['z0']) / W['c']; i, j = int(u), int(v)
        if not (0 <= i < W['nx'] - 1 and 0 <= j < W['nz'] - 1): return math.nan
        a, b = u - i, v - j; return float((H[j, i] * (1 - a) + H[j, i + 1] * a) * (1 - b) + (H[j + 1, i] * (1 - a) + H[j + 1, i + 1] * a) * b)
    import bisect
    def at(m):
        i = max(1, min(len(D) - 1, bisect.bisect_left(D, m))); f = (m - D[i - 1]) / ((D[i] - D[i - 1]) or 1); a, b = R[i - 1], R[i]; c, e = R[max(0, i - 2)], R[min(len(R) - 1, i + 1)]; l = math.hypot(e[0] - c[0], e[1] - c[1]) or 1
        return a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, a[2] + (b[2] - a[2]) * f, (e[0] - c[0]) / l, (e[1] - c[1]) / l
    RP = np.array([p[:2] for p in R]); used = {}
    for q in place: used[q['asset']] = used.get(q['asset'], 0) + 1
    cell = {}; cs = 60
    def add(x, z, r, o): cell.setdefault((int(x // cs), int(z // cs)), []).append((x, z, r, o))
    def close(x, z): i, j = int(x // cs), int(z // cs); return [t for a in (-1, 0, 1) for b in (-1, 0, 1) for t in cell.get((i + a, j + b), [])]
    for b in W['B']: add(b['x'], b['z'], (b.get('r') or 5) * .75, 'map')
    end = D[-1]; todo, runs, moves, n = [], [], {}, {'moved': 0, 'left out': 0, 'no good ground': 0, 'good where it was': 0}; KEY = list(keys(place))
    for i, (q, g) in enumerate(zip(place, W['PL'])):
        sh = shape(q['asset']); s = g.get('scale') or 1
        if not sh or not isinstance(s, (int, float)) or g.get('x') is None: continue
        r = max(sh[1] - sh[0], sh[3] - sh[2]) * s / 2
        if q.get('atM') is None or q.get('yAbs') is not None or q.get('keep') or q.get('overRoad') or (q.get('y') or 0) > 3 or (q.get('y') or 0) < 0 or r > 40: add(g['x'], g['z'], r * .8, i); continue
        (runs if used[q['asset']] > 60 else todo).append((r, i))
    def box(q, g, sh, s, m, sd, lat):
        x, z, y, fx, fz = at(m); x0, z0, y0, gx, gz = at(q['atM']); sg = 1 if sd == 'right' else -1; X, Z = x - fz * lat * sg, z + fx * lat * sg
        t = math.radians(g.get('rot') or 0) + math.atan2(fx, fz) - math.atan2(gx, gz) + (math.pi if sd != q['side'] else 0); c, n_ = math.cos(t), math.sin(t)
        return X, Z, y, [(X + s * (u * c + v * n_), Z + s * (-u * n_ + v * c)) for u, v in outline(sh)]
    def cost(q, g, sh, s, r, m, sd, lat):
        X, Z, y, C = box(q, g, sh, s, m, sd, lat); hs = [h(*c) for c in C]
        if any(v != v for v in hs): return 1e9, X, Z
        near = min(float(np.hypot(RP[:, 0] - a, RP[:, 1] - b).min()) for a, b in C); tilt = max(hs) - min(hs); tol = .25 + .05 * r; v = 0
        if near < 5.2: v += 12 + 6 * (5.2 - near)
        v += max(0, tilt - tol) * (4 if r > 2 else 2.5) + max(0, abs(hs[-1] - y) - 3) * .5
        for a, b, rr, o in close(X, Z):
            d = math.hypot(a - X, b - Z); need = (r + rr) * .8
            if d < need: v += 9 + 3 * (need - d)
        return v, X, Z
    for r, i in sorted(todo, reverse=True):
        if CAR.search(place[i]['asset']) and abs(place[i]['lateralM']) < 11 and any(a - 8 < place[i]['atM'] < b + 8 for a, b in fans): moves[KEY[i]] = None; n['left out'] += 1; continue      # (no car among the fans)
        q, g = place[i], W['PL'][i]; sh, s = shape(q['asset']), g.get('scale') or 1; m0, l0 = q['atM'], q['lateralM']; x, z = at(m0)[:2]; sg = 1 if q['side'] == 'right' else -1
        if math.hypot(x - at(m0)[4] * l0 * sg - g['x'], z + at(m0)[3] * l0 * sg - g['z']) > 4: add(g['x'], g['z'], r * .8, i); continue      # (its spot comes from something else)
        tn = any(a <= m0 <= b for a, b in town); c0, X, Z = cost(q, g, sh, s, r, m0, q['side'], l0); best = (c0, m0, q['side'], l0, X, Z)
        if c0 > .3:
            for dm in ((0, -4, 4, -8, 8) if tn and r < 6.5 else (0, -8, 8, -16, 16, -26, 26, -38, 38, -52, 52) if tn else (0, -10, 10, -20, 20, -35, 35, -50, 50, -70, 70, -95, 95, -120, 120)):
                for dl in ((0, .6, 1.2, 2, 3, 4.5) if tn else (0, 1, 2, 3.5, 5, 7, 10, 14) if r < 14 else (0, 2, 4, 7, 10, 14, 18, 24, 30)):
                    for sd in ((q['side'],) if tn else ('left', 'right')):
                        m, l = m0 + dm, l0 + dl
                        if not 20 < m < end - 8: continue
                        add_ = abs(dm) * .012 + dl * .12 + (1.2 if sd != q['side'] else 0)
                        if add_ >= best[0]: continue
                        v, X, Z = cost(q, g, sh, s, r, m, sd, l)
                        if v + add_ < best[0] - 1e-6: best = (v + add_, round(m, 1), sd, round(l, 2), X, Z)
        if best[0] > 9 and not tn and (used[q['asset']] <= 2 or q.get('pinned')): best = (c0, m0, q['side'], l0, *cost(q, g, sh, s, r, m0, q['side'], l0)[1:])      # (a one-off is a landmark the script means: no better ground, so it stays where it was — QC, 21 Dec: Stelvio had lost the Tibet hut and the fort)
        elif best[0] > 9 and not tn: moves[KEY[i]] = None; n['left out'] += 1; continue
        add(best[4], best[5], r * .8, i)
        if best[1:4] != (m0, q['side'], l0): moves[KEY[i]] = list(best[1:4]); n['moved'] += 1
        else: n['good where it was'] += 1
        if best[0] > 3: n['no good ground'] += 1
    for r, i in runs:      # (a run the script lays along the road edge — snow banks, kerbs, road blocks — stands there on purpose: only one on the asphalt itself is left out; it was 4.6 m, which took Stelvio's snow banks and Snaefell's kerbs, QC 21 Dec)
        q, g = place[i], W['PL'][i]; sh, s = shape(q['asset']), g.get('scale') or 1; X, Z, y, C = box(q, g, sh, s, q['atM'], q['side'], q['lateralM']); hs = [h(*c) for c in C]
        if any(v != v for v in hs) or max(hs) - min(hs) > max(1.0, .3 * r) or min(float(np.hypot(RP[:, 0] - a, RP[:, 1] - b).min()) for a, b in C) < 2.6 or any(math.hypot(a - X, b - Z) < rr + r * .5 for a, b, rr, o in close(X, Z)): moves[KEY[i]] = None; n['left out'] += 1
    return moves, n


def main():
    for rid in [a for a in sys.argv[1:] if not a.startswith('-')]:
        f = os.path.join(DIR, f'{rid}.json'); script = next((p for p in sorted(glob.glob(os.path.join(HERE, '*_scenes.py'))) if re.search(rf"['\"]{rid}['\"]: *\w+", open(p).read().partition('SCENES = {')[2])), None)
        if not script: print(f'{rid}: no scene script'); continue
        run = lambda **e: subprocess.run([sys.executable, script, rid], check=True, capture_output=True, text=True, cwd=ROOT, env={**os.environ, **e})
        if '--clear' in sys.argv: os.path.exists(f) and os.remove(f); run(); continue
        run(BIKEFREE_RAW='1'); M, n = solve(rid)
        if '--dry' not in sys.argv: os.makedirs(DIR, exist_ok=True); open(f, 'w').write('{\n' + ',\n'.join(f'{json.dumps(k)}: {json.dumps(v)}' for k, v in M.items() if not (v is None and KEEP_RUNS.search(k))) + '\n}\n')
        run(); print(f'{rid}: ' + ', '.join(f'{v} {k}' for k, v in n.items()))


if __name__ == '__main__': main()
