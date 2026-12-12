"""Long Valley — the north shore desert (9 Dec 2026; Project doc claude/long-valley-desert-plan.md, user: "Long valley -
North shore: desert update — desert dunes collapsing into the sea, winding trails around the dunes, ancient ruins poking
out of the sands here and there, winds towards an oasis, 2-3 routes … This should be a marquee update").

One place for the desert's shape, its ground and its roads, so the layout (the roads), the world (the ground, the land
cover, the oasis's pool) and the placements (the ruins, the rock, the life) agree:

  the desert    POLY: the whole north shore between the sea and la Brume's valley (Saint-Aubin, Valbrume, the river and the
                Pic's massif stay green), faded into the grass over ~300 m
  the coast     the dunes fall into the surf: a beach, then a steep sand scarp up to a rampart 25–45 m high; the Grande
                Dune (~110 m) near the middle
  the erg       ridges of linear dunes along the wind (NNE), star dunes here and there; held down along the trails, so the
                trails wind between them in the corridors
  the ridge     the Col des Sables: a sandstone ridge across the middle the climb crosses at ~130 m
  the oasis     a hollow at the foot of the red mesas: its pool (Oasis d'Ammara), the palms, the temple
  the ruins     the Cité des Sables in the north (a colonnade road, an arch, a theatre), the Nabataean tombs cut in the
                mesas' west wall, an obelisk and a colossal head in the sand

  the roads     Route des Dunes (the Quai des Lanternes north along the rampart), Voie des Colonnes (through the ruined
                city to the oasis), Piste des Caravanes (the oasis back to the coast through the erg), Montée des Sables
                (over the col to the oasis), Circuit de l'Oasis (round the pool, the temple and under the tombs)

Metres in the layout's frame (x east, y north from 44.30, −3.50). No randomness: a seeded hash and fixed noise.
"""
import math
import numpy as np

POLY = [(250, 3750), (1200, 3900), (2300, 4150), (3150, 4650), (3450, 5600), (3700, 6500), (4250, 7250), (4450, 9500),
        (300, 9500), (200, 6000), (110, 4300)]
FEATHER = 320.0             # (the desert's edge: sand to grass over this)
# the coast's line (the sea polygon's shore from Port-Lanterne's north end to the box's edge: world.SEA_POLY)
COAST = [(380, 2620), (330, 2950), (370, 3320), (250, 3700), (110, 4300), (200, 6000), (300, 9500)]

# the places (x, y)
JQ = (450.0, 3370.0)        # where Route des Dunes leaves the Quai des Lanternes (the nearest even sample of the quay)
B = (310.0, 5200.0)         # Route des Dunes × Montée des Sables
F = (950.0, 6950.0)         # Route des Dunes × Piste des Caravanes
C = (420.0, 8550.0)         # Route des Dunes' north end: Voie des Colonnes
D = (2200.0, 7700.0)        # the oasis's west gate: Voie des Colonnes × the circuit
E = (2450.0, 7080.0)        # the oasis's south: the circuit × Piste des Caravanes × Montée des Sables
OASIS = {'c': (2430.0, 7470.0), 'a': 115.0, 'b': 70.0, 'ang': 0.25, 'name': "Oasis d'Ammara"}   # the pool
OASIS_FLOOR = 6.0           # the hollow's floor
T = (2165.0, 7420.0)        # the circuit's node in front of the temple (the climb's finish and turn)
TEMPLE = (2222.0, 7428.0)   # the Temple d'Ammara: on the pool's west bank, its steps down to the circuit
GRANDE = {'c': (560.0, 6450.0), 'a': 230.0, 'b': 470.0, 'ang': -0.14, 'h': 112.0}   # the Grande Dune
RIDGE = [(1600.0, 6420.0), (1850.0, 6120.0), (2250.0, 5800.0), (2650.0, 5520.0)]   # the Col des Sables' ridge (NW → SE)
RIDGE_Z = 150.0
COL = (1850.0, 6100.0)      # where the climb crosses it
# the red mesas: (x, y, half-length, half-width, height, yaw rad (the long axis from east), name) — the rock is
# js/world/toolbox/landmarks/longvalley/desert.js's (RockBuilder buttes on talus the ground raises)
MESAS = [(3180.0, 7350.0, 390.0, 150.0, 50.0, 1.45, 'Falaise des Tombeaux'),   # ([cdb polish, 11 Dec] 480 → 390: its north end had stood over Circuit de l'Oasis (nord) — QC riderClip)
         (3520.0, 8420.0, 290.0, 230.0, 78.0, 0.4, 'Mesa Rouge'),
         (2950.0, 8820.0, 140.0, 110.0, 55.0, 1.0, 'La Table'),
         (2720.0, 6170.0, 170.0, 140.0, 50.0, 0.6, 'Butte du Col')]
CITY = [(1250.0, 8550.0), (2000.0, 8550.0), (2050.0, 8950.0), (1300.0, 9000.0)]   # the Cité des Sables (level ground)
STARS = [(2050.0, 4750.0, 42.0), (1450.0, 7700.0, 36.0), (2850.0, 5000.0, 34.0), (1150.0, 9250.0, 34.0), (3700.0, 9150.0, 32.0)]   # star dunes (x, y, h)
WRECK = (262.0, 7300.0)     # the shipwreck on the beach
WIND = math.radians(20.0)   # the dunes' crests run NNE
# ([10 Dec look plan 5] the east rim's escarpment: its line (the desert outline's inland edges), its height over the flats,
#  and the band it rises in (metres in from the line: the top's edge, the foot))
ESC = [(2300.0, 4150.0), (3150.0, 4650.0), (3450.0, 5600.0), (3700.0, 6500.0), (4250.0, 7250.0), (4450.0, 9500.0)]
ESC_H = 62.0
ESC_D = (300.0, 470.0)
# ([10 Dec look plan 2.4] the coast road's three lookouts over the sand cliff (pads on its sea side; desert.js lookout))
LOOKOUTS = [(300.0, 4700.0), (330.0, 7330.0), (330.0, 8250.0)]

KX_ = 0.0


def _h(n):
    x = math.sin(n * 127.1 + 311.7) * 43758.5453
    return x - math.floor(x)


# ------------------------------------------------------------------ fields (numpy, any shape)
def _vnoise(x, y, wl, seed):
    """Smooth value noise (−1…1) at wavelength wl."""
    x = np.asarray(x, float) / wl; y = np.asarray(y, float) / wl
    xi, yi = np.floor(x), np.floor(y); xf, yf = x - xi, y - yi
    def r(i, j):
        v = np.sin(i * 127.1 + j * 311.7 + seed * 74.7) * 43758.5453
        return (v - np.floor(v)) * 2 - 1
    u, v = xf * xf * (3 - 2 * xf), yf * yf * (3 - 2 * yf)
    return (r(xi, yi) * (1 - u) + r(xi + 1, yi) * u) * (1 - v) + (r(xi, yi + 1) * (1 - u) + r(xi + 1, yi + 1) * u) * v


def _fbm(x, y, wl, seed, oct_=4):
    s, a, t = 0.0, 1.0, 0.0
    for k in range(oct_):
        s = s + a * _vnoise(x, y, wl / 2 ** k, seed + k * 13); t += a; a *= 0.5
    return s / t


def _ss(a, b, v):
    t = np.clip((np.asarray(v, float) - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def _seg_dist(x, y, pts):
    """Distance from (x, y) to a polyline, and the fraction along it of the nearest point."""
    x = np.asarray(x, float); y = np.asarray(y, float)
    best = np.full(np.shape(x), 1e9); frac = np.zeros(np.shape(x))
    L = [0.0]
    for a, b in zip(pts, pts[1:]): L.append(L[-1] + math.dist(a, b))
    for k, ((ax, ay), (bx, by)) in enumerate(zip(pts, pts[1:])):
        dx, dy = bx - ax, by - ay; l2 = dx * dx + dy * dy or 1
        t = np.clip(((x - ax) * dx + (y - ay) * dy) / l2, 0, 1)
        d = np.hypot(x - ax - dx * t, y - ay - dy * t)
        m = d < best; best = np.where(m, d, best); frac = np.where(m, (L[k] + t * math.sqrt(l2)) / L[-1], frac)
    return best, frac


def _ell(x, y, c, a, b, ang):
    dx, dy = np.asarray(x, float) - c[0], np.asarray(y, float) - c[1]
    u = dx * math.cos(ang) + dy * math.sin(ang); v = -dx * math.sin(ang) + dy * math.cos(ang)
    return np.hypot(u / a, v / b)


def _inside(x, y, ring):
    x = np.asarray(x, float); y = np.asarray(y, float); c = np.zeros(np.shape(x), bool)
    for (x0, y0), (x1, y1) in zip(ring, ring[1:] + ring[:1]):
        cond = (y0 > y) != (y1 > y)
        xc = x0 + (y - y0) * (x1 - x0) / ((y1 - y0) or 1e-9)
        c ^= cond & (x < xc)
    return c


def weight(x, y):
    """0 outside the desert, 1 well inside it: the polygon's edge eased over FEATHER (the sea side counts as inside)."""
    inside = _inside(x, y, POLY)
    d, _ = _seg_dist(x, y, POLY + POLY[:1])
    # (the coast's own edges: no fade there — the sand runs to the water)
    dc, _ = _seg_dist(x, y, [(110, 4300), (200, 6000), (300, 9500)])
    d = np.where(dc < d + 1, 1e9, d)
    w = np.where(inside, _ss(0, FEATHER, d + 40 * _vnoise(x, y, 260, 5)), 0.0)
    return w


def coast_d(x, y):
    d, _ = _seg_dist(x, y, COAST)
    return d


def floor_z(x, y):
    """The desert's floor without dunes: the rampart along the coast, the inland flats rising gently east, the ridge, the
    oasis's hollow, the mesas' talus, the Grande Dune. (What the roads are laid on, eased.)"""
    x = np.asarray(x, float); y = np.asarray(y, float)
    dc = coast_d(x, y)
    n1 = _fbm(x, y, 1400, 3)
    base = 14 + 0.0045 * np.clip(x - 300, 0, None) + 5 * n1
    # the coast's rampart: the beach (1–2 m), a steep scarp of sand up to the rampart's top, easing back to the flats
    top = 27 + 5 * _fbm(x * 0 + 300, y, 900, 7) + 2.5 * _vnoise(x, y, 300, 9)
    beach = 0.8 + 1.4 * _ss(0, 38, dc)
    # ([10 Dec look plan 2.3] the scarp steep — the sand cliff's face is the landmark's (desert.js seaCliff), the ground
    #  behind it rising over ~40 m — with slumped fans of fallen sand at its foot here and there)
    scarp = beach + (top - beach) * _ss(40, 82, dc) ** 1.1
    fan = (top - beach) * 0.42 * _ss(0.15, 0.6, _vnoise(x * 0 + 11, y, 140, 31)) * _ss(26, 58, dc)
    scarp = np.maximum(scarp, beach + fan)
    back = top + (base - top) * _ss(260, 900, dc)
    # (the beach and the scarp are the coast's own — the flats' height doesn't reach the water; behind the crest the
    #  rampart or the flats, whichever is higher)
    z = np.where(dc < 140, scarp, np.where(dc < 950, np.maximum(base, back), base))
    # the Grande Dune: a long dome on the rampart, its sea side the steep scarp
    r = _ell(x, y, GRANDE['c'], GRANDE['a'], GRANDE['b'], GRANDE['ang'])
    gd = GRANDE['h'] * np.clip(1 - r, 0, 1) ** 1.25 * _ss(30, 140, dc)
    z = np.maximum(z, gd + 18 * _ss(0, 1, 1 - r) * _ss(30, 140, dc))
    # ([10 Dec] the inland shapes below (the ridge, the escarpment, the talus) all stand on the flats' base, ~15 m: kept off
    #  the coast's own profile — they had lifted the beach to the flats' height all along the shore, a smooth slope into
    #  the sea, not a beach under a cliff)
    cz = _ss(90, 220, dc)
    up = lambda z, v: z + np.clip(v - z, 0, None) * cz
    # the Col des Sables' ridge: a crest across the middle (its ends fall away)
    dr, fr = _seg_dist(x, y, RIDGE)
    ends = _ss(0, 0.18, fr) * _ss(0, 0.18, 1 - fr)
    z = up(z, base + (RIDGE_Z - 14) * np.exp(-(dr / 650) ** 2) * (0.55 + 0.45 * ends) * (1 + 0.08 * _vnoise(x, y, 220, 11)))
    # the mesas' talus: aprons of fallen rock and sand round each (the rock itself is the landmark's)
    for mx, my, ha, hb, mh, yaw, _ in MESAS:
        rm = _ell(x, y, (mx, my), ha * 1.15, hb * 1.25, yaw)
        z = up(z, base + mh * 0.32 * _ss(1.9, 0.9, rm))
    # ([10 Dec look plan 5] the east rim: a red sandstone escarpment, three steps of cliff and ledge, alluvial fans at its
    #  foot — the massif's slopes start above it, not straight off the sand)
    de, fe = _seg_dist(x, y, ESC)
    hs = ESC_H + 22 * _vnoise(fe * 9000, x * 0, 700, 41)
    t = _ss(ESC_D[1], ESC_D[0], de + 25 * _vnoise(x, y, 180, 42))
    q = t * 3; stp = (np.floor(np.minimum(q, 2.999)) + _ss(0.62, 1.0, q - np.floor(np.minimum(q, 2.999)))) / 3
    z = up(z, base + hs * stp)
    fanE = 14 * _ss(ESC_D[1] + 300, ESC_D[1], de) * (0.45 + 0.55 * _ss(-0.3, 0.5, _vnoise(fe * 9000, x * 0, 260, 43)))
    z = up(z, base + fanE * (1 - t))
    # the oasis's hollow
    ro = _ell(x, y, OASIS['c'], 430, 330, OASIS['ang'])
    k = _ss(0.55, 1.45, ro)
    z = OASIS_FLOOR + (z - OASIS_FLOOR) * k
    return z


def dunes(x, y, droad=None, dcoast=None):
    """The erg's relief over the floor: linear ridges along the wind (asymmetric: a gentle back, a steep lee face),
    star dunes, held down near the trails (droad: distance to the nearest desert road), in the oasis, the ruined city and
    on the ridge; big along the coast's rampart."""
    x = np.asarray(x, float); y = np.asarray(y, float)
    # (across-the-wind coordinate, warped so the crests wander)
    wx, wy = math.cos(WIND), math.sin(WIND)
    u = x * wx - y * wy + 120 * _fbm(x, y, 1100, 21) + 40 * _vnoise(x, y, 260, 22)
    lam = 210 + 60 * _vnoise(x, y, 1500, 23)
    ph = (u / lam) % 1.0
    # (windward 72 %, lee 28 %; [10 Dec look plan 2] a sharp brink: the back still rising at its top, the slip face
    #  dropping steeply from it and easing out at its toe — not two smooth halves meeting in a round crest)
    fw = np.clip(ph / 0.72, 0, 1); gl = np.clip((ph - 0.72) / 0.28, 0, 1)
    prof = np.where(ph < 0.72, fw * fw * (1.9 - 0.9 * fw), (1 - gl) ** 1.7)
    # (crests broken along their length: barchan-like chains, not walls)
    along = x * wy + y * wx
    brk = 0.55 + 0.45 * _ss(-0.3, 0.4, _vnoise(along, u * 0.3, 420, 24))
    amp = (8 + 12 * _ss(-0.2, 0.6, _fbm(x, y, 1800, 25))) * brk
    dc = coast_d(x, y)
    amp = amp * _ss(260, 460, dc)   # (none between the coast road and the rampart's edge: the sea in view; the rampart is its own)
    # ([10 Dec look plan 2.5] south of the Montée's junction the erg low and rolling, held back: the sea and Port-Lanterne
    #  in view from the coast road, no dune walls either side of it)
    south = _ss(5600, 5150, y)
    amp = amp * (1 - 0.55 * south)
    h = amp * prof
    for sx, sy, sh in STARS:   # star dunes: a peak with three or four arms
        r = np.hypot(x - sx, y - sy); a = np.arctan2(y - sy, x - sx)
        arms = 0.55 + 0.45 * np.cos(3 * a + sx * 0.01) ** 2
        rr = np.clip(r / (380 * arms), 0, 1); h = np.maximum(h, sh * (1 - rr * rr) ** 1.7)   # ([10 Dec] a rounded crest, not a spike)
    hold = np.ones(np.shape(x))
    if droad is not None: hold = hold * _ss(22, 170, droad)
    if dcoast is not None: hold = hold * _ss(50, 320 + 260 * _ss(5600, 5150, y), dcoast)   # ([10 Dec] Route des Dunes: the erg kept back from the coast road, the view open)
    hold = hold * _ss(0.8, 1.6, _ell(x, y, OASIS['c'], 430, 330, OASIS['ang']))
    dci, _ = _seg_dist(x, y, CITY + CITY[:1]); sci = np.where(_inside(x, y, CITY), dci, -dci)
    hold = hold * (1 - _ss(-90, 40, sci) * 0.85)   # ([10 Dec] eased, not cut at the city's edge)
    dr, _ = _seg_dist(x, y, RIDGE); hold = hold * (0.35 + 0.65 * _ss(150, 420, dr))
    for mx, my, ha, hb, mh, yaw, _ in MESAS: hold = hold * _ss(1.2, 2.2, _ell(x, y, (mx, my), ha, hb, yaw))
    de, _ = _seg_dist(x, y, ESC); hold = hold * _ss(ESC_D[1] + 40, ESC_D[1] + 300, de)   # (none on the escarpment and its fans)
    return h * hold


def ground(x, y, droad=None, dcoast=None):
    return floor_z(x, y) + dunes(x, y, droad, dcoast)


# ------------------------------------------------------------------ the roads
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


# the ways' plan (control points; the build's Catmull-Rom curves them): each [start, …, end]
PLAN = {
    'Route des Dunes': [JQ, (390, 3800), (275, 4500), B, (600, 5700), (950, 6150), (1060, 6550), F, (395, 7500), (410, 8100), C],
    'Voie des Colonnes': [C, (950, 8780), (1500, 8720), (1900, 8300), D],
    'Circuit de l\'Oasis': [D, (2300, 8100), (2800, 8250), (3150, 7950), (3250, 7450), (3050, 7050), (2780, 7110), E, (2150, 7250), T, D],
    'Piste des Caravanes': [E, (2150, 6960), (1750, 7080), (1400, 6800), (1150, 6950), F],
    'Montée des Sables': [B, (800, 5000), (1150, 4930), (1550, 4950), (1850, 5300), (1650, 5700), COL, (2300, 6250), (2700, 6500), (2560, 6800), E],
}
KIND = {'Route des Dunes': 'tertiary', 'Voie des Colonnes': 'residential', 'Piste des Caravanes': 'residential',
        'Montée des Sables': 'residential', 'Circuit de l\'Oasis': 'residential'}
SURF = {'Route des Dunes': 'compacted', 'Voie des Colonnes': 'paving_stones', 'Piste des Caravanes': 'dirt',
        'Montée des Sables': 'compacted', 'Circuit de l\'Oasis': 'dirt'}
# (the circuit's two halves: north of the pool, D → E by the temple and under the tombs; south, E → D)
SPLIT_CIRCUIT = 7


def build(catmull, quay_pt):
    """Layout entries (name, highway, surface, [(x, y, z)], spans) and the junctions. quay_pt: the exact (x, y, z) of the
    Quai des Lanternes sample Route des Dunes leaves from."""
    J = {'JQ': tuple(quay_pt)}
    # each junction's height: the floor there (eased); the quay's own
    for nm, p in (('B', B), ('F', F), ('C', C), ('D', D), ('E', E)):
        J[nm] = (p[0], p[1], round(float(np.mean([floor_z(p[0] + dx, p[1] + dy) for dx in (-40, 0, 40) for dy in (-40, 0, 40)])), 1))
    key = {JQ: 'JQ', B: 'B', F: 'F', C: 'C', D: 'D', E: 'E'}
    fixed = {'JQ'}
    roads = []
    for name, pts in PLAN.items():
        P, idx = catmull(pts, 5.0)
        s = [0.0]
        for a, b in zip(P, P[1:]): s.append(s[-1] + math.dist(a, b))
        g = np.array([float(floor_z(x, y)) for x, y in P])
        k = 20 if name == 'Route des Dunes' else 50 if name != 'Montée des Sables' else 18   # (±250 m: the dunes' floor eased; the climb a little tighter, its col kept)
        pad = np.r_[[g[0]] * k, g, [g[-1]] * k]
        z = np.convolve(pad, np.ones(2 * k + 1) / (2 * k + 1), 'valid')
        # (the ends on their junctions: the difference spread linearly along the way)
        za, zb = J[key[tuple(pts[0])]][2], J[key[tuple(pts[-1])]][2]
        fixed.add(key[tuple(pts[0])]); fixed.add(key[tuple(pts[-1])])
        L = s[-1]
        # ([10 Dec] each end's difference eased out over its first ~400 m, not spread along the whole way: a long road
        #  (Route des Dunes) had sunk ~10 m under the rampart it runs on)
        ea = [math.exp(-si / 260) for si in s]; eb = [math.exp(-(L - si) / 260) for si in s]
        z = [float(zz + (za - z[0]) * a_ + (zb - z[-1]) * b_) for zz, a_, b_ in zip(z, ea, eb)]
        # (no steeper than 7 % anywhere, the ends on their junctions: each sample within 7 % of both ends and of its
        #  neighbours — a forward and a backward pass from the pinned ends)
        z[0], z[-1] = za, zb
        G7 = 0.065
        for _ in range(4):
            for i in range(1, len(z)): d_ = s[i] - s[i - 1]; z[i] = min(max(z[i], z[i - 1] - G7 * d_), z[i - 1] + G7 * d_)
            z[-1] = zb
            for i in range(len(z) - 2, -1, -1): d_ = s[i + 1] - s[i]; z[i] = min(max(z[i], z[i + 1] - G7 * d_), z[i + 1] + G7 * d_)
            z[0] = za
        # control points with their heights (the build runs z linearly between them: one every ~60 m) — and every
        # junction the way passes (B and F on Route des Dunes, E and T on the circuit) exactly, so the ways share its node
        jidx = {idx[k]: key[tuple(q)] for k, q in enumerate(pts) if tuple(q) in key}
        if name == 'Circuit de l\'Oasis': jidx[idx[pts.index(T)]] = 'T'
        keep = sorted(set(jidx) | {i for i in range(12, len(P) - 6, 12) if all(abs(i - j) > 5 for j in jidx)} | {0, len(P) - 1})
        cps = []
        for i in keep:
            if i in jidx and jidx[i] in J and jidx[i] != 'T': cps.append(J[jidx[i]])
            else: cps.append((round(P[i][0], 1), round(P[i][1], 1), round(z[i], 1)))
            if i in jidx and jidx[i] == 'T': J['T'] = cps[-1]
        cps[0] = J[key[tuple(pts[0])]]; cps[-1] = J[key[tuple(pts[-1])]]
        if name == 'Circuit de l\'Oasis':
            # (in three pieces: its north and east half D → E; south E → T, the temple; west T → D)
            iE = cps.index(J['E']); iT = cps.index(J['T'])
            roads.append(('Circuit de l\'Oasis (nord)', KIND[name], SURF[name], cps[:iE + 1], []))
            roads.append(('Circuit de l\'Oasis (sud)', KIND[name], SURF[name], cps[iE:iT + 1], []))
            roads.append(('Circuit de l\'Oasis (ouest)', KIND[name], SURF[name], cps[iT:], []))
        else:
            roads.append((name, KIND[name], SURF[name], cps, []))
    roads = [(n, k_, s_, [(round(p[0], 1), round(p[1], 1), round(p[2], 1)) for p in pts], sp) for n, k_, s_, pts, sp in roads]
    return roads, J


NAMES = ['Route des Dunes', 'Voie des Colonnes', 'Piste des Caravanes', 'Montée des Sables', 'Circuit de l\'Oasis (nord)', 'Circuit de l\'Oasis (sud)', 'Circuit de l\'Oasis (ouest)']


if __name__ == '__main__':
    import sys, os
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import layout as LY
    for n, k, s_, pts, sp in LY.DESERT_ROADS:
        name, kind, surf, P, spans, s = LY.sample_road((n, k, s_, pts, sp))
        g = [abs(b[2] - a[2]) / max(1, math.dist(a[:2], b[:2])) for a, b in zip(P[::10], P[10::10])]
        up = sum(max(0, b[2] - a[2]) for a, b in zip(P, P[1:]))
        print(f'{n:28s} {s[-1]:6.0f} m  z {P[0][2]:6.1f} → {P[-1][2]:6.1f}  max {max(z for _, _, z in P):6.1f}  max 50 m grade {max(g) * 100:4.1f} %  up {up:5.0f} m')
    print({k: tuple(round(v, 1) for v in p) for k, p in LY.DESERT_J.items()})
