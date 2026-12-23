#!/usr/bin/env python3
"""A lap in the engine's own metres, for any route's builder, and the streets that leave it. [hanoi treatment, 23 Dec 2026; after tools/paris/junctions.py, which knows Paris only and a smaller earth]
  from lap_streets import Lap, houses      M = Lap(rid): M.at(m) [x, z] · M.dir(m) · M.y(m) · M.find(x, z) (metre, how far right) · M.xy(lat, lon) · M.geo(x, z) · M.spot(m, right) [lat, lon] · M.other(m) the other pass of the same street
  python3 tools/lap_streets.py <route id> [-v]      → tools/<route id>/junctions.json, for scene "avenue.streets" (js/world/toolbox/roadside/side-streets.js)
      needs the map's tiles (tools/.cache/osm-<id>: tools/polish/facts.py fetches them) and the built places (routes/scenes/<id>-places.bin.gz)
each street: s (m along the lap), side (-1 left), name, kind (the map's), way: [[x, z], …] from the lap's middle outward; hw: half the carriageway; L: how far it is free of houses."""
import glob, gzip, json, math, os, re, struct, sys
import xml.etree.ElementTree as ET
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); P = lambda *a: os.path.join(ROOT, *a); R_ = 6378137 * math.pi / 180      # (the engine's earth: js/world/toolbox/core/geo.js)
HALF = {'trunk': 6, 'primary': 6, 'secondary': 5.2, 'tertiary': 4.4, 'residential': 3.5, 'unclassified': 3.5, 'primary_link': 4, 'secondary_link': 4, 'tertiary_link': 4, 'living_street': 3.2}
RANK = list(HALF); REACH = 110


class Lap:
    def __init__(s, rid):
        s.rid = rid
        G = np.array([[float(v) for v in m] for m in re.findall(r'lat="([-\d.]+)" lon="([-\d.]+)"><ele>([-\d.]+)', open(P(f'routes/parks/{rid}.gpx')).read())])
        s.la0, s.lo0 = [(G[:, i].min() + G[:, i].max()) / 2 for i in (0, 1)]; s.kx = R_ * math.cos(math.radians(s.la0)); s.X = np.stack(s.xy(G[:, 0], G[:, 1]), 1); s.ele = G[:, 2]; s.D = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(s.X, axis=0).T))]); s.end = float(s.D[-1])
    def xy(s, la, lo): return (np.asarray(lo) - s.lo0) * s.kx, -(np.asarray(la) - s.la0) * R_
    def at(s, m): return np.array([np.interp(m, s.D, s.X[:, k]) for k in (0, 1)])
    def dir(s, m, h=6): v = s.at(m + h) - s.at(m - h); return v / (np.hypot(*v) + 1e-9)
    def geo(s, x, z): return round(s.la0 - z / R_, 7), round(s.lo0 + x / s.kx, 7)
    def spot(s, m, right=0): (x, z), u = s.at(m), s.dir(m); return s.geo(x - u[1] * right, z + u[0] * right)
    def y(s, m): return float(np.interp(m, s.D, s.ele))
    def find(s, x, z):
        """nearest place on the lap: its metre, how far right"""
        a, b = s.X[:-1], s.X[1:]; v = b - a; t = np.clip(((x - a[:, 0]) * v[:, 0] + (z - a[:, 1]) * v[:, 1]) / ((v ** 2).sum(1) + 1e-9), 0, 1); d = np.hypot(a[:, 0] + v[:, 0] * t - x, a[:, 1] + v[:, 1] * t - z); i = int(d.argmin()); return float(s.D[i] + t[i] * (s.D[i + 1] - s.D[i])), float(d[i] * (1 if v[i, 0] * (z - a[i, 1]) - v[i, 1] * (x - a[i, 0]) > 0 else -1))
    def other(s, m, most=30):
        """(how far left of m the other pass runs, its metre), or None: it runs the other way, on the left"""
        o, u = s.at(m), s.dir(m); n = np.array([-u[1], u[0]]); best = None; a, b = s.X[:-1], s.X[1:]; v = b - a; w = a - o; den = -n[0] * v[:, 1] + n[1] * v[:, 0]      # o − n·t meets a + v·k
        with np.errstate(all='ignore'): t = (w[:, 0] * v[:, 1] - w[:, 1] * v[:, 0]) / den; k = np.where(np.abs(n[0]) > np.abs(n[1]), (o[1] - n[1] * t - a[:, 1]) / v[:, 1], (o[0] - n[0] * t - a[:, 0]) / v[:, 0]); k = np.where(np.isfinite(k), k, -1); k2 = ((o[0] - n[0] * t - a[:, 0]) * v[:, 0] + (o[1] - n[1] * t - a[:, 1]) * v[:, 1]) / ((v ** 2).sum(1) + 1e-9)
        for i in np.nonzero((k2 >= -.001) & (k2 <= 1.001) & (t > 1) & (t < most))[0]:
            if abs(s.D[i] - m) < 60 or float(v[i] @ u) / (np.hypot(*v[i]) + 1e-9) > -.7: continue
            if best is None or t[i] < best[0]: best = (float(t[i]), float(s.D[i] + k2[i] * (s.D[i + 1] - s.D[i])))
        return best


def houses(M):
    b = gzip.open(P(f'routes/scenes/{M.rid}-places.bin.gz')).read(); n = struct.unpack('<I', b[4:8])[0]; out = []
    for q in json.loads(b[8:8 + n])['buildings']: x, z = M.xy(q[0], q[1]); p = np.array(q[2]).reshape(-1, 2) / 10; out.append((float(x), float(z), p + [x, z], float(np.abs(p).max() * 1.5)))
    return out
def inside(x, z, p):
    c, j = False, len(p) - 1
    for i in range(len(p)):
        (a, b), (d, e) = p[i], p[j]
        if (b > z) != (e > z) and x < (d - a) * (z - b) / (e - b) + a: c = not c
        j = i
    return c


def main(rid):
    M = Lap(rid); N, W = {}, {}
    for f in sorted(glob.glob(P(f'tools/.cache/osm-{rid}/t_*.osm'))):
        r = ET.parse(f).getroot()
        for n in r.iter('node'): N[n.get('id')] = (float(n.get('lat')), float(n.get('lon')))
        for w in r.iter('way'): W[w.get('id')] = ([x.get('ref') for x in w.iter('nd')], {x.get('k'): x.get('v') for x in w.iter('tag')})
    polys = houses(M); built = lambda x, z: any(abs(q[0] - x) < q[3] and abs(q[1] - z) < q[3] and inside(x, z, q[2]) for q in polys); road = M.find; G, tag = {}, {}
    for ns, t in W.values():
        if t.get('highway') not in RANK or t.get('tunnel') == 'yes' or t.get('bridge', 'no') != 'no' or not t.get('name'): continue
        for a, b in zip(ns, ns[1:]):
            if a in N and b in N: G.setdefault(a, []).append(b); G.setdefault(b, []).append(a); tag[a, b] = tag[b, a] = t
    XY = {n: tuple(float(q) for q in M.xy(*N[n])) for n in G}; found = []
    for n in G:
        x, z = XY[n]
        if np.hypot(M.X[:, 0] - x, M.X[:, 1] - z).min() > 34: continue
        s, l = road(x, z)
        if abs(l) > 30: continue
        for m in G[n]:
            nm = tag[n, m]['name']; path, L = [n, m], math.dist(XY[n], XY[m])
            while L < REACH:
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
            if abs(ls[-1][1]) < abs(l) + 17 or abs(ls[-2][1]) < abs(l) + 8.5: continue      # (it runs beside the lap: it is the lap's own street)
            sd = -1 if ls[-1][1] < 0 else 1
            if abs(l) > 11 and sd * l < 0: continue
            d = P_[0] * 0 + [at(14)[0] - P_[0][0], at(14)[1] - P_[0][1]]; d = d / np.hypot(*d); u = M.dir(s); n_ = np.array([-u[1], u[0]]) * sd; cs = float(d @ n_)      # (its line, brought back to the lap's middle)
            if cs < .35: continue
            if abs(l) > 11: s = road(*(P_[0] - d * (abs(l) / cs)))[0]
            found.append(dict(s=round(float(s), 1), side=sd, name=nm, kind=tag[n, m]['highway'], P=P_, C=C, one=tag[n, m].get('oneway') == 'yes', off=abs(l)))
    found.sort(key=lambda q: (RANK.index(q['kind']), q['off'] > 11, -q['C'][-1])); keep = []
    for q in found:
        way = lambda k: math.atan2(*(np.array([np.interp(30, k['C'], k['P'][:, j]) for j in (1, 0)]) - k['P'][0][::-1])); part = lambda k: abs((way(k) - way(q) + math.pi) % (2 * math.pi) - math.pi)
        same = [k for k in keep if k['side'] == q['side'] and abs(k['s'] - q['s']) < (34 if k['name'] == q['name'] else 16) and part(k) < .75]
        if same:
            if same[0]['name'] == q['name'] and q['one'] and abs(same[0]['s'] - q['s']) > 6: same[0]['wide'] = True
            continue
        keep.append(q)
    out = []
    for q in sorted(keep, key=lambda q: q['s']):
        hw = HALF[q['kind']]; hw = min(8, hw + 1.4) if q.get('wide') else hw; P_, C = q['P'], q['C']; a = M.at(q['s']); d = np.array([np.interp(14, C, P_[:, 0]), np.interp(14, C, P_[:, 1])]) - P_[0]; d /= np.hypot(*d)
        t = np.arange(0, C[-1], 5.0); W_ = [[round(float(np.interp(v, C, P_[:, j])), 1) for j in (0, 1)] for v in t]; b = -float(np.dot(P_[0] - a, d)); W_ = [[round(float(P_[0][j] + d[j] * min(-1, b)), 1) for j in (0, 1)]] + W_
        L = 0; Q = np.array(W_); CC = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(Q, axis=0).T))])
        for v in np.arange(18, CC[-1], 2):
            x, z = np.interp(v, CC, Q[:, 0]), np.interp(v, CC, Q[:, 1]); e = np.array([np.interp(v + 1, CC, Q[:, 0]) - x, np.interp(v + 1, CC, Q[:, 1]) - z]); e /= np.hypot(*e) + 1e-9
            if any(built(x - e[1] * w, z + e[0] * w) for w in (-hw - .4, -hw * .5, 0, hw * .5, hw + .4)): break
            if v > 40 and abs(road(x, z)[1]) < 16: break
            L = float(v)
        if L < 24: continue
        cc = np.searchsorted(CC, min(L, 84) + 8); W_ = W_[:max(2, int(cc) + 1)]; L = min(L, 84)
        out.append(dict(s=q['s'], side=q['side'], name=q['name'], kind=q['kind'], hw=hw, L=round(L), way=W_, one=int(q['one'])))
        if '-v' in sys.argv: print(f"{q['s']:8.1f} {'L' if q['side'] < 0 else 'R'} {q['name'][:32]:32} {q['kind']:13} hw {hw} free {L:.0f} of {CC[-1]:.0f}")
    OUT = P(f'tools/{rid}/junctions.json'); json.dump(out, open(OUT, 'w'), separators=(',', ':'), ensure_ascii=False); print(len(out), os.path.getsize(OUT) // 1024, 'KB')


if __name__ == '__main__': main(sys.argv[1])
