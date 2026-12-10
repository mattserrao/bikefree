"""Long Valley — the north shore desert's placements (9 Dec 2026; Project doc claude/long-valley-desert-plan.md). Built by
js/world/toolbox/landmarks/longvalley/desert.js (lv_desert) and, as they are, outwest-landmarks.js (ow_hoodoos, ow_arches,
ow_buttes: Out West's red rock — the user: "add elements from out west as well").

  lv_desert   the red mesas and the Falaise des Tombeaux with its Nabataean tombs; the Cité des Sables (the colonnade
              along the Voie des Colonnes, the arch over it, the theatre, a temple's ruin, fallen drums); the Temple
              d'Ammara by the oasis's pool and its obelisks; the colossal head in the sand; the palms; the caravans' camp
              and their camels (standing, kneeling); the shipwreck on the beach; a boardwalk over the soft sand on the
              Piste des Caravanes; sand blowing off the crests near the trails; sea fog drifting in over the coast road;
              race day at the climb's finish

The desert's shape is tools/longvalley/desert.py's; heights are read at run time. No randomness: a seeded hash.
"""
import math
import numpy as np
import desert as DS


def _h(n):
    x = math.sin(n * 127.1 + 311.7) * 43758.5453
    return x - math.floor(x)


def placements(road, ll, offset_line, LY):
    out = []
    roads = {r[0]: LY.sample_road(r) for r in LY.DESERT_ROADS}
    road_pts = np.array([(p[0], p[1]) for r in roads.values() for p in r[3][::2]])

    def clear(x, y, d):
        return float(np.min(np.hypot(road_pts[:, 0] - x, road_pts[:, 1] - y))) > d

    def bearing(name, x, y):
        """The way's bearing (deg from north, clockwise) at its sample nearest (x, y), and that sample."""
        P = roads[name][3]
        i = min(range(1, len(P) - 1), key=lambda k: math.dist(P[k][:2], (x, y)))
        dx, dy = P[i + 1][0] - P[i - 1][0], P[i + 1][1] - P[i - 1][1]
        return math.degrees(math.atan2(dx, dy)) % 360, P[i]

    spec = {'label': 'Désert du Nord', 'model': 'lv_desert', 'center': ll(*DS.OASIS['c'])}

    # ---- the mesas (one with a low talus: the tombs' cliff), each its long axis by a point along it
    spec['mesas'] = []
    for k, (mx, my, ha, hb, mh, yaw, name) in enumerate(DS.MESAS):
        ux, uy = math.cos(yaw), math.sin(yaw)
        spec['mesas'].append({'name': name, 'c': ll(mx, my), 'u': ll(mx + ux * 100, my + uy * 100), 'R': round(hb * .78), 'aspect': round(ha / hb, 2),
                              'H': mh, 'tombs': name == 'Falaise des Tombeaux', 'seed': 17 + k * 7})
    # the tombs: on the Falaise's west face (toward the oasis), along its middle
    mx, my, ha, hb, mh, yaw, _ = DS.MESAS[0]
    ux, uy = math.cos(yaw), math.sin(yaw); nx, ny = -uy, ux
    if nx > 0: nx, ny = -nx, -ny   # (the west side)
    spec['tombs'] = []
    for j, t in enumerate((-.42, -.24, -.05, .12, .3, .46)):
        big = j in (2, 4)
        spec['tombs'].append({'c': ll(mx + ux * ha * t * .78 + nx * hb * .78, my + uy * ha * t * .78 + ny * hb * .78), 'out': ll(mx + ux * ha * t * .78 + nx * (hb * .78 + 30), my + uy * ha * t * .78 + ny * (hb * .78 + 30)),
                              'w': 30 if big else 16 + 6 * _h(j), 'h': 40 if big else 22 + 8 * _h(j * 3), 'kind': 'khazneh' if big else ('step' if j % 2 else 'plain')})

    # ---- the Cité des Sables: the colonnade along the Voie des Colonnes inside the city, the arch over the way, the
    # theatre north of it, a temple's ruin south, fallen drums and a broken statue
    voie = roads['Voie des Colonnes'][3]
    inC = [i for i, p in enumerate(voie) if DS._inside(p[0], p[1], DS.CITY)]
    if inC:
        spec['colonnade'] = {'way': 'Voie des Colonnes', 'from': ll(*voie[inC[0]][:2]), 'to': ll(*voie[inC[-1]][:2]), 'off': 8.5, 'step': 5.5}
        am = voie[(inC[0] + inC[-1]) // 2]
        b_, _ = bearing('Voie des Colonnes', am[0], am[1])
        spec['arch'] = {'c': ll(am[0], am[1]), 'faceDeg': round(b_, 1)}
    spec['theatre'] = {'c': ll(1560, 8905), 'toward': ll(1560, 8700), 'r': 42}
    spec['ruinTemple'] = {'c': ll(1330, 8600), 'toward': ll(1300, 8740), 'w': 16, 'l': 30}
    spec['drums'] = [ll(1280 + 55 * _h(k), 8640 + 60 * _h(k * 2)) + [round(_h(k * 5) * 180, 1)] for k in range(10)]
    spec['statue'] = ll(1720, 8590)

    # ---- the Temple d'Ammara: on the pool's west bank, facing the circuit (its finish line before its steps)
    spec['temple'] = {'c': ll(*DS.TEMPLE), 'toward': ll(*DS.T[:2]), 'w': 22, 'l': 38}
    tx, ty = DS.TEMPLE; dx, dy = DS.T[0] - tx, DS.T[1] - ty; L = math.hypot(dx, dy); px, py = -dy / L, dx / L
    spec['obelisks'] = [ll(tx + dx * .55 + px * 17, ty + dy * .55 + py * 17), ll(tx + dx * .55 - px * 17, ty + dy * .55 - py * 17), ll(3050, 6880)]
    spec['finish'] = ll(*DS.T[:2])

    # ---- the colossal head: half buried beside the Piste des Caravanes, looking at it
    P = roads['Piste des Caravanes'][3]; i = len(P) * 2 // 5; x, y, _ = P[i]
    dx, dy = P[i + 1][0] - P[i - 1][0], P[i + 1][1] - P[i - 1][1]; L = math.hypot(dx, dy)
    hx, hy = x - dy / L * 34, y + dx / L * 34
    spec['head'] = {'c': ll(hx, hy), 'toward': ll(x, y)}

    # ---- the palms: a ring round the pool, a grove on its north side, a few out along the circuit
    (ox, oy), a, b, ang = DS.OASIS['c'], DS.OASIS['a'], DS.OASIS['b'], DS.OASIS['ang']
    palms = []
    for k in range(46):
        t = k / 46 * 2 * math.pi + .1 * _h(k); r = 1.22 + .5 * _h(k * 3)
        u, v = a * r * math.cos(t), b * r * math.sin(t)
        x, y = ox + u * math.cos(ang) - v * math.sin(ang), oy + u * math.sin(ang) + v * math.cos(ang)
        if clear(x, y, 9) and math.dist((x, y), DS.TEMPLE) > 30: palms.append(ll(x, y) + [round(9 + 9 * _h(k * 7), 1)])
    for k in range(40):
        x, y = ox + (_h(k * 11) - .5) * 360, oy + 120 + _h(k * 13) * 170
        if clear(x, y, 9) and math.dist((x, y), DS.TEMPLE) > 30: palms.append(ll(x, y) + [round(8 + 10 * _h(k * 5), 1)])
    spec['palms'] = palms

    # ---- the caravans: a camp of tents by the water, camels standing and kneeling there and resting along the trails
    camp = (2560.0, 7270.0)
    spec['tents'] = [ll(camp[0] + 40 * math.cos(k * 1.3), camp[1] + 26 * math.sin(k * 1.3)) + [round(k * 47 % 360, 1)] for k in range(5)]
    camels = []
    for k in range(10): camels.append(ll(camp[0] + (_h(k) - .5) * 80, camp[1] - 30 + (_h(k * 2) - .5) * 40) + [round(_h(k * 3) * 360, 1), 1 if _h(k * 4) < .45 else 0])
    for name, f in (('Piste des Caravanes', .7), ('Route des Dunes', .38), ('Voie des Colonnes', .2)):
        Pp = roads[name][3]; j = int(len(Pp) * f); x, y, _ = Pp[j]; dx, dy = Pp[j + 1][0] - Pp[j - 1][0], Pp[j + 1][1] - Pp[j - 1][1]; L = math.hypot(dx, dy)
        for k in range(4):
            o = 14 + 4 * k; camels.append(ll(x + dy / L * o + dx / L * (k - 1.5) * 4, y - dx / L * o + dy / L * (k - 1.5) * 4) + [round(math.degrees(math.atan2(dx, dy)) + 90 * (k % 2), 1), 1 if k == 3 else 0])
    spec['camels'] = camels

    # ---- the shipwreck on the beach (its bow to the dunes)
    spec['wreck'] = {'c': ll(*DS.WRECK), 'yawDeg': 70}

    # ---- the boardwalk over the soft sand: a stretch of the Piste des Caravanes where the dunes close in
    spec['boardwalk'] = {'way': 'Piste des Caravanes', 'from': ll(*P[int(len(P) * .52)][:2]), 'to': ll(*P[int(len(P) * .64)][:2])}

    # ---- the blowing sand: crests within 60–260 m of the trails (local maxima of the dunes), each a source
    xs = np.arange(-200, 4400, 30.0); ys = np.arange(3700, 9500, 30.0)
    XX, YY = np.meshgrid(xs, ys)
    from scipy.spatial import cKDTree
    T = cKDTree(road_pts); dd, _ = T.query(np.stack([XX.ravel(), YY.ravel()], 1)); dd = dd.reshape(XX.shape)
    w = DS.weight(XX, YY)
    Hd = DS.dunes(XX, YY, dd) * (w > .5)
    from scipy import ndimage
    mx_ = (Hd == ndimage.maximum_filter(Hd, size=5)) & (Hd > 9) & (dd > 50) & (dd < 280)
    js, is_ = np.nonzero(mx_)
    order = sorted(range(len(js)), key=lambda k: _h(k * 1.7))[:160]
    spec['spouts'] = [ll(float(XX[js[k], is_[k]]), float(YY[js[k], is_[k]])) + [round(float(Hd[js[k], is_[k]]), 1)] for k in order]
    spec['windDeg'] = 20

    # ---- the sea fog: banks offshore along the coast, patches drifting in over Route des Dunes
    fog = []
    for y in range(3900, 9400, 380): fog.append(ll(-140, y) + [260, 0])
    Pd = roads['Route des Dunes'][3]
    for k in range(0, len(Pd), 95):
        x, y, _ = Pd[k]; fog.append(ll(x - 40, y) + [150 + 60 * _h(k), 1])
    spec['fog'] = fog

    # ---- race day: the Montée de l'Oasis's finish at the temple (its last kilometre up the Montée and the circuit's
    # south piece)
    spec['race'] = {'ways': ['Montée des Sables', 'Circuit de l\'Oasis (sud)'], 'finish': ll(*DS.T[:2])}
    out.append(spec)

    # ---- Out West's red rock: hoodoos and spires round the col, arches by the climb
    hood = []
    for k in range(70):
        x, y = DS.COL[0] + (_h(k * 3.3) - .5) * 900, DS.COL[1] + (_h(k * 5.9) - .5) * 900
        if clear(x, y, 22) and DS.weight(x, y) > .8: hood.append(ll(x, y))
    out.append({'label': 'Cheminées des Sables', 'model': 'ow_hoodoos', 'points': hood})
    arches = []
    for name, f, kind in (('Montée des Sables', .36, 'delicate'), ('Montée des Sables', .62, 'window'), ('Piste des Caravanes', .25, 'landscape')):
        Pp = roads[name][3]; j = int(len(Pp) * f); x, y, _ = Pp[j]; dx, dy = Pp[j + 1][0] - Pp[j - 1][0], Pp[j + 1][1] - Pp[j - 1][1]; L = math.hypot(dx, dy)
        o = 55 if kind != 'landscape' else 90
        arches.append({'center': ll(x + dy / L * o, y - dx / L * o), 'faceDeg': round(math.degrees(math.atan2(dx, dy)) % 360, 1), 'kind': kind})
    out.append({'label': 'Arches des Sables', 'model': 'ow_arches', 'arches': arches})
    out.append({'label': 'Aiguilles des Sables', 'model': 'ow_buttes', 'buttes': [
        {'name': 'Aiguille du Col', 'center': ll(2050, 6350), 'kind': 'spire', 'R': 22, 'H': 70},
        {'name': 'Les Trois Sœurs', 'center': ll(1350, 5550), 'kind': 'sisters', 'R': 30, 'H': 55},
        {'name': 'La Moufle', 'center': ll(3400, 6200), 'kind': 'mitten', 'R': 70, 'H': 95}]})
    return out
