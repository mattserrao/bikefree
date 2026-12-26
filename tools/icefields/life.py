"""Who is there: elk in the meadow, a grizzly and her cubs above it, a moose in the pond, bighorn on the high road; people where there is something to see."""
from icefields import way as W
from icefields.places import BAY_B, BAY_C, BAY_H, LODGE

HELEN_AT = 11120
LOOK = {'jackets': .55, 'skirts': 0, 'sleeves': .8, 'hoodies': .4, 'beanies': .3, 'caps': .3, 'shorts': .05, 'packs': .4, 'shirts': ['#c8322f', '#e0a03a', '#2f6f9f', '#3f8a5a', '#e8e2d2', '#d8652a', '#7a4f9a'], 'pants': ['#3f5878', '#8a7a5a', '#7a6248', '#4a5a4a', '#5a5a60']}
def folk(m, s, lat, n, pose='photo', along=8, **o): return {'atM': m, 'side': s, 'lat': lat, 'alongM': along, 'count': n, 'pose': pose, 'look': LOOK, **o}
def herd(m, s, lat, kind, n, spread, **o): return {'atM': m, 'side': s, 'lat': lat, 'kind': kind, 'count': n, 'spreadM': spread, 'walk': .15, **o}


def apply(S, api):
    END = W.END; out = dict(face='away')
    S['roadsidePeople'] = [folk(330, 'right', [20.2, 22.6], 16, 'talk', 14, face='road', kids=.2, roadYM=-.55), folk(5748, 'right', [13, 17], 5, 'talk', 5, face='around'), folk(HELEN_AT, 'right', [10.5, 14], 5, along=6, **out), folk(180, 'left', [13, 17], 6, 'talk', 9, face='around'), folk(1776, 'left', [8.4, 11], 4, along=7, **out), folk(1700, 'right', [9, 13], 4, 'talk', 4, face='around'), folk(BAY_H + 2, 'left', [9.5, 12.6], 9, along=17, **out), folk(BAY_C + 2, 'left', [9.5, 12.6], 8, along=15, **out), folk(BAY_B, 'left', [9.5, 12.6], 11, along=20, **out),
                           folk(12330, 'right', [8, 9.6], 6, along=9, face='road'), folk(LODGE + 2, 'left', [13, 19], 14, 'talk', 24, face='around', kids=.2), folk(18752, 'left', [11, 17], 9, along=16, **out), folk(21420, 'left', [7.4, 8.8], 3, 'talk', 4, face='around'), folk(END - 27, 'left', [13.2, 17.2], 12, along=6.8, roadYM=.25, **out)]
    S['herdSpots'] = [herd(12420, 'left', 19, 'elkBull', 1, 3, scale=1.45), herd(12500, 'left', 27, ['elkCow', 'elkCalf'], 14, 22, scale=1.35), herd(12330, 'left', 38, ['elkCow', 'elkCow'], 8, 17, scale=1.35), herd(11960, 'left', 20, 'elkBull', 1, 2, scale=1.4), herd(12960, 'left', 47, ['moose', 'mooseCalf'], 2, 5, scale=1.25), herd(12700, 'right', 30, 'grizzly', 1, 2, scale=1.45), herd(12712, 'right', 34, 'grizzlyCub', 2, 4, scale=1.4),
                      herd(8560, 'left', 40, ['elkCow', 'elkCalf'], 4, 9, scale=1.15), herd(21440, 'right', 10.5, 'dallRam', 5, 7, scale=1.2), herd(21520, 'left', 13, 'dallRam', 3, 5, scale=1.2), herd(5716, 'right', 19, ['ponyBay', 'ponyChestnut'], 5, 7, scale=1.1), herd(6180, 'right', 15, ['elkCow', 'elkCalf'], 3, 6, scale=1.15), herd(10080, 'left', 24, 'moose', 1, 2, scale=1.25), herd(20990, 'right', 17, ['caribouBull', 'caribouCow'], 6, 9, scale=1.15)]
    S['groundFlocks'] = [{'atM': 8380, 'side': 'left', 'lat': 24, 'count': 26, 'spreadM': 11, 'riseM': 26, 'span': .62, 'body': '#5d5348', 'back': '#4a4038', 'wing': '#8a7d6c'}, {'atM': 20320, 'side': 'right', 'lat': 15, 'count': 14, 'spreadM': 7, 'riseM': 14, 'span': .55, 'body': '#d8d0c0', 'back': '#a08a6c', 'wing': '#f1ede4'}]
    S['life'] = {'kit': 'wildlife', 'name': 'Alberta', 'ravens': 5, 'eagles': 3, 'ducks': [{'atM': 2060, 'count': 7}, {'atM': 13010, 'count': 5}, {'atM': 16500, 'count': 7}, {'atM': 18420, 'count': 6}, {'atM': 20560, 'count': 6}]}
