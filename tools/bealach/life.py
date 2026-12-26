"""Who is about on a gold afternoon: a drove of Highland cattle brought down through the hairpins, as the pass has its name from; red deer that run beside the rider on the high moor; and small things for whoever looks: a stag on the skyline,
a phone box miles from anywhere, an otter on the shore, an eagle over the bends."""
import random
from britain import walls
from . import way

DROVE = (8650, 10150)
DEER = (12760, 13900)


def apply(S, api):
    T = walls.kit(S); R = random.Random(626); it = lambda asset, m, sd, lat, **o: T.append({'asset': asset, 'atM': m, 'side': sd, 'lat': lat, **o})
    # the drove: at km 8.65 its head stands under the first bend; they meet in the first two
    S['cattleDrove'] = [{'fromM': DROVE[0], 'toM': DROVE[1], 'headM': 9715, 'gapM': 6.4, 'pace': .16, 'side': 'left', 'lat': 4.0, 'kind': ['kyloe', 'kyloeDun', 'kyloeBlack', 'kyloe', 'kyloeCalf', 'kyloeBull'], 'count': 40, 'roomM': 60, 'scale': 1.12, 'dogs': 3}]
    for a, m, sd, l, r in (('be_drover', 9520, 'left', 7.4, 20), ('be_droverb', 9712, 'left', 8.0, -20), ('be_drover', 9900, 'right', 7.6, 0), ('be_droverb', 10060, 'right', 7.2, 30)): it(a, m, sd, l, rot=r, scale=1.12)
    # the deer
    S['herdRun'] = [{'fromM': DEER[0], 'toM': DEER[1], 'side': 'left', 'lat': lat, 'outLat': lat + 60, 'kind': k, 'count': n, 'leadM': lead, 'spreadM': sp, 'scale': sc, 'smooth': True} for lat, k, n, lead, sp, sc in ((13, 'redStag', 3, 20, 7, 1.12), (17, 'redHind', 12, 30, 11, 1.08), (22, 'redHind', 10, 16, 12, 1.08), (15, 'redHind', 8, 44, 9, 1.08), (19, 'redCalf', 6, 24, 9, 1.05), (12, 'redStag', 2, 48, 6, 1.12))]
    spot = lambda m, sd, l, k, n, sp, **o: {'atM': m, 'side': sd, 'lat': l, 'kind': k, 'count': n, 'spreadM': sp, 'walk': .3, **o}
    S['herdSpots'] = [spot(880, 'left', 24, 'kyloe', 5, 14, scale=1.1), spot(1700, 'left', 26, 'sheep', 8, 14), spot(3340, 'left', 22, 'sheepSuffolk', 7, 13), spot(5150, 'left', 22, 'sheep', 8, 14), spot(5900, 'right', 20, 'redHind', 5, 12), spot(6760, 'left', 26, 'sheep', 9, 16), spot(10900, 'right', 26, 'redHind', 6, 14), spot(14500, 'left', 24, 'sheepSuffolk', 9, 15), spot(15980, 'left', 20, 'kyloe', 5, 13, scale=1.1), spot(15975, 'left', 18, 'kyloeCalf', 3, 9), spot(16210, 'right', 12.5, 'sheep', 26, 11, flock=True), spot(17560, 'right', 24, 'sheep', 9, 15), spot(18160, 'left', 26, 'kyloeDun', 5, 13, scale=1.1), spot(18900, 'right', 24, 'sheepSuffolk', 8, 14)]
    for m, sd, l in ((2700, 'right', 7), (4040, 'left', 7), (5300, 'right', 8), (6300, 'left', 8), (7050, 'left', 7), (7440, 'right', 8), (8020, 'left', 6.6), (8560, 'right', 8), (9230, 'right', 7.4), (10360, 'right', 8), (11620, 'left', 8), (12300, 'right', 8), (14100, 'right', 8), (14720, 'left', 8), (15560, 'left', 8), (16620, 'right', 8), (17320, 'right', 8), (18320, 'right', 8)):      # (sheep that lie by the road as they do here)
        for k in range(R.randrange(2, 5)): it(('br_ewea', 'br_eweb', 'br_ewec', 'br_ewed', 'br_ewec', 'br_lambb')[R.randrange(6)], round(m + R.uniform(-6, 6), 1), sd, round(l + R.uniform(-.6, 4), 1), rot=R.randrange(360), scale=round(R.uniform(1.02, 1.18), 2))
    # small things
    it('br_quad', 16188, 'right', 7.6, rot=40); it('br_shepherd', 16196, 'right', 8.6, rot=70); it('br_collie', 16203, 'right', 8.8, rot=60); it('br_collie', 16226, 'right', 9.6, rot=200)
    it('br_phone', 13985, 'right', 7.4, rot=-12); it('be_otter', 2796, 'left', 8.5, rot=20, scale=1.35, up=.1)
    for m, sd, l, s in ((11150, 'left', 13, 1.25), (11290, 'left', 18, 1.45), (11330, 'right', 14, 1.1)): it('be_cairn', m, sd, l, scale=s)
    for m, sd, l in ((10620, 'right', 9), (10760, 'left', 8), (10840, 'right', 12), (10960, 'left', 10), (11060, 'right', 8), (11090, 'left', 9), (11200, 'left', 9), (11380, 'left', 8), (11420, 'right', 10), (12900, 'left', 9), (13960, 'right', 9)): it('be_smallcairn', m, sd, l, scale=1.4)
    it('be_seat', 11236, 'left', 9, face='away'); S['groundFlocks'] = [{'atM': m, 'side': sd, 'lat': l, 'count': n, 'spreadM': 9, 'riseM': 13, 'span': .75, 'body': '#f2f0ea', 'back': b, 'wing': w} for m, sd, l, n, b, w in ((560, 'left', 34, 26, '#aab2b8', '#8f979e'), (2960, 'left', 20, 24, '#24211f', '#2b2725'), (17950, 'right', 24, 26, '#aab2b8', '#8f979e'))]
    for m, sd, l in ((3900, 'right', 6.2), (6060, 'left', 6.4), (10700, 'right', 8.0), (12560, 'left', 7.0), (16150, 'right', 6.6), (18600, 'right', 6.4)): it('br_walkers', m, sd, l, face='along', rot=(0, 180)[m % 3 == 0])
    Q = lambda m, sd, l0, l1, n, pose, face, **o: {'atM': m, 'side': sd, 'lat': [l0, l1], 'alongM': o.pop('along', 6), 'count': n, 'pose': pose, 'face': face, 'kids': .1, 'look': {'shorts': .3, 'packs': .5, 'caps': .4, 'kids': .1}, **o}
    S['roadsidePeople'] = [Q(1492, 'right', 9, 13, 8, 'talk', 'around', along=10), Q(4900, 'right', 5.4, 8, 5, 'talk', 'away'), Q(11240, 'left', 7, 11, 7, 'talk', 'away', along=10), Q(19300, 'right', 6.5, 9, 6, 'cheer', 'road'), Q(19662, 'left', 6.6, 9, 9, 'talk', 'around', along=9)]
    S['company'] = 4; S['noHerds'] = True; S['life'].update(ravens=4, eagles=3, gulls=10)
