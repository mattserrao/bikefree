#!/usr/bin/env python3
"""[pittsburgh showcase, 22 Dec 2026] The Oakland lap's line, street by street: OpenStreetMap ways → tools/sources/drive-pghoakland.json.

Owner, 22 Dec: "a second, alternate route for Pittsburgh … over to of the three sisters bridges, as well as through downtown and the Christmas market, but should travel to Pitt and
Carnegie Mellon as well as through Phipps Conservatory"; home over the South Side. The first 1.5 km and the last streets are the Christmas lap's (drive-pittsburgh.json); through Phipps it
follows the old Oakland map's path under the glass (tools/city/pittsburgh-oakland.json `detours`).

  python3 tools/pittsburgh_oakland_route.py            needs the map tiles: --fetch gets them (tools/.cache/osm-pghoakland)"""
import glob, heapq, json, math, os, sys
import xml.etree.ElementTree as ET
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fetch_osm_corridor as osm
from citylib import dem
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); P = lambda *a: os.path.join(ROOT, *a); CACHE = P('tools/.cache/osm-pghoakland')
KY = 111320; KX = KY * math.cos(math.radians(40.44)); dist = lambda a, b: math.hypot((a[0] - b[0]) * KY, (a[1] - b[1]) * KX)
BOX = (40.4235, 40.4525, -80.0135, -79.934)
# the pins, in order: (what the line calls the stretch that begins there, the street it stands on ('' any way), lat, lon); no name: the stretch goes on; '=': straight there
F, SD = 'Forbes Avenue', 'Schenley Drive'
PINS = [('Federal Street', 'Federal Street', 40.44688, -80.00381), ('East General Robinson Street', 'East General Robinson Street', 40.4483, -80.0043), ('Andy Warhol Bridge', 'Andy Warhol Bridge', 40.44764, -80.00196), ('7th Street', '7th Street', 40.44483, -80.00095), ('Liberty Avenue', 'Liberty Avenue', 40.4424, -79.9999),
        ('Grant Street', 'Grant Street', 40.4437, -79.9939), (F, F, 40.43815, -79.9970), (None, F, 40.4378, -79.9900), (None, F, 40.4381, -79.9700), (None, F, 40.4412, -79.9580), ('Bigelow Boulevard', 'Bigelow Boulevard', 40.4432, -79.9535), ('Fifth Avenue', 'Fifth Avenue', 40.4446, -79.9548), ('South Bellefield Avenue', 'South Bellefield Avenue', 40.4465, -79.9519),
        (F, 'South Bellefield Avenue', 40.4439, -79.9508), ('The Cut', F, 40.44462, -79.94302), (None, '=', 40.44393, -79.94317), (None, '', 40.44317, -79.94343), (None, '', 40.44235, -79.94369), ('The Mall', '', 40.44227, -79.94379), (None, '', 40.44138, -79.94411), ('Frew Street', 'Frew Street', 40.44094, -79.94429), ('Tech Street', 'Tech Street', 40.44044, -79.94215),
        (SD, SD, 40.43866, -79.94580), ('Panther Hollow Road', 'Panther Hollow Road', 40.43869, -79.94646), (None, 'Panther Hollow Road', 40.43793, -79.94706)]
PINS2 = [(SD, SD, 40.4393, -79.9467), (None, SD, 40.44079, -79.94819), (None, SD, 40.4418, -79.9528), ('Bates Street', 'Bates Street', 40.4388, -79.9535), (None, 'Bates Street', 40.4312, -79.9592), ('Second Avenue', 'Second Avenue', 40.4310, -79.9590), ('Hot Metal Bridge', 'Hot Metal Street', 40.4300, -79.9578), (None, 'Hot Metal Street', 40.4254, -79.9645),
         ('East Carson Street', 'East Carson Street', 40.4254, -79.9648), (None, 'East Carson Street', 40.4285, -79.9790), ('Smithfield Street Bridge', 'Smithfield Street', 40.4321, -80.0039), ('Smithfield Street', 'Smithfield Street', 40.4372, -80.0004), (F, F, 40.43939, -79.99906)]
COST = {'primary': 1, 'secondary': 1, 'trunk': 1, 'tertiary': 1, 'residential': 1.05, 'unclassified': 1.1, 'service': 1.8, 'pedestrian': 2, 'footway': 2.6, 'cycleway': 2.6, 'path': 2.6, 'living_street': 1.1, 'primary_link': 1.3, 'secondary_link': 1.3, 'tertiary_link': 1.3, 'trunk_link': 1.4}


def load():
    N, W = {}, {}
    for f in sorted(glob.glob(os.path.join(CACHE, 't_*.osm'))):
        r = ET.parse(f).getroot()
        for n in r.iter('node'): N[n.get('id')] = (float(n.get('lat')), float(n.get('lon')))
        for w in r.iter('way'): W[w.get('id')] = ([x.get('ref') for x in w.iter('nd')], {x.get('k'): x.get('v') for x in w.iter('tag')})
    return N, W


def graph(N, W):
    G = {}; tag = {}
    for ns, t in W.values():
        c = COST.get(t.get('highway')); 
        if not c or t.get('footway') in ('sidewalk', 'crossing') or t.get('tunnel') == 'yes': continue
        for a, b in zip(ns, ns[1:]):
            if a in N and b in N: d = dist(N[a], N[b]); G.setdefault(a, []).append((b, d * c)); G.setdefault(b, []).append((a, d * c)); tag[(a, b)] = tag[(b, a)] = t
    seen, big = set(), set()      # the joined-up network only
    for n in G:
        if n in seen: continue
        q, c = [n], {n}
        while q:
            for m, _ in G[q.pop()]:
                if m not in c: c.add(m); q.append(m)
        seen |= c; big = max(big, c, key=len)
    return {n: G[n] for n in big}, tag


def route(N, G, tag, pins):
    near = lambda la, lo, nm: min((n for n in G if nm in ('', '=') or any(tag[(n, b)].get('name') == nm for b, _ in G[n])), key=lambda n: dist(N[n], (la, lo))); ids = [near(a, b, n) for _, n, a, b in pins]; out, st = [ids[0]], [(pins[0][0], 0)]
    for (nm, on, *_), a, b in zip(pins[1:], ids, ids[1:]):
        if on == '=': tag[(a, b)] = tag[(b, a)] = {'highway': 'pedestrian'}; out.append(b); continue
        D, prev, Q = {a: 0}, {}, [(0, a)]
        while Q:
            d, n = heapq.heappop(Q)
            if n == b: break
            if d > D[n]: continue
            for m, w in G[n]:
                if d + w < D.get(m, 1e18): D[m] = d + w; prev[m] = n; heapq.heappush(Q, (d + w, m))
        if b not in D: raise SystemExit(f'no way to {nm}')
        leg = [b]
        while leg[-1] != a: leg.append(prev[leg[-1]])
        leg = leg[::-1]; L = sum(dist(N[x], N[y]) for x, y in zip(leg, leg[1:])); names = []
        for x, y in zip(leg, leg[1:]):
            q = tag[(x, y)]; q = f"{q.get('name', '-')}/{q['highway']}{'/bridge' if q.get('bridge') else ''}"
            if not names or names[-1] != q: names.append(q)
        if '-v' in sys.argv: print(f'{L:6.0f} m to {nm}: {names}'[:330], 'crow', round(dist(N[a], N[b])))
        out += leg[1:]
        if nm: st.append((nm, len(out) - 1))
    return [N[i] for i in out], st, [(tag[(a, b)].get('bridge') not in (None, 'no')) for a, b in zip(out, out[1:])]


if __name__ == '__main__':
    if '--fetch' in sys.argv:
        S, NN, WW, E = BOX; th = .011; tw = th * 1.4
        for y in range(math.floor(S / th), math.floor(NN / th) + 1):
            for x in range(math.floor(WW / tw), math.floor(E / tw) + 1): osm.fetch_box(CACHE, y * th, x * tw, (y + 1) * th, (x + 1) * tw)
    N, W = load(); G, tag = graph(N, W); a, sa, ba = route(N, G, tag, PINS); b, sb, bb = route(N, G, tag, PINS2); print(sum(dist(x, y) for x, y in zip(a, a[1:])), sum(dist(x, y) for x, y in zip(b, b[1:])))
    H = dem.Sampler(14)
    old = json.load(open(P('tools/sources/drive-pittsburgh.json'))); X = old['points']; det = json.load(open(P('tools/city/pittsburgh-oakland.json')))['detours'][0]['path']
    at = lambda q: min(range(len(X)), key=lambda i: dist(X[i], q)); i0, i1 = at(a[0]), at(b[-1]); pts, streets, decks = [], [], []
    def add(P_, names=(), bridge=None, ele=None):
        k = len(pts); pts.extend([[la, lo, ele[i] if ele else None] for i, (la, lo) in enumerate(P_)]); streets.extend([[n, k + i] for n, i in names])
        if bridge:
            i = 0
            while i < len(bridge):
                if bridge[i]:
                    j = i
                    while j < len(bridge) and bridge[j]: j += 1
                    if sum(dist(P_[x], P_[x + 1]) for x in range(i, j)) > 30: decks.append([k + i, k + j])
                    i = j
                else: i += 1
    add([q[:2] for q in X[:i0]], [(n, i) for n, i in old['streets'] if i < i0 and n != 'Federal Street'], ele=[q[2] for q in X[:i0]]); decks += [d for d in old['decks'] if d[1] <= i0]
    add(a, sa, ba)
    def bez(p0, p1, q0, q1, n=14):      # from q0 (coming from p0) to p1's direction at q1
        u = [q0[k] - p0[k] for k in (0, 1)]; v = [p1[k] - q1[k] for k in (0, 1)]; m = dist(q0, q1) * .42; L, L2 = math.hypot(u[0] * KY, u[1] * KX), math.hypot(v[0] * KY, v[1] * KX); c1 = [q0[k] + u[k] / L * m for k in (0, 1)]; c2 = [q1[k] - v[k] / L2 * m for k in (0, 1)]
        return [[(1 - t) ** 3 * q0[k] + 3 * (1 - t) ** 2 * t * c1[k] + 3 * (1 - t) * t * t * c2[k] + t ** 3 * q1[k] for k in (0, 1)] for t in [x / n for x in range(1, n)]]
    # under the glass: off Panther Hollow Road in one bend, the old path, then from the front doors straight on to Schenley Drive northwards
    while dist(a[-1], det[0]) < 34: a.pop(); ba.pop()
    k0 = next(i for i in range(len(det)) if dist(det[i], (40.43793, -79.94706)) > 30); z0 = H(*a[-1]); w = bez(a[-2], det[k0 + 6], a[-1], det[k0]); add(w, ele=[z0 + (det[k0][2] - z0) * (i + 1) / 14 for i in range(13)])
    cut = min(range(900, len(det)), key=lambda i: dist(det[i], (40.43882, -79.94704)))
    add([q[:2] for q in det[k0:cut]], [('Phipps Conservatory', 0)], ele=[q[2] for q in det[k0:cut]]); add(bez(det[cut - 12], b[1], det[cut - 1], b[0]), ele=[det[cut][2] + (H(*b[0]) - det[cut][2]) * (i + 1) / 14 for i in range(13)]); add(b, sb, bb)
    add([q[:2] for q in X[i1 + 1:]], [(n, i - i1 - 1) for n, i in old['streets'] if i > i1], ele=[q[2] for q in X[i1 + 1:]])
    # heights: the land's where a point has none; a deck straight between its ends
    for q in pts:
        if q[2] is None: q[2] = H(q[0], q[1])
    for i, j in decks:
        d = [0]
        for x in range(i, j): d.append(d[-1] + dist(pts[x], pts[x + 1]))
        for x in range(i, j + 1): pts[x][2] = pts[i][2] + (pts[j][2] - pts[i][2]) * d[x - i] / d[-1]
    # one point about every 5 m, as the Christmas lap's file has them
    out, idx = [], []
    for i, q in enumerate(pts):
        if out:
            p = pts[i - 1]; n = int(dist(p, q) // 6)
            for t in range(1, n + 1): out.append([p[k] + (q[k] - p[k]) * t / (n + 1) for k in range(3)])
        idx.append(len(out)); out.append(q)
    T = lambda la, lo, e: [round(la, 7), round(lo, 7), round(e, 1)]
    json.dump({'note': 'tools/pittsburgh_oakland_route.py: OpenStreetMap ways (ODbL), heights AWS terrain tiles, decks straight between their ends; streets: [name, from point]; decks: [from, to]', 'points': [T(*q) for q in out], 'streets': [[n, idx[i]] for n, i in streets], 'decks': [[idx[i], idx[j]] for i, j in decks]}, open(P('tools/sources/drive-pghoakland.json'), 'w')); print(len(out), 'points', 'decks', [(round(sum(dist(pts[x], pts[x+1]) for x in range(i, j)))) for i, j in decks])
