"""[pittsburgh showcase, second polish, 22 Dec 2026] The buildings and landmarks, the whole lap. apply(S, api) after the area files: S the scene so far, api as theirs (tools/pittsburgh_oakland_scenes.py).
Its things: buildings_kit.py; PPG Place: js/world/toolbox/city/glass-place.js."""
import json, math, os, re

R_ = 6371000 * math.pi / 180


class Way:
    """The lap as a line: a point's metre and distance (+ right), and back."""
    def __init__(s, ROOT):
        s.P = [tuple(map(float, m)) for m in re.findall(r'lat="([-\d.]+)" lon="([-\d.]+)"><ele>([-\d.]+)', open(os.path.join(ROOT, 'routes/parks/pghoakland.gpx')).read())]; s.la0, s.lo0 = [(min(p[i] for p in s.P) + max(p[i] for p in s.P)) / 2 for i in (0, 1)]; s.kx = R_ * math.cos(math.radians(s.la0))
        s.xy = [s.to(p[0], p[1]) for p in s.P]; s.D = [0]
        for a, b in zip(s.xy, s.xy[1:]): s.D.append(s.D[-1] + math.dist(a, b))
    def to(s, la, lo): return ((lo - s.lo0) * s.kx, -(la - s.la0) * R_)
    def ll(s, x, z): return [round(s.la0 - z / R_, 6), round(s.lo0 + x / s.kx, 6)]
    def near(s, x, z):      # → (distance, metre, side −1 left +1 right, the nearest point)
        best = (1e9,)
        for i, (a, b) in enumerate(zip(s.xy, s.xy[1:])):
            dx, dz = b[0] - a[0], b[1] - a[1]; L = dx * dx + dz * dz or 1e-9; t = max(0, min(1, ((x - a[0]) * dx + (z - a[1]) * dz) / L)); q = (a[0] + dx * t, a[1] + dz * t); d = math.dist(q, (x, z))
            if d < best[0]: best = (d, s.D[i] + t * math.sqrt(L), 1 if -(x - a[0]) * dz + (z - a[1]) * dx > 0 else -1, q)
        return best
    def at(s, m, lat=0):
        i = max(0, min(len(s.D) - 2, next((k for k, d in enumerate(s.D) if d > m), len(s.D)) - 1)); a, b = s.xy[i], s.xy[i + 1]; L = s.D[i + 1] - s.D[i] or 1; t = (m - s.D[i]) / L; ux, uz = (b[0] - a[0]) / L, (b[1] - a[1]) / L; return (a[0] + (b[0] - a[0]) * t - uz * lat, a[1] + (b[1] - a[1]) * t + ux * lat)


def ppg(S, W):
    """PPG Place: the map's outlines, drawn back from the road; the low block at the last corner cut short, so that the great tree is seen from Market Street on."""
    H = json.load(open(os.path.join(ROOT, 'tools/sources/pittsburgh-heroes.json')))['buildings']; ring = {b['name']: [W.to(*p) for p in b['ring']] for b in H if b.get('name') and 'PPG' in b['name']}; clear = 10.6
    a = ring['Two PPG Place']; d = [W.near(*p)[0] for p in a]; i = d.index(min(d)); j = (i + 1) % len(a) if d[(i + 1) % len(a)] < 20 else (i - 1) % len(a); i, j = sorted((i, j)); i, j = (i, j) if j - i == 1 else (j, i)      # (its short side at the road: i → j)
    for k, far in ((i, (i - 1) % len(a)), (j, (j + 1) % len(a))): p, q = a[k], a[far]; t = (18.5 - W.near(*p)[0]) / (math.dist(p, q)); a[k] = (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)
    for n, r in ring.items():
        for _ in range(60):
            for i in range(len(r)):
                p, q = r[i], r[(i + 1) % len(r)]; w = min((W.near(p[0] + (q[0] - p[0]) * t / 8, p[1] + (q[1] - p[1]) * t / 8) + (t / 8, p[0] + (q[0] - p[0]) * t / 8, p[1] + (q[1] - p[1]) * t / 8) for t in range(9)), key=lambda v: v[0])
                if w[0] < clear: ex, ez = (w[5] - w[3][0]) / max(.1, w[0]), (w[6] - w[3][1]) / max(.1, w[0]); m = (clear - w[0]) * .6 + .02; r[i] = (p[0] + ex * m * (1 - w[4] * .6), p[1] + ez * m * (1 - w[4] * .6)); r[(i + 1) % len(r)] = (q[0] + ex * m * (.4 + w[4] * .6), q[1] + ez * m * (.4 + w[4] * .6))
    SPEC = {'One PPG Place': dict(h=172, tiers=[[0, .84], [4.5, .92], [9.5, 1]], arcade=7, crown=[6, 26]), 'Two PPG Place': dict(h=25, arcade=6), 'Three PPG Place': dict(h=25, arcade=6), 'Four PPG Place': dict(h=25, arcade=6), 'Five PPG Place': dict(h=25, arcade=6), 'Six PPG Place': dict(h=58, tiers=[[0, .86], [4, 1]], arcade=6), 'PPG Place Wintergarden': dict(h=13, arcade=7)}
    C = S['cityBlocks']; C['glass'] = [{'ring': [W.ll(*p) for p in ring[n]], **q} for n, q in SPEC.items() if n in ring]; C['baked']['skip'].append('ppg-place')
    C.setdefault('areas', []).extend({'pts': [list(p) for p in b['ring']], 'drop': True} for b in H if b.get('name') and 'PPG' in b['name'])
    # what the map has beside them that would stand in the way or in the glass
    for m, lat, r in ((19249, -20, 7),): x, z = W.at(m, lat); C['areas'].append({'pts': [W.ll(x + a * r, z + b * r) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], 'drop': True})
    t = next(q for q in S['street']['items'] if q['asset'] == 'greattree' and q['atM'] < 100); la, lo = W.ll(*W.at(t['atM'], t['lat'] * (-1 if t.get('side') == 'left' else 1))); C['glassTree'] = {'lat': la, 'lon': lo, 'h': 20 * t.get('scale', 1)}


def apply(S, api):
    global ROOT; ROOT = api['ROOT']; W = Way(ROOT); C = S['cityBlocks']; C['seat'] = True; C['fine'] = True
    ppg(S, W)
