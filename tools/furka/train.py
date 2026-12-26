"""The steam railway over the Furka: it comes out of a short tunnel under the first bends, keeps the rider company up the high valley towards the ice, and draws in at its halt at Muttbach, where the bends begin."""
from . import way
from .things import beside, item, people, stand

LINE = 21.5


def apply(S, api):
    S['linesideTrain'] = {'fromM': 8618, 'toM': 10912, 'side': 'left', 'lat': LINE, 'inM': 1, 'inLat': LINE, 'outM': 1, 'outLat': LINE, 'gaugeM': 1.1, 'setOutM': 8640, 'standM': 8716, 'leaveM': 10560, 'leadM': 58, 'maxMps': 17, 'cars': [['fu_loco', 9.6], ['fu_tender', 4.9], ['fu_coach', 11.4], ['fu_coach', 11.4], ['fu_coach', 11.4]], 'chimney': [0, 4.35, -3.55], 'rods': ['fu_rods', .24, .54], 'smoke': '#eef0f0', 'slope': '#5d6434', 'bed': '#8b867b', 'sleeper': '#54422f', 'rail': '#a8a49c'}
    x, y = way.xy(8615, -LINE); stand(S, 'fu_portal', x, y, way.head(8620), way.h(8620) - 2.75, clearM=8)
    x, y = way.xy(10862, -LINE - 4.6); stand(S, 'fu_halt', x, y, way.head(10862) + 90, way.h(10862) - .75, clearM=16); people(S, (10858, 'left', [24.6, 26.4], 16, 7, 'talk', 'around'), (10842, 'left', [7, 9], 8, 4, 'cheer', 'road')); beside(S, 'gk_alm', 10905, -30, 0, -.5)
