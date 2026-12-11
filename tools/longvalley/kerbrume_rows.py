"""Long Valley — Kerbrume's town houses as terraces (Project doc claude/kerbrume-review-2026-12-07.md; user, 7 Dec 2026:
"houses are sunk below road level", "corners are sharp with disconnected pieces").

The rows used to be detached boxes 1.2 m apart, dropped wherever one came within 2 m of a way — so the walled town read
as a suburb with holes at every corner. Here:

  * each street's houses stand shoulder to shoulder (party walls: the building kit's `attached` rule finds them), their
    fronts on one line — the street's half width plus its sidewalk (KB_WALK, the map config's `walkByName`): the
    sidewalk runs to the house fronts, so a door opens onto it;
  * the corners are built first: at every junction and every bend between two of the town's ways, a corner house whose
    two faces stand on the two streets' front lines (pushed back off a way that rounds into it), and the rows stop
    against it;
  * a house is kept only where it is clear of every way's sidewalk (each sample's half width and walk, −0.15 m), off the
    ramparts, out of the heroes' keeps and not over another house.

Tagged building=terrace (the city data's kind 0, a rowhouse: no driveway, mailbox or yard — a town house).
Seeded and deterministic: tools/longvalley/world.py's rng.
"""
import json, math, os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))

CFG = json.load(open(os.path.join(ROOT, 'tools', 'city', 'longvalley.json')))
WIDTHS = CFG.get('widths', {})
WIDTH_BY_NAME = CFG.get('widthByName', {})
KB_WALK = CFG.get('walkByName', {})   # (the sidewalks Kerbrume's streets carry, to the house fronts)


def half_of(name, kind):
    return WIDTH_BY_NAME.get(name, WIDTHS.get(kind, 7)) / 2


def front_off(name, kind):
    """A row's front line from its street's centre: the half width and the sidewalk, the facade 0.1 m over its back edge."""
    return half_of(name, kind) + KB_WALK.get(name, 0) - 0.1


# ------------------------------------------------------------------ small geometry
def _sub(a, b): return (a[0] - b[0], a[1] - b[1])
def _add(a, b): return (a[0] + b[0], a[1] + b[1])
def _mul(a, k): return (a[0] * k, a[1] * k)
def _unit(a):
    l = math.hypot(*a) or 1
    return (a[0] / l, a[1] / l)


def _convex_overlap(A, B, slack=0.15):
    """Two convex polygons overlap by more than `slack` m (separating axes; touching neighbours pass)."""
    for P in (A, B):
        for i in range(len(P)):
            e = _sub(P[(i + 1) % len(P)], P[i]); n = _unit((-e[1], e[0]))
            a = [p[0] * n[0] + p[1] * n[1] for p in A]; b = [p[0] * n[0] + p[1] * n[1] for p in B]
            if min(a) >= max(b) - slack or min(b) >= max(a) - slack: return False
    return True


def _probe(ring):
    """A footprint's corners, edge middles and centre."""
    mids = [((a[0] + b[0]) / 2, (a[1] + b[1]) / 2) for a, b in zip(ring, ring[1:] + ring[:1])]
    c = (sum(p[0] for p in ring) / len(ring), sum(p[1] for p in ring) / len(ring))
    return ring + mids + [c]


class Rows:
    """The town's houses: corner houses first, then the rows along each street."""

    def __init__(self, LY, rng, near_wall, inside):
        self.LY, self.r, self.near_wall, self.inside = LY, rng, near_wall, inside
        self.out = []          # [{ring, tags}]
        self._prev = None      # ([10 Dec, variety] the last house's storeys along the row being made)
        self.polys = []        # the accepted footprints (for the overlap test)
        # every way's samples with its half width and sidewalk (the clearance), the town's ways by name
        from scipy.spatial import cKDTree
        pts, need, self.ways = [], [], {}
        for road in LY.ROADS:
            name, kind, surf, P, spans, s = LY.sample_road(road)
            h, w = half_of(name, kind), KB_WALK.get(name, 0)
            for x, y, _ in P: pts.append((x, y)); need.append(h + w)
            if name in {r_[0] for r_ in LY.KERBRUME}: self.ways[name] = (kind, [(p[0], p[1]) for p in P], s, road[3])
        # (and the ways as the graph draws them, from the last build — its smoothing eases the bends and the junctions' mouths
        #  a few metres off the authored lines; tools/longvalley/qc_kerbrume.mjs checks against these. The roads don't
        #  depend on the houses: a second build settles on the same graph)
        gp = os.path.join(ROOT, 'routes', 'cities', 'longvalley.json')
        if os.path.exists(gp):
            G = json.load(open(gp))
            kl = (G.get('unit') or {}).get('latlon', 1e-6)
            undelta = lambda a: [v * kl for v in __import__('itertools').accumulate(a)]   # (js/graph.js decodeGraph)
            lat0, lon0 = LY.ORIGIN
            ky, kx = 110540.0, 111320.0 * math.cos(math.radians(lat0))
            for e in G['edges']:
                h, w = half_of(e.get('name', ''), e.get('kind', '')), KB_WALK.get(e.get('name', ''), 0)
                xy = [((lo - lon0) * kx, (la - lat0) * ky) for la, lo in zip(undelta(e['lat']), undelta(e['lon']))]
                if e.get('bridges'): pass
                for a, b in zip(xy, xy[1:]):
                    for f in (0, .25, .5, .75):
                        pts.append((a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f)); need.append(h + w)
        self.T, self.pts, self.need = cKDTree(pts), pts, need

    # -- tests
    def clear(self, ring, tol=0.15, min_clear=None):
        """Every probe point at least each nearby way's half width + sidewalk (− 0.15 m) from its centre."""
        for p in _probe(ring):
            for d, i in zip(*self.T.query(p, k=8)):
                if d - self.need[i] < -tol: return False
                if min_clear is not None and d - self.need[i] < min_clear: return False
        return True

    def free(self, ring, tol=0.15):
        if not self.clear(ring, tol): return False
        if self.near_wall(_probe(ring), 2.0): return False
        c = (sum(p[0] for p in ring) / len(ring), sum(p[1] for p in ring) / len(ring))
        if any(self.inside(x, y, k) for x, y in ring + [c] for k in self.LY.KB_KEEP): return False
        if any(_convex_overlap(ring, q) for q in self.polys): return False
        return True

    def variety_levels(self, levels):
        """[10 Dec, variety] A house's storeys: drawn from the row's choices, but rarely the same as its neighbour's (the
        roofline steps), and now and then one storey taller than the row allows (a tall narrow house, as on Burano)."""
        lv = int(self.r.choice(levels))
        if self._prev is not None and lv == self._prev and self.r.random() < .7:
            alt = [int(v) for v in set(levels) if int(v) != self._prev] or [lv + (1 if lv < 3 else -1)]
            lv = int(self.r.choice(alt))
        if self.r.random() < .12: lv += 1
        self._prev = lv
        return lv

    def add(self, ring, levels, **tags):
        self.polys.append(ring)
        self.out.append({'ring': ring, 'tags': {'building': 'terrace', 'building:levels': str(levels), **tags}})

    # -- the corner houses
    def corners(self, depth=(9.5, 11.5), levels=(2, 3, 3)):
        """At each junction and bend of the town's ways: a corner house in every sector between two arms 50–150° apart."""
        nodes = []
        for name, (kind, P, s, ctrl) in self.ways.items():
            for c in ctrl:
                if len(c) > 2 and c[2] is None: continue   # (_square's helper points: the bend's control point is the corner)
                if not self.inside(c[0], c[1], self.LY.KERBRUME_TOWN) or any(self.inside(c[0], c[1], k) for k in self.LY.KB_KEEP): continue
                if not any(math.dist(c[:2], n) < 3 for n in nodes): nodes.append((c[0], c[1]))
        made = 0
        for J in nodes:
            arms = []
            for name, (kind, P, s, ctrl) in self.ways.items():
                i = min(range(len(P)), key=lambda k: math.dist(P[k], J))
                if math.dist(P[i], J) > 3: continue
                for step in (-1, 1):   # (both ways out of a node the way runs through; one at its end)
                    j = i
                    while 0 <= j + step < len(P) and math.dist(P[j], J) < 14: j += step
                    if j == i: continue
                    arms.append((math.atan2(P[j][1] - J[1], P[j][0] - J[0]), _unit(_sub(P[j], J)), name, kind))
            if len(arms) < 2: continue
            arms.sort()
            for k in range(len(arms)):
                a, b = arms[k], arms[(k + 1) % len(arms)]
                gap = (b[0] - a[0]) % (2 * math.pi)
                if not (math.radians(55) < gap < math.radians(125)): continue
                if not (KB_WALK.get(a[2]) and KB_WALK.get(b[2])): continue   # (both streets built up: they carry sidewalks)
                ua, ub = a[1], b[1]
                na, nb = (-ua[1], ua[0]), (ub[1], -ub[0])   # (each arm's normal into the sector between them)
                oa, ob = front_off(a[2], a[3]), front_off(b[2], b[3])
                # the two front lines' crossing: J + na·oa + t·ua = J + nb·ob + u·ub
                pa, pb = _add(J, _mul(na, oa)), _add(J, _mul(nb, ob))
                den = ua[0] * ub[1] - ua[1] * ub[0]
                if abs(den) < 1e-6: continue
                d = _sub(pb, pa)
                t = (d[0] * ub[1] - d[1] * ub[0]) / den
                X = _add(pa, _mul(ua, t))
                bis = _unit(_add(ua, ub))
                Da, Db = self.r.uniform(*depth), self.r.uniform(*depth)
                for push in [0.0] + [0.5 * q for q in range(1, 13)]:   # (off a way rounding into the corner: back along the bisector)
                    Y = _add(X, _mul(bis, push))
                    ring = [Y, _add(Y, _mul(ua, Da)), _add(_add(Y, _mul(ua, Da)), _mul(ub, Db)), _add(Y, _mul(ub, Db))]
                    if self.free(ring):
                        self.add(ring, self.r.choice(levels)); made += 1
                        break
        return made

    # -- the rows
    def row(self, road_name, f0, f1, side, widths, depth, levels, off=None, min_w=4.5):
        """Houses shoulder to shoulder along a street (side 1: its left), fronts on its front line (or `off` m from a
        plain line — the rows backing onto the ramparts)."""
        if isinstance(road_name, str):
            kind, P, s, _ = self.ways.get(road_name) or (None, None, None, None)
            if P is None:
                rd = [r_ for r_ in self.LY.ROADS if r_[0] == road_name][0]
                _, kind, _, PP, _, s = self.LY.sample_road(rd); P = [(p[0], p[1]) for p in PP]
            o = front_off(road_name, kind) if off is None else off
        else:
            rd = ('kb:inner', 'residential', '', [(x, y, 0) for x, y in road_name], [])
            _, _, _, PP, _, s = self.LY.sample_road(rd); P = [(p[0], p[1]) for p in PP]
            o = off
        L = s[-1]

        def at(t):
            t = max(0.0, min(L, t))
            i = max(0, min(len(P) - 2, next((k for k, v in enumerate(s) if v >= t), len(s) - 1) - 1))
            f = (t - s[i]) / ((s[i + 1] - s[i]) or 1)
            p = (P[i][0] + (P[i + 1][0] - P[i][0]) * f, P[i][1] + (P[i + 1][1] - P[i][1]) * f)
            u = _unit(_sub(P[i + 1], P[i]))
            n = (-u[1] * side, u[0] * side)
            return _add(p, _mul(n, o)), n

        t, made = f0 * L, 0
        self._prev = None
        while t < f1 * L:
            w0 = self.r.uniform(*widths)
            if t + w0 > f1 * L: w0 = f1 * L - t
            if w0 < min_w: break
            dpt, lv, ok = self.r.uniform(*depth), self.variety_levels(levels), False
            # ([10 Dec, variety — user's photo of a Burano street: "variation in height, exact front") now and then a front
            #  stepped back off the line, 0.3–0.9 m: the row's face breaks into planes (only back: the sidewalk stays clear)
            jog = 0.0 if self.r.random() < .55 else self.r.uniform(.3, .9)
            for w in (w0, max(min_w, w0 * .7), min_w):   # (narrower on a bend, where a wide front's chord cuts the sidewalk)
                F0, n0 = at(t); F1, n1 = at(t + w)
                u = _unit(_sub(F1, F0)); v = (-u[1] * side, u[0] * side)
                if v[0] * n0[0] + v[1] * n0[1] < 0: v = (-v[0], -v[1])   # (away from the street)
                for j in ((jog, 0.0) if jog else (0.0,)):
                    A, B = _add(F0, _mul(v, j)), _add(F1, _mul(v, j))
                    ring = [A, B, _add(B, _mul(v, dpt - j * .5)), _add(A, _mul(v, dpt - j * .5))]
                    if math.dist(F0, F1) >= min_w - .3 and self.free(ring):
                        self.add(ring, lv); made += 1; t += w; ok = True
                        break
                if ok: break
            if not ok: t += 1.0   # (a bit on and try again: the row runs up to a corner house or a mouth, not a house short of it)
        return made
