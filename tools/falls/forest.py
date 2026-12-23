"""The forest in acts: open candlebarks at the foot, a gully of tree ferns, pale ash, silver ghosts of an old fire, snow gums. The planter's names stay the pack's
(alpineash, redgum, mulga …), which the Classic world draws; the engine grows its own trees for them (js/engine/routes.js, trees)."""
ASH, OPEN, FERN, GHOST, SNOW = ('alpineash0', 'alpineash1', 'alpineash0'), ('redgum0', 'redgum1'), ('ponga20', 'ponga21'), ('mulga0', 'mulga1'), ('snowgum0', 'snowgum1', 'snowgum0')


def loose(a, b, lo, hi, every, sp, gap=.1, **o): return {'fromM': a, 'toM': b, 'lateralM': lo, 'latToM': hi, 'everyM': every, 'species': list(sp), 'gap': gap, **o}


def apply(S, api):
    END = api['END']; V = S['vegetation']; Z = V['zones']
    Z['bands'] = [{'maxM': 470, 'mix': {'redgum': .62, 'ponga2': .20, 'alpineash': .18}}, {'maxM': 660, 'mix': {'ponga2': .44, 'alpineash': .46, 'redgum': .10}}, {'maxM': 1120, 'mix': {'alpineash': .84, 'ponga2': .16}}, {'maxM': 1255, 'mix': {'mulga': .52, 'alpineash': .34, 'snowgum': .14}}, {'mix': {'snowgum': 1}}]
    Z['town'] = {'redgum': .7, 'snowgum': .3}; Z['broadleafMaxM'] = 0; Z['maxSlope'] = .82; Z['sinkM'] = .5; Z['crowns'] = {**Z['crowns'], 'mulga': [2.8, 3], 'alpineash': [4.0, 14], 'snowgum': [3.8, 3]}
    S['treelineM'] = 1690      # above it the High Plains lie open
    V['windows'].update(everyM=900, at=[1350, 8450, 9500, 13550, 18600, 24050, 25650, 26120, 26590, 27060, 27530, 28000, 28470], atLengthM=460, keep=.06)
    S['viewLanes'] = [{'fromM': 900, 'toM': 1500, 'widthM': 30}, {'fromM': 13330, 'toM': 13820, 'widthM': 24}, {'fromM': 25900, 'toM': 28500, 'widthM': 15}, {'fromM': END - 420, 'toM': END, 'widthM': 24}]
    # beside the road: trees the rider passes close by, never in a line
    S['treeRows'] = [loose(60, 1000, 11, 26, 46, OPEN, .2, scale=.62),
                     loose(2050, 8300, 6.2, 15, 15, FERN, .15), loose(2050, 8300, 8.5, 24, 26, ASH, .2),
                     loose(8700, 13200, 6.4, 14, 34, FERN, .3), loose(8700, 13200, 8.5, 22, 22, ASH, .2),
                     loose(14700, 16100, 6.6, 14, 24, FERN, .3), loose(14700, 21300, 7.8, 20, 13, ASH, .12), loose(16100, 21300, 6.6, 14, 60, FERN, .3),
                     loose(21300, 25300, 7.8, 22, 17, GHOST, .15), loose(21300, 25300, 9, 24, 60, ASH, .2),
                     loose(25300, 25900, 7, 18, 15, SNOW, .2, scale=.9), loose(25900, 28600, 7.2, 26, 27, SNOW, .3, scale=.85), loose(28600, END - 120, 11, 26, 40, SNOW, .35, scale=.8)]
