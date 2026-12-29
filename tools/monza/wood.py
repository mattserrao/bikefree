"""Rows of trees near the road, each stretch its own kind, and what the wind does with their leaves. Metres of the plan. [monza, 28 Dec 2026]"""
import numpy as np
from shapely.geometry import Point
from . import plan, way as W
T = W.m
def row(a, b, lat, every, kinds, sides='both', to=None, gap=.1, scale=1.0): return {'fromM': T(a), 'toM': T(b), 'lateralM': lat, **({'latToM': to} if to else {}), 'everyM': every, 'species': kinds, 'gap': gap, 'sides': sides, 'scale': scale}
def apply(S, api):
    S['treeRows'] = [
        row(6080, 7180, 15, 36, ['ginkgo0'], 'right', 23), row(8300, 9280, 15, 36, ['ginkgo0'], 'right', 23),      # (birches on the lawn inside the bankings, thin enough to see the wall through)
        # (where the wood closes over the road: big trees right at its edge, their crowns meeting over it)
        row(600, 850, 7.6, 17, ['redoak0', 'plane0', 'redoak1'], 'both', 10, scale=1.08), row(1460, 1640, 7.4, 19, ['redoak1', 'plane1'], 'left', 9, scale=1.1), row(1790, 2080, 7.4, 17, ['redoak0', 'redoak1', 'plane0'], 'both', 9.5, scale=1.1), row(3290, 3540, 7.4, 15, ['plane0', 'elm0', 'plane1'], 'both', 9.6, scale=1.08), row(7250, 7490, 7.4, 17, ['plane1', 'redoak0'], 'both', 9.6, scale=1.08), row(7990, 8180, 7.4, 16, ['redoak1', 'pinoak0', 'redoak0'], 'both', 9.4, scale=1.08),
        row(860, 1430, 9.6, 15, ['plane0', 'plane1'], 'right', 14), row(870, 1010, 11, 16, ['plane1', 'plane0'], 'left', 16), row(1290, 1450, 16, 15, ['plane0', 'plane1'], 'left', 24),
        row(1450, 1650, 9.4, 13, ['redoak0', 'pinoak0', 'redoak1'], 'both', 14), row(1760, 2090, 9.4, 13, ['redoak1', 'redoak0', 'pinoak0'], 'both', 15), row(1650, 1760, 10, 14, ['redoak0'], 'left', 14),
        row(2100, 2340, 10, 12, ['sugar0', 'sugar1'], 'right', 16), row(2430, 2600, 11, 12, ['sugar0', 'sugar1'], 'right', 17), row(2200, 2440, 11, 13, ['sugar1', 'sugar0'], 'left', 16),
        row(2640, 3110, 8.8, 9, ['ginkgo0'], 'both', 16, .16), row(3330, 3560, 9.4, 12, ['elm0', 'elm1'], 'both', 14), row(3600, 3780, 11, 13, ['elm1', 'elm0'], 'left', 17),
        row(3800, 4140, 10.6, 8.5, ['bald0'], 'both', None, .04), row(4350, 4690, 10.6, 8.5, ['bald0'], 'right', None, .04), row(4540, 4700, 11, 15, ['redoak1'], 'left', 18),
        row(5110, 5300, 11, 16, ['redoak0', 'plane1'], 'right', 18), row(7240, 7540, 9.4, 14, ['plane0', 'plane1'], 'both', 12), row(7750, 7900, 9.2, 10, ['ginkgo0', 'pinoak0'], 'both', 14), row(7980, 8180, 9.4, 11, ['pinoak0', 'pinoak1'], 'both', 13)]
    S['leafWaves'] = [{'fromM': T(900), 'toM': T(1400), 'count': 3600, 'colors': ['#c98a34', '#a86a2c', '#d8a843', '#8f6a30', '#b8902c'], 'mps': 5.5}, {'fromM': T(7760), 'toM': T(8180), 'count': 3000, 'colors': ['#d8b04a', '#c98a34', '#a86a2c'], 'mps': 6}]
    S['petals'] = {'zones': [{'fromM': T(860), 'toM': T(5250), 'k': .32}, {'fromM': T(6050), 'toM': T(9300), 'k': .26}], 'colors': ['#c98a34', '#a86a2c', '#d8a843', '#8f6a30'], 'count': 200}
    S['sunBeams'] = {'zones': [[T(1460), T(2090), .42], [T(2620), T(3080), .40]], 'everyM': 7, 'acrossM': 30, 'highM': 30, 'wideM': [.6, 1.9], 'k': 1}
