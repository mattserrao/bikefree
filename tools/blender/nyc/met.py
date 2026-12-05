"""NYC — the Metropolitan Museum's park side and the Guggenheim (models/nyc/museums.json), user 5 Dec 2026 (item 2).
  nyc_met    the Met on its OSM outline (the footprint, 305 m along Fifth Avenue): the limestone mass in 6 m panels with a
             cornice, window reveals as geometry (recessed openings, stone sills), the Sackler Wing's slanting glass wall
             round the Temple of Dendur (mullioned panes leaning in, a glazed roof), the low Lehman Wing under glass
             pyramids, the American Wing's glazed court
  nyc_gugg   the Guggenheim (Frank Lloyd Wright, 1959): the rotunda — seven widening white rings with their ledges — under
             its ribbed glass dome, and the 1992 annex tower with its dark window bands
Origin: each outline's middle (OSM), Z up, ground at 0; the Met's walls are built to the OSM footprint, so the model is
placed at its centre with no turn.     $BLENDER_PY tools/blender/nyc/met.py
"""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kitlib as K
import skyline_spec as SP

LIME = '#d3c8b0'; LIME_D = '#b9b09b'; GLASS = '#6f8f9c'; MULL = '#4d575c'; ROOFC = '#8e8d88'; DARK = '#2b2f33'


class Soup:
    """Faces by tint → one Blender object each."""
    def __init__(self): self.d = {}
    def f(self, verts, tint):
        v, f = self.d.setdefault(tint, ([], []))
        b = len(v); v.extend(verts); f.append(tuple(range(b, b + len(verts))))
    def objs(self, prefix):
        out = []
        for i, (tint, (v, f)) in enumerate(self.d.items()):
            o = K.from_pydata(v, f, tint, f'{prefix}{i}'); o['flat'] = True; out.append(o)
        return out


def shade(hexc, k):
    c = K.rgb(hexc); return tuple(max(0, min(1, v * k)) for v in c)


def tint(hexc, k): r = shade(hexc, k); return '#%02x%02x%02x' % tuple(round(v * 255) for v in r)


def ring_local(key, rot=False):
    o = SP.OSM[key]; la0, lo0 = o['center']
    return SP.ccw([((lo - lo0) * SP.KX, (la - la0) * SP.KY) for la, lo in o['ring']]), (la0, lo0)


def to_sa(p): return (p[0] * SP.ST[0] + p[1] * SP.ST[1], p[0] * SP.AV[0] + p[1] * SP.AV[1])
def from_sa(s, a): return (s * SP.ST[0] + a * SP.AV[0], s * SP.ST[1] + a * SP.AV[1])


def met():
    rnd = random.Random(7); ring, _ = ring_local('met'); S = Soup(); n = len(ring)
    box = lambda p, lo, hi: lo[0] <= p[0] <= hi[0] and lo[1] <= p[1] <= hi[1]
    Hmain = 21.0
    glass_edges = set()
    for i in range(n):
        p, q = ring[i], ring[(i + 1) % n]; a, b = to_sa(p), to_sa(q)
        if a[0] < -44 and b[0] < -44 and abs(a[1]) <= 30 and abs(b[1]) <= 30 and math.hypot(q[0] - p[0], q[1] - p[1]) > 2: glass_edges.add(i)
    for i in range(n):
        p, q = ring[i], ring[(i + 1) % n]; L = math.hypot(q[0] - p[0], q[1] - p[1])
        if L < .5: continue
        ux, uy = (q[0] - p[0]) / L, (q[1] - p[1]) / L; nx, ny = uy, -ux   # outward (CCW ring)
        mid = to_sa(((p[0] + q[0]) / 2, (p[1] + q[1]) / 2))
        lehman = box(mid, (-62, -143), (-3, -86)); american = box(mid, (-63, 86), (-2, 142))
        H = 12.5 if lehman else 15.0 if american else Hmain
        if i in glass_edges:
            # the Sackler Wing: panes leaning in 4 m over 24 m, a mullion every 1.4 m
            cs = (-80, 0); ci = from_sa(*cs); Ht = 24.0
            npn = max(1, int(L / 1.4))
            for k in range(npn):
                t0, t1 = k / npn, (k + 1) / npn
                P0 = (p[0] + (q[0] - p[0]) * t0, p[1] + (q[1] - p[1]) * t0); P1 = (p[0] + (q[0] - p[0]) * t1, p[1] + (q[1] - p[1]) * t1)
                lean = lambda P: (P[0] - nx * 4.0, P[1] - ny * 4.0)
                T0, T1 = lean(P0), lean(P1)
                # the pane in three bands: the dark interior low down, the glass, the sky's reflection at the head
                at = lambda A_, B_, f: (A_[0] + (B_[0] - A_[0]) * f, A_[1] + (B_[1] - A_[1]) * f, Ht * f)
                for f0, f1, col in ((0, .3, '#2b3a41'), (.3, .72, '#587684'), (.72, 1, '#a3bfcc')):
                    a0, a1, b0, b1 = at(P0, T0, f0), at(P1, T1, f0), at(P1, T1, f1), at(P0, T0, f1)
                    S.f([a0, a1, b0, b1], tint(col, .94 + rnd.random() * .12))
                # the mullion: a bar .14 wide standing .1 proud of the glass, and a transom every 6 m
                o_ = lambda P_, d: (P_[0] + nx * d, P_[1] + ny * d)
                m0, m1 = (P0[0] + ux * .0, P0[1] + uy * .0), (P0[0] + ux * .14, P0[1] + uy * .14)
                M0, M1 = lean(m0), lean(m1)
                S.f([(*o_(m0, .1), 0.0), (*o_(m1, .1), 0.0), (*o_(M1, .1), Ht), (*o_(M0, .1), Ht)], MULL)
                for zt in (6.0, 12.0, 18.0):
                    f = zt / Ht; l0, l1 = at(P0, T0, f), at(P1, T1, f); l2, l3 = at(P1, T1, f + .012), at(P0, T0, f + .012)
                    S.f([(*o_((l0[0], l0[1]), .09), l0[2]), (*o_((l1[0], l1[1]), .09), l1[2]), (*o_((l2[0], l2[1]), .09), l2[2]), (*o_((l3[0], l3[1]), .09), l3[2])], MULL)
            # the glazed roof: a shallow slope back to the wall's top
            S.f([(p[0] - nx * 4.0, p[1] - ny * 4.0, Ht), (q[0] - nx * 4.0, q[1] - ny * 4.0, Ht), (q[0] - nx * 14, q[1] - ny * 14, Ht + 3.5), (p[0] - nx * 14, p[1] - ny * 14, Ht + 3.5)], tint('#7d9aa8', .85))
            continue
        # limestone panels, three courses
        npn = max(1, round(L / 6.0)); cour = [0, H * .34, H * .67, H]
        for k in range(npn):
            t0, t1 = k / npn, (k + 1) / npn
            P0 = (p[0] + (q[0] - p[0]) * t0, p[1] + (q[1] - p[1]) * t0); P1 = (p[0] + (q[0] - p[0]) * t1, p[1] + (q[1] - p[1]) * t1)
            for c in range(3):
                S.f([(*P0, cour[c]), (*P1, cour[c]), (*P1, cour[c + 1]), (*P0, cour[c + 1])], tint(LIME, .93 + rnd.random() * .12 - c * .015))
        # relief: a plinth course and a pilaster at each panel joint (.5 m wide, .35 proud), so the wall has depth in any light
        if not lehman:
            Q = lambda sx, d, z: (p[0] + ux * sx + nx * d, p[1] + uy * sx + ny * d, z)
            S.f([Q(0, .3, 0), Q(L, .3, 0), Q(L, .3, 1.3), Q(0, .3, 1.3)], tint(LIME_D, .82))
            S.f([Q(0, .3, 1.3), Q(L, .3, 1.3), Q(L, 0, 1.3), Q(0, 0, 1.3)], tint(LIME_D, 1.05))
            for k in range(1, npn):
                c = L * k / npn; w = .25
                S.f([Q(c - w, .35, 0), Q(c + w, .35, 0), Q(c + w, .35, H - .4), Q(c - w, .35, H - .4)], tint(LIME, 1.04))
                S.f([Q(c - w, 0, 0), Q(c - w, .35, 0), Q(c - w, .35, H - .4), Q(c - w, 0, H - .4)], tint(LIME, .66))
                S.f([Q(c + w, .35, 0), Q(c + w, 0, 0), Q(c + w, 0, H - .4), Q(c + w, .35, H - .4)], tint(LIME, .86))
        # window reveals: a tall opening every 7 m on the walls off Fifth Avenue's long face
        if L > 8 and not (nx * SP.ST[0] + ny * SP.ST[1] > .9):
            for k in range(int((L - 4) // 7) + 1):
                c = 3.0 + k * 7.0
                if c + 1.2 > L: break
                w0, w1 = c - 1.0, c + 1.0; z0, z1 = 4.5, min(H - 5.5, 13.0)
                if z1 - z0 < 3: continue
                A = lambda s, d, z: (p[0] + ux * s - nx * d, p[1] + uy * s - ny * d, z)
                dp = .7
                S.f([A(w0, dp, z0), A(w1, dp, z0), A(w1, dp, z1), A(w0, dp, z1)], DARK)                                  # the glass at the back of the reveal
                S.f([A(w0, 0, z0), A(w0, dp, z0), A(w0, dp, z1), A(w0, 0, z1)], tint(LIME, .62))                         # left jamb
                S.f([A(w1, dp, z0), A(w1, 0, z0), A(w1, 0, z1), A(w1, dp, z1)], tint(LIME, .8))                          # right jamb
                S.f([A(w0, 0, z1), A(w0, dp, z1), A(w1, dp, z1), A(w1, 0, z1)], tint(LIME, .55))                         # the head
                S.f([A(w0 - .25, -.28, z0 - .35), A(w1 + .25, -.28, z0 - .35), A(w1 + .25, -.28, z0), A(w0 - .25, -.28, z0)], tint(LIME, 1.05))   # the sill's face
                S.f([A(w0 - .25, -.28, z0), A(w1 + .25, -.28, z0), A(w1 + .25, 0, z0), A(w0 - .25, 0, z0)], tint(LIME, 1.1))               # …and top
        # cornice: a band standing .35 proud at the top
        if not lehman and not american:
            A2 = lambda s, d, z: (p[0] + ux * s - nx * d, p[1] + uy * s - ny * d, z)
            S.f([A2(0, -.4, H - 1.5), A2(L, -.4, H - 1.5), A2(L, -.4, H + .2), A2(0, -.4, H + .2)], tint(LIME_D, 1.04))
            S.f([A2(0, 0, H - 1.5), A2(L, 0, H - 1.5), A2(L, -.4, H - 1.5), A2(0, -.4, H - 1.5)], tint(LIME_D, .6))
            S.f([A2(0, -.4, H + .2), A2(L, -.4, H + .2), A2(L, 0, H + .2), A2(0, 0, H + .2)], tint(LIME_D, 1.1))
    # the roof: Blender triangulates the outline (concave) — flat grey, the cornice just under it
    S.f([(x, y, Hmain + .2) for x, y in ring], ROOFC)
    # the Lehman Wing's glass pyramids and the American Wing's court
    for sa in ((-33, -112), (-33, -126), (-48, -105)):
        c = from_sa(*sa); r = 7.0
        base = [(c[0] + sx * r * SP.ST[0] * 1 + sd * r * SP.AV[0], c[1] + sx * r * SP.ST[1] + sd * r * SP.AV[1]) for sx, sd in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        for k in range(4):
            a, b = base[k], base[(k + 1) % 4]; S.f([(*a, 12.7), (*b, 12.7), (c[0], c[1], 19.5)], tint(GLASS, .88 + .05 * k))
    c = from_sa(-32, 114)
    for sx in (-1,):
        pass
    r1, r2 = 20.0, 11.0
    cs = [(c[0] + sx * r1 * SP.ST[0] + sd * r2 * SP.AV[0], c[1] + sx * r1 * SP.ST[1] + sd * r2 * SP.AV[1]) for sx, sd in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    ridge = [from_sa(-32 - 20, 114), from_sa(-32 + 20, 114)]
    S.f([(*cs[0], 15.2), (*cs[1], 15.2), (*ridge[1], 22.0), (*ridge[0], 22.0)], tint(GLASS, .9))
    S.f([(*cs[3], 15.2), (*ridge[0], 22.0), (*ridge[1], 22.0), (*cs[2], 15.2)][::1], tint(GLASS, .8))
    return S.objs('met')


def gugg():
    S = Soup(); rnd = random.Random(3)
    # the rotunda: seven widening rings (r 14 → 19.5 over 28 m), a ledge at the top of each
    seg = 28; R = lambda z: 14.0 + 5.5 * z / 28.0
    for k in range(7):
        z0, z1 = k * 4.0, (k + 1) * 4.0 - .45
        for j in range(seg):
            a0, a1 = 2 * math.pi * j / seg, 2 * math.pi * (j + 1) / seg
            P = lambda a, r, z: (r * math.cos(a), r * math.sin(a), z)
            S.f([P(a0, R(z0), z0), P(a1, R(z0), z0), P(a1, R(z1), z1), P(a0, R(z1), z1)], tint('#ece7da', .96 + rnd.random() * .06))
            S.f([P(a0, R(z1), z1), P(a1, R(z1), z1), P(a1, R(z1 + .45) + .35, z1 + .45), P(a0, R(z1 + .45) + .35, z1 + .45)], tint('#c9c3b2', .9))        # the ledge's face
            S.f([P(a0, R(z1 + .45) + .35, z1 + .45), P(a1, R(z1 + .45) + .35, z1 + .45), P(a1, R(z1 + .45), z1 + .45), P(a0, R(z1 + .45), z1 + .45)], tint('#d8d2c2', 1))
    # the dome: a ribbed glass crown over the top ring
    top = 28.0; rt = R(top) - .6
    for j in range(seg):
        a0, a1 = 2 * math.pi * j / seg, 2 * math.pi * (j + 1) / seg
        prev = (rt, top)
        for s in range(1, 5):
            t = s / 4; r = rt * math.cos(t * math.pi / 2 * .9); z = top + 4.2 * math.sin(t * math.pi / 2)
            P = lambda a, rr, zz: (rr * math.cos(a), rr * math.sin(a), zz)
            S.f([P(a0, prev[0], prev[1]), P(a1, prev[0], prev[1]), P(a1, r, z), P(a0, r, z)], tint('#a9c3cb', .95 if j % 2 else .85)); prev = (r, z)
        if j % 2 == 0:
            S.f([(rt * math.cos(a0), rt * math.sin(a0), top), (rt * math.cos(a0) * .98, rt * math.sin(a0) * .98, top + .05), (0, 0, top + 4.3)], tint('#d3d6d6', 1))
    # the low entrance range on the avenue side: a drum of 4 m
    for j in range(20):
        a0, a1 = math.pi * .55 + math.pi * .9 * j / 20, math.pi * .55 + math.pi * .9 * (j + 1) / 20
        P = lambda a, r, z: (r * math.cos(a), r * math.sin(a), z)
        S.f([P(a0, 20.6, 0), P(a1, 20.6, 0), P(a1, 20.6, 4.2), P(a0, 20.6, 4.2)], tint('#e3ddcd', .97))
    # the annex tower (1992): 30 × 30 m, 41.6 m, dark window bands
    cx, cy = from_sa(2, 27); w = 15; Ht = 41.6
    rect = [(cx + sx * w * SP.ST[0] + sd * w * SP.AV[0], cy + sx * w * SP.ST[1] + sd * w * SP.AV[1]) for sx, sd in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for i in range(4):
        p, q = rect[i], rect[(i + 1) % 4]
        S.f([(*p, 0.0), (*q, 0.0), (*q, Ht), (*p, Ht)], tint('#e1ddd0', .98 + rnd.random() * .03))
        L = math.hypot(q[0] - p[0], q[1] - p[1]); ux, uy = (q[0] - p[0]) / L, (q[1] - p[1]) / L; nx, ny = uy, -ux
        for z in range(3, int(Ht) - 3, 5):
            for k in range(5):
                a0 = 1.0 + k * 5.8; a1 = a0 + 4.6
                if a1 > L - .6: break
                S.f([(p[0] + ux * a0 + nx * .08, p[1] + uy * a0 + ny * .08, z), (p[0] + ux * a1 + nx * .08, p[1] + uy * a1 + ny * .08, z), (p[0] + ux * a1 + nx * .08, p[1] + uy * a1 + ny * .08, z + 2.4), (p[0] + ux * a0 + nx * .08, p[1] + uy * a0 + ny * .08, z + 2.4)], tint('#454d54', .9 + rnd.random() * .25))
    S.f([(*r_, Ht + .2) for r_ in rect], '#9a9892')
    return S.objs('gugg')


if __name__ == '__main__':
    K.reset(); m = met()
    K.reset(); g = gugg()
    # (two resets: each asset's objects are exported from its own scene — build again, export together)
    K.reset(); m = met(); mo = list(m)
    g = gugg()
    K.export('models/nyc/museums.json', {'nyc_met': mo, 'nyc_gugg': g}, lods=(1.0, .5, .15), scale=50, note='NYC: the Met park side and the Guggenheim (tools/blender/nyc/met.py)')
