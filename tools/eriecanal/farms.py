"""km 5.3-15.8: Newport and Warners with their yards, the feed mill at the railway, then the farm hills, one large thing for every kilometre (a dairy farm, a pumpkin field, tall corn, a cider orchard), Amboy with its mill and covered bridge. km 19-22: the road below the aqueduct, a farm, the sugar wood."""
from . import way
from .layout import CREEK, HOMES
from .village import big, doors, edge, yards
from .water import kit
MAPLE, OAK, BEECH, GOLD, HEMLOCK = ('amaple0', 'amaple1'), ('aoak0', 'aoak1'), ('awalnut0', 'awalnut1'), ('tulip0', 'tulip1'), ('ahemlock0', 'ahemlock1')


def field(it, a, b, sd, n, l0, asset, step=6.1, deep=3.05, skip=()):
    for j in range(n):
        m = a + 3 * (j % 2)
        while m < b:
            if not any(abs(m - s) < 9 for s in skip): it(asset, m, sd, l0 + deep * j, foot=False, scale=1.02)
            m += step


def crossing(it, m):      # the railway: rails square across, a white cross on each side
    it('railcross', m, 'right', 0, y=round(way().ele(m) + .11, 3), foot=False)
    for sd in ('left', 'right'): [it('rails', m, sd, 4.6 + 12 * k, up=.22, foot=False) for k in range(5)]
    it('crossbuck', m - 7, 'right', 5.4, face='along', rot=180); it('crossbuck', m + 7, 'left', 5.4, face='along')


def apply(S, api):
    it = kit(S); big(it, 5290, 15800); big(it, 19060, 22080); row = api['row']; W = way()
    # Newport and Warners
    yards(it, 5440, 6010, 'left'); yards(it, 5470, 6010, 'right'); yards(it, 6012, 6470, 'left'); yards(it, 6012, 6440, 'right'); [it('lamp', m, ('left', 'right')[k % 2], 5.2) for k, m in enumerate(range(5900, 6460, 34))]; it('flagpole', 6140, 'left', 10); [it('bench', m, 'left', 7.6) for m in (6130, 6160)]; it('stallpie', 6150, 'right', 10); it('porchdress', 6190, 'left', 8); it('mailboxes', 5760, 'left', 6.5); edge(it, 'boardfence', 5552, 5592, 'right', 8.2); [it('shocks', m, 'right', l) for m, l in ((5562, 14), (5582, 20))]; field(it, 5730, 5764, 'right', 4, 9.4, 'pumpkinfield'); it('scarecrow', 5748, 'right', 14); it('stallpumpkin', 5720, 'right', 9.4); it('mailboxes', 6470, 'right', 6.5)
    # to the railway: open fields, the feed mill
    for a, b, sd in ((6620, 6880, 'left'), (6640, 7160, 'right'), (6930, 7420, 'left'), (7220, 7560, 'right'), (7470, 7960, 'left')): edge(it, 'postfence', a, b, sd, 8.0)
    [edge(it, 'picket', m - 18, m + 18, sd, 8.2, [(m, 2.6)]) for m, sd in ((6900, 'left'), (7180, 'right'), (7440, 'left'), (8960, 'left'), (9720, 'left'), (9560, 'right'), (11560, 'right'), (11900, 'left'), (14010, 'right'), (14240, 'left'), (21470, 'left'))]
    [it('shocks', m, sd, l) for m, sd, l in ((6700, 'left', 15), (6724, 'left', 26), (6750, 'left', 16), (6780, 'left', 34), (7280, 'right', 14), (7304, 'right', 24), (7330, 'right', 15), (7520, 'left', 14), (7546, 'left', 25), (7840, 'left', 15), (7870, 'left', 26), (7900, 'left', 14))]; [it('goldbale', m, sd, l, rot=r, scale=1.2) for m, sd, l, r in ((7020, 'left', 14, 10), (7034, 'left', 23, 50), (7060, 'left', 15, 90), (7600, 'right', 15, 20), (7616, 'right', 25, 60), (7640, 'right', 16, 0), (7700, 'left', 13, 30), (7716, 'left', 22, 110))]; it('windpump', 7100, 'right', 19); it('farmstand', 6980, 'right', 10.5)
    crossing(it, 8041); crossing(it, 12877)
    # the flats, and Pottery Hill through oaks
    edge(it, 'boardfence', 8480, 8800, 'right', 8.4, [(8586, 6)] + doors('right', 8480, 8800)); it('hayrack', 8600, 'right', 13.5, rot=14); it('silos', 8300, 'left', 40); field(it, 8180, 8460, 'left', 6, 9.2, 'drycorn'); field(it, 9010, 9230, 'left', 5, 9.2, 'drycorn'); [it('goldbale', m, 'right', l, rot=r, scale=1.2) for m, l, r in ((8860, 14, 0), (8880, 24, 40), (8904, 15, 80), (9120, 16, 20), (9140, 27, 70))]
    for a, b in ((9250, 9540), (9900, 10440)): edge(it, 'stonewall', a, b, 'left', 7.8)
    edge(it, 'stonewall', 9920, 10440, 'right', 7.8); it('ciderbarn', 9840, 'right', 22, rot=-12, foot=False)
    # the top: the dairy farm, then the great pumpkin field
    edge(it, 'boardfence', 10870, 11060, 'left', 8.4, [(10955, 6)] + doors('left', 10870, 11060)); it('hayrack', 10950, 'left', 13, rot=-12); it('windpump', 11090, 'left', 18); edge(it, 'postfence', 10480, 10860, 'left', 8.2); edge(it, 'postfence', 10480, 10680, 'right', 8.2); edge(it, 'postfence', 11080, 11180, 'right', 8.2)
    field(it, 11190, 11480, 'right', 6, 8.8, 'pumpkinfield', skip=(11330,)); field(it, 11200, 11460, 'left', 5, 8.8, 'pumpkinfield'); it('giantpumpkin', 11330, 'right', 13.5); it('stallpumpkin', 11496, 'right', 9.5); [it('scarecrow', m, sd, l) for m, sd, l in ((11240, 'right', 15), (11290, 'left', 13), (11400, 'right', 19), (11420, 'left', 17))]; it('hayrack', 11500, 'left', 13)
    field(it, 11620, 11860, 'left', 6, 9.2, 'drycorn'); [it('shocks', m, 'right', l) for m, l in ((11640, 14), (11664, 24), (11690, 15), (11760, 18))]; it('windpump', 12470, 'right', 18)
    # the cider orchard
    for sd, a, b in (('right', 12480, 12860), ('left', 12480, 12640), ('left', 12780, 12860)):
        for l in (12, 20.5, 29):
            m = a + (4.5 if l == 20.5 else 0)
            while m < b: it('appletree', m, sd, l, rot=(m * 37) % 360, scale=round(.95 + .2 * ((m * .618) % 1), 2)) if not (sd == 'right' and abs(m - 12470) < 14) else None; m += 9.5
    [it('applecrates', m, sd, 8.2, scale=1.15) for m, sd in ((12550, 'right'), (12620, 'left'), (12790, 'right'))]; it('stallcider', 12664, 'left', 9.6); edge(it, 'boardfence', 12480, 12860, 'right', 8.2, [(12550, 5), (12790, 5)])
    # the second farm, corn, then down to Amboy
    edge(it, 'boardfence', 13440, 13680, 'left', 8.4, [(13590, 6)] + doors('left', 13440, 13680)); it('hayrack', 13596, 'left', 13.5, rot=14); field(it, 13080, 13400, 'right', 6, 9.2, 'drycorn'); field(it, 13720, 13960, 'left', 5, 9.2, 'drycorn'); [it('goldbale', m, 'right', l, rot=r, scale=1.2) for m, l, r in ((13500, 15, 0), (13520, 25, 50), (13546, 16, 90), (13570, 32, 20), (13800, 15, 30), (13816, 24, 70))]
    [it('shocks', m, sd, l) for m, sd, l in ((13120, 'left', 14), (13146, 'left', 24), (13180, 'left', 15), (13210, 'left', 28), (14090, 'left', 14), (14116, 'left', 24), (14340, 'right', 15), (14366, 'right', 25), (14400, 'right', 16))]; edge(it, 'postfence', 13010, 13420, 'left', 8.0); edge(it, 'stonewall', 14040, 14220, 'right', 8.0); edge(it, 'stonewall', 14270, 14560, 'left', 8.0)
    # Amboy: a white church, the mill at the weir, the covered bridge
    yards(it, 14580, 14720, 'left'); yards(it, 14600, 14740, 'right'); yards(it, 14990, 15130, 'left'); yards(it, 14970, 15110, 'right'); [it('lamp', m, ('left', 'right')[k % 2], 5.2) for k, m in enumerate(range(14600, 15130, 34)) if abs(m - CREEK) > 24]; it('flagpole', 14784, 'right', 9.5); [it('bench', m, 'right', 7.4) for m in (14776, 14800, 14926)]; it('stallpie', 14812, 'right', 10)
    it('millwheel', 14922.2, 'left', 19.5, y=round(W.ele(14920) + 2.1, 2), spin={'rpm': 3.4, 'axis': 'z', 'up': 0}, foot=False)
    [it('shocks', m, 'right', l) for m, l in ((15170, 14), (15190, 23), (15214, 15), (15238, 26))]; edge(it, 'postfence', 15150, 15440, 'left', 8.0); edge(it, 'boardfence', 15290, 15560, 'right', 8.2); [it('goldbale', m, 'right', l, rot=r, scale=1.2) for m, l, r in ((15340, 15, 10), (15356, 24, 60), (15380, 16, 100))]; field(it, 15560, 15760, 'left', 5, 9.2, 'drycorn')
    # below the aqueduct: a wall on the hill's side, nothing on the other
    edge(it, 'stonewall', 19540, 20230, 'left', 7.8); edge(it, 'stonewall', 20300, 20900, 'left', 7.8); [it('bench', m, 'right', 6.6, rot=180) for m in (20640, 20700, 20726)]; it('stallcider', 20820, 'left', 9.5); it('hayrack', 20560, 'left', 12, rot=10)
    # the last farm, the sugar wood
    edge(it, 'boardfence', 21210, 21400, 'right', 8.4, [(21300, 6)] + doors('right', 21210, 21400)); it('hayrack', 21306, 'right', 13.5, rot=-14); it('farmstand', 21420, 'right', 10.5); edge(it, 'postfence', 21440, 21620, 'right', 8.0); [it('goldbale', m, 'left', l, rot=r, scale=1.2) for m, l, r in ((21240, 14, 10), (21256, 23, 60), (21280, 15, 90), (21560, 15, 30))]
    edge(it, 'stonewall', 21650, 21700, 'left', 7.8); edge(it, 'stonewall', 21762, 22060, 'left', 7.8); edge(it, 'stonewall', 21660, 22060, 'right', 7.8)
    V = S['vegetation']; st = lambda a, b, mix, reach=260, share=.92: {'fromM': a, 'toM': b, 'reachM': reach, 'share': share, 'mix': mix}
    V['zones']['roles'] = {**V['zones']['roles'], 'openPlant': ['oldfield', 'oldfield']}; V['zones']['stands'] = [st(2480, 3420, {'sycamore': .8, 'tulip': .2}, 190), st(3420, 3960, {'ahemlock': .5, 'awalnut': .5}, 230), st(3960, 4430, {'amaple': 1}), st(9250, 10450, {'aoak': .85, 'amaple': .15}), st(12000, 12440, {'awalnut': 1}, 180), st(15780, 16780, {'tulip': .85, 'amaple': .15}, 200), st(17420, 18640, {'aoak': .55, 'amaple': .45}, 200), st(19060, 19520, {'ahemlock': .7, 'tulip': .3}, 190), st(20980, 21200, {'awalnut': 1}, 220), st(21640, 22080, {'amaple': 1}, 220), st(22080, 22760, {'ahemlock': 1}, 280), st(22760, 23390, {'awalnut': .6, 'tulip': .4}, 280)]
    S['treeRows'] += [row(5450, 6460, 10.4, 'left', MAPLE, 34, scale=.8), row(5470, 6440, 36, 'both', OAK + MAPLE, 17, latToM=54), row(6640, 7960, 60, 'left', MAPLE + OAK, 46, latToM=130), row(6640, 7560, 15, 'right', OAK, 74, latToM=60), row(8080, 9200, 46, 'right', MAPLE, 44, latToM=110), row(8820, 9000, 12, 'left', MAPLE, 24, latToM=26),
                      row(9270, 9900, 9, 'left', OAK, 13, latToM=24), row(9580, 9820, 12, 'right', OAK, 22, latToM=30), row(9910, 10440, 9, 'both', OAK, 13, latToM=24), row(10480, 10860, 32, 'left', MAPLE, 62, latToM=60), row(10880, 11060, 74, 'left', MAPLE, 14, latToM=92), row(11080, 11600, 46, 'left', MAPLE + GOLD, 44, latToM=90), row(11900, 12000, 12, 'both', BEECH, 18, latToM=24), row(12000, 12440, 9, 'both', BEECH, 12, latToM=24),
                      row(12480, 13400, 52, 'left', GOLD + OAK, 40, latToM=100), row(12950, 13070, 10.5, 'both', MAPLE, 20), row(13440, 13680, 78, 'left', MAPLE, 14, latToM=95), row(13700, 14540, 44, 'right', MAPLE + OAK, 44, latToM=90), row(14040, 14560, 13, 'left', OAK, 48, latToM=30), row(14570, 15140, 34, 'both', MAPLE + OAK, 18, latToM=54), row(14590, 14740, 10.6, 'left', MAPLE, 32, scale=.8), row(14980, 15130, 10.6, 'right', MAPLE, 32, scale=.8), row(15150, 15780, 42, 'both', GOLD + MAPLE, 36, latToM=80),
                      row(19070, 19500, 9, 'left', HEMLOCK + GOLD, 12, latToM=24), row(19070, 19420, 9, 'right', HEMLOCK, 12, latToM=22), row(19540, 20450, 12, 'left', MAPLE + OAK, 30, latToM=60), row(20880, 20960, 12, 'left', MAPLE + OAK, 26, latToM=50), row(20990, 21190, 9, 'right', BEECH, 12, latToM=24), row(20970, 21300, 8.6, 'left', BEECH, 10, latToM=30), row(21200, 21420, 76, 'right', MAPLE, 14, latToM=94), row(21430, 21630, 14, 'left', OAK, 40, latToM=40), row(21650, 21700, 9, 'left', MAPLE, 12, latToM=22), row(21770, 22070, 9, 'left', MAPLE, 12, latToM=22), row(21650, 22070, 9, 'right', MAPLE, 14, latToM=20), row(21690, 21780, 40, 'left', MAPLE, 9, latToM=58)]
