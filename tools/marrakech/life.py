"""What stands along the way and who is there: a market of its own at each gate, the potters by the dry river, the tanners' vats, dyed wool on its lines, boys at football, a camp in the olives, the covered market; lamps, fires, people, the small finds."""
import math
import numpy as np
from . import AGN, AYL, DEB, DOU, HMA, KHE, NKO, ROY, SQ0
from .city import MARKET
from .road import CROSS, edge, kerb


def apply(S, api):
    put, R, M, END = api['put'], api['R'], api['M'], api['END']; T = S['street']; P = S['roadsidePeople']; H = S['herdSpots']; name = {1: 'right', -1: 'left'}; busy = lambda a, b, m: a <= m <= b
    # ---- lamps down the whole lap; fires in iron baskets along the walls
    for a, b, step in ((262, 826, 30), (918, 1536, 32), (1546, 1700, 24), (1708, 2286, 34), (2296, 3006, 36), (3016, 3286, 32), (3300, 3556, 26), (3570, 4166, 38), (4176, 4956, 36), (4966, 5128, 26), (5136, 5686, 34), (5696, 5798, 26), (5806, 6406, 36), (6416, 7636, 40)):
        for i, m in enumerate(np.arange(a, b, step)): [put('mk_lamp', m + d, sd * (kerb(m, sd) + .7), .35) for sd, d in ((1, 0), (-1, step / 2))]
    for m in np.arange(7752, 8386, 21): [put('mk_torch', m, sd * (kerb(m, sd) + 1.0), .5) for sd in (-1, 1)]
    for a, b in ((930, 1520), (3050, 3280), (4190, 4950), (5140, 5680), (5800, 6390)):
        for m in np.arange(a, b, 38): put('mk_torch', m, edge(m, 1) - .5, .45)
    # ---- Bab Nkob, the water gate: fountains, the water sellers in red
    for sd in (-1, 1): put('mk_basin', NKO + 14, sd * 13.6, 3.8, force=True); put('mk_water', NKO - 10, sd * 9.4, 1.4); put('mk_flag', NKO - 5, sd * 7.6, .4); put('mk_flag', NKO + 5, sd * 7.6, .4)
    put('mk_pennants', NKO, .01, 0, rot=0, force=True, face='along', y=round(float(M.y(NKO)), 2))
    # ---- Bab Doukkala: oranges and flowers
    put.line([('mk_oranges', 3.4), ('mk_flowers', 3.0), ('mk_juice', 2.2), ('mk_oranges', 3.4), ('mk_mint', 1.6), ('mk_flowers', 3.0)], 1552, 1698, 9.0, 8.6); put.line([('mk_flowers', 3.0), ('mk_juice', 2.2), ('mk_oranges', 3.4), ('mk_dates', 1), ('mk_mint', 1.6)][:3], 1552, 1698, -9.0, 9.4)
    # ---- the arcades: each shop has its wares out on the pavement
    W = [('mk_tagines', 2.0), ('mk_rugs', 3.0), ('mk_moped', .8), ('mk_brass', 1.9), ('mk_basketsell', 2.1), ('mk_tub', .7), ('mk_lampsell', 2.5), ('mk_potstack', 1.2), ('mk_moped', .8), ('mk_doors', 3.4), ('mk_tub', .7)]
    put.line(W, 1714, 2284, 8.0, 10, R); put.line(W[4:] + W[:4], 1714, 2284, -8.0, 10, R); put.line([('mk_bench', 1.2), ('mk_tub', .7)], 270, 826, 7.3, 21, R)
    for m in (1800, 1986, 2140): put('mk_carpetline', m, .01, 0, force=True, face='along', y=round(float(M.y(m)) + 1.0, 2))      # (a find: one of them is out in the wind)
    # ---- the palm grove: a feast tent, camels, a donkey and his cart
    put('mk_tent', 2824, 17, 5.4); H += [{'atM': 2884, 'side': 'left', 'lat': 15, 'kind': 'dromedarySaddle', 'count': 5, 'spreadM': 7}, {'atM': 7236, 'side': 'right', 'lat': 15, 'kind': 'dromedarySaddle', 'count': 4, 'spreadM': 6}, {'atM': 7575, 'side': 'left', 'lat': 16, 'kind': 'dromedarySaddle', 'count': 6, 'spreadM': 9}]
    for m, l in ((2360, 7.9), (2960, -7.9), (3780, 7.4), (6960, 7.4), (7420, -7.4), (6440, 7.4)): put('mk_cart', m, l, 2.4, face='along')
    put('mk_marabout', 3146, -20, 4)
    # ---- Bab el Khemis: the flea market, three deep on both hands
    Q = [('mk_doors', 3.3), ('mk_basketsell', 2.2), ('mk_brass', 2.0), ('mk_rugs', 3.0), ('mk_potstack', 1.2), ('mk_lampsell', 2.6), ('mk_tagines', 2.0), ('mk_olives', 2.0), ('mk_cart', 2.6), ('mk_mint', 1.6), ('mk_moped', .8), ('mk_kar', 2.4)]
    for j, l in enumerate((9.6, 15.6, 22.0)):
        for sd in (-1, 1): put.line(Q[(j * 4 + (sd > 0) * 3) % 12:] + Q[:(j * 4 + (sd > 0) * 3) % 12], 3294 if l < 12 else 3300, 3558, sd * l, 7.2, R)
    # ---- the dry river on the left behind its parapet, the potters on the right: kilns, rows of pots in the sun
    for m in np.arange(3632, 4152, 5.0): put('mk_parapet', m, -9.6, 0, force=True)
    for i, m in enumerate((3622, 3716, 3822, 3930, 4040, 4128)): put('mk_kiln', m, 17.5 + 2 * (i % 2), 3.4)
    put.line([('mk_pots', 4.2), ('mk_potstack', 1.2), ('mk_pots', 4.2), ('mk_potstack', 1.2), ('mk_tagines', 2.0)], 3576, 4160, 10.2, 9.2, R); put.line([('mk_pots', 4.2), ('mk_kar', 2.4), ('mk_potstack', 1.2), ('mk_pots', 4.2)], 3580, 4160, 24, 11, R)
    # ---- Bab Debbagh: the tanners' vats, yellow, red and blue; skins on poles
    for j, l in enumerate((11.4, 19.6)):
        for i, m in enumerate(np.arange(4978, 5118, 10.2)): put(f'mk_vats{(i + j) % 3}', m, -l, 4.0, up=1.25 * j)
    for m in np.arange(4972, 5124, 7.4): put('mk_hides', m, -27.5, 3.0)
    for m in (4972, 4980, 5054, 5062, 5070, 5078, 5086, 5094, 5102, 5110, 5118): put('mk_hides', m, 12.2, 3.0)
    put.line([('mk_basketsell', 2.2), ('mk_doors', 3.3), ('mk_rugs', 3.0), ('mk_moped', .8)], 4966, 5126, 16.4, 8.4, R)
    # ---- under the ramparts: dyed wool on its lines, a football pitch between two goals
    for m in np.arange(5188, 5342, 11.0): put('mk_wool', m, -14.5, 5.0); put('mk_wool', m + 5, -22.5, 5.0)
    put.at('mk_pitch', M.off(5440, -26), (lambda f: math.degrees(math.atan2(f[1], -f[0])))(np.array(M.at(5445)) - np.array(M.at(5435))), 0, float(M.y(5440)) - .22); put('mk_goal', 5411.5, -26, 1.8, face='along', rot=180); put('mk_goal', 5468.5, -26, 1.8, face='along')
    P += [{'atM': 5440, 'side': 'left', 'lat': [14, 37], 'alongM': 46, 'count': 24, 'pose': 'cheer', 'face': 'around', 'kids': .9}, {'atM': 5440, 'side': 'left', 'lat': [10, 12], 'alongM': 30, 'count': 14, 'pose': 'mixed', 'face': 'away'}]
    # ---- Bab Aylan: great carpets hung over the wall
    for a, b in ((5640, 5688), (5794, 5852)):
        for m in np.arange(a, b, 6.4): put('mk_wallrugs', m, 16.55, 0, force=True, up=.5)
    put.line([('mk_rugs', 3.0), ('mk_lampsell', 2.6), ('mk_rugs', 3.0), ('mk_brass', 2.0)], 5694, 5800, 10.6, 8.2); put.line([('mk_rugs', 3.0), ('mk_juice', 2.2), ('mk_basketsell', 2.2)], 5694, 5800, -10.6, 8.2); put.line([('mk_doors', 3.3), ('mk_rugs', 3.0), ('mk_tagines', 2.0), ('mk_basketsell', 2.2), ('mk_kar', 2.4)], 5694, 5800, 17.4, 7.4, R)
    put('mk_mosque', 6486, 52, 12)
    # ---- the olive groves: a camp of white tents by the road, tea, camels
    for m, l in ((7192, 19), (7206, 25), (7220, 20)): put('mk_tent', m, l, 5.2)
    put('mk_torch', 7200, 10.6, .5); put('mk_torch', 7214, 10.6, .5); P.append({'atM': 7206, 'side': 'right', 'lat': [10, 14], 'alongM': 12, 'count': 9, 'pose': 'talk', 'face': 'around'}); put('mk_tent', 7324, -17, 5.2)
    # ---- Bab Ahmar and the royal gates: flags, fires, nothing for sale
    for g in (HMA, *ROY): [put('mk_torch', g + d, sd * (kerb(g, sd) + 1.4), .5) for sd in (-1, 1) for d in (-6, 6)]; [put('mk_flag', g + d, sd * 9.6, .4) for sd in (-1, 1) for d in (-9, 9)]
    put.line([('mk_mint', 1.6), ('mk_bench', 1.2), ('mk_olives', 2.0), ('mk_potstack', 1.2), ('mk_bench', 1.2)], 8528, 8614, 11.6, 7.0, R); put.line([('mk_basketsell', 2.2), ('mk_bench', 1.2), ('mk_lampsell', 2.6), ('mk_bench', 1.2)], 8528, 8614, -11.6, 7.4, R)
    # ---- the blank end walls that the rider comes up to: carpets out to air, or a vine
    from .city import GARDEN, RAMP, ROWS
    starts = [(a, 1 if c == 'r' else -1, l) for a, b, sd, l, h, _ in ROWS for c in sd if h not in (GARDEN, RAMP, ['mkblue'], ['mkvilla'], ['mkclos']) and l < 20 and not any(b2 > a - 30 and a2 < a - 1 and c in s2 and abs(l2 - l) < 1.5 for a2, b2, s2, l2, *_ in ROWS)]
    for i, (a, sd, l) in enumerate(starts):
        f = np.array(M.at(a)) - np.array(M.at(a - 2)); yaw = math.degrees(math.atan2(f[0], f[1])); y = float(M.y(a))
        for asset, off, up in ((('mk_wallrugs', 4.0, -.6),) if i % 3 != 2 else (('mk_vine', 3.0, 1.0), ('mk_vine', 6.0, 1.6))): put.at(asset, M.off(a - .28, sd * (l + off)), yaw, 0, y + up)
    print('end walls dressed:', len(starts), [q[:2] for q in starts])
    S['balloons'] = {'glow': .8, 'list': [{'atM': 6120, 'side': 'left', 'latM': 46, 'upM': 26, 'r': 11, 'paints': ['#c8402a', '#f0b83a', '#f4ead2'], 'swayM': 8}, {'atM': 6330, 'side': 'left', 'latM': 120, 'upM': 48, 'r': 12, 'paints': ['#1f5f8a', '#f4ead2'], 'swayM': 10}, {'atM': 6560, 'side': 'left', 'latM': 40, 'upM': 40, 'r': 10, 'paints': ['#d8702a', '#7a2a3a'], 'swayM': 8}, {'atM': 6880, 'side': 'left', 'latM': 170, 'upM': 40, 'r': 12, 'paints': ['#c8402a', '#f4ead2'], 'swayM': 8}]}
    S['noStartGantryM'] = [9750]      # (the tower lights up behind it)
    for sd in (-1, 1): put.line([('mk_lampsell', 2.6), ('mk_bluepots', 1.8)], 9310, 9319, sd * 9.4, 5.2); put('mk_tub', 9315, sd * 13.4, .8)
    for g in ROY: [put('mk_wallend', g - 3.4, sd * 15.02, 0, force=True) for sd in (-1, 1)]
    # ---- corners that stood empty: before the great square, between market and potters, before the vats
    for i, m in enumerate((10068, 10077, 10086, 10095)):
        for j, l in enumerate((13, 22, 31)): put(('mk_food0', 'mk_rugs', 'mk_food2', 'mk_lampsell', 'mk_juice')[(i * 2 + j) % 5], m, -l, 3.6)
    for m, l in ((10064, 42), (10074, 40), (10088, 41), (10100, 38), (10060, 30)): put.tree(m, -l, ('dattier0', 'dattier1')[l % 2], 1.2)
    for l in (15, 20, 25, 30): put.line([('mk_pots', 4.2), ('mk_potstack', 1.2), ('mk_basketsell', 2.2)], 3560, 3592, l, 7.6, R)
    for m, l in ((3566, 34), (3574, 37), (3582, 33)): put.tree(m, l, ('dattier0', 'dattier1')[l % 2], 1.15)
    put.line([('mk_basketsell', 2.2), ('mk_rugs', 3.0), ('mk_mint', 1.6)], 4951, 4972, -9.2, 6.6); put.line([('mk_doors', 3.3), ('mk_basketsell', 2.2)], 4952, 4972, -16, 7)
    # ---- each wall its own company: calèches and orange sellers in the west, olive men and donkeys in the north, kites in the south
    put.line([('mk_oranges', 2.0), ('mk_caleche', 2.6), ('mk_flowers', 2.2), ('mk_bench', 1.2)], 930, 1525, 8.2, 36, R); put.line([('mk_olives', 2.0), ('mk_bench', 1.2), ('mk_cart', 2.6), ('mk_water', 1.0)], 4190, 4945, 8.0, 42, R)
    S['kites'] = [{'atM': m, 'side': 'left', 'lat': l, 'upM': h, 'awayM': 16, 'toDeg': 40 + 9 * i, 'sizeM': 3.6} for i, (m, l, h) in enumerate(((5930, 20, 15), (5975, 30, 20), (6020, 16, 13), (6080, 28, 22), (6130, 18, 15), (6190, 30, 21), (6250, 18, 14), (6320, 28, 19)))]
    P += [{'atM': m, 'side': 'left', 'lat': [9.6, 12], 'alongM': 14, 'count': 6, 'pose': 'cheer', 'face': 'around', 'kids': .8} for m in (5950, 6105, 6240)]
    # ---- before Bab Agnaou, on the left: a lamp seller, a kitchen, calèches waiting
    for i, m in enumerate(np.arange(9456, 9534, 9.6)): put(('mk_lampsell', 'mk_caleche', 'mk_food1', 'mk_rugs')[i % 4], m, -15.5, (2.6, 2.6, 3.6, 3.0)[i % 4])
    H.append({'atM': 7642, 'side': 'right', 'lat': 20, 'kind': 'dromedarySaddle', 'count': 6, 'spreadM': 9})
    for a, b, l in ((4186, 4946, 12.86), (7770, 8096, 14.86), (8124, 8276, 14.86), (8304, 8444, 14.86)):
        for i, m in enumerate(np.arange(a, b, 17)): put('mk_vine', m + R.uniform(-5, 5), -l, 0, force=True, up=-.3 - .3 * (i % 2))
    for m in np.arange(9698, 9908, 7.0): put('mk_wallrugs', m, -7.86, 0, force=True, up=-1.7)
    # ---- colour at the feet of the wool lines; the olive harvest, baskets and people under the trees
    put.line([('mk_basketsell', 2.2), ('mk_mint', 1.6), ('mk_basketsell', 2.2), ('mk_potstack', 1.2)], 5188, 5344, -9.6, 13, R)
    for m, sd in ((6590, 1), (6660, 1), (6980, -1), (7060, 1), (7110, -1), (7400, 1), (7450, -1)): put('mk_basketsell', m, sd * 9.4, 2.2); put('mk_basketsell', m + 7, sd * 13.5, 2.2); P.append({'atM': m + 3, 'side': name[sd], 'lat': [9.4, 14], 'alongM': 14, 'count': 6, 'pose': 'mixed', 'face': 'around'})
    put.line([('mk_pots', 4.2), ('mk_kar', 2.4), ('mk_potstack', 1.2), ('mk_tagines', 2.0)], 3566, 3640, -11, 8.6, R); put.line([('mk_juice', 2.2), ('mk_taxi', 2.4), ('mk_rugs', 3.0), ('mk_taxi', 2.4)], 856, 918, -9.2, 11, R)
    # ---- the lanes: lanterns across, wares at the doors
    for a, b in ((8478, 8518), (8626, 8868), (9322, 9436), (9566, 9688), (9920, 10062)):
        for i, m in enumerate(np.arange(a + 6, b, 23)): put('mk_string' if i % 5 != 3 else 'mk_pennants', m, .01, 0, force=True, face='along', y=round(float(M.y(m)) + .7, 2))
        put.line([('mk_tub', .6), ('mk_moped', .6), ('mk_potstack', .7), ('mk_tub', .6), ('mk_bluepots', .7)], a, b, 5.35, 13, R); put.line([('mk_moped', .6), ('mk_tub', .6), ('mk_bluepots', .7), ('mk_potstack', .7)], a + 5, b, -5.35, 13, R)
    for m in np.arange(9700, 9908, 26): put('mk_string', m, .01, 0, force=True, face='along', y=round(float(M.y(m)) - .6, 2)) if False else put('mk_tub', m, -7.0, .6)
    # ---- the open court in the middle of the market: spices, a storyteller, a cat
    a, b = MARKET[0][1], MARKET[1][0]; put('mk_cat', a + 12, 7.4, 1.6, force=True, scale=1.6); put('mk_tale', (a + b) / 2, -12.0, 3.6); put('mk_band', (a + b) / 2 + 14, 12, 3.0)
    put.line([('mk_olives', 2.0), ('mk_basketsell', 2.2), ('mk_brass', 2.0), ('mk_lampsell', 2.6)], a + 4, b - 3, 8.6, 6.4); put.line([('mk_lampsell', 2.6), ('mk_olives', 2.0), ('mk_mint', 1.6), ('mk_rugs', 3.0)], a + 4, b - 3, -8.4, 6.6); put.line([('mk_rugs', 3.0), ('mk_basketsell', 2.2)], a + 4, b - 3, 15.4, 7.4)
    for m in (a + 14, a + 37, a + 60): put('mk_string', m, .01, 0, force=True, face='along', y=round(float(M.y(m)) + .8, 2))
    # ---- before Bab Agnaou: calèches in line, the storks up on their nest
    for m in (9500, 9510, 9520): put('mk_caleche', m, 9.0, 2.6, face='along')
    [put('mk_torch', AGN + d, sd * 5.4, .5, force=True) for sd in (-1, 1) for d in (-7, 7)]; put('mk_nest', AGN - 1, -8.4, 0, force=True, y=round(float(M.y(AGN)) + 11.6, 2), scale=1.7); put('mk_nest', AGN + 1.5, 9.0, 0, force=True, y=round(float(M.y(AGN)) + 11.6, 2), scale=1.7)
    for m, l in ((DOU, 17.2), (NKO, -11.8), (NKO, 11.8)): put('mk_nest', m, l, 0, force=True, y=round(float(M.y(m)) + 12.0, 2), scale=1.7)
    # ---- who walks where
    look = {'shirts': ['#f4f2ea', '#e8d8b8', '#8a6a4a', '#5d6d7e', '#3a5f8a', '#a8322a', '#7a3a2a', '#d99a2b', '#6b7a5a'], 'skirtCols': ['#f4f2ea', '#e8d8b8', '#8a6a4a', '#3a5f8a', '#5d4e37'], 'pants': ['#3a4048', '#5d4e37', '#2c3440', '#8a7a60'], 'skirts': .4, 'skin': ['#bd8a69', '#a06c4c', '#d0a081', '#83543a'], 'hairs': [0, 0, 0, 1], 'sleeves': .9, 'caps': .08, 'jackets': .12, 'shorts': 0}
    Z = [(4, 250, 0, 16, None), (256, 826, 0, 9, None), (832, 908, 0, 12, None), (914, 1536, 0, 7, None), (1544, 1698, 0, 24, None), (1704, 2286, 0, 24, None), (2294, 3006, 0, 7, None), (3014, 3286, 0, 6, None), (3292, 3558, 0, 20, None), (3564, 4166, 1, 9, None), (4174, 4956, 1, 8, None), (4964, 5126, 0, 16, None), (5134, 5686, 1, 9, None), (5694, 5798, 0, 18, None), (5804, 6404, 0, 6, None), (6414, 7630, 0, 3, None), (7644, 8386, 0, 5, None), (8394, 8880, 0, 18, None), (8886, 9306, 0, 44, None), (9310, 10074, 0, 20, None), (SQ0, END - 2, 0, 18, None)]
    S['streetPeople'].update(smooth=1, look=look, kerbM=.4, zones=[{'fromM': a, 'toM': b, 'per100': n, 'walk': [.5, max(1.2, edge((a + b) / 2, sd or 1) - kerb((a + b) / 2, sd or 1) - .5)], **({'side': name[sd]} if sd else {})} for a, b, sd, n, _ in Z]); S['company'] = 5
    # ---- the race's people: at each gate in a way of its own
    RD = S['raceDay']; q0 = {k: v for k, v in RD['crowd'][0].items() if k in ('cheer',)}; RD['noCrowd'] = []; RD['bankM'] = 2; C = []
    for a, b, n, r, w, o in ((0, 176, 1.3, 3, 'Jemaa el-Fna', {}), (NKO - 40, NKO - 8, .45, 1, 'Bab Nkob', {'barrier': False}), (1546, 1702, 1.0, 2, 'Bab Doukkala', {}), (KHE - 24, KHE + 6, .3, 1, 'Bab el Khemis', {'barrier': False}), (DEB - 48, DEB + 64, .9, 2, 'Bab Debbagh', {'sides': 'right'}), (AYL - 46, AYL + 52, .8, 1, 'Bab Aylan', {'barrier': False, 'sides': 'left'}),
                              (HMA - 44, HMA - 6, .7, 1, 'Bab Ahmar', {'barrier': False}), (MARKET[0][1] + 2, MARKET[1][0] - 2, 1.0, 1, 'Souk', {'barrier': False, 'sides': 'left'}), (AGN - 38, AGN - 8, 1.0, 1, 'Bab Agnaou', {'barrier': False}), (10084, END, 1.3, 3, 'Jemaa el-Fna', {})):
        m = (a + b) / 2; C.append({**q0, 'fromM': a, 'toM': b, 'perM': n, 'rows': r, 'cheer': .94, 'name': w, 'lat': [round(kerb(m, -1) + .8, 2), round(kerb(m, 1) + .8, 2)], **o})
    RD['crowd'] = C; RD['barriers'] = [{'fromM': 0, 'toM': 250}, {'fromM': 1546, 'toM': 1702}, {'fromM': DEB - 50, 'toM': DEB + 66, 'sides': 'right'}, {'fromM': 10084, 'toM': END}]
    RD['paint'] = [{'fromM': a, 'toM': b, 'perKm': 20, 'words': .85} for a, b in ((1720, 1900), (5140, 5300))]
