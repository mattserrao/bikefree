"""The forest in acts: open candlebarks at the foot, a gully of tree ferns, pale ash, silver ghosts of an old fire, snow gums. The planter's names stay the pack's
(alpineash, redgum, mulga …), which the Classic world draws; the engine grows its own trees for them (js/engine/routes.js, trees)."""
ASH, OPEN, FERN, GHOST, SNOW = ('alpineash0', 'alpineash1', 'alpineash0'), ('redgum0', 'redgum1'), ('ponga20', 'ponga21'), ('mulga0', 'mulga1'), ('snowgum0', 'snowgum1', 'snowgum0')


def loose(a, b, lo, hi, every, sp, gap=.1, **o): return {'fromM': a, 'toM': b, 'lateralM': lo, 'latToM': hi, 'everyM': every, 'species': list(sp), 'gap': gap, **o}


def apply(S, api):
    END = api['END']; V = S['vegetation']; Z = V['zones']
    Z['bands'] = [{'maxM': 470, 'mix': {'redgum': .62, 'ponga2': .20, 'alpineash': .18}}, {'maxM': 660, 'mix': {'ponga2': .44, 'alpineash': .46, 'redgum': .10}}, {'maxM': 1045, 'mix': {'alpineash': .84, 'ponga2': .16}}, {'maxM': 1255, 'mix': {'mulga': .52, 'alpineash': .34, 'snowgum': .14}}, {'mix': {'snowgum': 1}}]
    Z['town'] = {'redgum': .7, 'snowgum': .3}; Z['broadleafMaxM'] = 0; Z['maxSlope'] = .74; Z['sinkM'] = .5; Z['crowns'] = {**Z['crowns'], 'mulga': [2.8, 3], 'alpineash': [4.0, 14], 'snowgum': [3.8, 3]}
    S['treeTileM'] = 1000      # (few, large tiles: the rows run the whole way)
    S['treelineM'] = 1690      # above it the High Plains lie open
    V['windows'].update(everyM=900, at=[1350, 8450, 9500, 10640, 13550, 18600, 23950, 24200, 25650, 26120, 26590, 27060, 27530, 28000, 28470], atLengthM=460, keep=.06)
    S['viewLanes'] = [{'fromM': 900, 'toM': 1500, 'widthM': 30}, {'fromM': 6100, 'toM': 6310, 'widthM': 20}, {'fromM': 8280, 'toM': 8680, 'widthM': 30}, {'fromM': 10480, 'toM': 10800, 'widthM': 24}, {'fromM': 13380, 'toM': 14080, 'widthM': 30}, {'fromM': 18430, 'toM': 18630, 'widthM': 17}, {'fromM': 23820, 'toM': 24330, 'widthM': 34}, {'fromM': 25900, 'toM': 28500, 'widthM': 15}, {'fromM': 26850, 'toM': 27150, 'widthM': 40}, {'fromM': END - 420, 'toM': END, 'widthM': 24}]
    # beside the road: trees the rider passes close by, never in a line
    S['treeRows'] = [loose(60, 1000, 11, 26, 46, OPEN, .2, scale=.62),
                     loose(2050, 5900, 7.7, 16, 13, FERN, .15), loose(2050, 5900, 8.5, 24, 28, ASH, .2),            # the fern gully
                     loose(6450, 8250, 7.4, 17, 9, ('alpineash1',), .15), loose(6450, 8250, 9, 24, 40, ASH, .2),       # young ash, close as a fence
                     loose(8800, 10450, 8.5, 26, 30, OPEN, .2, scale=.8),                                            # the gorge: rock and open gums
                     loose(10850, 13200, 7.7, 15, 16, FERN, .25), loose(10850, 13200, 8.5, 22, 20, ASH, .2),
                     loose(14800, 16100, 7.7, 15, 24, FERN, .3), loose(14800, 18420, 7.8, 20, 13, ASH, .12), loose(18640, 20900, 7.8, 20, 13, ASH, .12), loose(16100, 18420, 7.7, 15, 55, FERN, .3), loose(18640, 20900, 7.7, 15, 55, FERN, .3),
                     loose(20900, 25300, 7.8, 22, 17, GHOST, .15), loose(20900, 25300, 9, 24, 60, ASH, .2),
                     loose(25300, 25900, 7, 18, 15, SNOW, .2, scale=.9), loose(25900, 26800, 7.2, 26, 27, SNOW, .3, scale=.85), loose(27200, 28600, 7.2, 26, 27, SNOW, .3, scale=.85), loose(28600, END - 120, 11, 26, 40, SNOW, .35, scale=.8)]
    # the Classic world (phones) draws the pack's own ash with half its bole dark: every other one there is a paler gum
    S['suite']['trees'] = {**S['suite']['trees'], 'alpineash1': 'eucalipto'}
