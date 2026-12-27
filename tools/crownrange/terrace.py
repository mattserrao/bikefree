"""The Crown Terrace: high sheep country laid out in belts. Clipped shelter hedges beside the road and across the fields, stone walls, the woolshed with its yards, bales, merinos in the paddocks."""
from britain import walls
from . import plan as P, way
from .town import DRY, LOW
HEDGE = ('cr_hedgea', 'cr_hedgeb')


def apply(S, api):
    T = walls.kit(S); it = lambda a, m, sd, lat, **o: T.append({'asset': a, 'atM': m, 'side': sd, 'lat': lat, **o}); W = lambda a, b, sd, lat, k=DRY, **o: walls.beside(T, way, a, b, sd, lat, k, **{'ruin': False, **o})
    S['place'] = [q for q in S['place'] if q['asset'] not in ('nz_woolshed', 'nz_woolshedb', 'nz_hay', 'nz_hipi')]
    def belt(m, sd, l0, l1, lean=0):      # a hedge across the fields, from l0 to l1 metres off the road
        g = 1 if sd == 'right' else -1; a, b = way.plan(m, g * l0), way.plan(m + lean, g * l1); n = max(1, round(((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2) ** .5 / 8.8))
        for i in range(n): x, z = (a[0] + (b[0] - a[0]) * (i + .5) / n, a[1] + (b[1] - a[1]) * (i + .5) / n); way.near(x, z)[0] > 9 and T.append({'asset': HEDGE[i % 2], 'll': [round(v, 7) for v in way.latlon(x, z)], 'yaw': walls.yaw(b[0] - a[0], b[1] - a[1]), 'foot': False})
    along = lambda a, b, sd, lat: [it(HEDGE[(m // 9) % 2], m + 4.4, sd, lat, face='along', rot=90, foot=False) for m in range(a, b - 7, 9)]
    along(9330, 9520, 'left', 12.5); along(9560, 9700, 'right', 13); along(11360, 11520, 'right', 13)
    for m, sd, l0, l1, lean in ((8700, 'right', 11, 120, 10), (9190, 'right', 12, 150, -20), (9760, 'right', 13, 170, 15), (10320, 'right', 12, 150, -15), (10320, 'left', 14, 120, 10), (10900, 'right', 12, 160, 20), (11040, 'left', 14, 110, -10), (11540, 'left', 14, 70, 10)): belt(m, sd, l0, l1, lean)
    # walls from the top of the Zig Zag to the first paddock, and by the woolshed
    W(8270, 8560, 'left', 6.4, gates=(8420,)); W(8300, 8480, 'right', 6.4); W(9100, 9180, 'right', 6.4); W(9790, 9860, 'left', 6.6); W(9950, 10010, 'left', 6.6)
    F = lambda a, b, sd, lat=7.4: [it('cr_fence', m + 2.5, sd, lat, face='along', rot=90, foot=False) for m in range(a, b - 4, 5)]
    F(8570, 9090, 'left'); F(8490, 9095, 'right'); F(9195, 9540, 'right'); F(9540, 9780, 'left'); F(9710, 10290, 'right'); F(10330, 10880, 'right'); F(10910, 11350, 'right'); F(11060, 11110, 'left'); F(11530, 12080, 'right')
    # ---- the woolshed, its yards full
    for a, m, sd, off, _, _ in P.FARM[:3]:
        if a == 'cr_yards':
            g = -1 if sd == 'left' else 1
            for u in range(-12, 12, 4):
                for v in (-10, 0, 10): (u, v) not in ((-4, -10), (4, 0)) and T.append({'asset': 'cr_rail', 'atM': m + u + 2, 'side': sd, 'lat': off + v, 'face': 'along', 'rot': 90, 'foot': False})
            for v in range(-10, 10, 4):
                for u in (-12, 0, 12): T.append({'asset': 'cr_rail', 'atM': m + u, 'side': sd, 'lat': off + v + 1.6, 'face': 'road', 'rot': 90, 'foot': False}) if v < 8 else None
            it('cr_gate', m - 2, sd, off - 10, face='along', rot=90)
        else: it(a, m, sd, off, foot=False)
    it('cr_implement', 10935, 'left', 30, foot=False); it('cr_implement', 8655, 'left', 27, foot=False)
    for m, sd, l, r in ((8600, 'right', 15, 20), (8612, 'right', 17, 60), (9655, 'left', 15, 0), (10012, 'left', 22, 40), (11240, 'right', 16, 15), (11255, 'right', 19, 80)): it('cr_bales', m, sd, l, rot=r)
    it('br_quad', 9880, 'left', 13.5, rot=30); it('cr_musterer', 9874, 'left', 12.5, rot=10)
    spot = lambda m, sd, l, n, sp, k='sheepMerino', **o: {'atM': m, 'side': sd, 'lat': l, 'kind': k, 'count': n, 'spreadM': sp, 'walk': .3, **o}
    S['herdSpots'] = [spot(8880, 'right', 26, 9, 14), spot(9060, 'left', 24, 7, 12, 'sheepMerinoPale'), spot(9440, 'right', 25, 10, 15), spot(9868, 'left', 22, 26, 6.5, 'sheepMerinoDust', flock=True), spot(10220, 'right', 24, 9, 14, 'sheepMerinoPale'), spot(11200, 'right', 26, 10, 15), spot(11680, 'left', 22, 8, 13, 'sheepMerinoPale')]
    S['herdSpots'] += [spot(5600, 'right', 15, 5, 9), spot(6330, 'right', 13, 5, 8, 'sheepMerinoPale'), spot(6700, 'right', 15, 6, 9), spot(7700, 'right', 15, 6, 9, 'sheepMerinoDust'), spot(5180, 'left', 26, 8, 13), spot(8420, 'right', 24, 8, 13)]
    # ---- the road down to the river, each stretch with one thing of its own: horses under the maples, a deer farm in the open, a shed with its hay, clipped hedges
    S['herdSpots'] += [spot(1960, 'right', 16, 4, 8, 'horseGrey'), spot(1990, 'right', 17, 4, 7, 'horseChestnut'), spot(2925, 'left', 19, 9, 12, 'redHind'), spot(2945, 'left', 21, 3, 7, 'redStag'), spot(11080, 'left', 18, 7, 9, 'sheepMerinoDust')]
    along(1760, 1880, 'right', 11.5); belt(1885, 'right', 11, 70, 4); along(3300, 3420, 'left', 12.5); along(4215, 4330, 'left', 12)
    it('cr_implement', 3085, 'right', 24, foot=False); it('cr_bales', 3062, 'right', 15, rot=20); it('cr_bales', 3056, 'right', 18, rot=70); F(1900, 2050, 'right'); F(2790, 2960, 'right', 9)
    it('cr_implement', 11165, 'left', 20, foot=False); it('cr_bales', 11138, 'left', 14, rot=10); it('cr_bales', 11146, 'left', 17.5, rot=65); along(11235, 11330, 'left', 12)
    S['life']['movers'] = []; S['noHerds'] = True
