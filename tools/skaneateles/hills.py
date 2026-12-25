"""km 9.5 to the finish, away from the lake and over it: a hemlock gully with a brook, dairy farms, Borodino, the overlook, an orchard, sunflowers, the maple wood with its sugarhouse, the open meadows of Bacon Hill."""
from . import way
from .layout import BIG, FALLS, HOMES, VIEW
from .village import big, edge, kit

MAPLE, OAK, HEMLOCK, TULIP = ('amaple0', 'amaple1'), ('aoak0', 'aoak1'), ('ahemlock0', 'ahemlock1'), ('tulip0', 'tulip1')


def brook(S):
    """the brook on Nunnery Road: two leaps down a glen of dark shale into a pool, then under the road (js/world/toolbox/landscape/step-falls.js)"""
    m, _, l = FALLS; W = way(); y = W.ele(m); L = lambda a, h, w, r, c=0: [a, round(y + h, 2), w, r, r, c]
    S['stepFalls'] = [{'name': 'Nunnery brook', 'at': [round(q, 6) for q in W.at(m, -l)], 'bearing': round((W.head(m) + 90) % 360, 1), 'bedM': .62, 'jointM': 2.4, 'deepM': .45, 'seed': 5, 'color': '#33362f', 'color2': '#5c5d52', 'pool': '#24403c', 'foam': .75,
                       'line': [L(-26, 11.9, 1.3, 2), L(-20, 11.7, 1.5, 2.2), L(-16.3, 11.45, 1.9, 2.6), L(-15.4, 6.35, 2.3, 3), L(-8.6, 6.1, 2.3, 3), L(-7.6, .1, 2.8, 3.4), L(-1.5, -.35, 2.6, 3.2), L(3, -.7, 1.2, 1.8), L(6, -1.4, .9, 1.5)], 'spray': [{'along': -5, 'y': round(y + .6, 2), 'across': 0, 'wide': 4, 'n': 6, 'size': 2.6, 'rise': 2, 'rate': .14, 'drift': [1.5, 1]}]}]


def apply(S, api):
    END = api['END']; it = kit(S); row = api['row']; big(it, 9500, END + 1); home = lambda a, b, sd: [(m, 3.4) for m, s, *_ in HOMES if s == sd and a < m < b]
    # 1 Nunnery Road
    brook(S); it('glen', FALLS[0], 'left', FALLS[2], y=round(way().ele(FALLS[0]), 2), foot=False); it('culvert', FALLS[0], 'left', 6.4, y=round(way().ele(FALLS[0]) - .12, 2), foot=False); [it('mossrock', FALLS[0] + d, 'left', l, rot=r, scale=k, up=-.55) for d, l, r, k in ((-6.5, 10, 0, 1), (6.8, 9.6, 140, 1.1), (-9.5, 16, 60, 1.4), (10, 17, 200, 1.5), (-11, 25, 100, 1.3), (12, 27, 20, 1.2))]; edge(it, 'stonewall', 9640, 9760, 'right', 7.6); edge(it, 'stonewall', 9800, 10180, 'right', 7.6)
    # 2 dairy farms: wire along the pastures, white boards at the farms
    for a, b, sd in ((10340, 10900, 'left'), (10340, 10550, 'right'), (10700, 12040, 'right'), (11020, 11450, 'left'), (11510, 11550, 'left'), (11870, 12580, 'left'), (12160, 12190, 'right'), (12530, 13090, 'right'), (12660, 12770, 'left'), (12970, 13090, 'left')): edge(it, 'postfence', a, b, sd, 8.2)
    edge(it, 'boardfence', 10900, 11020, 'left', 8.4, [(10940, 6)] + home(10900, 11020, 'left')); edge(it, 'boardfence', 12040, 12160, 'right', 8.4, [(12100, 6)] + home(12040, 12160, 'right')); edge(it, 'picket', 11455, 11505, 'left', 8.2, home(11450, 11510, 'left')); edge(it, 'picket', 12582, 12656, 'left', 8.2, home(12580, 12660, 'left'))
    for m, sd, l, r in ((10740, 'right', 16, 20), (10752, 'right', 24, 70), (10770, 'right', 15, 40), (10788, 'right', 28, 110), (11900, 'left', 14, 30), (11914, 'left', 22, 80), (12560, 'right', 15, 60), (12576, 'right', 24, 20), (14520, 'right', 15, 30), (14534, 'right', 23, 80)): it('goldbale', m, sd, l, rot=r, scale=1.15)
    it('hayrack', 10936, 'left', 13, rot=-14); it('hayrack', 12106, 'right', 14, rot=24); it('farmstand', 11290, 'right', 10.5, rot=6); it('mailboxes', 11470, 'left', 6.4); it('mailboxes', 12622, 'left', 6.4)
    for sd, a, b, n in (('left', 11560, 11860, 7), ('right', 12200, 12520, 7), ('right', 10560, 10690, 6), ('left', 12780, 12960, 6)):      # standing corn right up to the verge
        for j in range(n):
            m = a + 3 * (j % 2)
            while m < b: it('corn', m, sd, 9.2 + 3.05 * j, foot=False, scale=1.02); m += 6.1
    it('windpump', 11110, 'left', 17); it('windpump', 12230, 'left', 19, rot=30); it('windpump', 14590, 'right', 19, rot=-20); it('windpump', 20350, 'right', 19, rot=20)
    # 3 Borodino, a white hamlet on both sides of the road
    for a, b, sd, k in ((13112, 13178, 'left', 'picket'), (13210, 13260, 'left', 'stonewall'), (13262, 13336, 'left', 'picket'), (13118, 13188, 'right', 'picket'), (13300, 13340, 'right', 'hedge')): edge(it, k, a, b, sd, 7.8, home(a, b, sd) + [(13235, 3)])
    [it('lamp', m, ('left', 'right')[k % 2], 5.6) for k, m in enumerate(range(13116, 13345, 28))]; it('flagpole', 13212, 'left', 10); it('bench', 13226, 'right', 9.4); it('bench', 13262, 'right', 9.4); it('hydrangeas', 13244, 'right', 10.5); it('farmstand', 13258, 'right', 13.5)
    # 4 to the overlook: stone walls between open pastures
    for a, b, sd in ((13480, 13860, 'right'), (13900, 14270, 'left'), (14060, 14860, 'right'), (14380, 14900, 'left'), (15140, 15600, 'left')): edge(it, 'stonewall', a, b, sd, 8.0)
    edge(it, 'boardfence', 14296, 14376, 'left', 8.4, [(14316, 6)]); edge(it, 'picket', 13862, 13900, 'left', 8.2, home(13860, 13900, 'left')); edge(it, 'picket', 15400, 15440, 'left', 8.2, home(15400, 15440, 'left'))
    edge(it, 'stonewall', VIEW - 34, VIEW + 34, 'right', 17.5); [it('bench', VIEW + d, 'right', 15.6, rot=180) for d in (-22, -8, 8, 22)]; it('flagpole', VIEW + 30, 'right', 15); it('giantchair', VIEW - 14, 'right', 13.2, rot=-24); it('scope', VIEW + 4, 'right', 16.3, rot=180); it('scope', VIEW + 18, 'right', 16.3, rot=180); [it('hydrangeas', VIEW + d, 'right', 16.2) for d in (-30, 0)]
    # 5 the orchard, both sides
    for sd, a, b in (('right', 16470, 17500), ('left', 16470, 16880), ('left', 17030, 17520)):
        for l in (12, 20.5, 29):
            m = a + (4.5 if l == 20.5 else 0)
            while m < b: it('appletree', m, sd, l, rot=(m * 37) % 360, scale=round(.95 + .2 * ((m * .618) % 1), 2)) if not any(s == sd and abs(q - m) < 16 for q, s, *_ in HOMES) and not (l < 24 and sd == 'right' and 16960 < m < 17030) else None; m += 9.5
    for m, sd in ((16640, 'right'), (16790, 'left'), (17180, 'right'), (17330, 'left')): it('applecrates', m, sd, 8.2, scale=1.15)
    it('farmstand', 16990, 'right', 10.5); it('hayrack', 16940, 'left', 13.5, rot=10); edge(it, 'boardfence', 16440, 17520, 'right', 8.2, [(m, 5) for m in (16640, 16990, 17180)] + [(17000, 14)]); edge(it, 'boardfence', 16440, 16880, 'left', 8.2, [(16790, 5)])
    # 6 sunflowers
    for sd, a, b, n in (('right', 17640, 18090, 7), ('left', 17650, 17960, 5), ('left', 18000, 18130, 5)):
        for j in range(n):
            m = a + 3 * (j % 2)
            while m < b: it('sunflowers', m, sd, 9.0 + 3.1 * j, foot=False, scale=1.02); m += 6.1
    # 7 the maple wood: buckets on the trunks beside the road, the sugarhouse, cordwood
    edge(it, 'stonewall', 18360, 18860, 'left', 8.0); edge(it, 'stonewall', 19000, 19540, 'left', 8.0); edge(it, 'stonewall', 18420, 19500, 'right', 7.8)
    # 8 Bacon Hill: hay in bales on an open slope, the last farm, white boards down to the line
    for k, (m, sd, l) in enumerate(((19720, 'right', 16), (19738, 'right', 27), (19770, 'right', 18), (19990, 'left', 14), (20010, 'left', 24), (20500, 'right', 15), (20524, 'right', 26), (20560, 'right', 17), (20610, 'right', 34), (20900, 'left', 13), (21130, 'left', 14), (21146, 'left', 23), (21320, 'right', 15), (21345, 'right', 25))): it('goldbale', m, sd, l, rot=(k * 47) % 180, scale=1.2)
    for a, b, sd in ((19580, 20180, 'right'), (20190, 20320, 'left'), (21420, 21560, 'left')): edge(it, 'boardfence', a, b, sd, 8.2, [(20240, 6), (21470, 6)] + home(a, b, sd))
    edge(it, 'postfence', 20180, 21400, 'right', 8.2); edge(it, 'stonewall', 20340, 21040, 'left', 8.0); edge(it, 'picket', 19600, 19640, 'left', 8.2, home(19600, 19640, 'left')); edge(it, 'picket', 21040, 21080, 'left', 8.2, home(21040, 21080, 'left')); it('hayrack', 20236, 'left', 13.5, rot=-10); it('mailboxes', 21090, 'left', 6.4)
    edge(it, 'stonewall', 21580, END - 4, 'right', 17.2)
    # the road ends in a farmyard: the last barn stands square behind the finish
    from .layout import YARD
    y = YARD(); it('dairybarn', END - 2, 'left', 9, ll=[round(q, 6) for q in y['ll']], yaw=y['yaw']); it('silos', END - 2, 'left', 9, ll=[round(q, 6) for q in y['silo']], yaw=y['yaw'])
    V = S['vegetation']; S['scrub'].update(perHa=2, tufts=.4, edge={'bracken': 3}); V['zones']['stands'] = [{'fromM': 9480, 'toM': 10340, 'reachM': 320, 'share': .9, 'mix': {'ahemlock': 1}}, {'fromM': 15600, 'toM': 16430, 'reachM': 280, 'share': .85, 'mix': {'tulip': .8, 'aoak': .2}}, {'fromM': 18320, 'toM': 19570, 'reachM': 320, 'share': .92, 'mix': {'amaple': 1}}]
    S['treeRows'] += [row(9560, 9690, 9, 'both', HEMLOCK, 11, latToM=22), row(9830, 10320, 9, 'both', HEMLOCK, 11, latToM=22), row(9690, 9830, 9, 'right', HEMLOCK, 12, latToM=20), row(9690, 9760, 27, 'left', HEMLOCK, 9, latToM=44), row(9760, 9830, 44, 'left', HEMLOCK, 8, latToM=62),
                      row(10360, 10860, 30, 'left', MAPLE, 70, latToM=60), row(11040, 11420, 12, 'left', OAK, 44, latToM=20), row(11520, 12560, 40, 'left', OAK + MAPLE, 60, latToM=80), row(10860, 11040, 74, 'left', MAPLE, 14, latToM=90), row(12000, 12180, 76, 'right', MAPLE, 15, latToM=90), row(12670, 13090, 11, 'left', MAPLE, 24), row(12800, 13090, 11, 'right', MAPLE, 24),
                      row(13100, 13360, 34, 'both', MAPLE + OAK, 17, latToM=52), row(13120, 13350, 10.4, 'left', MAPLE, 46, scale=.8), row(13500, 13860, 40, 'left', OAK, 40, latToM=70), row(14420, 14900, 24, 'left', OAK, 52, latToM=60), row(15100, 15600, 14, 'left', MAPLE, 36, latToM=50),
                      row(15640, 16410, 9, 'both', TULIP, 13, latToM=22), row(16890, 17030, 62, 'left', MAPLE, 13, latToM=80), row(17530, 17630, 12, 'both', MAPLE, 22, latToM=30), row(18150, 18320, 13, 'left', MAPLE, 22, latToM=40),
                      row(18340, 18890, 9, 'both', MAPLE, 13, latToM=22), row(18980, 19550, 9, 'both', MAPLE, 13, latToM=22), row(18890, 18980, 9, 'right', MAPLE, 13, latToM=22), row(18880, 18990, 42, 'left', MAPLE, 9, latToM=60),
                      row(19660, 20170, 40, 'left', OAK, 60, latToM=80), row(20180, 20340, 78, 'left', MAPLE, 14, latToM=95), row(20360, 21030, 13, 'left', MAPLE, 48, latToM=22), row(21100, 21420, 16, 'left', OAK, 60, latToM=50), row(21420, 21560, 86, 'left', MAPLE, 14, latToM=100)]
    # what the rider is to see stays open: over the lawns, at the brook, at the overlook, from the sunflowers and down Bacon Hill
    W = way(); spot = lambda m, r, w: (lambda q: {'lat': q[0], 'lon': q[1], 'widthM': w})(W.at(m, r)); V['zones'].update(bands=[{'mix': {'amaple': .42, 'aoak': .28, 'tulip': .12, 'awalnut': .1, 'sycamore': .08}}])
    S['viewLanes'] = [q for q in S['viewLanes'] if 'lat' in q] + [{'lat': round(y[k][0], 6), 'lon': round(y[k][1], 6), 'widthM': w} for k, w in (('ll', 26), ('silo', 18), ('mid', 22), ('near', 18))] + [spot(m, r, 34) for m in (1610, 1650, 1690, 1730) for r in (24, 52, 76)] + [spot(FALLS[0] + d, -l, w) for d, l, w in ((-70, 10, 12), (-50, 10, 13), (-32, 12, 14), (-14, 14, 15), (0, 12, 14), (0, 24, 12), (14, 12, 12))] + [spot(m, r, 60) for m in range(VIEW - 60, VIEW + 420, 80) for r in (50, 130, 220, 320, 450, 600, 780)] + [spot(m, r, 150) for m in range(VIEW - 60, VIEW + 700, 200) for r in (900, 1100, 1300, 1500)] + [spot(m, r, 90) for m in range(VIEW + 420, VIEW + 700, 130) for r in (110, 260, 420, 600, 780)] + [spot(m, -r, 9) for m in range(18868, 18970, 14) for r in (10, 18)] + [spot(m, r, 55) for m in range(17660, 18240, 90) for r in (60, 150, 250)] + [spot(m, r, 130) for m in range(17660, 18500, 200) for r in (400, 600, 800, 1000, 1250, 1500)] + [spot(m, r, 60) for a, b in ((19600, 20940), (21240, 21800)) for m in range(a, b, 100) for r in (55, 150, 260)] + [spot(m, r, 45) for a, b in ((1500, 1960), (2120, 2430), (2620, 2920), (3050, 3580), (3760, 4070), (4170, 4540), (4640, 4780), (4895, 5040), (5250, 5460), (5520, 5840), (5900, 6200), (6300, 6540)) for m in range(a, b, 70) for r in (45, 120, 200)]  #      # (the rows of vines keep theirs; the woods stand where cover.py put them)
