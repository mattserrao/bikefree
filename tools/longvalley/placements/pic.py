"""Long Valley — the Pic des Brumes' placements (5 Dec 2026; user: "start in Kerbrume, out to a valley, then a mountain …
small villages, gradually more alpine … snowy, rugged rocks, pine trees, snow banks and bluffs … switchbacks, flats, a
tunnel … a climb to a summit peak"). Built by js/world/toolbox/landmarks/longvalley/pic.js (lv_pic) and valley.js (lv_tunnel,
reused as it is for the Tunnel des Neiges).

The roads' lines go to the builder at 10 m (it puts the snow banks, the marker poles, the conifers, the bluffs and the
boulders along them by the height it reads at run time); the villages' props and the summit's pieces are placed here.
"""
import math


def _h(n):
    x = math.sin(n * 127.1 + 311.7) * 43758.5453
    return x - math.floor(x)


CLIMB = ['Route de la Brume', 'Combe de Fer', 'Route des Granges', 'Montée du Haut-Col', 'Corniche des Neiges', 'Montée du Pic',
         'Boucle du Pic (est)', 'Boucle du Pic (nord)', 'Boucle du Pic (ouest)']


def placements(road, ll, offset_line, LY):
    out = []
    P_ = LY.PIC

    # ---- the Tunnel des Neiges: valley.js's lv_tunnel, as the rail tunnel (its portals, lining, lanterns and the lid)
    name, kind, surf, G, gspans, gs = road('Route des Granges')
    t0, t1 = [(a, b) for a, b, k, n in gspans if k == 'tunnel'][0]
    out.append({'label': 'Tunnel des Neiges', 'model': 'lv_tunnel', 'center': ll((G[t0][0] + G[t1][0]) / 2, (G[t0][1] + G[t1][1]) / 2),
                'path': [ll(x, y) for x, y, _ in G[t0:t1 + 1]], 'year': 1911})

    # ---- the roads' lines (10 m), with the tunnel's run marked so nothing goes on its lid by the portals
    roads = []
    for nm in CLIMB:
        name, kind, surf, P, spans, s = road(nm)
        cut = [(a, b) for a, b, k, n in spans if k == 'tunnel']
        pts = []
        for i in range(0, len(P), 2):
            x, y, z = P[i]
            if any(a - 12 <= i <= b + 12 for a, b in cut): continue
            pts.append(ll(x, y) + [round(z, 1)])
        roads.append({'name': nm, 'path': pts, 'hw': 3.2 if 'Boucle' in nm else 3.6})

    # ---- the villages: Saint-Aubin (valley stone), Valbrume, Les Granges (alpine) — the alps pack's farm edge and the
    # valley kit's fountain and cross, each a little off the road on its side
    def beside(nm, f, side, off):
        name, kind, surf, P, spans, s = road(nm)
        i = max(1, min(len(P) - 2, int(f * (len(P) - 1))))
        x, y, _ = P[i]; dx, dy = P[i + 1][0] - P[i - 1][0], P[i + 1][1] - P[i - 1][1]; L = math.hypot(dx, dy) or 1
        return x + dy / L * off * side, y - dx / L * off * side, math.atan2(dy, dx)

    props = []
    def put(k, nm, f, side, off, turn=0.0):
        x, y, a = beside(nm, f, side, off)
        props.append({'k': k, 'at': ll(x, y), 'dir': round(a + turn, 3)})
    # Saint-Aubin: a wayside cross at each end, dry-stone walls along the fields past the houses
    put('cross', 'Route de la Brume', 0.43, 1, 6.5); put('cross', 'Route de la Brume', 0.65, -1, 6.5)
    for k in range(6): put('stonewall', 'Route de la Brume', 0.66 + k * 0.012, 1, 9)
    for k in range(5): put('stonewall', 'Route de la Brume', 0.36 + k * 0.012, -1, 9)
    # Valbrume: the fountain on its little square, a cross, troughs, haybales in the meadow below the Combe
    put('fountain', 'Route de la Brume', 0.93, -1, 9, math.pi / 2); put('vcross', 'Route de la Brume', 0.97, 1, 7)
    put('trough', 'Route de la Brume', 0.88, 1, 6.5); put('trough', 'Combe de Fer', 0.04, -1, 6.5)
    for k in range(7): put('haybale', 'Combe de Fer', 0.05 + k * 0.004, 1, 22 + 9 * _h(k), _h(k + 9) * 3)
    for k in range(8): put('fence', 'Combe de Fer', 0.02 + k * 0.004, 1, 7.5)
    # Les Granges: the fountain trough, the cross, fences and haybales round the barns, a woodpile's logs
    put('fountain', 'Route des Granges', 0.33, 1, 10, math.pi / 2); put('vcross', 'Route des Granges', 0.12, -1, 7)
    put('trough', 'Route des Granges', 0.42, -1, 6.5); put('trough', 'Route des Granges', 0.22, 1, 6.5)
    for k in range(10): put('fence', 'Route des Granges', 0.05 + k * 0.006, -1, 8)
    for k in range(10): put('fence', 'Route des Granges', 0.5 + k * 0.006, 1, 8)
    for k in range(6): put('haybale', 'Route des Granges', 0.55 + k * 0.01, -1, 25 + 12 * _h(k + 3), _h(k + 4) * 3)
    for k in range(4): put('log', 'Route des Granges', 0.27 + k * 0.003, -1, 7.5, math.pi / 2)
    # ([6 Dec] race day) bunting across the road in the three villages
    for nm, fs in (('Route de la Brume', (.5, .54, .58, .62, .9, .93, .96)), ('Route des Granges', (.24, .3, .36, .42))):
        for f in fs: put('bunting', nm, f, 1, 0)
    # the col (Haut-Col): a cross on the pass
    put('cross', 'Montée du Haut-Col', 0.995, 1, 7)

    # ---- the summit: the loop's middle holds an old watchtower (Osnabrück's Bucksturm, from the Kerbrume kit), a ring
    # of standing stones round it, cairns on the loop's edge; the KOM banner over the finish at the loop's far corner
    sx = (P_['summit'][0] + P_['summit_s'][0] + P_['summit_w'][0]) / 3
    sy = (P_['summit'][1] + P_['summit_s'][1] + P_['summit_w'][1]) / 3
    # ([6 Dec] the tower drawn in toward the finish corner, so the line's shot has it: 45 % of the way from the line to
    #  the loop's middle; the stones ringed round it)
    # ([6 Dec] still behind the rider at the line: now ahead of it, past the line on the right, where the finish's
    #  picture looks)
    name, kind, surf, E0, _, _ = road('Boucle du Pic (est)')
    dx, dy = E0[-1][0] - E0[-4][0], E0[-1][1] - E0[-4][1]; dl = math.hypot(dx, dy) or 1; dx, dy = dx / dl, dy / dl
    sx, sy = E0[-1][0] + dx * 40 + dy * 16, E0[-1][1] + dy * 40 - dx * 16
    ring = [ll(sx + 16 * math.cos(a), sy + 16 * math.sin(a)) + [round(a, 3)] for a in [k * math.tau / 9 + 0.3 for k in range(9)]]
    name, kind, surf, E_, es, ess = road('Boucle du Pic (est)')
    fx, fy, _ = E_[-1]; ex, ey, _ = E_[-3]
    cairns = []
    for nm, f in (('Boucle du Pic (est)', .5), ('Boucle du Pic (nord)', .5), ('Boucle du Pic (ouest)', .45), ('Montée du Pic', .985)):
        x, y, a = beside(nm, f, 1 if nm != 'Montée du Pic' else -1, 8)
        cairns.append(ll(x, y))
    summit = {'center': ll(sx, sy), 'stones': ring, 'cairns': cairns, 'finish': ll(fx, fy), 'finishFrom': ll(ex, ey)}

    out.append({'label': 'Pic des Brumes', 'model': 'lv_pic', 'center': ll(sx, sy), 'snowLineM': 1000, 'snowFullM': 1140,
                'roads': roads, 'props': props, 'summit': summit})
    return out
