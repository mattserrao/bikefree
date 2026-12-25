"""km 9.5 to the finish, away from the lake and over it: a hemlock gully with a brook, dairy farms, Borodino, the overlook, an orchard, sunflowers, the maple wood with its sugarhouse, the open meadows of Bacon Hill."""
from .layout import BIG, FALLS, HOMES, VIEW
from .village import big, edge, kit

MAPLE, OAK, HEMLOCK, TULIP = ('amaple0', 'amaple1'), ('aoak0', 'aoak1'), ('ahemlock0', 'ahemlock1'), ('tulip0', 'tulip1')


def apply(S, api):
    END = api['END']; it = kit(S); row = api['row']; big(it, 9500, END + 1); home = lambda a, b, sd: [(m, 3.4) for m, s, *_ in HOMES if s == sd and a < m < b]
    # 1 Nunnery Road
    it('falls', FALLS[0], 'left', FALLS[2], rot=0, foot=False, scale=.92); edge(it, 'stonewall', 9640, 9760, 'right', 7.6); edge(it, 'stonewall', 9800, 10180, 'right', 7.6)
    # 2 dairy farms: wire along the pastures, white boards at the farms
    for a, b, sd in ((10340, 10900, 'left'), (10340, 12040, 'right'), (11020, 11450, 'left'), (11510, 12580, 'left'), (12150, 13090, 'right'), (12660, 13090, 'left')): edge(it, 'postfence', a, b, sd, 8.2)
    edge(it, 'boardfence', 10900, 11020, 'left', 8.4, [(10940, 6)] + home(10900, 11020, 'left')); edge(it, 'boardfence', 12040, 12160, 'right', 8.4, [(12100, 6)] + home(12040, 12160, 'right')); edge(it, 'picket', 11455, 11505, 'left', 8.2, home(11450, 11510, 'left')); edge(it, 'picket', 12582, 12656, 'left', 8.2, home(12580, 12660, 'left'))
    for m, sd, l, r in ((10700, 'right', 16, 20), (10712, 'right', 24, 70), (10730, 'right', 15, 40), (10748, 'right', 28, 110), (11680, 'left', 14, 30), (11694, 'left', 22, 80), (11712, 'left', 15, 10), (12420, 'right', 15, 60), (12436, 'right', 24, 20), (12460, 'right', 17, 95)): it('goldbale', m, sd, l, rot=r, scale=1.15)
    it('hayrack', 10936, 'left', 13, rot=-14); it('hayrack', 12106, 'right', 14, rot=24); it('farmstand', 11290, 'right', 10.5, rot=6); it('mailboxes', 11470, 'left', 6.4); it('mailboxes', 12622, 'left', 6.4)
    # 3 Borodino, a white hamlet on both sides of the road
    for a, b, sd, k in ((13112, 13178, 'left', 'picket'), (13210, 13260, 'left', 'stonewall'), (13262, 13336, 'left', 'picket'), (13118, 13188, 'right', 'picket'), (13300, 13340, 'right', 'hedge')): edge(it, k, a, b, sd, 7.8, home(a, b, sd) + [(13235, 3)])
    [it('lamp', m, ('left', 'right')[k % 2], 5.6) for k, m in enumerate(range(13116, 13345, 28))]; it('flagpole', 13212, 'left', 10); it('bench', 13226, 'right', 9.4); it('bench', 13262, 'right', 9.4); it('hydrangeas', 13244, 'right', 10.5); it('farmstand', 13258, 'right', 13.5)
    # 4 to the overlook: stone walls between open pastures
    for a, b, sd in ((13480, 13860, 'right'), (13900, 14270, 'left'), (14060, 14500, 'right'), (14380, 14900, 'left'), (15140, 15600, 'left')): edge(it, 'stonewall', a, b, sd, 8.0)
    edge(it, 'boardfence', 14296, 14376, 'left', 8.4, [(14316, 6)]); edge(it, 'picket', 13862, 13900, 'left', 8.2, home(13860, 13900, 'left')); edge(it, 'picket', 15400, 15440, 'left', 8.2, home(15400, 15440, 'left'))
    edge(it, 'stonewall', VIEW - 34, VIEW + 34, 'right', 17.5); [it('bench', VIEW + d, 'right', 15.6, rot=180) for d in (-22, -8, 8, 22)]; it('flagpole', VIEW + 30, 'right', 15); [it('hydrangeas', VIEW + d, 'right', 16.2) for d in (-30, 0)]
    # 5 the orchard, both sides
    for sd, a, b in (('right', 16470, 17500), ('left', 16470, 16880), ('left', 17030, 17520)):
        for l in (12, 20.5, 29):
            m = a + (4.5 if l == 20.5 else 0)
            while m < b: it('appletree', m, sd, l, rot=(m * 37) % 360, scale=round(.95 + .2 * ((m * .618) % 1), 2)) if not any(s == sd and abs(q - m) < 16 for q, s, *_ in HOMES) and not (l < 24 and sd == 'right' and 16960 < m < 17030) else None; m += 9.5
    for m, sd in ((16640, 'right'), (16790, 'left'), (17180, 'right'), (17330, 'left')): it('applecrates', m, sd, 8.2, scale=1.15)
    it('farmstand', 16990, 'right', 10.5); it('hayrack', 16940, 'left', 13.5, rot=10); edge(it, 'boardfence', 16440, 17520, 'right', 8.2, [(m, 5) for m in (16640, 16990, 17180)] + [(17000, 14)]); edge(it, 'boardfence', 16440, 16880, 'left', 8.2, [(16790, 5)])
    # 6 sunflowers
    for sd, a, b, n in (('right', 17640, 18090, 8), ('left', 17650, 17960, 6), ('left', 18000, 18130, 6)):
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
    V = S['vegetation']; V['zones']['stands'] = [{'fromM': 9480, 'toM': 10340, 'reachM': 320, 'share': .9, 'mix': {'ahemlock': 1}}, {'fromM': 15600, 'toM': 16430, 'reachM': 280, 'share': .85, 'mix': {'tulip': .8, 'aoak': .2}}, {'fromM': 18320, 'toM': 19570, 'reachM': 320, 'share': .92, 'mix': {'amaple': 1}}]
    S['treeRows'] += [row(9560, 9745, 9, 'both', HEMLOCK, 11, latToM=22), row(9825, 10320, 9, 'both', HEMLOCK, 11, latToM=22), row(9745, 9825, 9, 'right', HEMLOCK, 12, latToM=20), row(9745, 9825, 40, 'left', HEMLOCK, 8, latToM=60),
                      row(10360, 10860, 30, 'left', MAPLE, 70, latToM=60), row(11040, 11420, 12, 'left', OAK, 44, latToM=20), row(11520, 12560, 40, 'left', OAK + MAPLE, 60, latToM=80), row(10860, 11040, 74, 'left', MAPLE, 14, latToM=90), row(12000, 12180, 76, 'right', MAPLE, 15, latToM=90), row(12670, 13090, 11, 'left', MAPLE, 24), row(12800, 13090, 11, 'right', MAPLE, 24),
                      row(13100, 13360, 34, 'both', MAPLE + OAK, 17, latToM=52), row(13120, 13350, 10.4, 'left', MAPLE, 46, scale=.8), row(13500, 13860, 40, 'left', OAK, 40, latToM=70), row(14420, 14900, 24, 'left', OAK, 52, latToM=60), row(15100, 15600, 14, 'left', MAPLE, 36, latToM=50),
                      row(15640, 16410, 9, 'both', TULIP, 13, latToM=22), row(16890, 17030, 62, 'left', MAPLE, 13, latToM=80), row(17530, 17630, 12, 'both', MAPLE, 22, latToM=30), row(18150, 18320, 13, 'left', MAPLE, 22, latToM=40),
                      row(18340, 18890, 9, 'both', MAPLE, 13, latToM=22), row(18980, 19550, 9, 'both', MAPLE, 13, latToM=22), row(18890, 18980, 9, 'right', MAPLE, 13, latToM=22), row(18880, 18990, 42, 'left', MAPLE, 9, latToM=60),
                      row(19660, 20170, 40, 'left', OAK, 60, latToM=80), row(20180, 20340, 78, 'left', MAPLE, 14, latToM=95), row(20360, 21030, 13, 'left', MAPLE, 48, latToM=22), row(21100, 21420, 16, 'left', OAK, 60, latToM=50), row(21420, 21560, 86, 'left', MAPLE, 14, latToM=100)]
    S['viewLanes'] = [q for q in S['viewLanes'] if 'lat' in q]      # (the rows of vines keep theirs; the woods stand where cover.py put them)
