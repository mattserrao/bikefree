"""A row of vines in leaf, for any kit. [tree pilot, 20 Dec 2026; shared 20 Dec]

    from vines import hedge;  hedge(M, x0, x1, y, lod, random, leaves a metre, bx, z=0 (the ground), colours=LOOF)
"""
import math

LOOF = ('#5f7d30', '#6f8a38', '#7d9642', '#8aa24a', '#a39a44')
def hedge(M, x0, x1, y, lod, R, per, bx, z0=0., LOOF=LOOF):
    """[tree pilot, 20 Dec 2026] a row of vines in leaf: a thin dark heart, and over it leaves of their own, each at its own angle, with shoots standing out of the top (they were folded boxes)."""
    n = max(1, round((x1 - x0) / (2.4, 4, 12)[lod]))
    for k in range(n):
        a, b = x0 + (x1 - x0) * k / n, x0 + (x1 - x0) * (k + 1) / n; w, t = (.12, 1.15) if lod < 2 else (.34, 1.4); bx(M, a, b, y - w, y + w, z0 + .5, z0 + t + R.uniform(-.06, .08), ('#56722d', '#56722d', '#66823a')[lod])
    if lod == 2: return
    for k in range(round((x1 - x0) * per)):
        x = R.uniform(x0, x1); u = R.random(); z = z0 + .48 + .95 * u ** .8 + (R.uniform(.05, .4) if R.random() < .12 else 0); s = R.choice((-1, 1)); d = s * (.1 + .24 * math.sin(math.pi * min(1, .15 + u * .8))) * R.uniform(.7, 1.2); L = (.29, .46)[lod] * R.uniform(.8, 1.3)
        yaw, tip = R.uniform(-.9, .9), R.uniform(-.5, .45); ux, uy, uz = math.cos(yaw), math.sin(yaw) * s, 0.; vx, vy, vz = -math.sin(yaw) * .3, s * math.cos(tip) * .55, -.8 + tip * .4; c = LOOF[min(4, int(u * 3.2 + R.random() * 1.4))]; p = (x, y + d, z)
        q = [(p[0] + (ux * a + vx * b) * L, p[1] + (uy * a + vy * b) * L, p[2] + (uz * a + vz * b) * L) for a, b in ((0, -.6), (.62, 0), (0, .85), (-.62, 0))]; M.face(q if s > 0 else q[::-1], c)
