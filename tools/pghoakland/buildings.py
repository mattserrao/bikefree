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
    wrong(S, W); hot_metal(S, W, api)


def wrong(S, W):
    """Things that stood where nothing stands."""
    C, B, T = S['cityBlocks'], S['cityBlocks']['baked'], S['street']; box = lambda x0, x1, z0, z1: {'pts': [W.ll(x, z) for x, z in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))], 'drop': True}
    B.setdefault('base', {})['uss-requin'] = .35      # (the model has the river's height in it)
    B.setdefault('move', {})['uss-requin'] = W.ll(-3714.7, -893.8 + 47)      # (off the bank, into the river)
    C['areas'] += [box(-2562, -2488, -1100, -1002), box(-2536, -2512, -1176, -1152)]      # sheds and houses on the river's bank and in it, and round the ballpark
    x, z = W.at(10240, -23.7); C['areas'].append(box(x - 14, x + 14, z - 14, z + 14))      # the dark cottage at the conservatory's gate
    C['areas'] += [box(x - r, x + r, z - r, z + r) for x, z, r in ((2200, -137, 9), (2256, -78, 9), (1295, 470, 5), (1264, 490, 5), (1277, 494, 6), (1264, 502, 5))]      # two dark cottages in the conservatory's garden, one inside the hoops of light; sheds that hung on the slope at 13350
    for m, lat, r, below in ((5727, 3, 9, 243.05), (5737, 3, 9, 243.05), (5747, 3, 9, 243.05)): la, lo = W.ll(*W.at(m, lat)); B.setdefault('cut', {}).setdefault('bridge-birmingham-bridge', []).append({'lat': la, 'lon': lo, 'r': r, 'below': below})      # a pier's head over the road, with no pier under it
    B['skip'].append('andy-warhol-museum')      # (a box with its cellar windows at the kerb: the map's own outline instead)
    T['fences'] = [q for q in T['fences'] if not (q['asset'] == 'stonewall' and (q['side'] == 'left' and 5480 < q['fromM'] < 5540 or q['side'] == 'right' and 3975 < q['fromM'] < 4190))]
    T['items'] += [{'asset': 'spruce2', 'atM': 4543.5, 'side': 'left', 'lat': 11.5, 'r': 2, 'scale': 1.1}, {'asset': 'spruce1', 'atM': 4544.5, 'side': 'left', 'lat': 16, 'r': 1.5}]      # (the church's bare flank)      # (a wall before the houses' doors)
    T['items'] = [q for q in T['items'] if not (q.get('side') == 'right' and 5030 < q['atM'] < 5070 and q['asset'] in ('mural0', 'spruce2', 'parkbench'))]      # (a painted gable through a row of houses)


def hot_metal(S, W, api):
    """The Hot Metal Bridge: the map's one river span again before and behind it, so that the ride is under steel from bank to bank; lamps at the foot of every post."""
    B = S['cityBlocks']['baked']; ele = lambda m: (lambda i: W.P[i][2])(min(range(len(W.D)), key=lambda i: abs(W.D[i] - m))); mid = 13945; a, b = W.at(13900), W.at(13990); L = math.dist(a, b); d = [round((b[0] - a[0]) / L, 4), round((b[1] - a[1]) / L, 4)]; deck = ele(mid) - 1.7; span = 112.4
    k0 = (13889 - 13826) / span
    B['repeat'] = {'bridge-hot-metal-bridge': [{'dir': d, 'by': span, 'dy': round(ele(mid + span) - ele(mid), 2), 'deck': round(deck, 2)}, {'dir': d, 'by': round(-span / 2 - 63 / 2, 2), 'along': round(k0, 3), 'up': .72, 'dy': round(ele(13857) - ele(mid), 2), 'deck': round(deck, 2)}]}
    B.setdefault('uplit', {})['bridge-hot-metal-bridge'] = {'y0': round(deck + 1.2, 1), 'fadeM': 12, 'color': '#ff8a35', 'top': '#6a2c22', 'k': .2, 'least': .018, 'pools': 9, 'dir': d}
    river(S); light(S, W); sights(S, W)


def river(S):
    R = S['cityBlocks']['riverLights']; R.update(box=[40.4530, -80.0230, 40.4235, -79.9470], cellM=7, soft=True, ice=.85, dim={'pnc-park': .16, 'acrisure-stadium': .3})      # (as far up the Monongahela as is seen from the Hot Metal Bridge)


def light(S, W):
    B = S['cityBlocks']['baked']; B.setdefault('lamps', {})['pnc-park'] = {'least': 8, 'k': .55}
    i = min(range(len(W.D)), key=lambda i: abs(W.D[i] - 3298)); B['uplit']['u-s-steel-tower'] = {'y0': round(W.P[i][2] - 1, 1), 'fadeM': 46, 'color': '#ffab6a', 'top': '#5a3428', 'k': .22}      # rust-brown steel, lit from the plaza


def sights(S, W):
    T = S['street']; T.setdefault('kits', []).append('models/pittsburgh/buildings.json'); put = lambda asset, x, z, yaw, y, m, **o: T['items'].append({'asset': asset, 'atM': m, 'side': 'left', 'lat': 0, 'r': .1, 'xz': [round(x, 2), round(z, 2)], 'yaw': yaw, 'y': y, **o})
    # Liberty Avenue ends at the railway station: rotunda and clock straight ahead
    o, u = W.at(2990), (.9427, -.3335); P = lambda a, l: (o[0] + u[0] * a - u[1] * l, o[1] + u[1] * a + u[0] * l); st = P(97, 13); put('bk_station', *st, 109.5, 226.3, 3010); S['cityBlocks']['areas'].append({'pts': [W.ll(*P(a, l)) for a, l in ((80, -30), (80, 60), (150, 60), (150, -30))], 'drop': True})      # (beside the street that runs on: road.py)
    for a, l in ((42, -24), (42, 17)): x, z = P(a, l); T['items'].append({'asset': 'dt_cone', 'atM': 3010, 'side': 'left', 'lat': 0, 'r': .1, 'xz': [round(x, 2), round(z, 2)], 'yaw': 0, 'scale': .8})
    # the Monongahela Incline: its own model in the place of the baked one, the slope before it cleared
    a, b = (-2571.1, 510.1), (-2651.2, 629.6); S['cityBlocks']['baked']['skip'].append('monongahela-incline'); put('bk_incline', *a, -33.8, 225.1, 17980)
    d = ((b[0] - a[0]) / 143.9, (b[1] - a[1]) / 143.9); n = (-d[1], d[0]); Q = lambda t, l: W.ll(a[0] + d[0] * t + n[0] * l, a[1] + d[1] * t + n[1] * l); clear = [[Q(-22, -17), Q(165, -15), Q(165, 15), Q(-22, 17)], [W.ll(*W.at(17800, -4)), W.ll(*W.at(18060, -4)), Q(-6, 16), Q(75, 15), Q(75, -15), Q(-6, -16)]]
    S['cityBlocks']['areas'] += [{'pts': [W.ll(x + i * 9, z + j * 9) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))], 'drop': True} for x, z in ((-2527, 594.3), (-2661.7, 634.4), (-2573, 507.2), (-2496.5, 514.4))]; S['cityBlocks']['baked']['skip'].append('station-square')      # (what hid its foot from the road)
    for q in S['treeRows']: q['clear'] = clear
    for q in T['movers']:
        if q.get('asset') == 'incline2': q.update(scale=1.6, upM=3.2, trackM=2.8, waitS=8)
