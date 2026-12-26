"""The stack of hairpins: a coped wall of red stone under every leg, so that from below and from above the whole zigzag reads as one sight; the café and its terrace over it, the finish that looks back down."""
from . import plan as P, way as W


def apply(S, api):
    END, FIN = api['END'], api['FIN']; R = api['R']; items = S['roadKit']['items']; it = lambda a, m, s, lat, **o: items.append({'asset': a, 'atM': round(float(m), 1), 'side': s, 'lat': round(float(lat), 1), **o})
    A, B = 27380, 29040; wall = {'color': '#b06c4c', 'cope': '#e0b08a', 'offM': 4.5, 'parapetM': .7, 'leanM': .3, 'maxM': 13, 'pierM': 0, 'minDropM': 1.0, 'verge': '#a5714f', 'nearM': 4.0}
    S['terraceWalls'] = [{'fromM': A, 'toM': 28080, 'side': 'left', **wall}, {'fromM': 28080, 'toM': B, 'side': 'left', **wall}, {'fromM': 28080, 'toM': B, 'side': 'right', **wall}]
    marks = [A, *P.TIPS, B]; S['groundMesh'].update(easeM=[5.2, 24], terraces=[[a + (8 if a != A else 0), b - (8 if b != B else 0)] for a, b in zip(marks, marks[1:]) if b - a > 30])
    S['hairpinWalls'] = {**S['hairpinWalls'], 'skip': [[27300, 29100]]}; S['mountainRoad']['chevrons'] = {'fromM': 1500, 'chevronDeg': 95}
    S['noGantryM'] = [28100, FIN - 1000, FIN - 2000]
    # ---- the café and its terrace beside the last bend, over the drop
    it('cafe', FIN + 34, 'left', 15, foot=False)
    S['finishView'] = {**S['finishView'], 'coastM': 26, 'bearingDeg': 207, 'side': 'left', 'pushM': 84, 'liftM': 27, 'pitchDeg': -25, 'arcM': 8, 'arcUpM': 4, 'clearM': 60}
    S['preview'] = {'positionM': 27150, 'camera': 'chase'}
