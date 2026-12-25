"""Quays, bridges, causeways and floors, laid along the road and the water's edge as models of their own, about 90 m each (drawn with everything else in one batch). A piece keeps the compass: x east, z south, y the height over the sea; PIECES says where each stands.
 edge     the wall at every shore near the road: white coping, brick or stone, the green line of the tide
 ramp     a bridge's two sides: its arch over the water, its railing, the lower pavement beside it
 floor    the squares' paving"""
import math
import numpy as np
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union
from shapely.prepared import prep
from .forms import *
from . import plan
from .plan import BR, END, L, QUAY, S, at, find, height, off, reach, way
from . import land
TOP = QUAY + .27; PIECES = {}; OUTER = 5.05      # the pavement's height; a ramp's outer face, m from the road's middle
ROAD = LineString(L)


class Piece:
    def __init__(s, name, x, y): s.name, s.o = name, np.array((x, y)); s.m = {False: V(1), True: V(1)}; PIECES[name] = (x, y)
    def P(s, p, h): return (p[0] - s.o[0], h, -(p[1] - s.o[1]))
    def q(s, a, b, c, d, col, glow=0, gloss=0, far=True, near=True):
        for f, m in s.m.items():
            if (far if f else near): m.quad(a, b, c, d, col, glow, gloss, both=False)
    def look(s, want, a, b, c, d, col, **k):      # a face that looks the way it should, however its corners were named
        n = np.cross(np.subtract(b, a), np.subtract(d, a)); n = n if np.any(n) else np.cross(np.subtract(c, b), np.subtract(d, b)); s.q(*((a, b, c, d) if float(np.dot(n, want)) >= 0 else (b, a, d, c)), col, **k)
pieces = {}
def cell(p, kind, size=110):
    k = (kind, int(p[0] // size), int(p[1] // size)); 
    if k not in pieces: pieces[k] = Piece(f"{kind}{k[1]}_{k[2]}".replace('-', 'n'), (k[1] + .5) * size, (k[2] + .5) * size)
    return pieces[k]


def edges():
    """the walls at the water: only the shores a rider can see"""
    G = unary_union(land.LAND); near = prep(ROAD.buffer(430)); ramps = prep(unary_union([LineString([tuple(at(m)) for m in np.arange(b['m'] - b['gap'] - 1, b['m'] + b['gap'] + 1.1, 2)]).buffer(6.2, cap_style=2) for b in BR if b['kind'] != 'rialto'] + [LineString([tuple(at(m)) for m in np.arange(land.RIALTO - 19, land.RIALTO + 19.1, 2)]).buffer(11.4, cap_style=2)]))
    n, bad = 0, []; LANES = ROAD.buffer(4.7)
    for g in getattr(G, 'geoms', [G]):
        for ring in [g.exterior, *g.interiors]:
            ln = LineString(ring.coords).simplify(.12); P = []
            for a, b in zip(ln.coords, ln.coords[1:]):
                k = max(1, math.ceil(math.dist(a, b) / 14)); P += [(a[0] + (b[0] - a[0]) * i / k, a[1] + (b[1] - a[1]) * i / k) for i in range(k)]
            P = np.array(P + [P[0]]); ccw = ring.is_ccw == (ring is g.exterior)
            segs = []
            for a, b in zip(P, P[1:]):      # (no wall's end in a lane: cut where the carriageway and its pavement begin)
                q = LineString([a, b])
                if near.contains(q.centroid) and not ramps.contains(q.centroid) and q.distance(ROAD) < 4.7: segs += [tuple(np.array(v) for v in g_.coords) for g_ in (lambda r: getattr(r, 'geoms', [r]))(q.difference(LANES)) if g_.length > .3]
                else: segs.append((a, b))
            for i, (a, b) in enumerate(segs):
                mid = Point(*(a + b) / 2)
                if not near.contains(mid): continue
                if ROAD.distance(mid) < 4.6 and not ramps.contains(mid): bad.append(round(find(mid.x, mid.y))); continue      # (never a wall in a lane)
                u = (b - a) / (np.hypot(*(b - a)) + 1e-9); o = np.array((u[1], -u[0])) * (1 if ring.is_ccw else -1)      # o: out over the water
                if ring is not g.exterior: o = -o if ring.is_ccw == g.exterior.is_ccw else o
                if g.contains(Point(*((a + b) / 2 + o * .4))): o = -o
                c = cell((a + b) / 2, 'ed'); n += 1; W = lambda p, d, h: c.P(p + o * d, h); low = ramps.contains(mid); t = TOP if not low else -1; flip = (o[0] * u[1] - o[1] * u[0]) < 0; A, B = (a, b) if flip else (b, a)
                br = BRICK if (int(a[0] // 160) + int(a[1] // 160)) % 3 else '#c2b49c'
                if low: continue
                out = (o[0], 0, -o[1]); up = (0, 1, 0)
                for E, sg in ((a, -1), (b, 1)):      # a cut end is closed
                    if abs(ROAD.distance(Point(*E)) - 4.7) < .02: c.look((sg * u[0], 0, -sg * u[1]), W(E, -.75, -.7), W(E, .14, -.7), W(E, .14, t + .05), W(E, -.75, t + .05), ISTRIA2)
                c.look(out, W(A, 0, .75), W(B, 0, .75), W(B, 0, t - .32), W(A, 0, t - .32), tint(br, .92)); c.look(out, W(A, .05, -.7), W(B, .05, -.7), W(B, .03, .5), W(A, .03, .5), ALGA); c.look(out, W(A, .03, .5), W(B, .03, .5), W(B, 0, .78), W(A, 0, .78), tint(br, .72))
                c.look(out, W(A, .14, t - .34), W(B, .14, t - .34), W(B, .14, t + .05), W(A, .14, t + .05), ISTRIA); c.look(up, W(A, .14, t + .05), W(B, .14, t + .05), W(B, -.75, t + .05), W(A, -.75, t + .05), '#e4dccb'); c.look((-out[0], 0, -out[2]), W(A, -.75, t - .1), W(B, -.75, t - .1), W(B, -.75, t + .05), W(A, -.75, t + .05), ISTRIA2)
    if bad: print('  walls left out, they would have stood in the road at', sorted(set(bad)))
    return n


def lace(c, A, B, y0, y1, h, col, kind):      # a railing between two points; A, B on the map
    d = B - A; L_ = np.hypot(*d); u = d / L_; n = np.array((-u[1], u[0])); P = lambda t, y, o=0: c.P(A + d * t + n * o, y); at_ = lambda t: y0 + (y1 - y0) * t
    def slab(t0, t1, lo, hi, w, col, far=True):
        for s in (-1, 1): q = [P(t0, at_(t0) + lo, s * w), P(t1, at_(t1) + lo, s * w), P(t1, at_(t1) + hi, s * w), P(t0, at_(t0) + hi, s * w)]; c.look(tuple(np.array((n[0], 0, -n[1])) * s), *q, col, far=far)
        c.look((0, 1, 0), P(t0, at_(t0) + hi, -w), P(t1, at_(t1) + hi, -w), P(t1, at_(t1) + hi, w), P(t0, at_(t0) + hi, w), tint(col, 1.04), far=far)
    if kind == 'brick': slab(0, 1, -.1, h - .14, .16, BRICK); slab(0, 1, h - .14, h + .04, .25, ISTRIA); return
    if kind in ('wood', 'timber'):
        col = '#7a5638'; [slab(max(0, t - .09 / L_), min(1, t + .09 / L_), -.1, h + .14, .10, '#6a4a30') for t in (0, 1)]; slab(0, 1, h - .1, h + .03, .09, col); slab(0, 1, .38, .46, .05, col); slab(0, 1, -.12, .08, .12, '#5e4430')
        for i in range(max(1, round(L_ / 1.5))): t = (i + .5) / max(1, round(L_ / 1.5)); slab(t - .05 / L_, t + .05 / L_, 0, h - .05, .06, col, far=False)
        return
    slab(0, 1, h - .15, h + .03, .17, col); slab(0, 1, -.05, .12, .16, col); k = max(1, round(L_ / .38))
    for m, far in ((c.m[False], False),):
        for i in range(k): t = (i + .5) / k; x, y, z = np.round(np.array(P(t, at_(t) + .1)) * 50) / 50; m.lathe(x, y, z, [(.05, 0), (.085, .2), (.04, .45), (.06, h - .24)], 5, tint(col, .97))
    m = c.m[True]; [m.quad(P(0, at_(0) + .1, s * .04), P(1, at_(1) + .1, s * .04), P(1, at_(1) + h - .14, s * .04), P(0, at_(0) + h - .14, s * .04), tint(col, .84), both=True) for s in (1,)]
    slab(0, .2 / L_, -.05, h + .1, .2, col)


def ramps():
    for b in BR:
        if b['kind'] == 'rialto': continue
        R, g, M_ = reach(b) - 3, b['gap'], b['m']; c = Piece(f"br{int(M_)}", *at(M_)); pieces[('br', M_)] = c; kind = b['kind']; col = {'stone': ISTRIA, 'brick': BRICK, 'wood': '#7a5638', 'timber': '#7a5638', 'causeway': '#d8cfbd'}[kind]; crown = height(M_); step = 3.0
        T = np.unique(np.round(np.r_[np.arange(-R, R + .1, step), -g, g, np.linspace(-g, g, 13)], 2)); H = {t: height(M_ + t) for t in T}; base = -1.5; arch = crown - (.62 if kind != 'causeway' else .75); spring = .55
        def under(t):
            if abs(t) >= g: return base
            if kind == 'timber': return min(H.get(t, crown), crown) - .55
            k = math.sqrt(max(0, 1 - (t / g) ** 2)); return spring + (min(arch, height(M_ + t) - .5) - spring) * k
        for s in (-1, 1):
            q = lambda t, d=0: off(M_ + t, s * (OUTER + d))
            for t0, t1 in zip(T, T[1:]):
                a, e = q(t0), q(t1); o0, o1 = q(t0, .14), q(t1, .14); u0, u1 = under(t0 + 1e-6), under(t1 - 1e-6); P = c.P; rt = off(M_ + (t0 + t1) / 2, 1) - off(M_ + (t0 + t1) / 2, 0); face = (s * rt[0], 0, -s * rt[1]); Q = lambda A, B, C, D, col, **k: c.look(face, A, B, C, D, col, **k); inside = abs((t0 + t1) / 2) < g
                h0, h1 = H[t0] + .02, H[t1] + .02
                if max(h0, h1) < QUAY + .20 and not inside: continue      # (still level with the quay: its paving is enough)
                if inside or kind != 'timber': Q(P(a, u0), P(e, u1), P(e, h1), P(a, h0), col if kind in ('stone', 'brick', 'causeway') else '#5e4430')
                Q(P(o0, h0 - .28), P(o1, h1 - .28), P(o1, h1 + .1), P(o0, h0 + .1), ISTRIA if kind != 'timber' and kind != 'wood' else '#6a4a32')      # a white string at the road's level
                i0, i1 = q(t0, -.75), q(t1, -.75); c.look((0, 1, 0), P(i0, h0 + .1), P(i1, h1 + .1), P(o1, h1 + .1), P(o0, h0 + .1), '#d8cfbd' if kind not in ('wood', 'timber') else '#8a6848')
                if inside:      # the ring of the arch and what one sees under it
                    Q(P(q(t0, .09), u0), P(q(t1, .09), u1), P(q(t1, .09), u1 + .42), P(q(t0, .09), u0 + .42), ISTRIA if kind != 'timber' and kind != 'wood' else '#8a6040')
                    if s > 0: m0, m1 = off(M_ + t0, -OUTER), off(M_ + t1, -OUTER); c.look((0, -1, 0), P(m0, u0), P(m1, u1), P(e, u1), P(a, u0), '#8a7a68' if kind != 'timber' else '#4a3626')
                    if kind == 'wood' and abs(t0) < g - .1: Q(P(q(t0, .12), u0 + .4), P(q(t0, .12) + (q(t1, .12) - q(t0, .12)) * .16, u0 + .4), P(q(t0, .12) + (q(t1, .12) - q(t0, .12)) * .16, h0 - .3), P(q(t0, .12), h0 - .3), '#9a7048', far=False)
                if kind == 'timber' and int(round(t0 / 3)) % 2 == 0:
                    for m in c.m.values(): p = P(q(t0, -.3), -2.4); m.lathe(*p, [(.17, 0), (.16, 2.4 + h0 - .3)], 6, '#5a4632')
                if h0 > QUAY + .22 or h1 > QUAY + .22: lace(c, q(t0, -.12), q(t1, -.12), h0 + .1, h1 + .1, .95, ISTRIA if kind in ('stone', 'causeway') else col, 'brick' if kind == 'brick' else 'wood' if kind in ('wood', 'timber') else 'stone')
                # the lower pavement goes on beside the ramp, on the land
                if kind != 'causeway' and not inside:
                    rim = lambda t: land.EDGE if land.wet(M_ + t, s) else 8.9; f0, f1 = off(M_ + t0, s * rim(t0)), off(M_ + t1, s * rim(t1))
                    c.look((0, 1, 0), P(a, TOP), P(e, TOP), P(f1, TOP), P(f0, TOP), '#b9ad98')
            if kind not in ('timber',):
                for t in (-g, g):      # the abutment's face in the water
                    a, e = off(M_ + t, -OUTER), off(M_ + t, OUTER); w = (a, e); al = way(M_ + t) * (-1 if t > 0 else 1); al = (al[0], 0, -al[1]); c.look(al, P(w[0], -2.2), P(w[1], -2.2), P(w[1], spring + .1), P(w[0], spring + .1), tint(col, .7), far=False)
                    if s > 0 and kind != 'causeway':
                        for sg in (-1, 1): m0, m1 = off(M_ + t, sg * OUTER), off(M_ + t, sg * (land.EDGE if land.wet(M_ + t, sg) else 8.9)); W = (m0, m1); c.look(al, P(W[0], -1.5), P(W[1], -1.5), P(W[1], TOP), P(W[0], TOP), tint(BRICK, .85))


def lay(c, P_, col, h, glow=0, gloss=0):
    from shapely import constrained_delaunay_triangles as cdt
    for g in getattr(P_, 'geoms', [P_]):
        if g.geom_type != 'Polygon' or g.area < .02: continue
        for t in cdt(g).geoms:
            p = [np.array(v) for v in t.exterior.coords[:3]]; cr = (p[1] - p[0])[0] * (p[2] - p[0])[1] - (p[1] - p[0])[1] * (p[2] - p[0])[0]; p = p if cr > 0 else p[::-1]; [m.add([c.P(v, h) for v in p], [(0, 1, 0)] * 3, rgb(col), [0, 1, 2], glow, gloss) for m in c.m.values()]
FLOORS = []      # (polygon, colour, colour of the bands, their distance, their bearing): the squares
def floors():
    for i, (poly, y, col, bands, *how) in enumerate(FLOORS):
        c = Piece(f'fl{i}', *poly.centroid.coords[0]); pieces[('fl', i)] = c; x0, y0, x1, y1 = poly.bounds; sz = 6.0
        g_ = dict(glow=.07, gloss=.12) if how else {}; lay(c, poly, col, y, **g_)
        if bands: [lay(c, poly.intersection(b), bands[0] if not how else '#cbbfa8', y + .012, **({'glow': .04, 'gloss': .1} if how else {})) for b in bands[1]]; [lay(c, poly.intersection(b), tint(col, .86), y + .006) for b in bands[2]]


PAVED = unary_union([land.strip(a, b, -34, 34) for a, b in ((8292, 8364), (8410, 8470), (10480, 10540), (10594, 10700), (15286, 15345), (5230, 5262), (6338, 6376), (12676, 12716))])      # the open corners that carry a pattern of slabs
def aprons():
    """the ground between the pavement and whatever comes next, where no house and no square lies: paved in the towns, grass on the garden island"""
    from . import city; city.lay(); houses = [g for L_ in city.G.c.values() for g in L_ if not any(g is r_ for r_ in city.RI)]; tree = city.STRtree(houses); n = 0
    band = ROAD.buffer(34, cap_style=2).difference(ROAD.buffer(4.9, cap_style=2)).intersection(unary_union([land.TOWNS.difference(land.ISLA.difference(ROAD.buffer(13)).difference(land.LANDING)), land.WEDGE]).buffer(-.7)).union(land.WEDGE.difference(ROAD.buffer(5.8, cap_style=2)).buffer(0)); taken = unary_union([houses[i].buffer(.02) for i in sorted(set(tree.query(band)))] + [strip_ for strip_ in (Polygon(f[0].exterior) if f[0].geom_type == 'Polygon' else f[0] for f in FLOORS)]); ramps_ = unary_union([LineString([tuple(at(m)) for m in np.arange(b['m'] - reach(b), b['m'] + reach(b) + 1, 4)]).buffer(5.05 if b['kind'] != 'rialto' else 11.2, cap_style=2) for b in BR]); band = band.difference(taken).difference(ramps_).simplify(.15)
    x0, y0, x1, y1 = band.bounds
    for i in range(int(x0 // 110), int(x1 // 110) + 1):
        for j in range(int(y0 // 110), int(y1 // 110) + 1):
            q = band.intersection(box(i * 110, j * 110, i * 110 + 110, j * 110 + 110))
            for g in getattr(q, 'geoms', [q]):
                if g.geom_type != 'Polygon' or g.area <= 1.5: continue
                c = cell(g.representative_point().coords[0], 'ap'); green = land.ISLA.contains(g.representative_point()) and not land.LANDING.intersects(g.representative_point()) or land.WEDGE.contains(g.representative_point()); lay(c, g, '#5f7c38' if green else '#b9ad98', TOP - .05); n += 1
                pz = None if green else g.intersection(PAVED)
                if pz is not None and pz.area > 2: x0_, y0_, x1_, y1_ = pz.bounds; lay(c, pz.intersection(unary_union([box(x - .03, y0_, x + .03, y1_) for x in np.arange(math.ceil(x0_ / 1.9) * 1.9, x1_, 1.9)] + [box(x0_, y - .03, x1_, y + .03) for y in np.arange(math.ceil(y0_ / 1.2) * 1.2, y1_, 1.2)])), '#9c917d', TOP - .03)
    print('  bare ground covered:', n, 'pieces')


def build():
    pieces.clear(); PIECES.clear(); from . import city; city.floors_wanted(FLOORS); n = edges(); ramps(); floors(); aprons(); print(f'  {n} lengths of quay wall, {len(pieces)} pieces')
    for p in pieces.values():
        if p.name[:2] in ('br', 'ed', 'ap'): [setattr(m, 'fine', 100) for m in p.m.values()]
    return {p.name: (lambda far, p=p: p.m[bool(far)]) for p in pieces.values() if p.m[False].V}, {p.name: 2600 if p.name.startswith('ed') else 5000 if p.name.startswith(('fl',)) else 3200 for p in pieces.values()}
