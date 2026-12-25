"""km 1.5 to 9.5, the lake on the right all the way: summer houses behind stone walls and a horse farm, the water's edge with its cottages, docks and boathouses, then vines running down to the water."""
from . import LAKE, shore as edge_at
from .layout import BIG, HOMES
from .village import big, edge, kit

MAPLE, OAK, LAKESIDE = ('amaple0', 'amaple1'), ('aoak0', 'aoak1'), ('sycamore0', 'sycamore1')
# kind, middle (m), side, along, deep: vines in rows that run away from the road (js/engine/row-fields.js draws them)
VINES = [('vine', 6800, 'right', 300, 74), ('vine', 6810, 'left', 330, 110), ('vine', 7330, 'left', 330, 110), ('vine', 7980, 'right', 230, 78), ('vine', 8010, 'left', 330, 110), ('vine', 8300, 'right', 200, 100), ('vine', 8600, 'right', 330, 120), ('vine', 8590, 'left', 380, 110), ('vine', 8905, 'left', 170, 110), ('vine', 8990, 'right', 330, 120), ('vine', 9190, 'left', 170, 110)]


def clumps(row, spots, sp, side='right'):
    """a few trees together, standing back, to frame the water: (metre, how far off, how many along)"""
    return [row(m, m + 11 * n, l, side, sp, 11, latToM=l + 14, gap=.05) for m, l, n in spots]


def apply(S, api):
    it = kit(S); row = api['row']; big(it, 1500, 9500); home = lambda a, b, sd='left': [(m, 3.4) for m, s, *_ in HOMES if s == sd and a < m < b]; gate = lambda sd: [(m, 5.2) for n, m, s, *_ in BIG if s == sd and n in ('templehouse', 'towerhouse', 'cupolahouse')]
    [it('gate', m, 'left', 8.6) for m, _ in gate('left') if 1500 < m < 9500]
    # 1 summer houses: dry walls under old maples on the left, a low wall on the right and the lawns falling to the lake
    for a, b, k in ((1500, 1700, 'stonewall'), (1840, 2010, 'stonewall'), (2190, 2330, 'picket'), (2480, 2660, 'hedge'), (2940, 3090, 'stonewall'), (3270, 3380, 'picket')): edge(it, k, a, b, 'left', 8.4, gate('left') + home(a, b))
    for a, b, k in ((1500, 1596, 'stonewall'), (1756, 1820, 'stonewall'), (2330, 2520, 'stonewall'), (2640, 2920, 'stonewall')): edge(it, k, a, b, 'right', 8.0)
    # … a horse farm behind white boards, km 3.1 to 4.5
    for a, b, sd in ((3100, 3270, 'left'), (3400, 4480, 'left'), (3080, 4300, 'right')): edge(it, 'boardfence', a, b, sd, 8.2, home(a, b) + ([(3690, 6)] if sd == 'left' else []))
    for l in (52, 92): edge(it, 'boardfence', 3420, 3640, 'left', l); edge(it, 'boardfence', 3300, 3900, 'right', l + 30)
    it('goldbale', 3560, 'left', 19, rot=20); it('goldbale', 3566, 'left', 22, rot=80); it('mailboxes', 1700, 'left', 6.4); it('mailboxes', 3392, 'left', 6.4); it('hayrack', 3645, 'left', 15, rot=12)
    # boathouses and docks at the foot of the lawns
    for k, m in enumerate((1980, 2300, 2700, 3050, 3420, 3760, 4060, 4330, 4720, 4980, 5240,  6640, 7120, 7480, 7700, 8160, 8420, 8900, 9200)):
        s = edge_at(m); it(('boathouse', 'boathouseb')[k % 2], m, 'right', s + 6, y=LAKE, foot=False, scale=1.15 if s < 150 else 1.4); it(('dock', 'dockb')[k // 2 % 2], m + 24, 'right', edge_at(m + 24) - 2, y=LAKE, foot=False, scale=1 if s < 150 else 1.3)
        if k % 3 != 1: it('mooring', m + 60, 'right', edge_at(m + 60) + 48 + 9 * (k % 4), y=LAKE, rot=20 + 37 * k % 90, foot=False, scale=1 if s < 150 else 1.25)
    # 1b Field Days on the lawn: a Ferris wheel and a carousel that turn, stalls in two rows
    it('ferriswheel', 1672, 'right', 58, rot=62, spin={'rpm': 1.1, 'up': 15.5}); it('carouselhorses', 1716, 'right', 40, spin={'rpm': 2.6, 'axis': 'y'})
    for k, (m, l, r) in enumerate(((1612, 15, 0), (1621, 15.4, 0), (1630, 15, 0), (1639, 15.4, 0), (1690, 15, 0), (1699, 15.4, 0), (1708, 15, 0), (1742, 15.4, 0), (1610, 34, 180), (1622, 35, 180), (1634, 34, 180))): it(('booth', 'boothb', 'boothc')[k % 3], m, 'right', l, rot=r)
    edge(it, 'picket', 1598, 1754, 'right', 8.0, [(1664, 9), (1724, 6)]); [it('lamp', m, 'right', l) for m, l in ((1600, 24), (1626, 25), (1650, 24), (1700, 25), (1734, 24))]; it('flagpole', 1656, 'right', 12)
    # 2 the water's edge: cottages behind pickets and hydrangeas, chairs on the grass, a raft, a red canoe
    for a, b, sd, k in ((4590, 4700, 'left', 'picket'), (4930, 5030, 'left', 'picket'), (5100, 5210, 'right', 'picket'), (5250, 5330, 'left', 'stonewall'), (5530, 5590, 'left', 'picket'), (5735, 5835, 'right', 'picket'), (5940, 6030, 'left', 'hedge'), (6145, 6200, 'right', 'picket'), (6262, 6318, 'left', 'picket'), (6440, 6520, 'left', 'stonewall')): edge(it, k, a, b, sd, 8.2, gate(sd) + home(a, b, sd) + [(m, 2.6) for n, m, s, *_ in BIG if n == 'cottage' and s == sd])
    for m in (4640, 4980, 5116, 5196, 5262, 5320, 5744, 5826, 5950, 6020, 6156, 6276, 6310): it('hydrangeas', m, 'left' if any(n in ('cottage', 'towerhouse', 'cupolahouse') and s == 'left' and abs(q - m) < 45 for n, q, s, *_ in BIG) or m == 4980 else 'right', 6.9)
    for m in (5050, 5360, 5420, 5440, 5620, 5660, 6060, 6400, 6420): it('adirondack', m, 'right', max(9.5, edge_at(m) - 8), scale=1.1)
    it('raft', 5395, 'right', edge_at(5395) + 26, y=LAKE, rot=30, foot=False, scale=1.15); it('raft', 6080, 'right', edge_at(6080) + 24, y=LAKE, rot=-20, foot=False, scale=1.15); it('canoedog', 5545, 'right', edge_at(5545) + 13, y=LAKE + .04, rot=-62, foot=False, scale=1.9); it('heron', 5615, 'right', edge_at(5615) + 4, y=LAKE - .55, rot=70, foot=False, scale=.6); it('mailboxes', 5040, 'left', 6.4); it('mailboxes', 5846, 'right', 6.4); it('flagpole', 5215, 'right', 17); it('flagpole', 2460, 'left', 12)
    it('flagpole', 4852, 'right', 13); edge(it, 'picket', 4760, 4850, 'right', 8.2, [(4800, 6)]); edge(it, 'picket', 4852, 4892, 'right', 8.2, [(4870, 3)]); it('hydrangeas', 2108, 'right', 17); it('hydrangeas', 2152, 'right', 17)
    edge(it, 'stonewall', 5340, 5520, 'right', 7.6)      # where the road runs on the bank itself
    # 3 the vineyards: a rose at the end of each row, first metres of the rows modelled, the tasting barn, barrels
    from row_fields import rows
    S['rowFields'], clear = rows('skaneateles', VINES); S['viewLanes'] = S.get('viewLanes', []) + clear
    for _, m, sd, along, deep in VINES:
        a, b = m - along / 2 + 4, m + along / 2 - 4; n = int((b - a) / 5.2)
        for k in range(n): s = a + (b - a) * k / (n - 1); it('rosepost', s, sd, 9.6) if k % 2 == 0 else None; it('vines', s, sd, 13.0, rot=90)
    for m, sd, l in ((7026, 'left', 13), (7098, 'left', 12)): it('goldbale', m, sd, l, rot=35 * (m % 3))
    for a, b in ((6980, 7034), (7072, 7125)): edge(it, 'stonewall', a, b, 'left', 8.4)
    [it('rosepost', 7042 + 9 * k, 'left', l) for k in (0, 1, 2) for l in (10, 14, 18)]; [it('vines', 6985 + 5.8 * k, 'left', 13 + 3 * j, rot=0) for k in range(7) for j in range(4)]; it('gate', 7053, 'left', 8.6); it('hydrangeas', 7036, 'left', 20); it('hydrangeas', 7074, 'left', 20)
    edge(it, 'stonewall', 7690, 7780, 'left', 8.4, gate('left')); edge(it, 'postfence', 7180, 7440, 'right', 8.2); edge(it, 'stonewall', 8790, 8960, 'left', 8.2); edge(it, 'postfence', 9270, 9470, 'right', 8.2); it('hayrack', 8350, 'left', 11.5, rot=8); edge(it, 'picket', 8985, 9035, 'left', 8.2, [(9010, 2.6)]); edge(it, 'hedge', 9275, 9325, 'left', 8.4, home(9270, 9330))
    S['treeRows'] += [row(1500, 3090, 11, 'left', MAPLE, 25), row(1500, 4500, 60, 'left', MAPLE + OAK, 13, latToM=110), row(1500, 1590, 10.5, 'right', MAPLE, 46), row(1770, 1860, 10.5, 'right', MAPLE, 46), row(3400, 4500, 26, 'left', OAK, 62, latToM=46),
                      *clumps(row, ((1990, 44, 3), (2450, 60, 3), (2960, 50, 2), (3600, 70, 3), (4090, 40, 2), (4560, 46, 3)), MAPLE + OAK),
                      row(4510, 6590, 34, 'left', OAK + MAPLE, 14, latToM=70), row(4520, 6590, 12, 'left', LAKESIDE, 58, gap=.3), *clumps(row, ((4730, 70, 2), (5070, 34, 1), (5225, 30, 1), (5480, 19, 1), (5850, 34, 1), (6225, 36, 2), (6555, 40, 2)), LAKESIDE),
                      row(6600, 9480, 150, 'left', OAK + MAPLE, 15, latToM=240), *clumps(row, ((7000, 30, 3), (7230, 46, 2), (7600, 34, 3), (8330, 60, 3), (8740, 70, 3), (9330, 60, 3)), OAK), row(7150, 7220, 12, 'right', ('tulip0',), 24), row(8240, 8420, 15, 'left', MAPLE, 24, latToM=60), row(7500, 7700, 14, 'left', OAK, 34, latToM=60), row(8780, 9480, 14, 'left', MAPLE, 30, latToM=70)]
