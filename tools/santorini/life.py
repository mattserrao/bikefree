"""People, boats, animals, small finds, the camera's turns, the race and the finish."""
from . import way as W
from .houses import SIZE


def ahead(m, right, up=None): la, lo = W.at(m, right); return la, lo


def apply(S, api):
    I = api['item']; END = api['END']; R = S['raceDay']
    crowd = lambda a, b, per, rows, name: {'fromM': a, 'toM': b, 'perM': per, 'rows': rows, 'flags': .1, 'orange': .1, 'cheer': .8, 'name': name}
    R['crowd'] = [crowd(8, 140, .4, 2, 'Athinios'), crowd(4062, 4260, .5, 2, 'The rim'), crowd(8450, 8590, .45, 2, 'Fira'), crowd(10930, 11090, .45, 2, 'Imerovigli'), {**crowd(19360, 19470, 1.1, 3, 'Oia'), 'sides': 'left'}, {**crowd(19470, 19620, 1.3, 3, 'Finish'), 'sides': 'left'}]
    R['barriers'] = [{'fromM': 19355, 'toM': 19620, 'sides': 'left'}]; R['paint'] = [q for q in R['paint'] if q['toM'] < 18600]
    P = S.setdefault('roadsidePeople', [])
    def people(m, side, lat, n, pose='mixed', along=8, **o): P.append({'atM': m, 'side': side, 'lat': lat, 'alongM': along, 'count': n, 'pose': pose, **o})
    for m in [3660, 3740, *range(7600, 11640, 62)]: people(m, 'right', 5.6, 3, 'talk' if m % 3 else 'mixed', 9, roadYM=.19)
    for k, m in enumerate(range(7440, 11700, 104)): people(m, 'left', 4.6, 3, 'mixed', 8, face='away' if k % 2 else 'road', roadYM=.19)
    for m in range(18690, 19300, 52): people(m, 'left' if m % 4 else 'right', 4.1, 3, 'cheer', 9)
    for m, sd, lat, n, pose in ((44, 'right', 9, 4, 'talk'), (4600, 'right', 11, 4, 'talk'), (6420, 'right', 11, 4, 'talk'), (12222, 'left', 6.6, 3, 'mixed'), (14400, 'left', 6.6, 2, 'mixed'), (16210, 'left', 8.2, 5, 'talk'), (16700, 'right', 5.6, 2, 'talk'), (15800, 'left', 5.6, 2, 'talk'), (17100, 'left', 5.6, 3, 'cheer'), (17840, 'right', 6.0, 3, 'cheer')): people(m, sd, lat, n, pose)
    for m, lat in ((6660, 13), (6680, 15), (6120, 14), (17620, -14)): people(m, 'right' if lat > 0 else 'left', abs(lat), 3, 'mixed', 14, face='around', note='the harvest')
    for m, lat, n, pose in ((5466, 19, 2, 'talk'), (5512, 19.5, 3, 'mixed'), (5601, 17, 4, 'photo'), (5655, 19.5, 2, 'sit'), (5712, 12.5, 4, 'photo'), (5745, 12.5, 3, 'talk'), (5822, 19.5, 2, 'mixed'), (5890, 12, 3, 'talk'), (5975, 19.5, 3, 'mixed')): people(m, 'right', lat, n, pose, 5, roadYM=-2.25, note='the dig')
    I('train', 6640, 13.5, face='along', dy=.0)
    # ---- small finds, each against a light background
    I('octo', 96, 6.4, y=.05, yaw=30); I('cat', 7705, -5.0, y=1.04, face='road', scale=1.25); I('wed', 10984, -4.6, y=.08, face='back', yaw=25, scale=1.05); I('train', 14330, -8.2, face='back', y=-.15); I('cat', 16244, 5.6, y=1.0, face='road', scale=1.25); I('train', 1390, -7.2 if False else 7.4, face='back', dy=0)
    I('arch', 18668, 0, y=0, face='back'); I('arch2', 18846, 0, y=0, face='back'); I('arch', 19112, 0, y=0, face='back')
    # ---- boats: working sails under the bare rim, the evening's fleet off Oia, ferries out on the caldera
    def at(m, r): la, lo = W.at(m, r); return [round(la, 6), round(lo, 6)]
    S['life']['movers'] = [{'kind': 'boats', 'kit': 'mv_sailboat', 'label': 'sails on the caldera', 'center': {'atM': 7200, 'side': -1, 'lateralM': 900}, 'count': 4, 'r': [150, 500], 'when': 'day'}, {'kind': 'boats', 'kit': 'mv_sailboat', 'label': 'sails under the rim', 'center': {'atM': 12200, 'side': -1, 'lateralM': 800}, 'count': 4, 'r': [120, 420], 'when': 'day'}]
    S['life'].update(eagles=0, ravens=2)
    for m, r, t, k in ((1700, -560, 30, 1.4), (5700, -520, 60, 1.6), (7000, -640, 150, 1.6), (9100, -520, 100, 1.6), (11900, -420, 20, 1.8), (12350, -520, 340, 1.8), (12700, -640, 10, 1.8), (14450, -460, 60, 1.7), (17900, -430, 100, 1.7), (18500, -520, 80, 1.7)): I('ketch', m, r, y=-W.ele(m), face='along', yaw=t, scale=k, foot=False)
    import math
    from .ground import E_, ll
    for b, d, t, k in ((262, 640, 200, 1.9), (268, 980, 20, 2.0), (274, 760, 160, 1.9), (283, 900, 340, 2.0), (290, 620, 210, 1.8), (277, 1500, 30, 2.2), (255, 1200, 190, 2.0)): la, lo = ll(E_[0] + math.sin(math.radians(b)) * d, E_[1] + math.cos(math.radians(b)) * d); I('ketch', 19560, 0, at=(la, lo), head=t, yy=0, scale=k, foot=False)
    la, lo = at(3000, -1500); I('stern', 3000, 0, at=(la, lo), head=200, yy=0, foot=False); la, lo = at(9000, -1900); I('stern', 9000, 0, at=(la, lo), head=30, yy=0, foot=False)
    # the older kit's cars and a boat or two (an empty list of placed models would hide people, rock walls and boats: a shared fault)
    from france_scenes import pinned as pin
    car = lambda a, m, r, t: {**pin(a, *(round(v, 6) for v in W.at(m, r)), t), 'yAbs': round(W.ele(m) + .03, 2)} if False else pin(a, *(round(v, 6) for v in W.at(m, r)), round(t))
    S['place'] = [pin('gr_kaiki', *(round(v, 6) for v in W.at(m, r)), t, yAbs=-.35) for m, r, t in ((214, -15, 60), (236, -19, 85))] + [car(a, m, r, W.head(m)) for a, m, r in (('gr_amaxi', 4300, 7.6), ('gr_agrotiko', 4570, 8.2), ('gr_amaxib', 6390, 8.2), ('gr_agrotiko', 16166, -7.4), ('gr_amaxi', 17720, 7.4))]
    # ---- the finish: the camera stays behind the rider and looks into the sunset between the mills
    S['finishView'].update(bearingDeg=276, side='left', pushM=-9, liftM=9, pitchDeg=4.5, arcM=6, arcUpM=3); S['finishView'].pop('viewDeg', None); S['finishView'].pop('clear', None); S['finishView']['holdS'] = 13; S['finishView']['summaryDelayS'] = 21
    S['company'] = 5
    from region_kit import sight
    S['sights'] = [sight('Oia’s windmills', 36.4626, 25.3752, topM=150, wideM=120), sight('Skaros rock', *W.at(11190, -235), topM=318, wideM=60), sight('Fira’s great church', *W.at(8560, -46), topM=232, wideM=30)]
    for q in S['boards']: q['front'] = True
    S['boards'] = [q for q in S['boards'] if not (q['atM'] > 18600)]
