"""Rock pillars, horns and towers as a sculptor would cut them, for the sights people ride to see. [batch 4, 20 Dec 2026; first made for Paine in run 3]

    from sculpt import sculpt
    sculpt(face, x, y, z0, h, r, seed, cols, cap=None, …)      face(pts, colour): the kit's own way to add a polygon (kaap.poly, kitlib Mesh.face)

Walls stand sheer for most of the height (wall), fluted by vertical cracks (flutes, crack), with ledges that hold snow (ledges); the top may carry a cap of another rock whose foot is ragged and dips with
its beds (cap, capfrom, tilt) and one or more horns (horns); blocky: a flat, broken top (the Dolomites' towers). Colours go from shade to sun round the pillar (cols, darkest first). Used by
tools/blender/austral/austral.py (Paine) and tools/blender/italia/italia.py (Tre Cime)."""
import math, random
ICE, ICE_B = '#f3f7fa', '#d3e2ee'


def sculpt(face, x, y, z0, h, r, sd, cols, cap=None, capfrom=.7, tilt=.08, horns=0, wall=1.0, flutes=7, crack=.12, n=30, m=26, squash=1.0, turn=0., lean=(0, 0), ledges=(.42, .58, .8), blocky=0., snow=True):
    """[run 3, 20 Dec 2026] A granite pillar or horn as a sculptor would cut it: walls that stand sheer for most of its height, fluted by vertical cracks, ledges that hold
    snow, then the top: a cap of another rock whose foot is ragged and dips with its beds (the Cuernos' black sediments), and one or more horns."""
    R = random.Random(sd); ph = [R.uniform(0, math.tau) for _ in range(4)]; P = []
    fl = lambda k: 1 - crack * (abs(math.sin(k / n * math.pi * flutes + ph[0])) ** 8) - .05 * math.sin(k / n * math.tau * 3 + ph[1])
    def top(k):
        a = k / n * math.tau
        if not horns: return 1.0
        return 1 - .16 * (1 - abs(math.cos(a * horns / 2 + ph[2])) ** 3)
    for j in range(m + 1):
        t = j / m; s0 = .5 * wall; sheer = (1 - .3 * t) * (1 - max(0, (t - s0) / (1 - s0)) ** 1.05) if not blocky else (1 - .18 * t) * (1 - blocky * max(0, (t - .9) / .1) ** 2); rr = r * (max(.02, sheer) * (1 + .25 * max(0, 1 - t * 5) ** 2) + .03 * math.sin(t * 9 + ph[3]))
        lg = any(abs(t - q) < .5 / m for q in ledges); row = []
        for k in range(n):
            a = k / n * math.tau + turn; q = max(.02 * r, rr * fl(k) - (.05 * r if lg and math.sin(a * 2 + ph[2] + j) > .35 else 0)); c, s_ = math.cos(a), math.sin(a)
            row.append((x + lean[0] * t * h + c * q, y + lean[1] * t * h + s_ * q * squash, z0 + h * t * (top(k) if j == m else 1 - (1 - top(k)) * max(0, (t - .8) / .2) ** 2)))
        P.append(row)
    for j in range(m):
        for k in range(n):
            q = (P[j][k], P[j][(k + 1) % n], P[j + 1][(k + 1) % n], P[j + 1][k]); t = (j + .5) / m; a = (k + .5) / n * math.tau + turn
            run = math.hypot(q[0][0] - q[3][0], q[0][1] - q[3][1]) / max(.01, abs(q[3][2] - q[0][2])); lit = .5 + .5 * math.cos(a - 3.6)
            c = cols[min(len(cols) - 1, int(lit * len(cols) * .999))] if len(cols) > 1 else cols[0]
            if cap and t > capfrom + .05 * math.sin(k * 1.3 + ph[0]) + tilt * math.cos(a - ph[1]): c = cap[(j // 2 + (k % 3 == 0)) % len(cap)]
            elif snow and (run > .8 or (fl(k) < 1 - crack * .6 and t > .85)): c = (ICE, ICE_B)[(j + k) % 2]
            elif fl(k) < 1 - crack * .5: c = '#5f5a55' if not cap or t < capfrom else cap[0]
            face([q[0], q[1], q[2]], c); face([q[0], q[2], q[3]], c)
    face(P[-1], cap[0] if cap else cols[0])
