"""Long Valley — the coast's hero placements (tools/longvalley/heroes.py merges them into longvalley-heroes.json; the
models are built by js/world/toolbox/landmarks/longvalley/coast.js).

    lv_lighthouse    the Phare des Brumes on the headland, its plaza at the Route du Phare's end
    lv_harbour       Port-Lanterne's quay wall, the Môle (breakwater) and its light, the slipway, bollards, lamps, boats
    lv_coastcliffs   the granite cliffs under the Corniche, the sea stacks, the foam, la Vive's waterfall into its cove
    lv_market        the night market on the quay by the Halle aux Poissons
    lv_crowd         spectators at the finish ramp (Montée du Phare)
"""
import math

# the coastline (copied from tools/longvalley/world.py SEA_POLY): the bay's shore, north of the headland, and the
# cliffs' foot, from the headland's west face round to la Vive's cove
BAY = [(250, 3700), (370, 3320), (290, 2960), (380, 2620), (430, 2250), (385, 1880), (295, 1500), (165, 1150), (25, 860)]
CLIFFS = [(-1090, -150), (-910, -470), (-660, -720), (-300, -1170), (100, -1680), (600, -2180), (1200, -2680), (1900, -3080),
          (2550, -3500), (2900, -3720), (3350, -3720), (3700, -3850)]


def dense(P, step):
    out = []
    for (x0, y0), (x1, y1) in zip(P, P[1:]):
        n = max(1, int(math.hypot(x1 - x0, y1 - y0) / step))
        out += [(x0 + (x1 - x0) * k / n, y0 + (y1 - y0) * k / n) for k in range(n)]
    out.append(P[-1])
    return out


def seaward(P, i):
    """The unit normal toward the sea at P[i]: the right of travel (BAY runs north→south, CLIFFS west→east)."""
    a, b = P[max(0, i - 1)], P[min(len(P) - 1, i + 1)]
    dx, dy = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dy) or 1
    return dy / L, -dx / L


def placements(road, ll, offset_line, LY):
    out = []
    R = lambda v: round(v, 2)

    # the lighthouse: its plaza at the road's end (J lighthouse), the tower ~90 m west (the builder seats it on the
    # flattest ground near there, clear of the road)
    # (inside the ring road 'Tour du Phare' round the tower; the headland wall 7.5 m outside the ring, on the sea side)
    ring = road('Tour du Phare')[3]
    out.append({'label': 'Phare des Brumes', 'model': 'lv_lighthouse', 'center': ll(-795, -25), 'plaza': ll(*LY.J['lighthouse'][:2]),
                'heightM': 30, 'wall': [ll(x, y) for x, y, _ in offset_line(ring, 7.5, 0, len(ring) - 1, 1)]})

    # the harbour: the shore line (dense), the Môle (a breakwater WNW from the shore at y 1700), the slipway, boats
    shore = dense(BAY[1:-1], 6.0)
    # the Môle: from the shore at y ≈ 1700, out to the west-north-west
    m0 = (342, 1700); m1 = (225, 1760)
    # a slipway at y ≈ 1320, down into the bay
    s0 = (240, 1330); s1 = (214, 1318)
    # the boats: moored along the quay inside the Môle, and two out at anchor; each its spot, its heading (bow), its variant
    sh = dense(BAY, 4.0)
    boats = []
    spots = [(1800, 8, 1), (1880, 7, 2), (1960, 9, 4), (2050, 7, 3), (2150, 8, 5), (2330, 9, 2), (2420, 7, 1), (2520, 8, 4)]
    for y, off, v in spots:
        i = min(range(len(sh)), key=lambda k: abs(sh[k][1] - y) + (0 if 1700 < sh[k][1] < 2700 else 1e9))
        nx, ny = seaward(sh, i)
        x, yy = sh[i][0] + nx * off, sh[i][1] + ny * off
        # bow along the shore, alternately north and south
        tx, ty = ny, -nx   # along the shore (southward going north→south… sign by k)
        sgn = 1 if v % 2 else -1
        boats.append({'p': ll(x, yy), 'bow': [R(tx * sgn), R(ty * sgn)], 'v': v, 'moor': 4.6})   # (moored: alongside the quay as the terrain draws it — coast.js)
    for (x, y, h, v) in [(150, 2050, 200, 2), (190, 2360, 250, 4), (180, 1640, 300, 1)]:
        a = math.radians(h)
        boats.append({'p': ll(x, y), 'bow': [R(math.cos(a)), R(math.sin(a))], 'v': v})
    # the quay lamps: west of the road, between the road and the quay's edge
    P = road('Quai des Lanternes')[3]
    lamps = [ll(x, y) for x, y, _ in offset_line(P, -9.5, 50, 470, 5)]   # every ~25 m (samples are 5 m)
    out.append({'label': 'Port-Lanterne', 'model': 'lv_harbour', 'center': ll(300, 1900),
                'shore': [ll(x, y) for x, y in shore], 'mole': [ll(*m0), ll(*m1)], 'slip': [ll(*s0), ll(*s1)],
                'boats': boats, 'lamps': lamps})

    # the night market: a row of stalls on the quay by the Halle, facing the road
    stalls = [ll(x, y) for x, y, _ in offset_line(P, -19, 0, len(P) - 1, 1) if 1990 < y < 2190][::2]
    face = [ll(x, y) for x, y, _ in offset_line(P, -6, 0, len(P) - 1, 1) if 1990 < y < 2190][::2]
    out.append({'label': 'Marché de Nuit', 'model': 'lv_market', 'center': ll(440, 2090), 'stalls': stalls, 'face': face})

    # the cliffs: the foot line dense; the sea stacks offshore; la Vive's fall
    cl = dense(CLIFFS, 6.0)
    stacks = []
    for (i_seg, f, off, v, sc, yaw) in [(3, .45, 85, 1, 1.0, 20), (3, .8, 150, 3, 1.0, 80), (4, .6, 120, 2, 1.0, 140),
                                         (5, .35, 70, 3, .8, 200), (6, .5, 140, 1, .75, 300)]:
        (x0, y0), (x1, y1) = CLIFFS[i_seg], CLIFFS[i_seg + 1]
        x, y = x0 + (x1 - x0) * f, y0 + (y1 - y0) * f
        dx, dy = x1 - x0, y1 - y0; L = math.hypot(dx, dy)
        nx, ny = dy / L, -dx / L   # (the right of travel: the sea)
        stacks.append({'p': ll(x + nx * off, y + ny * off), 'v': v, 's': sc, 'yaw': yaw})
    vive = LY.VIVE
    out.append({'label': 'Falaises de la Corniche', 'model': 'lv_coastcliffs', 'center': ll(1000, -2300),
                'coast': [ll(x, y) for x, y in cl], 'stacks': stacks,
                'fall': [ll(*vive[-2]), ll(*vive[-1]), ll(vive[-1][0], vive[-1][1] - 120)]})

    # spectators along the finish ramp's last 400 m (the builder keeps them off the road, on its verges)
    P = road('Montée du Phare')[3]
    n = len(P)
    out.append({'label': 'Montée du Phare spectators', 'model': 'lv_crowd', 'center': ll(*P[n // 2][:2]),
                'left': [ll(x, y) for x, y, _ in offset_line(P, -8.0, n // 3, n - 2, 1)],
                'right': [ll(x, y) for x, y, _ in offset_line(P, 8.0, n // 3, n - 2, 1)]})
    return out
