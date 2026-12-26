"""What stands beside the road (kit.py): the market at Biretwo, farms, Tambach's street, church, school and track, maize terraces, the look-outs, Iten's high street and the square past the line; the race's dress and the finish."""
import math, random
from . import plan, way
from .land import SEEN, beside

W = {'duka0': 6.4, 'duka1': 7.4, 'duka2': 5.8, 'duka3': 8.2, 'duka4': 6.2, 'duka5': 7.0, 'duka6': 6.0, 'duka7': 7.8, 'duka8': 6.6, 'duka9': 7.2, 'ghorofa0': 11.5, 'ghorofa1': 9.5, 'ghorofa2': 12.5, 'ghorofa3': 10.5, 'ghorofa4': 10., 'mawe0': 11, 'mawe1': 9, 'mawe2': 13}


def apply(S, api):
    END, I = api['END'], []; R = random.Random(2350); sides = ('left', 'right')
    def put(asset, m, side, lat, face='road', rot=0, scale=1., **o): I.append({'asset': asset, 'atM': round(m, 1), 'side': side, 'lat': lat, 'face': face, **({'rot': rot} if rot else {}), **({'scale': scale} if scale != 1 else {}), **o})
    sign = lambda asset, m, side='right', lat=6.8: put(asset, m, side, lat, 'along', 180)
    def past(asset, d, lat, yaw, **o): la, lo = beside(way.END + d, lat); I.append({'asset': asset, 'll': [la, lo], 'yaw': round((way.head(way.END) + yaw) % 360, 1), **o})
    def row(side, a, b, names, lat, gap=(.7, 2.4), skip=()):
        """houses shoulder to shoulder, fronts in one line"""
        m, k = a, 0
        while m < b:
            n = names[k % len(names)]; w = W[n]; c = m + w / 2; k += 1
            if any(p - w / 2 < c < q + w / 2 for p, q in skip): m += 3; k -= 1; continue
            put(n, c, side, lat + (2.2 if n.startswith('mawe') else 0)); m += w + R.uniform(*gap)
    # 1. Biretwo: a market on the red earth of the valley's floor
    row('left', 205, 300, ['duka1', 'duka4', 'duka8', 'duka0', 'duka5'], 10.5); row('left', 352, 440, ['duka6', 'duka2', 'duka9', 'duka3'], 10.5); row('right', 238, 330, ['duka7', 'duka0', 'duka6', 'duka2', 'duka1'], 10.5); sign('bao_soko', 176)
    for k, (m, s, l) in enumerate(((312, 'left', 8.6), (318, 'left', 9.2), (325, 'left', 8.4), (332, 'left', 9.0), (340, 'left', 8.6), (346, 'right', 8.8), (353, 'right', 8.4), (360, 'right', 9.2))): put(f'soko{k % 4}', m, s, l)
    put('matatu', 382, 'right', 7.0, 'along'); put('bodas', 404, 'right', 8.0); put('boda', 296, 'right', 7.2); put('nyumba', 500, 'right', 17); put('shamba3', 560, 'left', 15)
    # 2. farms: always a yard with its hedge, its maize and a granary, never a box in the grass
    for m, s, k in ((1240, 'left', 0), (1860, 'right', 2), (2360, 'left', 3), (2860, 'left', 1), (3420, 'left', 0), (3780, 'right', 2), (4240, 'left', 3), (5130, 'right', 1), (5560, 'left', 2), (6520, 'left', 0), (12100, 'right', 3), (12560, 'left', 1), (12860, 'left', 2), (13320, 'left', 0), (14260, 'left', 3), (16330, 'right', 0), (17120, 'right', 2), (19660, 'left', 1), (20120, 'right', 3), (20480, 'left', 0), (20930, 'left', 2), (21560, 'right', 1), (22880, 'left', 0), (23520, 'left', 2), (24040, 'left', 3), (25780, 'left', 1)):
        put(f'shamba{k}', m, s, 12.5)
        if m < 21000 and k != 3: put('mahindi', m + 15, s, 15, rot=R.choice((0, 180))); put('mahindi', m + 15, s, 20, rot=180); put('mahindi', m + 22, s, 16.5)
    for m, s, l, k in ((760, 'right', 11, 0), (900, 'left', 12, 1), (1080, 'right', 10, 2), (1420, 'right', 11, 0), (1640, 'left', 13, 2), (2050, 'left', 10.5, 1), (2180, 'right', 12, 0), (2620, 'left', 11, 2), (3050, 'right', 12, 1), (3560, 'left', 12, 0), (4660, 'right', 12, 2), (5230, 'left', 12, 1)): put(f'mound{k}', m, s, l, rot=(m * 37) % 360, scale=round(1.15 + (m % 7) * .06, 2))
    for m, s, l in ((1730, 'right', 14), (3180, 'left', 13), (4420, 'right', 14), (5720, 'right', 13), (6250, 'left', 13), (2520, 'right', 11), (5010, 'left', 12), (8560, 'right', 13), (9080, 'left', 12)): put('mizinga', m, s, l, rot=(m * 13) % 360)
    # small stops at the roadside: a hut with a bench, a stall of fruit, a motorbike waiting
    for m, s, a in ((1130, 'left', 'duka8'), (2960, 'right', 'duka2'), (4560, 'left', 'duka6'), (6330, 'left', 'duka0'), (8610, 'right', 'duka4'), (8960, 'right', 'duka9'), (12290, 'left', 'duka2'), (14560, 'left', 'duka8'), (17830, 'left', 'duka6'), (21720, 'left', 'duka4'), (22040, 'left', 'duka0'), (24180, 'left', 'duka2')): put(a, m, s, 10.5); put(('soko0', 'soko1', 'soko3')[m % 3], m + 8.5, s, 8.8); put('boda', m - 7, s, 7.6)
    # the plain and the forest between the farms: a pump with its yellow cans, a kraal of thorn, a kiln of red bricks, maize drying, firewood for sale, churns waiting for the milk lorry
    put('pampu', 3000, 'left', 11.5); put('kuni', 2420, 'right', 8.8); put('zizi', 2230, 'right', 21); put('zizi', 3520, 'right', 21); put('tanuru', 12842, 'right', 13.5); put('mahindi_kavu', 12540, 'right', 9.2); put('mahindi_kavu', 13150, 'left', 9.2); put('nyumba1', 13084, 'right', 17); put('nyumba', 12664, 'right', 18); put('kuni', 25742, 'right', 8.6); put('maziwa', 26000, 'left', 8.6); put('zizi', 25690, 'left', 19); put('kuni', 21400, 'left', 8.6); put('zizi', 5250, 'left', 20)
    put('deadtree0', 980, 'left', 15); put('deadtree2', 2740, 'right', 15, rot=80); put('deadtree0', 4830, 'left', 15, rot=200); put('banda', 6990, 'right', 9.5); put('banda', 9690, 'right', 8.4)
    for m, s, l in ((1335, 'right', 7.2), (4015, 'left', 7.4), (6620, 'right', 7.0), (16960, 'left', 7.2), (20330, 'right', 7.4)): put('mchungaji', m, s, l, rot=30)
    # 3. Tambach: the track with its stand, then the street up the hill, the church, the school
    T = plan.TRACK; put('kiwanja', T['m'], 'left', -T['right'], y=T_Y(), foot=False); put('jukwaa', T['m'] + 6, 'left', 103, y=T_Y() - .1); sign('bao_track', 13770)
    row('left', 14842, 15000, ['duka3', 'mawe1', 'duka0', 'duka9', 'duka6', 'mawe0', 'duka1'], 9.4); row('left', 15030, 15280, ['duka7', 'duka2', 'mawe2', 'duka4', 'duka5', 'duka8', 'mawe1', 'duka3', 'duka6', 'duka0'], 9.4); row('left', 15330, 15440, ['duka9', 'mawe0', 'duka2', 'duka7'], 9.4)
    row('right', 14836, 15060, ['duka5', 'duka8', 'mawe2', 'duka1', 'duka4', 'duka7', 'duka2', 'mawe1', 'duka9'], 9.4); row('right', 15118, 15440, ['duka0', 'mawe0', 'duka6', 'duka3', 'duka5', 'duka1', 'mawe1', 'duka8', 'duka4', 'duka7'], 9.4)
    put('kanisa', 15306, 'left', 15.5); put('matatu', 15014, 'left', 6.6, 'along', 180); put('bodas', 15074, 'right', 8.4); put('soko1', 15088, 'right', 8.8); put('soko0', 15096, 'right', 8.6); put('soko2', 15104, 'right', 8.8); put('boda', 15210, 'right', 6.9); put('matatu', 15392, 'right', 6.6, 'along')
    # (a second row climbs the hill behind the street)
    for m, l, n in ((14880, 34, 'nyumba'), (14915, 40, 'nyumba2'), (14956, 35, 'nyumba1'), (15046, 36, 'nyumba2'), (15092, 38, 'nyumba'), (15140, 33, 'nyumba1'), (15196, 40, 'nyumba'), (15236, 35, 'nyumba2'), (15370, 36, 'nyumba1'), (15420, 40, 'nyumba')): put(n, m, 'left', l, rot=R.uniform(-9, 9))
    Q = plan.SCHOOL; put('shule', Q['m'], 'left', 45, y=round(way.ele(Q['m']) + .5, 2)); put('lango_goli', Q['m'] - 24, 'left', 29, 'along'); put('lango_goli', Q['m'] + 20, 'left', 29, 'along')
    # 4. maize on terraces: dry walls in steps up the bank, maize behind each
    m = plan.FIELDS[0]; bank = SEEN['bank']
    while m < plan.FIELDS[1]:
        for s, key in (('left', '-14'), ('right', '14')):
            b = bank[key][min(len(bank[key]) - 1, int(m // 25))]
            if -2.2 < b < 5.5 and all(-3 < bank[key][min(len(bank[key]) - 1, int((m + d) // 25))] < 6.5 for d in (-30, 30)) and not any(abs(q['atM'] - m) < 20 and q['side'] == s and not q['asset'].startswith(('ukuta', 'mahindi')) for q in I if 'atM' in q):
                put(('ukuta', 'ukuta1')[int(m / 6) % 2], m, s, 10.6 if s == 'left' and m < 16910 else 9.2, foot=False)
                if int(m / 6) % 2 == 0: put('mahindi', m + 1, s, 13.6); 
                if int(m / 6) % 4 == 0: put('mahindi', m + 2, s, 18.4, rot=180)
        m += 6
    # 5. under the wall, in the wood
    sign('bao_maji', 20360); sign('bao_run', 22080); put('rundo', 23260, 'left', 8.0); put('rundo', 16900, 'right', 8.0)
    # 6. the look-outs over the drops
    for m in plan.DECKS: put('kitazamio', m, 'right', 11.5, 'road', y=round(way.ele(m) - .02, 2), foot=False); put('scope', m + 3, 'right', 14.0, 'away', y=round(way.ele(m) + .06, 2))
    sign('bao_view', 18360, 'left'); sign('bao_view', 24620, 'left'); sign('bao_view', 26640, 'left')
    # 7. Iten: a closed high street to the line, and a square behind it
    row('left', 27098, 27300, ['duka7', 'duka1', 'duka4', 'ghorofa1', 'duka3', 'duka0', 'duka5'], 10.4); row('right', 27092, 27300, ['duka9', 'duka2', 'duka8', 'ghorofa4', 'duka6', 'duka7'], 10.4)
    row('left', 27316, way.END + 6, ['ghorofa2', 'duka5', 'ghorofa0', 'ghorofa1', 'duka8', 'ghorofa3', 'duka9', 'ghorofa4'], 11.2, (.5, 1.4)); row('right', 27312, way.END + 6, ['ghorofa3', 'ghorofa1', 'duka1', 'ghorofa2', 'duka6', 'ghorofa0', 'duka3', 'ghorofa4'], 11.2, (.5, 1.4))
    for m, s, a in ((27130, 'right', 'bodas'), (27178, 'left', 'matatu'), (27236, 'right', 'matatu'), (27268, 'left', 'boda')): put(a, m, s, 6.9 if a == 'matatu' else 7.8, 'along' if a == 'matatu' else 'road')
    for d, l, y, a in ((20, -15, 90, 'ghorofa1'), (33, -15, 90, 'duka3'), (44, -15, 90, 'ghorofa4'), (20, 15, -90, 'ghorofa3'), (33, 15, -90, 'duka7'), (45, 15, -90, 'ghorofa2'), (66, -9, 180, 'ghorofa0'), (66, 4, 180, 'ghorofa2'), (66, 17, 180, 'ghorofa3'), (30, -8.6, 90, 'soko1'), (37, -8.6, 90, 'soko0'), (30, 8.6, -90, 'soko2'), (38, 8.6, -90, 'soko3')): past(a, d, l, y)
    # the town behind the street: small houses on red earth, never in rows as straight as the street's
    yards = []
    for k, m in enumerate(range(27085, 27700, 17)):
        for sd in (-1, 1):
            for l in (33, 50, 68):
                if R.random() < .16: continue
                a, b = m + R.uniform(-5, 5), sd * (l + R.uniform(-4, 4)); la, lo = beside(a, b); I.append({'asset': ('ua0', 'nyumba1', 'ua1', 'nyumba', 'ua2', 'nyumba2')[(k * 7 + l // 16 + sd) % 6], 'll': [la, lo], 'yaw': round((way.head(min(a, way.END)) + sd * -90 + R.choice((0, 0, 90, 180)) + R.uniform(-14, 14)) % 360, 1)})
        yards += [[m, sd * l, 12] for sd in (-1, 1) for l in (38, 58)] if m < way.END else []
    S['roadKit'] = {'kit': 'models/iten/street.json', 'items': [q for q in I], 'lie': {'ukuta': 6, 'ukuta1': 6}, 'shadow': {'none': ['mahindi', 'mound0', 'mound1', 'mound2', 'kiwanja', 'bao_run', 'bao_view', 'bao_track', 'bao_soko', 'bao_maji', 'scope']},
                    'bare': [[q['atM'], -(q['lat'] - 1) if q['side'] == 'left' else q['lat'] - 1, 9] for q in I if q['asset'].startswith(('duka', 'soko', 'pampu', 'tanuru', 'maziwa', 'kuni', 'zizi', 'mahindi_kavu', 'nyumba')) and q.get('atM', 0) and not (190 < q['atM'] < 540 or 14830 < q['atM'] < 15450 or q['atM'] > 27000)] + [[q['atM'], -(q['lat'] + 6) if q['side'] == 'left' else q['lat'] + 6, 11] for q in I if q['asset'].startswith('shamba')] + [[m, s * 13, 13] for m in range(210, 450, 14) for s in (-1, 1)] + [[m, s * 13, 13] for m in range(14836, 15450, 14) for s in (-1, 1)] + [[m, s * 14, 14] for m in range(27090, 27680, 14) for s in (-1, 1)] + [[plan.SCHOOL['m'] + d, l, 15] for d in (-26, -10, 6, 22) for l in (-20, -34)] + [[27660, s, 22] for s in (-28, 28)] + yards}
    S['place'] = [q for q in S['place'] if q['asset'] == 'af_tao'] + api['at']('af_kichuguu', *[(m, sd, l) for m, sd, l in ((1500, 'left', 38), (2500, 'right', 40), (4100, 'right', 40), (5400, 'left', 38))], clear=3)
    S['roadKit']['bare'] += [[m + d, 11.8, 6] for m in plan.DECKS for d in (-6, 0, 6)] + [[m, l, 12] for m in range(13822, 13994, 14) for l in range(-108, -12, 12)]
    S['roadKit']['bare'] += [[m, (l if sd == 'right' else -l), round(w / 2 + .5, 1)] for a, b, sd, l, w, _ in plan.PATHS for m in range(a, b, 3 if w > 3 else 4)]
    S['roadKit']['bare'] += [[m + 14 * (math.sin(l / 62 + m % 3) - math.sin(m % 3)) + 5 * (math.sin(l / 24 + 1) - math.sin(1)), l, w * .42] for m, w in plan.SANDS for l in list(range(-120, -4, 7)) + list(range(6, 121, 7))]      # (nothing grows in the sand)
    # no tree grows into a house, a farm or the maize
    big = {'shamba': 14, 'duka': 8, 'ghorofa': 11, 'mawe': 11, 'kanisa': 15, 'shule': 19, 'nyumba': 7, 'mahindi': 6, 'ua': 10, 'zizi': 10, 'tanuru': 7, 'pampu': 7, 'kuni': 4, 'maziwa': 6, 'soko': 5, 'kiwanja': 80, 'jukwaa': 14, 'banda': 6, 'kitazamio': 12, 'rundo': 5}
    for q in I:
        r = next((v for k, v in big.items() if q['asset'].startswith(k)), 0)
        if not r: continue
        deep = {'shamba': 7, 'duka': 4, 'ghorofa': 5, 'mawe': 4, 'kanisa': 9}.get(q['asset'].rstrip('0123456789'), 0); la, lo = q['ll'] if 'll' in q else way.at(q['atM'], (q['lat'] + deep) * (-1 if q['side'] == 'left' else 1)); S['viewLanes'].append({'lat': la, 'lon': lo, 'widthM': r})
    # the race: people only at the start, in Tambach, at the last look-out and in Iten
    S['paving'] = []; D = S['raceDay']; D['flammeRouge'] = False      # (its arch would stand across the last view of the valley)
    D['barriers'] = [{'fromM': 0, 'toM': 128}, {'fromM': 27470, 'toM': END}]
    D['crowd'] = [{'fromM': 0, 'toM': 122, 'perM': .55, 'rows': 2, 'flags': .1, 'orange': 0, 'cheer': .85, 'name': 'Kerio Valley'}, {'fromM': 15032, 'toM': 15082, 'perM': .4, 'rows': 1, 'flags': .1, 'orange': 0, 'cheer': .9, 'name': 'Tambach', 'barrier': False}, {'fromM': 27474, 'toM': END, 'perM': 1.0, 'rows': 2, 'flags': .1, 'orange': 0, 'cheer': .96, 'name': 'Iten'}]
    D['paint'] = [{'fromM': 40, 'toM': 160, 'perKm': 22, 'words': .85}, {'fromM': 27480, 'toM': END, 'perKm': 22, 'words': .85}]
    S['finishView'] = {'coastM': 24, 'brakeMps2': 3.4, 'side': 'left', 'pushM': 50, 'liftM': 44, 'pitchDeg': -7, 'arcM': 8, 'arcUpM': 4, 'bearingDeg': 103, 'wideDeg': -8, 'holdS': 8, 'swingS': 9}


def T_Y(): return round(way.ele(plan.TRACK['m']) - 1.05, 2)
