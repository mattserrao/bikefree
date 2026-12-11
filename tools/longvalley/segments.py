#!/usr/bin/env python3
"""Long Valley's timed segments (routes/cities/longvalley-segments.json, format "bikefree-segments-1"; 11 Dec 2026, owner:
"timed segments — KOMs and sprints"): every named climb that has km bornes (placements/country.py CLIMBS), each climbed
from its lower end, plus a few short flat sprints (the straightest, flattest window of a given length on a flat road).

Each segment: its line (lat/lon every ~10 m, authoritative for the detection at ride time: js/segments.js), its start and end,
its length, climbing and average gradient (from the graph's heights, the road the rider actually rides), and the graph edges
it runs over ({edge, dir, fromM, toM}: informational — edge ids change with a rebuild, the line doesn't).

A build step of tools/build_map.mjs longvalley (tools/city/longvalley.json buildSteps, after the graph, before heroes.py:
tools/longvalley/placements/segment_arches.py puts the start / finish arches from the same definitions).

    python3 tools/longvalley/segments.py [--check]
"""
import json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import layout as LY

LAT0, LON0 = LY.ORIGIN
KY = 110540.0
KX = 111320.0 * math.cos(math.radians(LAT0))
MAP = 'longvalley'
STEP = 10.0          # the line's spacing (m)
MATCH_M = 25.0       # a line point further than this from every graph edge is "unmatched" (a QC warning)

# the climbs with km bornes (placements/country.py CLIMBS: the same names, the bornes' titles as the KOM's subtitle)
CLIMBS = {'Route de la Forêt': 'Côte de la Forêt', 'Le Mur': 'Le Mur', 'Route des Vignes': 'Côte des Vignes',
          'Route de la Brume': 'Côte de la Brume', 'Combe de Fer': 'Combe de Fer', 'Montée du Haut-Col': 'Col du Haut-Col',
          'Montée du Pic': 'Pic des Brumes', 'Montée du Cratère': 'Cratère de Braise', 'Chemin du Moulin': 'Côte du Moulin'}
# the sprints: (road, the sprint's name, its length in m) — the straightest, flattest window of that length on the road
SPRINTS = [('Pavé des Moulins', 'Pavé des Moulins', 500), ('Quai des Lanternes', 'Quai des Lanternes', 600),
           ('Boucle de la Lande (ouest)', 'Boucle de la Lande', 800), ('Boulevard de la Brume', 'Boulevard de la Brume', 400)]


def ll(x, y): return [round(LAT0 + y / KY, 6), round(LON0 + x / KX, 6)]
def xy(lat, lon): return ((lon - LON0) * KX, (lat - LAT0) * KY)


def slug(name):
    import unicodedata
    s = unicodedata.normalize('NFKD', name).encode('ascii', 'ignore').decode().lower()
    return '-'.join(''.join(c if c.isalnum() else ' ' for c in s).split())


def road(name):
    r = [r_ for r_ in LY.ROADS if r_[0] == name][0]
    _, _, _, P, _, s = LY.sample_road(r)
    return P, s


def resample(P, s, a=0.0, b=None, step=STEP):
    """Points every `step` m along P (arc lengths s) from a to b."""
    b = s[-1] if b is None else b
    n = max(1, int(round((b - a) / step)))
    out, k = [], 0
    for j in range(n + 1):
        d = a + (b - a) * j / n
        while k + 1 < len(s) - 1 and s[k + 1] < d: k += 1
        f = 0 if s[k + 1] == s[k] else max(0.0, min(1.0, (d - s[k]) / (s[k + 1] - s[k])))
        out.append(tuple(P[k][i] + (P[k + 1][i] - P[k][i]) * f for i in range(3)))
    return out


# ---- the graph (routes/cities/longvalley.json: delta-coded lat / lon / ele)
def load_graph():
    path = os.path.join(ROOT, 'routes', 'cities', f'{MAP}.json')
    if not os.path.exists(path): return None
    g = json.load(open(path))
    kl, ke = g.get('unit', {}).get('latlon', 1e-6), g.get('unit', {}).get('ele', 0.1)
    edges = []
    for e in g['edges']:
        acc = [0, 0, 0]; pts = []
        for a, b, c in zip(e['lat'], e['lon'], e['ele']):
            acc[0] += a; acc[1] += b; acc[2] += c
            x, y = xy(acc[0] * kl, acc[1] * kl); pts.append((x, y, acc[2] * ke))
        edges.append({'id': e['id'], 'name': e.get('name'), 'pts': pts})
    # a coarse grid over the samples, for the nearest-sample lookups
    grid = {}
    for e in edges:
        for i, (x, y, _) in enumerate(e['pts']): grid.setdefault((int(x // 50), int(y // 50)), []).append((e, i))
    return {'edges': edges, 'grid': grid}


def nearest(G, x, y):
    best, bd = None, 1e18
    gx, gy = int(x // 50), int(y // 50)
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            for e, i in G['grid'].get((gx + dx, gy + dy), ()):
                px, py, _ = e['pts'][i]; d = (px - x) ** 2 + (py - y) ** 2
                if d < bd: bd, best = d, (e, i)
    return best, math.sqrt(bd)


def snap(e, i, x, y):
    """(x, y) onto the edge's line near its sample i: (x, y, z, metres along the edge)."""
    P, best = e['pts'], None
    for j in (i - 1, i):
        if j < 0 or j + 1 >= len(P): continue
        (ax, ay, az), (bx, by, bz) = P[j], P[j + 1]
        dx, dy = bx - ax, by - ay; l2 = dx * dx + dy * dy or 1
        t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / l2))
        qx, qy = ax + dx * t, ay + dy * t; d = math.hypot(x - qx, y - qy)
        if best is None or d < best[0]: best = (d, qx, qy, az + (bz - az) * t, (j + t) * STEP)
    if best is None: x0, y0, z0 = P[i]; return x0, y0, z0, i * STEP
    return best[1:]


def edge_path(G, line):
    """The line put onto the graph's roads (the road the rider rides: within MATCH_M, else left as drawn), its heights
    there, and the graph edges under it, in order: [{edge, dir, fromM, toM}] (metres along the edge from its own start)."""
    runs, worst, ele, out = [], 0.0, [], []
    for x, y, z in line:
        hit, d = nearest(G, x, y)
        worst = max(worst, d)
        if not hit or d > MATCH_M: ele.append(z); out.append((x, y, z)); continue
        e, i = hit
        sx, sy, sz, m = snap(e, i, x, y)
        ele.append(sz); out.append((sx, sy, sz))
        m = round(m)
        if runs and runs[-1]['edge'] == e['id']: runs[-1]['toM'] = m
        else: runs.append({'edge': e['id'], 'fromM': m, 'toM': m})
    runs = [r for r in runs if r['fromM'] != r['toM'] or len(runs) == 1]   # (a junction's shared sample: no run of its own)
    runs = [{'edge': r['edge'], 'dir': '+' if r['toM'] >= r['fromM'] else '-', 'fromM': r['fromM'], 'toM': r['toM']} for r in runs]
    return runs, worst, ele, out


def stats(line, ele):
    L = sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(line, line[1:]))
    gain = sum(max(0.0, b - a) for a, b in zip(ele, ele[1:]))
    # (steepest 200 m)
    w = int(200 / STEP); mx = 0.0
    for i in range(0, max(1, len(ele) - w)): mx = max(mx, (ele[min(len(ele) - 1, i + w)] - ele[i]) / (min(len(ele) - 1, i + w) - i or 1) / STEP * 100)
    return round(L), round(gain), round((ele[-1] - ele[0]) / L * 100, 1) if L else 0.0, round(mx, 1)


def straight_window(P, s, length):
    """The window [a, a + length] of the road that's flattest and straightest: (a, score)."""
    best = None
    a = 0.0
    while a + length <= s[-1] - 20:
        pts = resample(P, s, a, a + length, 20)
        hd = [math.atan2(q[1] - p[1], q[0] - p[0]) for p, q in zip(pts, pts[1:])]
        turn = max(abs((h - hd[0] + math.pi) % (2 * math.pi) - math.pi) for h in hd)
        g = max(abs(q[2] - p[2]) / 20 * 100 for p, q in zip(pts, pts[1:]))
        score = turn * 30 + g + abs(pts[-1][2] - pts[0][2]) / length * 100 * 3
        if best is None or score < best[1]: best = (a, score)
        a += 20
    return best


def build():
    G = load_graph()
    out = []

    def add(kind, name, sub, line):
        runs, worst, ele, line = edge_path(G, line) if G else ([], 0.0, [p[2] for p in line], line)
        if runs and worst <= MATCH_M:
            # the line itself from the graph's edges, sample by sample: exactly the road ridden (its length, its heights)
            byid = {e['id']: e for e in G['edges']}
            pts = []
            for r in runs:
                P = byid[r['edge']]['pts']; a, b = int(round(r['fromM'] / STEP)), int(round(r['toM'] / STEP))
                idx = range(a, b + 1) if b >= a else range(a, b - 1, -1)
                seg_pts = [P[i] for i in idx if 0 <= i < len(P)]
                if pts and seg_pts and math.dist(pts[-1][:2], seg_pts[0][:2]) < 1: seg_pts = seg_pts[1:]
                pts += seg_pts
            if len(pts) >= 4: line, ele = pts, [q[2] for q in pts]
        ridden = sum(abs(r['toM'] - r['fromM']) for r in runs) if runs and worst <= MATCH_M else None
        L, gain, avg, mx = stats(line, ele)
        if ridden:   # (the length as the ride counts it: the graph's metres along its edges — a little more than the line's own)
            L = round(ridden); avg = round((ele[-1] - ele[0]) / L * 100, 1)
        seg = {'id': f'{MAP}-{kind}-{slug(name)}', 'name': name, 'sub': sub, 'kind': kind, 'map': MAP,
               'start': ll(*line[0][:2]), 'end': ll(*line[-1][:2]), 'lengthM': L, 'gainM': gain, 'avgGradePct': avg, 'maxGradePct': mx,
               'eleStart': round(ele[0], 1), 'eleEnd': round(ele[-1], 1),
               'edges': runs, 'path': [ll(x, y) for x, y, _ in line]}
        seg['_worst'] = worst
        if worst > MATCH_M: print(f'  ! {name}: the line strays {worst:.0f} m from the graph', file=sys.stderr)
        out.append(seg)

    for nm, sub in CLIMBS.items():
        try: P, s = road(nm)
        except IndexError: print(f'  ! no road {nm}', file=sys.stderr); continue
        if P[0][2] > P[-1][2]: P = P[::-1]; s = [s[-1] - v for v in s[::-1]]
        add('climb', nm, sub, resample(P, s))
    for nm, title, length in SPRINTS:   # (its subtitle: "Sprint")
        try: P, s = road(nm)
        except IndexError: print(f'  ! no road {nm}', file=sys.stderr); continue
        w = straight_window(P, s, length)
        if not w: continue
        add('sprint', title, 'Sprint', resample(P, s, w[0], w[0] + length))
    return {'format': 'bikefree-segments-1', 'map': MAP, 'note': 'Generated by tools/longvalley/segments.py. Do not edit.', 'segments': out}


def main():
    doc = build()
    worst = {sg['id']: sg.pop('_worst', 0) for sg in doc['segments']}
    path = os.path.join(ROOT, 'routes', 'cities', f'{MAP}-segments.json')
    text = json.dumps(doc, separators=(',', ':'), ensure_ascii=False) + '\n'
    if '--check' in sys.argv:
        same = os.path.exists(path) and open(path, encoding='utf-8').read() == text
        print('  segments up to date' if same else '  segments out of date: run python3 tools/longvalley/segments.py'); sys.exit(0 if same else 1)
    open(path, 'w', encoding='utf-8').write(text)
    for sg in doc['segments']:
        print(f"  {sg['kind']:6} {sg['name']:28} {sg['lengthM'] / 1000:5.2f} km  {sg['avgGradePct']:5.1f} %  +{sg['gainM']} m  ({len(sg['edges'])} edge runs, ≤ {worst[sg['id']]:.1f} m off the graph)")
    print(f"  wrote routes/cities/{MAP}-segments.json: {len(doc['segments'])} segments")


if __name__ == '__main__':
    main()
