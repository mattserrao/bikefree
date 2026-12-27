"""Who is there: javelinas among the saguaros, deer in the oaks, a herd that runs along the ranch, bighorn on the rock, a black bear and her cub in the firs; climbers on the tallest tower; balloons over the desert; people where there is something to see."""
import math
import numpy as np
from lemmon import plan, way as W
from lemmon.places import VIEW
from lemmon.squeeze import ll

LOOK = {'jackets': .15, 'skirts': .15, 'sleeves': .2, 'hoodies': .15, 'beanies': 0, 'caps': .6, 'shorts': .6, 'packs': .4, 'shirts': ['#c8322f', '#e0a03a', '#2f6f9f', '#3f8a5a', '#e8e2d2', '#d8652a', '#7a4f9a'], 'pants': ['#3f5878', '#8a7a5a', '#7a6248', '#4a5a4a', '#c8b48a']}
def folk(m, s, lat, n, pose='photo', along=8, **o): return {'atM': m, 'side': s, 'lat': lat, 'alongM': along, 'count': n, 'pose': pose, 'look': LOOK, **o}
def herd(m, s, lat, kind, n, spread, **o): return {'atM': m, 'side': s, 'lat': lat, 'kind': kind, 'count': n, 'spreadM': spread, 'walk': .15, **o}


def apply(S, api):
    out = dict(face='away')
    S['roadsidePeople'] = [folk(VIEW, 'left', [15.8, 18.4], 22, along=26, roadYM=-.2, **out), folk(VIEW - 4, 'left', [11.8, 14], 7, 'talk', 22, face='around', roadYM=-.2, kids=.2), folk(17150, 'right', [10, 14], 4, 'talk', 4, face='around'), folk(17440, 'right', [10, 14], 4, 'talk', 4, face='around'), folk(15540, 'left', [7.4, 8.6], 4, along=7, **out), folk(18384, 'right', [11, 15], 5, 'talk', 5, face='around'), folk(23956, 'left', [9, 13], 6, along=9, **out), folk(26120, 'right', [12.4, 14.2], 9, 'talk', 26, face='around', kids=.3), folk(26162, 'left', [13, 16], 8, 'talk', 14, face='around'), folk(26262, 'left', [12, 15], 6, 'talk', 5, face='around'), folk(505, 'right', [30, 36], 9, 'talk', 9, face='around'), folk(236, 'right', [16, 20], 4, 'talk', 4, face='around')]
    a = math.radians(335); e = np.array(W.xy(*W.at(W.END, 0))); la, lo = W.ll7(*(e + 44.5 * np.array([math.sin(a), math.cos(a)]))); S['roadsidePeople'] += [{'at': [la, lo], 'yM': round(W.ground(la, lo) + .85, 2), 'faceDeg': 335, 'side': 'right', 'lat': [11, 14.4], 'alongM': 24, 'count': n, 'pose': p, 'face': f, 'kids': .2, 'look': LOOK} for n, p, f in ((11, 'photo', 'road'), (6, 'talk', 'around'))]
    S['herdSpots'] = [herd(1610, 'right', 12, ['boar', 'boarYoung'], 7, 7, scale=1.25), herd(3260, 'left', 13, 'muleDeer', 3, 6, scale=1.2), herd(3990, 'left', 12, ['boar', 'boarYoung'], 6, 6, scale=1.25), herd(6985, 'right', 17, ['horseChestnut', 'horseBay'], 6, 11, scale=1.1), herd(8250, 'right', 14, ['muleDeerBuck', 'muleDeer'], 5, 8, scale=1.25), herd(12500, 'left', 14, 'muleDeer', 3, 5, scale=1.2), herd(18080, 'left', 14, ['muleDeerBuck', 'muleDeer'], 4, 8, scale=1.25),
                      herd(19180, 'left', 17, ['muleDeer'], 5, 9, scale=1.2), herd(21140, 'right', 11.5, 'brownBear', 1, 1, scale=1.5, faceDeg=round(W.head(21140) + 140) % 360, walk=0), herd(21158, 'right', 11.5, 'brownBearCub', 2, 2.4, scale=1.5, faceDeg=round(W.head(21140) + 100) % 360, walk=0), herd(25500, 'right', 14, ['elkCow', 'elkBull'], 5, 9, scale=1.1), herd(24380, 'right', 13, ['elkCow', 'elkCalf'], 4, 7, scale=1.1)]
    S['herdRun'] = [{'fromM': 7300, 'toM': 7560, 'side': 'right', 'lat': 13, 'outLat': 34, 'kind': 'horseChestnut', 'count': 5, 'leadM': 16, 'spreadM': 9, 'scale': 1.1}]
    S['life'] = {'kit': 'wildlife', 'name': 'Arizona', 'ravens': 4, 'eagles': 5}
    # the balloons: they lift off from the desert while the rider climbs Bear Canyon and hang below and beside the edge at Windy Point
    B = lambda x, y, up, r, *c, **o: (x, y, up, r, list(c), o)
    items = []
    for x, y, h, r, c in ((-330, -330, 1662, 15, ('#d8402f', '#f4ead2')), (-520, -470, 1692, 18, ('#e8a82e', '#c8452a', '#f4ead2')), (-120, -560, 1640, 16, ('#2f6fa8', '#f0c24a')), (-700, -240, 1684, 18, ('#7a3f8a', '#f2b632')), (-820, -640, 1722, 20, ('#2f8f86', '#f4ead2', '#e0632e')), (-330, -820, 1655, 18, ('#e0632e', '#f4ead2')), (200, -640, 1684, 17, ('#c8322f', '#f0c24a', '#2f5f9a')), (-1080, -330, 1700, 19, ('#f0b429', '#2f6f9f')), (-560, -1080, 1720, 20, ('#d8402f', '#f0c24a')), (-1180, -900, 1685, 20, ('#3f8a5a', '#f4ead2')),
                          (60, -980, 1712, 18, ('#f0c24a', '#d8402f')), (-900, -1180, 1668, 19, ('#2f5f9a', '#f4ead2', '#d8402f')), (-1500, -620, 1735, 20, ('#e0632e', '#2f8f86')), (440, -960, 1670, 17, ('#7a3f8a', '#f4ead2')), (-250, -1300, 1690, 19, ('#2f8f86', '#f0c24a')), (-1450, -1250, 1705, 21, ('#c8322f', '#f4ead2'))):
        la, lo = (float(q) for q in ll(x, y)); g = W.ground(la, lo); d = [(((W.Q[i, 0] - lo * W.KX) ** 2 + (W.Q[i, 1] - la * W.R) ** 2) ** .5, i) for i in range(int(15200 / 2), int(16500 / 2), 5)]; r_, i = min(d); side = W.off(la, lo, i * 2)[1]; items.append({'atM': i * 2, 'side': 'left' if side < 0 else 'right', 'latM': round(r_), 'upM': round(h - g), 'r': r, 'paints': list(c), 'swayM': 9})
    # and a second flock over the other desert, for the last look from the end of the road
    e = np.array(W.xy(*W.at(W.END, 0))); z = W.ele(W.END)
    for brg, far, h, r, c in ((334, 290, -8, 15, ('#d8402f', '#f4ead2')), (322, 460, 16, 17, ('#e8a82e', '#c8452a', '#f4ead2')), (306, 520, 8, 17, ('#2f6fa8', '#f0c24a')), (326, 760, -60, 19, ('#7a3f8a', '#f2b632')), (345, 820, 6, 20, ('#2f8f86', '#f4ead2', '#e0632e')), (299, 900, 40, 20, ('#c8322f', '#f4ead2')), (314, 1150, 30, 22, ('#f0b429', '#2f6f9f'))):
        la, lo = W.ll7(*(e + far * np.array([math.sin(math.radians(brg)), math.cos(math.radians(brg))])))
        r_, side, m = min((r, s, m) for m in range(18000, 26760, 2) for r, s in (W.off(la, lo, m),) if abs(abs(s) - 90) < .4)      # (a balloon is hung square to the road: the nearest metre that has this spot at its side)
        items.append({'atM': m, 'side': 'left' if side < 0 else 'right', 'latM': round(r_), 'upM': round(z + h - W.ground(la, lo)), 'r': r, 'paints': list(c), 'swayM': 9})
    S['balloons'] = {'riseM': [12000, 15000], 'glow': .25, 'list': items}
    # three climbers on the tower by the road
    S['roadKit']['items'].append({'asset': 'climbers', 'atM': 0, **_on_rock()})


def _on_rock():
    """where the climbers hang: on the face of the tower at km 16.13 that looks at the road (rock_kit.py: its middle 21.5 m out; that face, to the south-east, stands twelve metres from it all the way up)"""
    import math
    x, y = W.xy(*W.at(16130, 21.5)); a = math.radians(142); f = (math.sin(a), math.cos(a)); la, lo = W.ll7(x + f[0] * 12.1, y + f[1] * 12.1); return {'ll': [la, lo], 'yaw': round(math.degrees(math.atan2(-f[0], f[1])), 1), 'y': round(W.ele(16130) + 2.4, 2), 'foot': False}
