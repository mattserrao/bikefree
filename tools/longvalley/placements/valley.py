"""Long Valley — the valley area's hero placements (merged into routes/cities/longvalley-heroes.json by heroes.py):
the aqueduct, the four locks, the rail tunnel, the orchards, the village's dressing (with the barge and the lift
bridge on the canal), the lake's jetty, boathouse, reeds and mist. Built by js/world/toolbox/landmarks/longvalley/valley.js.

Everything here is in layout.py's local metres (x east, y north) turned to [lat, lon] with ll(); the builders take
every height at runtime (the terrain may shift).
"""
import math

CANAL_OFF = None    # (layout.CANAL_OFF: the canal's centre line, this far right of the towpath — south; set in placements)


def _h(n):
    """A seeded hash in [0, 1)."""
    x = math.sin(n * 127.1 + 311.7) * 43758.5453
    return x - math.floor(x)


def placements(road, ll, offset_line, LY):
    global CANAL_OFF
    CANAL_OFF = LY.CANAL_OFF
    out = []
    name, kind, surf, P, spans, s = road('Chemin de Halage')
    a0, a1 = [(a, b) for a, b, k, n in spans if k == 'bridge'][0]

    def near_x(x):
        return min(range(len(P)), key=lambda i: abs(P[i][0] - x))

    # ---- the aqueduct: the towpath's bridge run and the canal's line beside it, out to where the canal's ribbons end
    # (heroes.py: offset_line(P, 12, 0, a0 - 4) and (a1 + 4, end), every 2nd sample)
    rib_w = offset_line(P, CANAL_OFF, 0, a0 - 4)[-1]
    rib_e = offset_line(P, CANAL_OFF, a1 + 4)[0]
    canal = offset_line(P, CANAL_OFF, a0 - 6, a1 + 7, step=1)
    tow = [P[i] for i in range(a0 - 6, a1 + 7)]
    out.append({'label': 'Aqueduc de la Gorge', 'model': 'lv_aqueduct', 'center': ll(4010, 3115), 'arches': 9,
                'path': [ll(x, y) for x, y, _ in tow], 'canal': [ll(x, y) for x, y, _ in canal],
                'ribbonEnds': [ll(rib_w[0], rib_w[1]), ll(rib_e[0], rib_e[1])],
                'span': [ll(P[a0][0], P[a0][1]), ll(P[a1][0], P[a1][1])]})

    # ---- the locks: the canal's line 45 m either side of each (the pounds' levels for reference; the water is read at
    # runtime), the keeper's cottage at the second (east of the aqueduct, the canal's busiest)
    locks = []
    for k, x in enumerate(LY.LOCKS):
        i = near_x(x)
        line = offset_line(P, CANAL_OFF, max(1, i - 6), min(len(P) - 2, i + 7), step=1)   # (±30 m: the flight's locks are ~65 m apart)
        lo = [p for p in LY.POUNDS if p[1] == x][0][2]
        hi = [p for p in LY.POUNDS if p[0] == x][0][2]
        locks.append({'line': [ll(px, py) for px, py, _ in line], 'lo': lo, 'hi': hi, 'keeper': k == 4, 'name': f'Écluse {k + 1}'})
    out.append({'label': 'Écluses du Canal des Lanternes', 'model': 'lv_locks', 'center': ll(LY.LOCKS[1], 3150), 'locks': locks})

    # ---- the barge: up and down the pound between locks 2 and 3 (its line clear of the chambers)
    # (the longest pound off the aqueduct: [2 Dec] the flight's pounds between its locks are short)
    bx0, bx1, _ = max((p for p in LY.POUNDS if p[0] >= LY.AQUEDUCT[1]), key=lambda p: p[1] - p[0])
    i0, i1 = near_x(bx0 + 70), near_x(bx1 - 70)
    line = offset_line(P, CANAL_OFF, i0, i1, step=2)
    out.append({'label': 'La Marie-Jeanne (barge)', 'model': 'lv_barge', 'center': ll(line[len(line) // 2][0], line[len(line) // 2][1]),
                'path': [ll(x, y) for x, y, _ in line]})

    # ---- the lift bridge over the canal basin at the harbour end: across the canal, square to the towpath
    i = near_x(2190)
    x, y, _ = P[i]; dx, dy = P[i + 1][0] - P[i - 1][0], P[i + 1][1] - P[i - 1][1]; L = math.hypot(dx, dy)
    nx, ny = dy / L, -dx / L
    out.append({'label': 'Pont-levis du Bassin', 'model': 'lv_liftbridge', 'center': ll(x + nx * LY.canal_off(x), y + ny * LY.canal_off(x)),
                'from': ll(x + nx * 4, y + ny * 4), 'to': ll(x + nx * (LY.canal_off(x) + 9), y + ny * (LY.canal_off(x) + 9))})

    # ---- the rail tunnel: the forest road's tunnel run (valley.js takes the graph's own samples of it)
    name, kind, surf, F, fspans, fs = road('Route de la Forêt')
    t0, t1 = [(a, b) for a, b, k, n in fspans if k == 'tunnel'][0]
    out.append({'label': 'Tunnel du Chemin de Fer', 'model': 'lv_tunnel', 'center': ll((F[t0][0] + F[t1][0]) / 2, (F[t0][1] + F[t1][1]) / 2),
                'path': [ll(x, y) for x, y, _ in F[t0:t1 + 1]], 'year': 1887})

    # ---- the orchards: parcels of rows on the valley floor either side of the Route des Vergers (x 6400–8600), each
    # its own row bearing and spacing; valley.js fills them and keeps the trees off the ways, the buildings and water
    name, kind, surf, R, rspans, rs = road('Route des Vergers')
    parcels = []
    k = 0
    for i in range(6, len(R) - 6, 15):
        x, y, _ = R[i]
        if 8040 < x < 8600: continue   # (the village)
        dx, dy = R[i + 1][0] - R[i - 1][0], R[i + 1][1] - R[i - 1][1]; L = math.hypot(dx, dy)
        nx, ny = dy / L, -dx / L
        for side in (1, -1):
            k += 1
            if _h(k * 1.7) < .18: continue   # (a meadow between)
            off = 22 + _h(k * 3.1) * 14
            depth = 40 + _h(k * 5.3) * 50
            c = (x + nx * side * (off + depth / 2), y + ny * side * (off + depth / 2))
            bearing = math.degrees(math.atan2(dx, dy)) + (_h(k * 7.9) - .5) * 24
            parcels.append({'c': ll(*c), 'deg': round(bearing, 1), 'len': round(30 + _h(k * 2.3) * 12, 1), 'wid': round(depth, 1),
                            'row': round(6.5 + _h(k * 4.1) * 1.5, 1), 'gap': round(5 + _h(k * 6.7) * 1.2, 1), 'seed': k})
    out.append({'label': 'Les Vergers', 'model': 'lv_orchards', 'center': ll(7400, 3700), 'parcels': parcels})

    # ---- the village of Pommeraye: bunting across the cobbled climb, the fountain-trough, the wayside cross
    bunt = []
    for i in range(len(R)):
        x, y, _ = R[i]
        if 8280 <= x <= 8430 and i % 5 == 0:
            dx, dy = R[i + 1][0] - R[i - 1][0], R[i + 1][1] - R[i - 1][1]; L = math.hypot(dx, dy)
            bunt.append({'p': ll(x, y), 'dir': [round(dx / L, 4), round(dy / L, 4)]})
    def beside(x0, side, off):
        i = min(range(1, len(R) - 1), key=lambda j: abs(R[j][0] - x0))
        x, y, _ = R[i]; dx, dy = R[i + 1][0] - R[i - 1][0], R[i + 1][1] - R[i - 1][1]; L = math.hypot(dx, dy)
        return ll(x + dy / L * side * off, y - dx / L * side * off), [round(dx / L, 4), round(dy / L, 4)]
    fpos, fdir = beside(8230, -1, 9.5)
    cpos, cdir = beside(8120, 1, 9)
    out.append({'label': 'Pommeraye', 'model': 'lv_village', 'center': ll(8330, 3780), 'bunting': bunt,
                'fountain': {'p': fpos, 'dir': fdir}, 'cross': {'p': cpos, 'dir': cdir}})

    # ---- the lake: the jetty and the boathouse on its north shore, reeds round its shallows, mist over the water
    (cx, cy), a, b, lvl = LY.LAKE['c'], LY.LAKE['a'], LY.LAKE['b'], LY.LAKE['level']
    shore = lambda x: (x, cy + b * math.sqrt(max(0, 1 - ((x - cx) / a) ** 2)))
    jx, jy = shore(11470)
    bx, by = shore(11640)
    reeds = []
    for k in range(64):
        t = 2 * math.pi * k / 64
        if 0.9 < t < 2.0 or _h(k * 9.1) < .3: continue   # (clear of the jetty and the boathouse)
        reeds.append(ll(cx + a * .985 * math.cos(t), cy + b * .975 * math.sin(t)))
    out.append({'label': LY.LAKE['name'], 'model': 'lv_lake', 'center': ll(cx, cy), 'axes': [a, b], 'level': lvl,
                'jetty': {'p': ll(jx, jy + 2), 'dir': [0, -1]}, 'boathouse': {'p': ll(bx, by - 2), 'dir': [0, -1]}, 'reeds': reeds})
    return out
