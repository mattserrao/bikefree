#!/usr/bin/env python3
"""[pittsburgh showcase, second polish, 22 Dec 2026] Where the Oakland lap meets other streets, read off the map once and kept beside this file (junctions.json) for road.py.
  python3 tools/pghoakland/junctions.py [-v]      needs the map's tiles (tools/.cache/osm-pghoakland: tools/pittsburgh_oakland_route.py --fetch) and the built places
each: s (m along the lap), side (-1 left), name, kind (the map's), way: [[x, z], …] metres in the ride's own frame, from the lap's middle outward; hw: half the carriageway; L: how far it is free of houses."""
import json, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from southside_sites import Map, inside, bftg, P
OUT = P('tools/pghoakland/junctions.json')
HALF = {'primary': 6.2, 'secondary': 5.6, 'trunk': 6.2, 'tertiary': 5.2, 'residential': 3.9, 'unclassified': 3.9, 'primary_link': 4, 'secondary_link': 4, 'tertiary_link': 4, 'living_street': 3.4}
RANK = ['trunk', 'primary', 'secondary', 'tertiary', 'residential', 'unclassified', 'primary_link', 'secondary_link', 'tertiary_link', 'living_street']
REACH = 110
SHORT = {'Street': 'St', 'Avenue': 'Ave', 'Boulevard': 'Blvd', 'Place': 'Pl', 'Drive': 'Dr', 'Road': 'Rd', 'Way': 'Way', 'Lane': 'Ln', 'Court': 'Ct', 'East': 'E', 'West': 'W', 'North': 'N', 'South': 'S', 'Southwest': 'SW'}


def main():
    import pittsburgh_oakland_route as T
    N, W = T.load(); M = Map(); R, D = M.R, M.D; near = [(float(x), float(z), np.array(b[2]).reshape(-1, 2) / 10) for b in bftg('routes/scenes/pghoakland-places.bin.gz')[0]['buildings'] for x, z in [M.xy(b[0], b[1])]]
    polys = [(x, z, p + [x, z], np.abs(p).max() * 1.5) for x, z, p in near]; built = lambda x, z: any(abs(q[0] - x) < q[3] and abs(q[1] - z) < q[3] and inside(x, z, q[2]) for q in polys)
    def road(x, z):      # nearest place on the lap: its metre, how far right
        a, b = R[:-1], R[1:]; v = b - a; t = np.clip(((x - a[:, 0]) * v[:, 0] + (z - a[:, 1]) * v[:, 1]) / ((v ** 2).sum(1) + 1e-9), 0, 1); d = np.hypot(a[:, 0] + v[:, 0] * t - x, a[:, 1] + v[:, 1] * t - z); i = int(d.argmin()); return D[i] + t[i] * (D[i + 1] - D[i]), d[i] * (1 if v[i, 0] * (z - a[i, 1]) - v[i, 1] * (x - a[i, 0]) > 0 else -1)
    G, tag = {}, {}
    for ns, t in W.values():
        if t.get('highway') not in RANK or t.get('tunnel') == 'yes' or t.get('bridge', 'no') != 'no' or not t.get('name'): continue
        for a, b in zip(ns, ns[1:]):
            if a in N and b in N: G.setdefault(a, []).append(b); G.setdefault(b, []).append(a); tag[a, b] = tag[b, a] = t
    XY = {n: tuple(float(q) for q in M.xy(*N[n])) for n in G}; found = []
    for n in G:
        x, z = XY[n]
        if np.hypot(R[:, 0] - x, R[:, 1] - z).min() > 16: continue
        s, l = road(x, z)
        if abs(l) > 11: continue
        for m in G[n]:
            nm = tag[n, m]['name']; path, last, L = [n, m], n, math.dist(XY[n], XY[m])
            while L < REACH:      # on along the same street, as straight as it goes
                a, b = path[-2:]; u = np.subtract(XY[b], XY[a]); u = u / (np.hypot(*u) + 1e-9); best = None
                for c in G[b]:
                    if c in path or tag[b, c]['name'] != nm: continue
                    v = np.subtract(XY[c], XY[b]); k = float(v @ u) / (np.hypot(*v) + 1e-9)
                    if k > .5 and (best is None or k > best[0]): best = (k, c)
                if not best: break
                L += math.dist(XY[b], XY[best[1]]); path.append(best[1])
            P_ = np.array([XY[q] for q in path]); C = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P_, axis=0).T))])
            if C[-1] < 26: continue
            at = lambda q: (float(np.interp(q, C, P_[:, 0])), float(np.interp(q, C, P_[:, 1]))); ls = [road(*at(q)) for q in (16, 24, 32) if q <= C[-1]]
            if abs(ls[-1][1]) < 17 or abs(ls[-2][1]) < 8.5: continue      # (it runs beside the lap: it is the lap's own street)
            found.append(dict(s=round(float(s), 1), side=-1 if ls[-1][1] < 0 else 1, name=nm, kind=tag[n, m]['highway'], P=P_, C=C, one=tag[n, m].get('oneway') == 'yes', lanes=tag[n, m].get('lanes')))
    found.sort(key=lambda q: (RANK.index(q['kind']), -q['C'][-1])); keep = []
    for q in found:
        way = lambda k: math.atan2(*(np.array([np.interp(30, k['C'], k['P'][:, j]) for j in (1, 0)]) - k['P'][0][::-1])); part = lambda k: abs((way(k) - way(q) + math.pi) % (2 * math.pi) - math.pi)      # (at a corner two streets may leave on one side: the one the ride turns off, going on, and the one it turns into, coming from behind)
        same = [k for k in keep if k['side'] == q['side'] and abs(k['s'] - q['s']) < (26 if k['name'] == q['name'] else 15) and part(k) < .75]
        if same:
            if same[0]['name'] == q['name'] and q['one'] and abs(same[0]['s'] - q['s']) > 6: same[0]['wide'] = True      # (two carriageways of one street)
            continue
        keep.append(q)
    from pittsburgh_oakland_road import streets
    ST, DECKS = streets(); G0, G1 = ST['Phipps Conservatory'][0] - 60, ST['Schenley Drive'][1]; GOLDEN = [float(v) for v in __import__('re').findall(r'<ele>([-\d.]+)', open(P('routes/parks/pghoakland.gpx')).read())]; ele = lambda s: float(np.interp(s, D, GOLDEN))
    out = []
    for q in sorted(keep, key=lambda q: q['s']):
        hw = HALF[q['kind']]; hw = min(8, hw + 1.4) if q.get('wide') else hw; P_, C = q['P'], q['C']; s0 = q['s']; a = np.array([float(v) for v in M.pt(s0, 0)]); d = np.array([np.interp(14, C, P_[:, 0]), np.interp(14, C, P_[:, 1])]) - P_[0]; d /= np.hypot(*d); off = P_[0] - a; k = float(off @ d)
        # its middle line, begun on the lap's own middle: straight back from its first metres
        t = np.arange(0, C[-1], 5.0); W_ = [[round(float(np.interp(v, C, P_[:, j])), 1) for j in (0, 1)] for v in t]; b = -float(np.dot(P_[0] - a, d)); W_ = [[round(float(P_[0][j] + d[j] * min(-1, b)), 1) for j in (0, 1)]] + W_
        L = 0; Q = np.array(W_); CC = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(Q, axis=0).T))])
        for v in np.arange(18, CC[-1], 2):
            x, z = np.interp(v, CC, Q[:, 0]), np.interp(v, CC, Q[:, 1]); e = np.array([np.interp(v + 1, CC, Q[:, 0]) - x, np.interp(v + 1, CC, Q[:, 1]) - z]); e /= np.hypot(*e) + 1e-9
            if any(built(x - e[1] * w, z + e[0] * w) for w in (-hw - .6, -hw * .5, 0, hw * .5, hw + .6)): break
            sl = road(x, z)
            if v > 40 and abs(sl[1]) < 16: break      # (it comes back to the lap)
            L = float(v)
        if L < 24 or G0 - 95 < q['s'] < G1 or any(a - 6 < q['s'] < b + 6 for a, b in DECKS) or abs(float(M.ground(*W_[1])) - ele(q['s'])) > 3.2: continue      # (built over; Phipps' garden; under a bridge)
        cc = np.searchsorted(CC, min(L, 84) + 8); W_ = W_[:max(2, int(cc) + 1)]; L = min(L, 84)
        out.append(dict(s=q['s'], side=q['side'], name=' '.join(SHORT.get(w, w) for w in q['name'].split()), kind=q['kind'], hw=hw, L=round(L), way=W_, one=int(q['one']), sign=1))
        if '-v' in sys.argv: print(f"{q['s']:8.1f} {'L' if q['side'] < 0 else 'R'} {q['name'][:32]:32} {q['kind']:13} hw {hw} free {L:.0f} of {CC[-1]:.0f} y {float(M.ground(*W_[0])):.1f} {float(M.ground(*W_[len(W_) // 2])):.1f} {float(M.ground(*W_[-1])):.1f}")
    json.dump(out, open(OUT, 'w'), separators=(',', ':')); print(len(out), os.path.getsize(OUT) // 1024, 'KB')


if __name__ == '__main__': main()
