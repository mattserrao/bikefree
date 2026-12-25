#!/usr/bin/env python3
"""Big Sur's white arches, cast along the road's own line (way.py), so that deck, rail and road never part: two ribs, columns that stand on them joined by little arches, two great towers where the arch springs, piers on both banks. Each stands at its reference metre, x east, z south, y 0 at the road there.
  bs_bixby_bridge · bs_rocky_bridge · bs_granite_bridge · bs_garrapata_bridge      python3 tools/bigsur/bridgekit.py      → models/bigsur/bridges.json"""
import gzip, json, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pittsburgh_kit import M
from bigsur import way as W
from bigsur.kitlib import pack, SCALE, ROOT, mix
# name: from, to, the arch's middle, half its span, how deep under the road it springs, the crown's depth, towers' half thickness, ribs' width, the piers' spacing
ARCHES = {'bixby': dict(a=15606, b=15800, mid=15704, half=57, spring=50, crown=4.6, tower=3.4, rib=2.3, bay=7.6), 'rocky': dict(a=14538, b=14664, mid=14587, half=33, spring=27, crown=3.6, tower=2.3, rib=1.8, bay=6.6),
          'granite': dict(a=7672, b=7772, mid=7714, half=27, spring=18.5, crown=3.2, tower=1.9, rib=1.6, bay=5.9), 'garrapata': dict(a=9900, b=9992, mid=9937, half=27, spring=17.5, crown=3.2, tower=1.9, rib=1.6, bay=5.9),
          # (the small ones, a deck on piers with the same rail)
          'wildcat': dict(a=207, b=245, mid=226, bay=9.0), 'malpaso': dict(a=2031, b=2095, mid=2063, bay=10.5), 'soberanes': dict(a=5256, b=5309, mid=5282, bay=9.5), 'littlesur': dict(a=20965, b=21083, mid=21024, bay=13.0)}
C1, C2, C3, DARK = '#e2dac8', '#d3cab6', '#ece5d5', '#b3a892'; HALF = 5.2


class Bridge:
    def __init__(s, q, ground, seed=3): s.q = q; s.x0, s.y0 = W.xy(*W.at(q['mid'])); s.z0 = W.ele(q['mid']); s.g = ground; s.m = M(seed)

    def p(s, m, right=0., up=0.):
        """a point `up` m over the road's own surface"""
        i = m / 2; k = min(int(i), len(W.Q) - 2); f = i - k; c = W.Q[k] * (1 - f) + W.Q[k + 1] * f; d = W.D[k] * (1 - f) + W.D[k + 1] * f; h = W.H[k] * (1 - f) + W.H[k + 1] * f
        return np.array([c[0] + d[1] * right - s.x0, h + up - s.z0, -(c[1] - d[0] * right - s.y0)])

    def foot(s, m, right=0.): c = s.p(m, right); return s.g(*W.ll(c[0] + s.x0, s.y0 - c[2])) - s.z0

    def span(s, m0, m1, r0, r1, t0, t1, b0, b1, col, ends=False, top=True, bottom=True):
        """a piece from m0 to m1, between r0 and r1 right of the middle, its top and underside given as heights over the model's zero at both ends"""
        P = lambda m, r, y: np.array([s.p(m, r)[0], y, s.p(m, r)[2]]); A = [P(m0, r0, t0), P(m1, r0, t1), P(m1, r1, t1), P(m0, r1, t0)]; B = [P(m0, r0, b0), P(m1, r0, b1), P(m1, r1, b1), P(m0, r1, b0)]; under = mix(col, '#8d8574', .5)
        up = np.cross(A[1] - A[0], A[3] - A[0])[1] > 0; mid = (A[0] + A[2] + B[0] + B[2]) / 4
        if top: s.m.quad(*(A if up else A[::-1]), col)
        if bottom: s.m.quad(*(B[::-1] if up else B), under)
        faces = [(A[0], A[1], B[1], B[0]), (A[2], A[3], B[3], B[2])] + ([(A[3], A[0], B[0], B[3]), (A[1], A[2], B[2], B[1])] if ends else [])
        for a, b, c, d in faces: out = np.cross(b - a, d - a) @ ((a + c) / 2 - mid) > 0; s.m.quad(*((a, b, c, d) if out else (d, c, b, a)), col)

    def post(s, m, r, w, d, top, bot, col, taper=0):
        """an upright: w across the road, d along it"""
        if top - bot < .2: return
        c = s.p(m, r); f = s.p(m + .5) - s.p(m - .5); yaw = math.atan2(f[0], f[2])
        if not taper: s.m.box(c[0], bot, c[2], w, top - bot, d, col, yaw=yaw); return
        n = max(2, int((top - bot) / 9)); y = bot
        for i in range(n): h = (top - bot) / n; k = 1 + taper * (1 - (i + .5) / n); s.m.box(c[0], y, c[2], w * k, h + .01, d * k, col, yaw=yaw); y += h

    def head(s, u, v, r):
        """the flat little arch under the beam between two columns"""
        n = 5; f = lambda t: 1.5 * (abs(2 * t - 1) ** 2.4)
        for i in range(n): t0, t1 = i / n, (i + 1) / n; a, b = u + (v - u) * t0, u + (v - u) * t1; ya, yb = s.p(a, 0, -1.7)[1], s.p(b, 0, -1.7)[1]; s.span(a, b, r - .4, r + .4, ya, yb, ya - f(t0) - .05, yb - f(t1) - .05, C2, top=False)

    def build(s, lod=0):
        q = s.q; a, b, mid, H = q['a'], q['b'], q['mid'], q.get('half', 0); R = 3.15; y = lambda m, up=0: s.p(m, 0, up)[1]; step = (4, 8)[lod]; ms = np.append(np.arange(a - 5, b + 5, step), b + 5)
        for u, v in zip(ms[:-1], ms[1:]):
            s.span(u, v, -HALF, HALF, y(u, -.03), y(v, -.03), y(u, -.55), y(v, -.55), C1)
            for sd in (-1, 1):
                lo, hi = sorted((sd * (HALF - .02), sd * (HALF + .32))); s.span(u, v, lo, hi, y(u, .05), y(v, .05), y(u, -.40), y(v, -.40), C3)
                lo, hi = sd * R - .9, sd * R + .9; s.span(u, v, lo, hi, y(u, -.5), y(v, -.5), y(u, -1.75), y(v, -1.75), C2, top=False)
                # the open rail: a kerb, a cap, a pillar at every second joint
                o = sd * (HALF - .12); lo, hi = o - .17, o + .17; s.span(u, v, lo, hi, y(u, .34), y(v, .34), y(u, -.1), y(v, -.1), C1, bottom=False); s.span(u, v, lo - .05, hi + .05, y(u, 1.12), y(v, 1.12), y(u, .90), y(v, .90), C3)
                if lod: [s.post(u + (v - u) * k / 6, o, .24, .44, y(u + (v - u) * k / 6, .95), y(u + (v - u) * k / 6, .2), C1) for k in range(6)]; continue
                for k in range(5): t = u + (v - u) * k / 5; s.post(t, o, .24 if k else .46, .30 if k else .62, y(t, .95 if k else 1.24), y(t, .2), C1 if k else C3)
        for e, w in ((a - 5, 1), (b + 5, -1)):      # where the rail ends: a pillar, and a wall under it into the bank
            for sd in (-1, 1):
                o = sd * (HALF - .10); s.post(e + .4 * w, o, .62, .9, y(e, 1.34), y(e, -.4), C3); lo, hi = sorted((o - .24, o + .24)); s.span(*sorted((e, e + 7 * w)), lo, hi, y(min(e, e + 7 * w), .1), y(max(e, e + 7 * w), .1), y(e, -4.5), y(e, -4.5), C2, ends=True, top=False)
        if not H:      # a deck on piers
            n = max(1, round((b - a) / bay0)) if (bay0 := q['bay']) else 1
            for i in range(1, n):
                m = a + (b - a) * i / n; g = min(s.foot(m, r) for r in (-R, R)); top = y(m, -1.7)
                if top - g < .6: continue
                for sd in (-1, 1): s.post(m, sd * R, 1.2, 1.1, top, g - 2, C2)
                s.span(m - .7, m + .7, -R - 1, R + 1, top, top, top - .9, top - .9, C2)
            return s.m
        arch = lambda m: -q['spring'] + (q['spring'] - q['crown']) * (1 - abs((m - mid) / H) ** 2.15); base = y(mid); thick = lambda m: q['rib'] * (1.0 + .75 * abs((m - mid) / H) ** 1.6)
        A = np.linspace(mid - H, mid + H, (30, 16)[lod] + 1)
        for u, v in zip(A[:-1], A[1:]):
            for sd in (-1, 1): s.span(u, v, sd * R - q['rib'] * .52, sd * R + q['rib'] * .52, base + arch(u), base + arch(v), base + arch(u) - thick(u), base + arch(v) - thick(v), C1)
        bay = q['bay']; k = int((H - 3) // bay); cols = [mid + bay * i for i in range(-k, k + 1)]
        for m in cols:
            top = y(m, -1.7); bot = base + arch(m) - .3
            if top - bot < .8: continue
            for sd in (-1, 1): s.post(m, sd * R, 1.05, 1.0, top, bot, C2)
            if not lod and top - bot > 3: s.span(m - .4, m + .4, -R, R, top, top, top - .9, top - .9, C2)
            for yy in np.arange(top - 11, bot + 3, -11): s.span(m - .32, m + .32, -R, R, yy, yy, yy - .75, yy - .75, C2)
        if not lod:      # the little arches between the columns' heads, and the struts between the ribs
            for u, v in zip(cols[:-1], cols[1:]):
                if y(u, -1.7) - base - arch(u) < 1.6 and y(v, -1.7) - base - arch(v) < 1.6: continue
                for sd in (-1, 1): s.head(u, v, sd * R)
            for m in np.arange(mid - H + 5, mid + H - 4, 9.5): s.span(m - .6, m + .6, -R, R, base + arch(m) - .3, base + arch(m) - .3, base + arch(m) - 1.4, base + arch(m) - 1.4, C2)
        for e in (-1, 1):      # the two towers, from the canyon's wall to the deck
            m = mid + e * (H + q['tower'] * .55); t = q['tower']; g = min(s.foot(m, r) for r in (-4, 0, 4)) - 3; top = y(m, -.5)
            for sd in (-1, 1): s.post(m, sd * (R + .55), 3.0, t * 2, top, g, C1, taper=.16); s.post(m, sd * (R + .55), 1.3, t * 2 + .7, top, g, C3, taper=.16); s.post(m, sd * (HALF + .16), .86, t * .8, y(m, 1.46), y(m, -3.4), C3); s.post(m, sd * (HALF + .16), 1.0, t * .8 + .16, y(m, 1.56), y(m, 1.42), C1)
            for yy in np.arange(top - 6, g + 6, -15): s.span(m - t * .7, m + t * .7, -R, R, yy, yy, yy - 2.2, yy - 2.2, C2)
        for side, lim in ((-1, a), (1, b)):      # the piers on the banks
            m = mid + side * (H + q['tower'] * 1.6 + bay * 1.1); was = mid + side * (H + q['tower'] * 1.4)
            while (m - lim) * side < 3:
                g = min(s.foot(m, r) for r in (-R, R)); top = y(m, -1.7)
                if top - g > .8:
                    for sd in (-1, 1): s.post(m, sd * R, 1.25, 1.15, top, g - 2, C2)
                    for yy in np.arange(top, g + 1, -11): s.span(m - .4, m + .4, -R, R, yy, yy, yy - .9, yy - .9, C2)
                    if not lod: [s.head(min(was, m), max(was, m), sd * R) for sd in (-1, 1)]
                was = m; m += side * bay * 1.1
        return s.m


if __name__ == '__main__':
    from amalfi.ground import sampler; from citylib.grid_edit import Grid
    g = sampler(Grid(os.path.join(ROOT, 'routes/scenes/bigsur-terrain.grid.bin.gz'))); A = {}
    for n, q in ARCHES.items(): A[f'bs_{n}_bridge'] = pack(Bridge(q, g).build(0)); A[f'bs_{n}_bridge-lod2'] = pack(Bridge(q, g).build(1))
    p = os.path.join(ROOT, 'models/bigsur/bridges.json'); json.dump({'format': 'bikefree-scenery-1', 'positionScale': SCALE, 'note': "Big Sur's arches: tools/bigsur/bridgekit.py", 'assets': A}, open(p, 'w'), separators=(',', ':')); print(os.path.getsize(p) // 1024, 'kB,', len(gzip.compress(open(p, 'rb').read(), 6, mtime=0)) // 1024, 'zipped', {k: v['triangles'] for k, v in A.items()})
