"""What stands along the way and who is there: lamps, the gardens of Recoletos and the Paseo del Prado (a tree, a stall, a thing to look at for every stretch, no two alike), terraces, people, the small finds. Things: kit.py."""
import math
import numpy as np
from . import lap
from .road import CROSS, END, at, kerb, shared, walk
from .sights import CIB, COL, GLO, NEP

PL, MA, TI, OL, CI, PI = ('platane0', 'platane1'), ('marronnier0',), ('tilleul0',), ('olivo0', 'olivo1'), ('cipresso0', 'cipresso1'), ('pinodom0', 'pinodom1')


def apply(S, api):
    M = lap(); T = S['street']; items = T['items']; R = api['R']; rows = S['treeRows'] = []; streets = S['avenue']['streets']; name = {1: 'right', -1: 'left'}; busy = []; bed = S['cityBlocks']
    mouth = lambda s, pad: any(abs(q['s'] - s) < q['hw'] + pad for q in streets); cross = lambda s, pad: any(abs(c - s) < pad for c in CROSS)
    def clear(p, r): return all(math.hypot(p[0] - x, p[1] - z) > r + q for x, z, q in busy)
    def far_from_road(p, d): return float(np.hypot(*(M.X - p).T).min()) > d
    def it(asset, s, lat, r=.6, turn=0, free=True, up=None, **o):
        """a thing lat m right of the road (left: less than 0), its front to it; not in a street's mouth, on a crossing or on another thing"""
        p = M.off(s, lat); sd = 1 if lat > 0 else -1
        if free and (sd > 0 and mouth(s, r + 2) or abs(lat) < kerb(s, sd) + walk(s, sd) + 1 and cross(s, r + 2.4) or not clear(p, r) or not far_from_road(p, kerb(s, sd) + min(r, .5) if abs(lat) < 12 else 6.4 + r)): return False
        busy.append((float(p[0]), float(p[1]), r)); far = abs(lat) > kerb(s, sd) + walk(s, sd) + 21; items.append({'asset': asset, 'atM': round(float(s) % END, 1), 'side': name[sd], 'lat': round(abs(float(lat)), 2), 'r': .5, 'rot': turn, 'foot': False, **({'y': round(float(M.y(s)) + up, 2)} if up is not None else {}), **o}); return True
    def tree(s, lat, sp, k, r=1.0):
        p = M.off(s, lat)
        if lat > 0 and mouth(s, 3.4) or not clear(p, r) or not far_from_road(p, 6.4): return
        busy.append((float(p[0]), float(p[1]), r)); rows.append({'fromM': round(float(s), 1), 'toM': round(float(s) + .5, 1), 'lateralM': round(abs(float(lat)), 1), 'everyM': 5, 'species': [sp], 'sides': name[1 if lat > 0 else -1], 'scale': round(k * (.92 + .16 * R.random()), 2)})
    U = S['suite'] = {**S['suite']}; U['trees'] = {n: n[:-1] for n in (*PL, *MA, *TI, *OL, *CI, *PI)} | {'palmizio0': 'palm', 'hazel': 'hazel'}      # (its own list: the script's other routes rename the shared one)
    U['vergeCards'] = {**U['vergeCards'], 'density': 0}; S['vegetation'] = {**S['vegetation'], 'vergeDensity': 0}      # (a street: nothing grows along the kerb)
    for p, r in ((CIB, 19), (NEP, 14.5), (COL, 9.5), (GLO, 12)): busy.append((*p, r))
    G = lambda s: kerb(s, 1) + walk(s, 1)      # the back of the pavement
    # ---- lamps
    def lamps(a, b, step, kind, sd=1, ban=0):
        k = 0
        for s in np.arange(a, b, step):
            for d in (0, 2, -2, 4, -4, 6):
                if it(kind, s + d, sd * (kerb(s + d, sd) + .7), .4):
                    if ban and k % ban == 0: items.append({**items[-1], 'asset': 'md_banderola', 'rot': 180 if k % 2 else 0})
                    break
            k += 1
    lamps(8, 232, 26, 'md_farola'); lamps(20, 232, 26, 'md_farola', -1); lamps(246, 770, 28, 'md_farola', 1, 2); lamps(784, 996, 24, 'md_farola'); lamps(796, 990, 24, 'md_farola', -1); lamps(1008, 1530, 28, 'md_farola', 1, 2); lamps(1540, 1690, 26, 'md_farola'); lamps(1548, 1684, 26, 'md_farola', -1)
    lamps(1700, 1956, 30, 'md_candelabro'); lamps(1966, 2630, 32, 'md_candelabro', 1, 2); lamps(2640, 2790, 22, 'md_candelabro'); lamps(2800, 3486, 32, 'md_candelabro', 1, 2); lamps(3496, 3738, 30, 'md_candelabro')
    lamps(3750, 4850, 28, 'md_farola'); lamps(3764, 4844, 28, 'md_farola', -1); lamps(4862, 5132, 24, 'md_farola'); lamps(4870, 5126, 24, 'md_farola', -1); lamps(5144, END - 6, 28, 'md_farola'); lamps(5158, END - 6, 28, 'md_farola', -1)
    # ---- the big pieces of the gardens first: they need the room
    for s, l, a, r, t in ((300, 20, 'md_pabellon', 7.5, 0), (470, 20, 'md_pabellon', 7.5, 0), (1452, 20.5, 'md_pabellon', 7.5, 0), (1196, 21, 'md_carrusel', 6.0, 0), (4560, -17, 'md_pabellon', 7.5, 0), (5236, 0, None, 0, 0)):
        a and it(a, s, l, r, t, up=.16)
    for s, l in ((420, 14.4), (1106, 14.6), (1318, 14.6), (3560, 10.6), (4420, 9.6), (5790, 14)): it('md_quiosco', s, l, 1.9)
    it('md_metro', 372, 14.6, 3.4, 90); it('md_metro', 2756, 14, 3.4, 90); it('md_metro', 4884, 14.5, 3.4, 90); it('md_metro', 1720, 10.0, 3.2, 90)
    # ---- the finds, each where a rider looks
    it('md_gorriones', 1262, 9.4, 1.6); it('md_guitarra', 566, 8.8, 1.2); it('md_castanas', 3590, 9.2, 1.4); it('md_organillero', 4308, 8.6, 1.6); it('md_pintor', 4148, -9.4, 1.2, 200); it('md_churros', 5470, 9.6, 2.2)
    # ---- Recoletos, out: planes in two rows, books and cafés under them. Back: limes and chestnuts, terraces, flowers
    def dress(a, b, lat, seq, step, r=1.6, turn=0, sd=1):
        s, k = a, 0
        while s < b:
            q = seq[k % len(seq)]; rr = {'md_parterre': 4.4, 'md_parterreb': 4.4, 'md_libros': 1.9, 'md_librosb': 1.9, 'md_flores': 2.0, 'md_cuadros': 2.9, 'md_seto': 2.2}.get(q, 2.4 if q.startswith('md_terraza') else 1.2)
            if it(q, s, sd * (lat if not callable(lat) else lat(s)), rr, turn): k += 1; s += step * (.8 + .4 * R.random())
            else: s += 1.5
    for i, s in enumerate(range(252, 604, 13)): tree(s, 13.4, PL[i % 2], .62, 1.1); i % 2 and tree(s + 6, 23.2, MA[0], .62, 1.2)
    dress(256, 596, 10.4, ['md_libros', 'md_banco', 'md_librosb', 'md_libros', 'md_urna', 'md_terraza0', 'md_libros', 'md_banco'], 11.5); dress(262, 596, 17.2, ['md_terraza1', 'md_parterre', 'md_terraza1', 'md_terraza0', 'md_parterreb'], 10)
    for i, s in enumerate(range(1006, 1534, 13)): tree(s, 13.2, TI[0] if (i // 4) % 2 else MA[0], .72, 1.1); i % 2 and tree(s + 6, 24.4, PL[0], .66, 1.2)
    dress(1012, 1526, 10.4, ['md_terraza2', 'md_urna', 'md_terraza2', 'md_banco', 'md_flores', 'md_terraza0', 'md_urna'], 12); dress(1016, 1524, 17.6, ['md_parterreb', 'md_terraza2', 'md_seto', 'md_terraza1', 'md_parterre'], 11)
    # the library's lawn: hedges, stone pines, cypresses either side of the stair, its railing
    for s in np.arange(618, 772, 4.05): abs(s - 690) < 13 or it('md_verja', s, 12.6, .2, up=.1)
    for s in (676, 704): it('md_pilar', s, 12.6, .5, up=.1)
    for s, l in ((640, 21), (656, 26), (668, 19), (712, 19), (724, 26), (742, 21)): tree(s, l, CI[int(s) % 2] if l == 19 else PI[int(s) % 2], .8 if l == 19 else .62)
    dress(624, 668, 16, ['md_parterre', 'md_seto'], 9.5); dress(712, 764, 16, ['md_parterre', 'md_seto'], 9.5)
    # Colón: olives in stone rings outside the turn and in the loop, cones and beds
    for s in (790, 812, 878, 902, 926, 952, 978): it('md_olivo', s, 15.5, 2.2) and tree(s, 15.5, OL[int(s) % 2], .9, 0) or None
    for i, s in enumerate((800, 822, 890, 914, 939, 964)): it('md_parterre' if i % 2 else 'md_conos', s, 22, 4 if i % 2 else 1.4)
    for i, a in enumerate(np.arange(.4, 6.6, math.pi / 3)): x, z = COL[0] + math.cos(a) * 13.5, COL[1] + math.sin(a) * 13.5; far_from_road(np.array([x, z]), 8.2) and items.append({'asset': 'md_conos' if i % 2 else 'md_urna', 'atM': 900, 'side': 'left', 'lat': 9, 'r': .1, 'xz': [round(x, 2), round(z, 2)], 'yaw': round(-math.degrees(a) - 90, 1), 'y': round(float(M.y(900)) + .14, 2), 'foot': False})
    dress(782, 996, 9.4, ['md_banco', 'md_urna', 'md_conos'], 15)
    # Alcalá: clipped cones, benches, taxis and a bus at the kerb
    for a, b in ((1702, 1950), (3498, 3736)): dress(a, b, 9.6, ['md_conos', 'md_terraza0', 'md_urna', 'md_banco', 'md_flores', 'md_conos'], 15)
    # the Gran Vía's pavements: narrow; a terrace, a flower stall, cones by the doors
    for a, b in ((1972, 2624), (2806, 3478)): dress(a, b, 8.3, ['md_conos', 'md_urna', 'bikes', 'md_conos', 'md_banco', 'md_urna'], 24)
    dress(2640, 2786, 14.5, ['md_terraza0', 'md_terraza1', 'md_conos', 'md_flores', 'md_terraza0'], 9); dress(2640, 2786, 9.6, ['md_urna', 'md_banco', 'md_conos'], 13)
    # ---- the long garden between the two ways, from Cibeles to Atocha: hedge and lamps at each kerb, planes over the walks, and down its middle a line of rooms: beds, small fountains, olives, painters, a café
    def garden(a, b, sp, sp2, k):
        for i, s in enumerate(np.arange(a, b, 12.5)):
            if 4010 < s < 4185 or 5806 < s < 5852: continue      # (the view to Neptune, from both ways)
            tree(s, -(kerb(s, -1) + 5.6), sp[i % len(sp)], k, 1.2)
            if i % 2: tree(s + 5, -(kerb(s, -1) + 15.5), sp2[i // 2 % len(sp2)], k * 1.05, 1.4)
        s = a
        while s < b:
            it('md_seto', s, -(kerb(s, -1) + walk(s, -1) + .7), 2.05); s += 4.06 if int(s / 26) % 3 else 8.2
    from .road import middle; middle(S, [(NEP, 19), ((325, 146), 19)])
    for (x, z), s in ((NEP, 4193), ((325, 146), 4140), ((393, -240), 115)):      # round floors: under Neptune, and in the middle of the two wide lawns
        y = float(M.y(s)) + (0 if s > 4000 else .1); put = lambda a, dx, dz, up, r: (items.append({'asset': a, 'atM': s, 'side': 'left', 'lat': 9, 'r': .1, 'xz': [round(x + dx, 2), round(z + dz, 2)], 'yaw': round(-math.degrees(math.atan2(-dx, dz)), 1) if dx or dz else 0, 'y': round(y + up, 2), 'foot': False}), busy.append((x + dx, z + dz, r)))
        put('mm_rondel', 0, 0, 0, 18)
        if (x, z) != NEP: put('md_fuente', 0, 0, .28, 5); [put('md_banco', math.sin(a) * 10.6, math.cos(a) * 10.6, .29, 1) for a in (.8, 2.36, 3.93, 5.5)]
        s > 4000 and [put('md_farola', math.sin(a) * 12.2, math.cos(a) * 12.2, .29, .5) for a in np.arange(0.12, 6, math.pi / 2)]
    mids = []
    for s in np.arange(3790, 4850, 21.0):
        p = M.at(s); u = M.right(s); d = np.hypot(*(M.X - p).T); far = np.abs(M.D - s) > 300; j = int(np.where(far, d, 1e9).argmin()); q = M.X[j]; gap = float(d[j]); mids.append((s, (p + q) / 2, gap))
    for i, (s, p, gap) in enumerate(mids):
        if gap < 30 or not clear(p, 5): continue
        l = float((p - M.at(s)) @ M.right(s)); kind = ('md_fuente', 'md_parterre', 'md_olivo', 'md_parterreb')[i % 4]
        if it(kind, s, l, 4.6, 90, up=.27) and kind == 'md_olivo': tree(s, l, OL[i % 2], 1.0, 0)
        if gap > 52: [it(('md_banco', 'md_urna', 'md_conos')[(i + q) % 3], s + 9 * q, l + 7.5 * q, 1.4, up=.27) for q in (-1, 1)]
    for s in (4320, 4340, 4362, 4384): it('md_cuadros', s, -10.4, 2.9)      # (the painters' market, km 4.3)
    dress(4540, 4590, 10.6, ['md_terraza1', 'md_terraza2'], 6.5, sd=-1)
    garden(3776, 4236, PL, MA, .74); garden(4236, 4850, PL, PL, .78); garden(5150, 5420, MA, TI, .76); garden(5420, 5760, PL, PL, .72); garden(5880, 6076, PL, MA, .66)
    # right of the way down: the pavement of the writers' quarter
    dress(3766, 4146, 9.4, ['md_banco', 'md_urna', 'md_terraza0', 'md_conos'], 17); dress(4250, 4840, 10.6, ['md_terraza2', 'md_urna', 'md_terraza0', 'md_banco', 'md_flores', 'md_terraza1', 'bikes'], 13)
    # ---- Atocha: beds in the loop, palms before the station, taxis waiting
    for i, a in enumerate(np.arange(0, 6.28, math.pi / 4)): x, z = GLO[0] + math.cos(a) * 16.5, GLO[1] + math.sin(a) * 16.5; items.append({'asset': 'md_parterre' if i % 2 else 'md_conos', 'atM': 4950, 'side': 'left', 'lat': 9, 'r': .1, 'xz': [round(x, 2), round(z, 2)], 'yaw': round(-math.degrees(a) - 90, 1), 'y': round(float(M.y(4950)) + .14, 2), 'foot': False}) if far_from_road(np.array([x, z]), 9.6) else None
    dress(4866, 5128, 9.6, ['md_urna', 'md_banco', 'md_conos', 'md_terraza1'], 12); dress(4870, 5126, 16, ['md_parterreb', 'md_conos', 'md_parterre'], 11)
    for i, s in enumerate((4958, 4972, 4998, 5012)): tree(s, 22, 'palmizio0', .9)
    for i in range(6): it('md_taxi', 5056 + i * 5.6, 14.2, 2.2, free=False, face='along')
    for s in range(5160, 5436, 17): abs(s - 5290) > 14 and it('md_farola', s, 24.5, .5, up=.27)      # (lamps along the garden's own walk, inside the railing)
    # ---- the Botanic Garden behind its railing, its gate and glasshouse; then the museum's forecourt; the last straight's gardens
    for s in np.arange(5146, 5440, 4.05): abs(s - 5290) < 8.4 or it('md_verja', s, 12.8, .2, free=not mouth(s, 1), up=.1)
    it('md_puerta', 5290, 13.4, 6, free=False, up=.1); [it('md_pilar', s, 12.8, .5, free=False, up=.1) for s in (5144, 5281.4, 5298.6, 5440)]
    for i, s in enumerate(range(5150, 5440, 9)): tree(s, 19 + 5 * (i % 3), (TI[0], CI[0], MA[0], PI[0], 'palmizio0', OL[0])[i % 6], (.8, .8, .8, .75, .8, 1.2)[i % 6]); tree(s + 4, 34 + 7 * (i % 3), (PI[1], PL[0], CI[1], MA[0])[i % 4], .85) if abs(s - 5330) > 26 else None
    dress(5150, 5436, 16, ['md_parterre', 'md_seto', 'md_parterreb'], 10); dress(5150, 5436, 10.2, ['md_libros', 'md_banco', 'md_librosb', 'md_banco', 'md_urna'], 14)      # (the old book stalls stand by this garden)
    dress(5466, 5742, 15.5, ['md_parterre', 'md_conos', 'md_parterreb', 'md_conos'], 10); dress(5466, 5742, 24, ['md_seto'], 4.1); dress(5466, 5742, 10, ['md_banco', 'md_urna'], 19)
    for i, s in enumerate((5478, 5500, 5524, 5548, 5654, 5678, 5702, 5726)): tree(s, 19.5, CI[i % 2], .8)
    dress(5780, END - 8, 16, ['md_parterreb', 'md_terraza1', 'md_parterre', 'md_conos'], 11); dress(5780, END - 8, 10.2, ['md_terraza0', 'md_urna', 'md_banco', 'md_quiosco'], 15)
    for i, s in enumerate(range(5780, END - 90, 14)): tree(s, 13.2, PL[i % 2], .62, 1.1)
    # Cibeles: beds on the lawn round the fountain, on the palace's forecourt; nothing tall before either
    for i, a in enumerate(np.arange(.2, 6.4, math.pi / 5)): x, z = CIB[0] + math.cos(a) * 23.5, CIB[1] + math.sin(a) * 23.5; p = np.array([x, z]); far_from_road(p, 10.2) and items.append({'asset': ('md_parterre', 'md_parterreb')[i % 2], 'atM': 150, 'side': 'left', 'lat': 9, 'r': .1, 'xz': [round(x, 2), round(z, 2)], 'yaw': round(-math.degrees(a) - 90, 1), 'y': round(float(M.y(150)) + .14, 2), 'foot': False})
    dress(6, 236, 17, ['md_parterre', 'md_conos', 'md_parterreb', 'md_urna'], 10); dress(8, 232, 10.2, ['md_banco', 'md_urna', 'md_conos'], 16); dress(1540, 1690, 10.2, ['md_banco', 'md_urna', 'md_terraza0'], 13); dress(1540, 1690, 17, ['md_parterreb', 'md_conos', 'md_parterre'], 11)
    # ---- trees that close the wide gaps: behind the library, north of Alcalá, at Neptuno, at the garden's two ends
    def grove(a, b, l0, l1, sp, k, step=13):
        i = 0
        for l in np.arange(l0, l1, step):
            for s in np.arange(a + (i % 2) * step / 2, b, step): tree(s + R.uniform(-2, 2), l + R.uniform(-2, 2), sp[i % len(sp)], k, 2.4); i += 1
    grove(604, 800, 84, 124, (*PI, *PL, CI[0]), .95, 15); grove(606, 640, 34, 80, PI, .8, 15); grove(746, 790, 34, 80, PI, .8, 15); grove(1544, 1690, 25, 62, (*PL, MA[0]), .72); grove(4164, 4230, 18, 30, PL, .6, 12); dress(4164, 4232, 13.5, ['md_terraza1', 'md_parterre', 'md_terraza0'], 10)
    grove(5100, 5146, 18, 38, (MA[0], *PL), .66, 12); grove(5442, 5476, 52, 98, (*PI, *PL), .95, 13); grove(5442, 5470, 17, 48, (*PL, TI[0]), .8, 12); grove(796, 866, 30, 52, (*OL, CI[0]), 1.0, 11); grove(900, 1000, 29, 50, (*OL, CI[1]), 1.0, 11)
    grove(5704, 5750, 52, 90, (PI[0], PL[0], CI[0]), .9, 13)
    for a, b, l in ((1948, 1970, 15), (3478, 3500, 16), (3728, 3764, 17)):      # the street corners: a tree and a terrace
        tree((a + b) / 2, l + 4, PL[0], .62, 1.6); dress(a, b, l, ['md_terraza1', 'md_parterre', 'md_conos'], 7)
    for s, p, gap in mids[::2]:      # lamps along the walk down the middle
        if gap > 34: l = float((p - M.at(s)) @ M.right(s)); [it('md_farola', s + 6, l + q * 4.2, .5, up=.27) for q in (-1, 1)]
    # ---- taxis at the kerb, a bus in the side streets' mouths
    for a, n in ((640, 4), (1902, 3), (3536, 3), (4806, 3)): [it('md_taxi', a + i * 5.6, G(a) + .9, 1, free=False, face='along') for i in range(n) if not mouth(a + i * 5.6, 3)]
    for q in streets:
        if q['hw'] >= 4.4 and len(q['way']) > 9: (x0, z0), (x1, z1) = q['way'][7], q['way'][8]; b = math.degrees(math.atan2(x0 - x1, -(z0 - z1))); a = math.radians(b); items.append({'asset': 'md_bus', 'atM': q['s'], 'side': 'right', 'lat': 9, 'r': .1, 'xz': [round(x0 + math.cos(a) * 1.9, 2), round(z0 + math.sin(a) * 1.9, 2)], 'yaw': round(-b % 360, 1)})
    # ---- the race: people behind the kerb, not between the two ways; where the crowd is thin others walk
    RD = S['raceDay']; RD['noCrowd'] = []; RD['bankM'] = 2
    RD['crowd'] = [{**q, 'fromM': a, 'toM': b, 'perM': n, 'rows': r} for q, (a, b, n, r) in zip(RD['crowd'], ((0, 101, 1.2, 3), (246, 317, .8, 2), (782, 993, .9, 2), (1384, 1475, .6, 2), (1986, 2107, .9, 2), (2250, 2371, .8, 2), (2590, 2831, 1.1, 3), (3126, 3247, .8, 2), (4182, 4293, .6, 2), (4900, 5061, .8, 2), (5562, 5663, .7, 2), (5800, 6086, 1.1, 3)))]
    for q in RD['crowd']:
        m = (q['fromM'] + q['toM']) / 2; q['lat'] = [round(kerb(m, -1) + .8, 2), round(kerb(m, 1) + .8, 2)]
        if shared(m): q['sides'] = 'right'
    RD['barriers'] = [{'fromM': a, 'toM': b, **({'sides': 'right'} if shared((a + b) / 2) else {})} for a, b in ((0, 110), (782, 996), (1986, 2110), (2250, 2374), (2590, 2632), (2634, 2790), (2794, 2834), (3126, 3250), (4900, 5064), (5800, 6086))]
    RD['paint'] = [{'fromM': a, 'toM': b, 'perKm': 16, 'words': .8} for a, b in ((264, 520), (2000, 2350))]      # (none on the last straight, where the lane's dashes ran through them; the middle dashes leave off here: road.py)
    look = {'shorts': .12, 'skirts': .3, 'jackets': .35, 'packs': .1, 'caps': .05, 'skin': ['#e6b98c', '#dcab7c', '#efc79c', '#d6a070'], 'shirts': ['#f4f1e8', '#2b4a78', '#a5322c', '#e9c04c', '#4f7f6b', '#7fa6c9', '#23262d', '#d97a3a', '#c98aa0']}
    Z = [(4, 236, 1, 12, [1.6, 6]), (4, 230, -1, 5, [.8, 2.6]), (246, 770, 1, 20, [1.4, 6.4]), (782, 996, 1, 12, [1.4, 5.4]), (1004, 1530, 1, 20, [1.4, 6.4]), (1540, 1690, 1, 11, [1.4, 6.4]), (1700, 1956, 1, 17, [1.4, 6.4]), (1966, 2630, 1, 26, [1.3, 4.2]), (2636, 2790, 1, 24, [1.3, 5.6]), (2796, 3486, 1, 26, [1.3, 4.2]), (3494, 3740, 1, 17, [1.4, 6.4]),
         (3750, 4232, 1, 12, [1.3, 5]), (3750, 4840, -1, 7, [.8, 2.6]), (4240, 4850, 1, 18, [1.4, 6.2]), (4862, 5130, 1, 15, [1.4, 6.2]), (5142, 5440, 1, 22, [1.4, 6.2]), (5142, 6080, -1, 7, [.8, 2.6]), (5444, 5756, 1, 15, [1.4, 6.2]), (5780, 6080, 1, 13, [1.4, 6.2])]
    S['streetPeople'].update(smooth=1, look=look, zones=[{'fromM': a, 'toM': b, 'per100': n, 'walk': w, 'side': name[sd]} for a, b, sd, n, w in Z]); S['company'] = 5
    S['treeTileM'] = 640
