#!/usr/bin/env python3
"""Out West — the range country's set pieces along the long empty roads (11 Dec 2026; the map review: 10 of 11 rides
65–100 % empty, Johnson Canyon's 11.8 km gap). Writes the 'ow_country' landmark into routes/cities/outwest-heroes.json
(replacing any earlier one) and the kits it needs; built by js/world/toolbox/landmarks/outwest-country.js from the
Blender kit models/outwest/country*.json (tools/blender/outwest/country.py).

    python3 tools/outwest/country.py           (a build step once the rides are laid out: "afterRoutes" in tools/city/outwest.json)
    python3 tools/qc_emptiness.py --map outwest

How: every ride (and then every way outside Kanab) is walked in 25 m steps against everything already there (the
houses, the heroes, the bridges and the pieces placed so far); where a stretch has gone EMPTY_RUN_M with nothing within
150 m, a SITE is set ~130 m further on — a few kit pieces that belong together, chosen by where it is:
  highway (US 89)    ranch gates with their mailboxes and fence, stock windmills, hay bales near town, wrecks
  country roads      the same, line shacks, the odd trailer
  BLM tracks, trails stock tanks and windmills with corrals, line shacks, wrecks, mine headframes on the northern
                     benches, petroglyph boulders, hogans on the east side
  the dunes          petroglyph boulders and wrecks only (open sand)
and, not as fill (fill: false — the emptiness measure doesn't count them): fence runs round the sites, a BLM kiosk and a
cattle guard where each BLM track leaves a paved road (an OPEN RANGE sign facing the riders coming off the pavement),
green mileposts each mile along US 89 (both directions) and the welcome signs where the highways come into Kanab.

Each item is anchored to a road (two candidate spots: the given side and the mirror, the road point it faces); the
builder takes the first that's dry, clear of the ways and not too steep (heights at run time). Deterministic.
"""
import json, math, os, sys
import numpy as np
from scipy.spatial import cKDTree

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import qc_emptiness as QE
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ground import Ground

MAP = 'outwest'
NEAR_M, STEP_M, EMPTY_RUN_M, AHEAD_M = 150, 25, 440, 140
TOWN_R = 1700   # (Kanab's own streets: no sites inside, the houses are there)
KITS = ['models/outwest/country.json', 'models/outwest/country-sites.json', 'models/outwest/country-props.json']
RANCHES = ['BAR 7 RANCH', 'VERMILION CATTLE CO', 'CANE BEDS RANCH', 'TWO MILE RANCH', 'CROSS T RANCH', 'JOHNSON CANYON RANCH',
           'LAZY H RANCH', 'SKUTUMPAH LIVESTOCK', 'CIRCLE C RANCH', 'MOCCASIN SPRINGS', 'ROCKING R RANCH', 'BUCKSKIN RANCH',
           'DIAMOND J RANCH', 'WHITE CLIFFS RANCH', 'ELEPHANT BUTTE RANCH', 'KANAB CREEK RANCH']
# the pieces' footprints (half the bounding box's diagonal, m) for the builder's slope rule (outwest-country.js placeItem):
# a spot is kept if the ground's rise across the footprint is at most max(2 m, r / 4) for a building, max(3 m, r / 2) else
R_OF = {'ow_windmill': 5.5, 'ow_corral': 12., 'ow_stocktank': 5., 'ow_lineshack': 6., 'ow_wreck': 3.5, 'ow_trailer': 3.5,
        'ow_petroglyph': 4., 'ow_hogan': 8., 'ow_headframe': 10., 'ow_ranchgate': 7., 'ow_bales': 3.5, 'ow_kiosk': 4.5}
import re
DUNE_ROADS = re.compile(r'^(Coral Pink Sand Dunes Road|Ford Road|Dune Access Road|BLM 3[23][A-Z]?)$')
MP_TOWN = 64   # (US 89's milepost at Kanab: the numbers count up north toward Mount Carmel, down east toward Page)


def h(n):
    x = math.sin(n * 127.1 + 311.7) * 43758.5453
    return x - math.floor(x)


class Map:
    def __init__(self):
        self.G = json.load(open(os.path.join(ROOT, f'routes/cities/{MAP}.json')))
        self.cfg = json.load(open(os.path.join(ROOT, f'tools/city/{MAP}.json')))
        G = self.G
        self.lat0, self.lon0 = G['origin']['lat'], G['origin']['lon']
        self.kx, self.ky = 111320 * math.cos(math.radians(self.lat0)), 110540
        kl = G['unit']['latlon']
        self.E = {}
        for e in G['edges']:
            la, lo = np.cumsum(e['lat']) * kl, np.cumsum(e['lon']) * kl
            x, y = (lo - self.lon0) * self.kx, (la - self.lat0) * self.ky
            self.E[e['id']] = dict(e=e, x=x, y=y, name=e['name'] or '', kind=e['kind'])
        H = json.load(open(os.path.join(ROOT, G['heroes'])))
        tc = H.get('villages', [{}])[0].get('center') or [G['start']['lat'], G['start']['lon']]
        self.town = self.xy(*tc)
        R = np.concatenate([np.c_[d['x'], d['y']] for d in self.E.values()])
        self.roads = cKDTree(R)
        self.surf = json.load(open(os.path.join(ROOT, G['cityData'])))['edges']

    def xy(self, lat, lon):
        return ((lon - self.lon0) * self.kx, (lat - self.lat0) * self.ky)

    def ll(self, x, y):
        return [round(self.lat0 + y / self.ky, 7), round(self.lon0 + x / self.kx, 7)]

    def unpaved(self, eid):
        s = self.surf.get(eid, {}).get('s')
        return bool(s) and sum(b - a + 1 for a, b, c in s if c in (5, 6)) > sum(b - a + 1 for a, b, c in s) / 2

    def zone(self, x, y, d):
        if DUNE_ROADS.match(d['name']): return 'dunes'   # (the dune tracks: tools/outwest/landforms.py's field)
        if d['kind'] == 'primary': return 'highway'
        if d['kind'] in ('path', 'track') or d['name'].startswith('BLM') or self.unpaved(d['e']['id']): return 'range'
        return 'country'


def walk(M, things):
    """The rides' paths, then every way outside town: (x, y, tx, ty, edge record) every STEP_M."""
    paths = []
    for p in M.G.get('presets', []):
        seq = []
        for s in p['path']:
            d = M.E[s[:-1]]; x, y = d['x'], d['y']
            if s[-1] == '-': x, y = x[::-1], y[::-1]
            seq.append((x, y, d))
        paths.append(seq)
    for eid in sorted(M.E, key=lambda k: int(k[1:])): paths.append([(M.E[eid]['x'], M.E[eid]['y'], M.E[eid])])
    for seq in paths:
        out = []
        for x, y, d in seq:
            seg = np.hypot(np.diff(x), np.diff(y)); s = np.r_[0, np.cumsum(seg)]
            for t in np.arange(0, s[-1], STEP_M):
                i = min(len(x) - 2, max(0, np.searchsorted(s, t) - 1)); f = (t - s[i]) / (seg[i] or 1)
                px, py = x[i] + (x[i + 1] - x[i]) * f, y[i] + (y[i + 1] - y[i]) * f
                L = seg[i] or 1
                out.append((px, py, (x[i + 1] - x[i]) / L, (y[i + 1] - y[i]) / L, d))
        yield out


def placements():
    M = Map()
    GR = Ground()
    gnd = lambda x, y: float(GR.at(M.lat0 + y / M.ky, M.lon0 + x / M.kx))
    cfg = QE.config(MAP)
    _, _, _, T0, _ = QE.load(MAP, cfg, skip_models=('ow_country', 'ow_landforms'))
    pts = [tuple(p) for p in T0.data]
    items, cross, signs = [], [], []
    placed = []   # (x, y) of fill pieces placed so far

    def tree():
        return cKDTree(np.array(pts + placed)) if placed else T0

    def rise(a, q, s=1.):
        r = R_OF.get(a, 3.) * s
        hs = [gnd(q[0] + r * math.cos(k * .785), q[1] + r * math.sin(k * .785)) for k in range(8)] + [gnd(*q)]
        return max(hs) - min(hs), r

    def flat_ok(a, q, reach, s=1.):
        rs, r = rise(a, q, s)
        return rs <= max(2. if reach == 'bldg' else 3., r * (.25 if reach == 'bldg' else .5)) and M.roads.query(q)[0] > r * .8 + 5

    def put(a, x, y, tx, ty, off, side, reach='bldg', s=1., shift=0., face=True, fill=True, yaw=None, extra=None):
        nx, ny = ty, -tx   # (right of travel)
        px, py = x + tx * shift, y + ty * shift
        c1 = (px + nx * off * side, py + ny * off * side); c2 = (px - nx * off * side, py - ny * off * side)
        if fill and a in R_OF and not flat_ok(a, c1, reach, s):
            # (too steep or on a way there: the other side, then a little further along either way, as the builder would)
            for sh, sd2 in ((0, -1), (35, 1), (-35, 1), (35, -1), (-35, -1), (70, 1), (-70, 1)):
                qx, qy = px + tx * sh, py + ty * sh
                q = (qx + nx * off * side * sd2, qy + ny * off * side * sd2)
                if flat_ok(a, q, reach, s):
                    px, py = qx, qy; c1 = q; c2 = (qx - nx * off * side * sd2, qy - ny * off * side * sd2); break
            else:
                return None   # (nowhere flat enough near: no piece — the stretch stays open, and the walk tries again further on)
        it = {'a': a, 'p': [M.ll(*c1), M.ll(*c2)], 'f': M.ll(px, py) if face else None, 'reach': reach, 's': round(s, 3),
              'yaw': None if face else (round(h(len(items) * 3.7) * 6.283, 3) if yaw is None else yaw)}
        if not fill: it['fill'] = False
        if extra: it.update(extra)
        items.append(it)
        if fill: placed.append(c1)
        return c1

    def side_for(x, y, tx, ty, off):
        """The side of the road with no other way near the spot (the given one first, by hash)."""
        nx, ny = ty, -tx
        sides = (1, -1) if h(x * .013 + y * .007) < .5 else (-1, 1)
        for sd in sides:
            q = (x + nx * off * sd, y + ny * off * sd)
            if M.roads.query(q)[0] > off * .6 and math.hypot(q[0] - M.town[0], q[1] - M.town[1]) > TOWN_R: return sd
        return sides[0]

    def fence_run(x, y, tx, ty, sd, n=4, off=13.):
        for k in range(n):
            put('ow_fence', x, y, tx, ty, off, sd, 'prop', shift=(k - n / 2 + .5) * 24, face=False, fill=False, yaw=round(math.atan2(ty, tx), 4))

    ranch_k, site_k = [0], [0]
    east = M.xy(37.04, -112.46)[0]   # (the east side: the hogans)
    north = M.xy(37.12, -112.6)[1]   # (the northern benches above the canyon: the old mine)

    def site(x, y, tx, ty, d):
        zone = M.zone(x, y, d)
        k = site_k[0]; site_k[0] += 1
        hk = h(k * 1.31 + x * .001)
        if zone == 'dunes':
            sd = side_for(x, y, tx, ty, 30)
            if hk < .55: put('ow_petroglyph', x, y, tx, ty, 26 + 20 * h(k), sd, 'bldg', s=.8 + .4 * h(k * 2.2), face=True)
            else: put('ow_wreck', x, y, tx, ty, 22 + 10 * h(k), sd, 'bldg', face=False)
            return
        choices = {'highway': ['ranch', 'stock', 'ranch', 'wreck', 'bales', 'stock', 'tank', 'ranch'],
                   'country': ['ranch', 'stock', 'shack', 'trailer', 'ranch', 'tank', 'wreck', 'bales'],
                   'range': ['stock', 'tank', 'shack', 'glyph', 'wreck', 'tank', 'glyph', 'corral', 'stock', 'trailer']}[zone]
        if zone == 'range' and x > east and hk < .3: kind = 'hogan'
        elif zone == 'range' and y > north and hk > .82: kind = 'mine'
        else: kind = choices[int(h(k * 7.7 + y * .0013) * len(choices))]
        if kind == 'bales' and math.hypot(x - M.town[0], y - M.town[1]) > 7000: kind = 'stock'
        sd = side_for(x, y, tx, ty, 40)
        if kind == 'ranch':
            name = RANCHES[ranch_k[0] % len(RANCHES)]; ranch_k[0] += 1
            put('ow_ranchgate', x, y, tx, ty, 11, sd, 'bldg', extra={'face': [name]})
            put('ow_mailboxes', x, y, tx, ty, 6.5, sd, 'prop', shift=-14, fill=False)
            fence_run(x, y, tx, ty, sd, 5, 11.5)
            if h(k * 5.1) < .45: put('ow_windmill', x, y, tx, ty, 140 + 40 * hk, sd, 'hero', shift=30, fill=False)
        elif kind == 'stock':
            put('ow_windmill', x, y, tx, ty, 38 + 25 * hk, sd, 'hero')
            put('ow_corral', x, y, tx, ty, 62 + 25 * hk, sd, 'bldg', shift=26 * (1 if hk < .5 else -1))
        elif kind == 'tank':
            put('ow_stocktank', x, y, tx, ty, 18 + 10 * hk, sd, 'bldg')
            fence_run(x, y, tx, ty, sd, 3, 12.)
        elif kind == 'corral':
            put('ow_corral', x, y, tx, ty, 34 + 20 * hk, sd, 'bldg')
            put('ow_stocktank', x, y, tx, ty, 22, sd, 'bldg', shift=-28)
        elif kind == 'shack':
            put('ow_lineshack', x, y, tx, ty, 30 + 25 * hk, sd, 'bldg')
            put('ow_wreck', x, y, tx, ty, 40 + 20 * hk, sd, 'bldg', shift=22, face=False)
        elif kind == 'trailer':
            put('ow_trailer', x, y, tx, ty, 26 + 15 * hk, sd, 'bldg', face=False)
            fence_run(x, y, tx, ty, sd, 3, 12.)
        elif kind == 'wreck':
            put('ow_wreck', x, y, tx, ty, 18 + 25 * hk, sd, 'bldg', face=False)
        elif kind == 'bales':
            put('ow_bales', x, y, tx, ty, 20 + 10 * hk, sd, 'bldg')
            fence_run(x, y, tx, ty, sd, 4, 11.)
        elif kind == 'glyph':
            put('ow_petroglyph', x, y, tx, ty, 16 + 14 * hk, sd, 'bldg', s=.8 + .5 * h(k * 3.1))
        elif kind == 'hogan':
            put('ow_hogan', x, y, tx, ty, 45 + 20 * hk, sd, 'bldg')
            put('ow_wreck', x, y, tx, ty, 40, sd, 'bldg', shift=-26, face=False)
        elif kind == 'mine':
            put('ow_headframe', x, y, tx, ty, 60 + 30 * hk, sd, 'bldg')

    # ---- the fill: a site wherever a stretch has gone EMPTY_RUN_M with nothing near
    for seq in walk(M, pts):
        run, T = 0., tree()
        for k, (x, y, tx, ty, d) in enumerate(seq):
            if math.hypot(x - M.town[0], y - M.town[1]) < TOWN_R: run = 0.; continue
            if T.query((x, y))[0] <= NEAR_M: run = 0.; continue
            run += STEP_M
            if run >= EMPTY_RUN_M:
                j = min(len(seq) - 1, k + int(AHEAD_M / STEP_M))
                ax, ay, atx, aty, ad = seq[j]
                site(ax, ay, atx, aty, ad)
                T = tree(); run = 0.

    # ---- the trailheads: where a BLM track leaves a paved road — a kiosk, a cattle guard 60 m in, its OPEN RANGE sign
    nodes = {}
    for eid, d in M.E.items():
        nodes.setdefault(d['e']['from'], []).append((eid, 0)); nodes.setdefault(d['e']['to'], []).append((eid, -1))
    done = set()
    for eid in sorted(M.E, key=lambda k: int(k[1:])):
        d = M.E[eid]
        if not d['name'].startswith('BLM') or d['name'] in done: continue
        for end in (0, -1):
            nid = d['e']['from'] if end == 0 else d['e']['to']
            if not any(M.E[o]['kind'] in ('primary', 'secondary', 'tertiary', 'residential') and not M.E[o]['name'].startswith('BLM') and not M.unpaved(o) for o, _ in nodes.get(nid, []) if o != eid): continue
            x, y = (d['x'], d['y']) if end == 0 else (d['x'][::-1], d['y'][::-1])
            s = np.r_[0, np.cumsum(np.hypot(np.diff(x), np.diff(y)))]
            if s[-1] < 220: continue
            i = int(np.searchsorted(s, 60)); L = math.hypot(x[i + 1] - x[i], y[i + 1] - y[i]) or 1
            tx, ty = (x[i + 1] - x[i]) / L, (y[i + 1] - y[i]) / L
            if math.hypot(x[i] - M.town[0], y[i] - M.town[1]) < TOWN_R: continue
            w = M.G['widths'].get(d['kind'], 4)
            cross.append({'a': 'ow_cattleguard', 'c': M.ll(x[i], y[i]), 'd': M.ll(x[i] + tx * 5, y[i] + ty * 5), 'w': max(4.5, w + 1.5)})
            j = int(np.searchsorted(s, 25)); L2 = math.hypot(x[j + 1] - x[j], y[j + 1] - y[j]) or 1; ux, uy = (x[j + 1] - x[j]) / L2, (y[j + 1] - y[j]) / L2
            sd = side_for(x[j], y[j], ux, uy, 9)
            put('ow_kiosk', x[j], y[j], ux, uy, 9.5, sd, 'bldg', fill=False)
            # (the sign before the guard, on the riders' right, facing them as they come off the pavement)
            k2 = int(np.searchsorted(s, 40)); rx, ry = uy, -ux
            signs.append({'a': 'ow_rangesign', 'p': M.ll(x[k2] + rx * 4.5, y[k2] + ry * 4.5), 'side': M.ll(x[k2] - rx * 4.5, y[k2] - ry * 4.5), 'c': M.ll(x[k2], y[k2]),
                          'f': M.ll(x[0], y[0]), 'lines': ['OPEN', 'RANGE']})
            done.add(d['name'])
            break

    # ---- US 89's mileposts (both directions) and OPEN RANGE signs out of town; the welcome signs into Kanab
    us = [eid for eid, d in M.E.items() if d['name'] == 'US 89']
    adj = {}
    for eid in us:
        e = M.E[eid]['e']; L = float(np.hypot(np.diff(M.E[eid]['x']), np.diff(M.E[eid]['y'])).sum())
        adj.setdefault(e['from'], []).append((e['to'], L, eid, 1)); adj.setdefault(e['to'], []).append((e['from'], L, eid, -1))
    if adj:
        # (from the node nearest the town's centre, the distance along the highway: Dijkstra)
        def nxy(nid):
            for eid in us:
                e = M.E[eid]
                if e['e']['from'] == nid: return e['x'][0], e['y'][0]
                if e['e']['to'] == nid: return e['x'][-1], e['y'][-1]
        n0 = min(adj, key=lambda n: math.hypot(nxy(n)[0] - M.town[0], nxy(n)[1] - M.town[1]))
        import heapq
        dist, Q = {n0: 0.}, [(0., n0)]
        while Q:
            dd, n = heapq.heappop(Q)
            if dd > dist.get(n, 1e18): continue
            for m, L, _, _ in adj[n]:
                if dd + L < dist.get(m, 1e18): dist[m] = dd + L; heapq.heappush(Q, (dd + L, m))
        for eid in us:
            d = M.E[eid]; e = d['e']
            if e['from'] not in dist or e['to'] not in dist: continue
            fwd = dist[e['to']] >= dist[e['from']]
            x, y = (d['x'], d['y']) if fwd else (d['x'][::-1], d['y'][::-1])
            s = np.r_[0, np.cumsum(np.hypot(np.diff(x), np.diff(y)))]
            d0 = min(dist[e['from']], dist[e['to']])
            northward = y.mean() - M.town[1] > x.mean() - M.town[0]   # (the canyon branch north of town; else the east branch)
            sign = 1 if northward else -1
            for mile in range(int(d0 // 1609.34) + 1, int((d0 + s[-1]) // 1609.34) + 1):
                t = mile * 1609.34 - d0
                i = min(len(x) - 2, int(np.searchsorted(s, t)))
                L = math.hypot(x[i + 1] - x[i], y[i + 1] - y[i]) or 1; tx, ty = (x[i + 1] - x[i]) / L, (y[i + 1] - y[i]) / L
                if math.hypot(x[i] - M.town[0], y[i] - M.town[1]) < TOWN_R: continue
                mp = str(MP_TOWN + sign * mile)
                for sd in (1, -1):   # (each side faces the riders on it: outbound on the right going out, inbound coming in)
                    rx, ry = ty * sd, -tx * sd
                    fx, fy = (x[i] - tx * 40, y[i] - ty * 40) if sd == 1 else (x[i] + tx * 40, y[i] + ty * 40)
                    signs.append({'a': 'ow_milepost', 'p': M.ll(x[i] + rx * 7.5, y[i] + ry * 7.5), 'c': M.ll(x[i], y[i]), 'f': M.ll(fx, fy), 'lines': [mp], 'clear': 1.0})
                if mile % 4 == 2:
                    k = min(len(x) - 2, i + 6); rx, ry = ty, -tx
                    signs.append({'a': 'ow_rangesign', 'p': M.ll(x[k] + rx * 7.8, y[k] + ry * 7.8), 'c': M.ll(x[k], y[k]), 'f': M.ll(x[i] - tx * 60, y[i] - ty * 60), 'lines': ['OPEN', 'RANGE']})
    # the welcome signs: where each through road crosses the town's edge coming in
    for eid in sorted(M.E, key=lambda k: int(k[1:])):
        d = M.E[eid]
        if d['kind'] not in ('primary', 'secondary'): continue
        r = np.hypot(d['x'] - M.town[0], d['y'] - M.town[1])
        for i in range(len(r) - 1):
            if (r[i] - TOWN_R - 250) * (r[i + 1] - TOWN_R - 250) >= 0: continue
            inward = 1 if r[i + 1] < r[i] else -1   # (the riders come in along +index if inward = 1)
            a, b = (i, i + 1) if inward == 1 else (i + 1, i)
            L = math.hypot(d['x'][b] - d['x'][a], d['y'][b] - d['y'][a]) or 1; tx, ty = (d['x'][b] - d['x'][a]) / L, (d['y'][b] - d['y'][a]) / L
            rx, ry = ty, -tx
            signs.append({'a': 'ow_townsign', 'reach': 'bldg', 'p': M.ll(d['x'][i] + rx * 11, d['y'][i] + ry * 11), 'side': M.ll(d['x'][i] - rx * 11, d['y'][i] - ry * 11),
                          'c': M.ll(d['x'][i], d['y'][i]), 'f': M.ll(d['x'][a] - tx * 60, d['y'][a] - ty * 60), 'lines': ['WELCOME TO', 'KANAB', 'LITTLE HOLLYWOOD · EST. 1870'], 'clear': 3.0})
    return {'label': 'Out West range country', 'model': 'ow_country', 'items': items, 'cross': cross, 'signs': signs,
            'note': 'the range country between the heroes (tools/outwest/country.py; kit tools/blender/outwest/country.py)'}


def write(heroes_path=None):
    p = heroes_path or os.path.join(ROOT, f'routes/cities/{MAP}-heroes.json')
    H = json.load(open(p))
    H['landmarks'] = [l for l in H['landmarks'] if l.get('model') != 'ow_country'] + [placements()]
    H['kits'] = sorted(set([k for k in H.get('kits', []) if not k.startswith('models/outwest/')] + KITS))
    json.dump(H, open(p, 'w'), separators=(',', ':'))
    L = H['landmarks'][-1]
    from collections import Counter
    c = Counter(it['a'] for it in L['items'])
    print(f"wrote {os.path.relpath(p, ROOT)}: ow_country {len(L['items'])} items ({sum(1 for it in L['items'] if it.get('fill', True))} fill), "
          f"{len(L['cross'])} cattle guards, {len(L['signs'])} signs · " + ', '.join(f'{k} {v}' for k, v in c.most_common()))


if __name__ == '__main__':
    write()
