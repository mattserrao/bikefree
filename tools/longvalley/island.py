"""Long Valley — Île de Braise, the volcanic island off the headland (7 Dec 2026; Project doc claude/long-valley-biomes-plan.md,
user: "Island earlier", after "Expand on the volcano and route").

One place for the island's shape and its roads, so the layout (the roads), the world (the ground) and the placements
(the dressing) agree:

  the island    an ellipse 1.9 × 1.6 km (centre C, turned ROT) raised from a 20–45 m sea floor: a low shelf round a cone
  the cone      centred CONE, its foot at CONE_R, its crest at RIM_R (~205 m, a little uneven), the crater's floor below it
  the roads     Viaduc de Braise (stone arches from the headland's foot, the coast road's junction, down to the island),
                the ring road in three pieces (Route de Braise: est, sud — through the lava tube —, nord), the climb
                (Montée du Cratère: a steady spiral up the cone) and the crest loop (Bord du Cratère: three pieces)

Metres in the layout's frame (x east, y north from 44.30, −3.50). No randomness.
"""
import math
import numpy as np

C = (-1450.0, -2050.0)        # the island's centre
ROT = 0.3                     # its turn (radians, anticlockwise)
A, B = 950.0, 800.0           # its half axes (the coast)
RING_A, RING_B = 800.0, 650.0 # the ring road's ellipse
CONE = (-1650.0, -2280.0)     # the cone's axis (south-west of centre: its flank meets the sea there, and the ring road goes through it — the lava tube)
CONE_R = 580.0                # the cone's foot
RIM_R = 140.0                 # its crest (the crater's edge)
RIM_Z = 205.0                 # the crest's mean height
FLOOR_Z = 160.0               # the crater's floor (the lava lake)
SHAPE = 1.6                   # the flank's profile (concave: steeper toward the crest)
HEADLAND = (-330.0, -560.0, 43.0)   # layout J["headland_s"] (42 m there; the graph fits the junction at ~43 m from the ground round it — the viaduct starts at that)
GRADE = 0.065                 # the climb's steady grade


def rim_z(th):
    """The crest's height round the crater (gentle: the crest loop rides it)."""
    return RIM_Z + 3.0 * np.sin(2 * th + 0.5)


def local(x, y):
    """(u, v) in the island's own axes."""
    dx, dy = x - C[0], y - C[1]
    c, s = math.cos(ROT), math.sin(ROT)
    return dx * c + dy * s, -dx * s + dy * c


def rho(x, y):
    """0 at the centre, 1 on the coast."""
    u, v = local(x, y)
    return np.hypot(u / A, v / B)


def ell_pt(a, b, t):
    c, s = math.cos(ROT), math.sin(ROT)
    u, v = a * math.cos(t), b * math.sin(t)
    return C[0] + u * c - v * s, C[1] + u * s + v * c


def coast(n=96):
    return [ell_pt(A, B, 2 * math.pi * k / n) for k in range(n)]


def cone_z(x, y):
    """The cone alone (0 past its foot): the flank, the crest, the crater's bowl."""
    r = np.hypot(x - CONE[0], y - CONE[1]); th = np.arctan2(y - CONE[1], x - CONE[0])
    rz = rim_z(th)
    s = np.clip((r - RIM_R) / (CONE_R - RIM_R), 0, 1)
    flank = rz * (1 - s) ** SHAPE
    bowl = FLOOR_Z + (rz - FLOOR_Z) * np.clip(r / RIM_R, 0, 1) ** 3
    return np.where(r < RIM_R, bowl, flank)


def shelf_z(x, y):
    """The low ground round the cone: the beach and the shelf, rising a little inland."""
    p = rho(x, y)
    edge = np.clip((1 - p) / 0.09, 0, 1); edge = edge * edge * (3 - 2 * edge)
    return -6 + 14 * edge + 5 * np.clip(1 - p, 0, 1)


def height(x, y):
    """The island's ground (the sea floor's job outside it is the world's)."""
    return np.maximum(shelf_z(x, y), cone_z(x, y))


def _resample(P, step):
    out = [P[0]]; acc = 0.0; nxt = step
    for a, b in zip(P, P[1:]):
        d = math.dist(a[:2], b[:2])
        while d > 0 and acc + d >= nxt:
            t = (nxt - acc) / d
            out.append(tuple(a[i] + (b[i] - a[i]) * t for i in range(len(a)))); nxt += step
        acc += d
    if math.dist(out[-1][:2], P[-1][:2]) > step * 0.3: out.append(P[-1])
    else: out[-1] = P[-1]
    return out


def _smooth(z, w):
    z = list(z)
    if len(z) <= 2 * w: return z
    out = z[:]
    for i in range(w, len(z) - w): out[i] = sum(z[i - w:i + w + 1]) / (2 * w + 1)
    return out


def _ring_samples(n=1440):
    pts = [ell_pt(RING_A, RING_B, -2 * math.pi * k / n) for k in range(n + 1)]   # (clockwise)
    return pts


def _nearest(pts, q):
    return min(range(len(pts)), key=lambda i: math.dist(pts[i], q))


def build():
    """The island's roads as layout entries (name, highway, surface, [(x, y, z)], spans), and its junctions."""
    ring = _ring_samples()
    iL = _nearest(ring, HEADLAND[:2])                       # the landing (the viaduct's island end)
    ring = ring[iL:-1] + ring[:iL + 1]                      # clockwise from the landing
    iS = _nearest(ring, (CONE[0] + 560, CONE[1] + 120))     # the climb's foot (east of the cone)
    iW = _nearest(ring, (C[0] - 900, C[1] + 250))           # the west corner (the tube's far side)
    # the ring's heights: the shelf, a little of the cone's foot, eased (the tube's run keeps the shelf's height)
    acc = [0.0]
    for a, b in zip(ring, ring[1:]): acc.append(acc[-1] + math.dist(a, b))
    Lr = acc[-1]
    roll = [3.2 * math.sin(2 * math.pi * a_ / Lr * 3 + 0.7) + 1.6 * math.sin(2 * math.pi * a_ / Lr * 7 + 2.1) for a_ in acc]   # (it rolls a little: the lap isn't a billiard table)
    zs = [float(shelf_z(x, y)) + min(10.0, float(cone_z(x, y))) * 0.6 + rl for (x, y), rl in zip(ring, roll)]
    zs = _smooth(_smooth([max(5.0, z) for z in zs], 25), 25)
    lo = min(zs); zs = [z - lo + 5.0 for z in zs]   # (5 m at its lowest: over the beach, under the shelf's top)
    zs[-1] = zs[0]
    R = [(x, y, z) for (x, y), z in zip(ring, zs)]
    J = {'landing': R[0], 'climb_foot': R[iS], 'west': R[iW]}

    def piece(a, b, step=110):
        return _resample(R[a:b + 1], step)
    south, north = piece(iS, iW), piece(iW, len(R) - 1)
    # (7 Dec, pass 2) the lava flow: from a vent low on the cone's east flank down to the sea, under the ring road's
    # east side on a short stone bridge (Pont de la Coulée) — the east piece's control points put at the bridge's ends
    mid_e = R[iS // 2]; af = math.atan2(mid_e[1] - CONE[1], mid_e[0] - CONE[0])
    flow = []
    for k in range(200):
        r = 520.0 + k * 6.0
        a = af + 0.05 * math.sin(r / 70.0) + 0.03 * math.sin(r / 23.0)
        x, y = CONE[0] + r * math.cos(a), CONE[1] + r * math.sin(a)
        flow.append((x, y))
        if rho(x, y) > 1.06: break
    kx = min(range(iS), key=lambda i: min(math.dist(R[i][:2], f) for f in flow))
    sR = [0.0]
    for a_, b_ in zip(R, R[1:iS + 1]): sR.append(sR[-1] + math.dist(a_[:2], b_[:2]))
    ka = max(1, next(i for i in range(iS) if sR[i] >= sR[kx] - 14)); kb = next(i for i in range(iS) if sR[i] >= sR[kx] + 14)
    east = _resample(R[0:ka + 1], 110) + [R[kb]] + _resample(R[kb:iS + 1], 110)[1:]
    ia = len(_resample(R[0:ka + 1], 110)) - 1
    spans_e = [(ia, ia + 1, 'bridge', 'Pont de la Coulée')]
    build.flow = [(round(x, 1), round(y, 1)) for x, y in flow]
    # the lava tube: where the cone stands well over the ring road (span in the piece's control-point index space)
    cover = [float(cone_z(x, y)) - z for x, y, z in south]
    deep = [i for i, c in enumerate(cover) if c > 14]
    spans_s = []
    if deep: spans_s.append((max(0.5, deep[0] - 0.6), min(len(south) - 1.5, deep[-1] + 0.6), 'tunnel', 'Tunnel de Lave'))

    # the viaduct: from the headland's junction, out over the water, down to the landing at a steady grade
    L0 = HEADLAND; L1 = R[0]
    mid = ((L0[0] + L1[0]) / 2 - 60, (L0[1] + L1[1]) / 2 + 40)   # (a gentle bow seaward)
    line = []
    for k in range(41):
        t = k / 40
        x = (1 - t) ** 2 * L0[0] + 2 * (1 - t) * t * mid[0] + t * t * L1[0]
        y = (1 - t) ** 2 * L0[1] + 2 * (1 - t) * t * mid[1] + t * t * L1[1]
        line.append((x, y))
    s = [0.0]
    for a, b in zip(line, line[1:]): s.append(s[-1] + math.dist(a, b))
    # (level for its first 90 m — the junction keeps the coast roads' height — then down at a steady grade)
    vi = [(x, y, L0[2] + (L1[2] - L0[2]) * max(0.0, si - 90.0) / (s[-1] - 90.0)) for (x, y), si in zip(line, s)]
    vcp = _resample(vi, 100)
    # (the deck from 45 m off the junction — the cliff top — to the island's beach)
    sc = [0.0]
    for a, b in zip(vcp, vcp[1:]): sc.append(sc[-1] + math.dist(a[:2], b[:2]))
    def idx_at(dist):
        for k in range(len(sc) - 1):
            if sc[k] <= dist <= sc[k + 1]: return k + (dist - sc[k]) / max(1e-6, sc[k + 1] - sc[k])
        return len(sc) - 1.0
    land_in = next(si for (x, y, _), si in zip(vi, s) if rho(x, y) < 1.0)
    spans_v = [(round(idx_at(45.0), 2), round(idx_at(land_in + 40.0), 2), 'bridge', 'Viaduc de Braise')]

    # the climb: a spur off the ring onto the cone, then a spiral at a steady grade to the crest
    x0, y0, z0 = R[iS]
    th = math.atan2(y0 - CONE[1], x0 - CONE[0])
    def r_of(z):   # the flank's radius at height z (its inverse)
        z = min(z, RIM_Z - 0.01)
        return RIM_R + (CONE_R - RIM_R) * (1 - (z / RIM_Z) ** (1 / SHAPE))
    d0 = math.hypot(x0 - CONE[0], y0 - CONE[1])
    def flank(r): return RIM_Z * (1 - min(1.0, max(0.0, (r - RIM_R) / (CONE_R - RIM_R)))) ** SHAPE
    lo_, hi_ = RIM_R + 5, d0   # (the spur straight in at the grade until it meets the flank)
    for _ in range(60):
        m_ = (lo_ + hi_) / 2
        if z0 + GRADE * (d0 - m_) > flank(m_): lo_ = m_
        else: hi_ = m_
    r = hi_
    sp = [(x0, y0, z0), (CONE[0] + r * math.cos(th), CONE[1] + r * math.sin(th), z0 + GRADE * (d0 - r))]
    z = sp[-1][2]; ds = 2.0
    while True:
        zn = z + GRADE * ds
        if zn >= float(rim_z(th)) - 0.3: break
        rn = min(r, r_of(zn)); dr = rn - r
        dth = math.sqrt(max(1e-9, ds * ds - dr * dr)) / max(rn, 1)
        th += dth; r, z = rn, zn   # (anticlockwise)
        sp.append((CONE[0] + r * math.cos(th), CONE[1] + r * math.sin(th), z))
    climb = _resample(sp, 90)
    top = sp[-1]
    # the top (7 Dec, pass 2: the crest loop had run 17–35 m above the spiral's last 300 m): a small belvedere loop on
    # the crest where the climb tops out — a level terrace jutting over the crater, the lava lake below — to turn on
    th_top = math.atan2(top[1] - CONE[1], top[0] - CONE[0])
    rad = 24.0
    tx_, ty_ = -math.sin(th_top), math.cos(th_top)   # (the climb arrives anticlockwise: the loop runs on along the crest, straddling it)
    cx0, cy0 = top[0] + tx_ * rad, top[1] + ty_ * rad
    ph0 = math.atan2(top[1] - cy0, top[0] - cx0)
    zt = top[2]
    crest = [(cx0 + rad * math.cos(ph0 + 2 * math.pi * k / 180), cy0 + rad * math.sin(ph0 + 2 * math.pi * k / 180), zt) for k in range(181)]
    crest[0] = crest[-1] = (top[0], top[1], zt)
    if math.dist(climb[-1][:2], crest[0][:2]) < 25: climb[-1] = crest[0]
    else: climb.append(crest[0])
    c1, c2 = 60, 120
    rim = [_resample(crest[0:c1 + 1], 12), _resample(crest[c1:c2 + 1], 12), _resample(crest[c2:], 12)]
    rim[2][-1] = crest[0]
    J.update({'crest': crest[0], 'crest_b': crest[c1], 'crest_c': crest[c2]})

    roads = [
        ('Viaduc de Braise', 'secondary', 'asphalt', vcp, spans_v),
        ('Route de Braise (est)', 'tertiary', 'asphalt', east, spans_e),
        ('Route de Braise (sud)', 'tertiary', 'asphalt', south, spans_s),
        ('Route de Braise (nord)', 'tertiary', 'asphalt', north, []),
        ('Montée du Cratère', 'tertiary', 'asphalt', climb, []),
        ('Bord du Cratère (est)', 'residential', 'asphalt', rim[0], []),
        ('Bord du Cratère (nord)', 'residential', 'asphalt', rim[1], []),
        ('Bord du Cratère (ouest)', 'residential', 'asphalt', rim[2], []),
    ]
    # (rounded: the layout's points are whole decimetres)
    roads = [(n, k, s_, [(round(p[0], 1), round(p[1], 1), round(p[2], 1)) for p in pts], sp_) for n, k, s_, pts, sp_ in roads]
    return roads, J


ROADS, JUNCTIONS = build()
FLOW = build.flow   # the lava flow's line (vent → sea)
# (7 Dec, pass 2) Port-Braise's church, the hot spring's pool (a terraced basin on the north shelf), the vineyards' patch
CHURCH = (-983.0, -1612.0)
SPRING = {'c': (-1070.0, -1556.0), 'a': 16.0, 'b': 10.0, 'name': 'Source de Braise'}
CURRAIS = {'t': (1.0, 1.95), 'rho': (0.5, 0.74), 'cell': 15.0}
NAMES = [r[0] for r in ROADS]


if __name__ == '__main__':
    for n, k, s_, pts, sp_ in ROADS:
        L = sum(math.dist(a[:2], b[:2]) for a, b in zip(pts, pts[1:]))
        g = max(abs(b[2] - a[2]) / max(1, math.dist(a[:2], b[:2])) for a, b in zip(pts, pts[1:]))
        print(f'{n:26s} {len(pts):3d} cps {L:7.0f} m  z {pts[0][2]:6.1f} → {pts[-1][2]:6.1f}  max cp grade {g * 100:4.1f} %  {sp_}')
    print({k: tuple(round(v, 1) for v in p) for k, p in JUNCTIONS.items()})
