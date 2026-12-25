"""Who is about on a June morning: Herdwicks everywhere, and the gather: a hundred of them brought down Wrynose Bottom beside the rider, dogs behind and out on the flank, the farm's people strung out over the valley, down to the pens at Cockley Beck. Walkers, a painter's morning at the tarn, people at the hairpins and the fort."""
import random
from britain import walls
from . import way

GATHER = (13900, 15420)      # the metres they run beside the road


def apply(S, api):
    T = walls.kit(S); R = random.Random(1951); it = lambda asset, m, sd, lat, **o: T.append({'asset': asset, 'atM': m, 'side': sd, 'lat': lat, **o})
    a, b = GATHER
    S['herdRun'] = [{'fromM': a, 'toM': b, 'side': 'left', 'lat': lat, 'outLat': lat + 9, 'kind': k, 'count': n, 'leadM': lead, 'spreadM': sp, **({'scale': sc} if sc != 1 else {})} for lat, k, n, lead, sp, sc in
                    ((15.5, 'herdwick', 26, 15, 9.5, 1.08), (19, 'herdwick', 26, 31, 10.5, 1.12), (16.5, 'herdwick', 24, 48, 10, 1.08), (24, 'herdlamb', 20, 24, 12, .74), (13.5, 'herdlamb', 12, 40, 8, .74), (12.5, 'collie', 1, 3, 1, 1.25), (31, 'collie', 1, 28, 1, 1.25), (22, 'collie', 1, -3, 1, 1.25))]
    # the people of it: at the ends of the valley and between, arms out, sticks, the quad
    for asset, m, sd, l in (('br_shepherd', 13862, 'left', 9.5), ('br_quad', 13846, 'left', 11), ('br_shepherdess', 14230, 'left', 33), ('br_shepherd', 14600, 'left', 37), ('br_shepherdess', 14960, 'left', 32), ('br_shepherd', 15230, 'left', 9.0), ('br_shepherdess', 15436, 'left', 34), ('br_quad', 15458, 'left', 31)): it(asset, m, sd, l, rot=R.uniform(-30, 30), scale=1.12)
    # the pens beside the road where they end: hurdles in three squares, some already in
    for i in range(3):
        x0 = 15466 + i * 9.6 + (7 if i else 0) * 0
        for k in range(4): it('br_hurdle', x0 + 1.2 + 2.4 * k, 'left', 12.4, foot=False); it('br_hurdle', x0 + 1.2 + 2.4 * k, 'left', 22.0, foot=False)
        for k in range(4): it('br_hurdle', x0, 'left', 13.6 + 2.4 * k, face='along', foot=False)
        for k in range(9): it(('br_ewea', 'br_eweb', 'br_ewed', 'br_lamba')[k % 4], round(x0 + R.uniform(1.4, 8.2), 1), 'left', round(R.uniform(13.6, 20.8), 1), rot=R.randrange(360), scale=1.08)
    for k in range(4): it('br_hurdle', 15466 + 28.8, 'left', 13.6 + 2.4 * k, face='along', foot=False)
    # Herdwicks close to the road, one or two at a time: on the banks, under the walls, asleep where the stone is warm
    for m, sd, l in ((8420, 'left', 12), (9560, 'right', 9), (10290, 'right', 9), (10780, 'left', 8), (11150, 'left', 7), (11600, 'left', 8), (11930, 'right', 8), (12210, 'left', 8), (12700, 'left', 8), (13220, 'right', 9), (13560, 'left', 9), (16130, 'right', 9), (16440, 'left', 8), (16560, 'left', 7), (16850, 'left', 7.4), (17090, 'left', 7.2), (17560, 'left', 8), (17820, 'right', 8), (18120, 'left', 8), (18380, 'left', 7.4), (18650, 'left', 7.4), (19050, 'left', 9), (19170, 'right', 8), (19540, 'left', 9), (19890, 'right', 8), (20330, 'left', 11), (20800, 'left', 15), (21560, 'right', 14), (22330, 'left', 14), (23260, 'right', 14)):
        for k in range(R.randrange(2, 5)): it(('br_ewea', 'br_eweb', 'br_ewec', 'br_ewed', 'br_eweb', 'br_lamba', 'br_lambb')[R.randrange(7)], round(m + R.uniform(-6, 6), 1), sd, round(l + R.uniform(-.6, 4), 1), rot=R.randrange(360), scale=round(R.uniform(1.02, 1.18), 2))
    it('br_ewec', 12298.6, 'right', 4.3, rot=70, scale=1.15)      # asleep under the Three Shire Stone
    S['herdSpots'] = [{'atM': m, 'side': sd, 'lat': l, 'kind': k, 'count': n, 'spreadM': sp, 'walk': .3, **({'scale': .74} if k == 'herdlamb' else {'scale': 1.08})} for m, sd, l, k, n, sp in ((2560, 'left', 17, 'herdwick', 9, 16), (2840, 'left', 16, 'herdlamb', 7, 12), (8960, 'left', 26, 'herdwick', 8, 14), (10240, 'left', 30, 'herdwick', 9, 16), (12980, 'left', 26, 'herdwick', 10, 16), (12990, 'left', 24, 'herdlamb', 6, 12), (13420, 'right', 30, 'herdwick', 9, 15), (16300, 'left', 28, 'herdwick', 9, 14), (16290, 'left', 25, 'herdlamb', 5, 11), (19000, 'left', 28, 'herdwick', 9, 14), (20900, 'left', 34, 'herdwick', 10, 18), (21560, 'left', 24, 'herdwick', 12, 20), (21552, 'left', 21, 'herdlamb', 8, 14), (21860, 'right', 24, 'herdwick', 9, 16), (22480, 'right', 32, 'herdwick', 10, 18), (22470, 'right', 30, 'herdlamb', 6, 14))]
    # walkers, and people where there is something to look at
    for m, sd, l in ((3300, 'right', 4.9), (6620, 'left', 4.6), (8720, 'left', 4.4), (10880, 'right', 4.4), (12120, 'right', 4.2), (13480, 'right', 4.4), (17700, 'left', 4.4), (19480, 'left', 4.6), (21180, 'right', 4.4), (22880, 'left', 4.6)): it('br_walkers', m, sd, l, face='along', rot=(0, 180)[m % 3 == 0])
    P = lambda m, sd, l0, l1, n, pose, face, **o: {'atM': m, 'side': sd, 'lat': [l0, l1], 'alongM': o.pop('along', 6), 'count': n, 'pose': pose, 'face': face, 'kids': o.pop('kids', .1), 'look': {'shorts': .5, 'packs': .5, 'caps': .4, 'kids': .1}, **o}
    S['roadsidePeople'] = [P(7960, 'right', 9, 13, 9, 'talk', 'around', along=12), P(8840, 'left', 5.2, 8, 5, 'talk', 'away'), P(12410, 'right', 4.8, 7.5, 6, 'cheer', 'road'), P(15250, 'right', 4.6, 7, 6, 'cheer', 'away'), P(19330, 'right', 5, 8, 6, 'talk', 'away'), P(22640, 'right', 8, 12, 9, 'talk', 'around', along=12)]
    S['company'] = 4
    L = S['life']; L.update(ravens=5, eagles=2, gulls=0)
