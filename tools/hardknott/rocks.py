"""[hardknott, second round, 28 Dec 2026] What steep.py's land needs in the scene: the sculpted crags, the coped walls that hold up every leg of the hairpins, the paint on the fells, becks in beds of their own, the shower that crosses the valley."""
import json, os
from . import steep, way

KERBS = ((10620, 10900, 'left'), (11080, 11432, 'left'), (11388, 11432, 'right'), (11470, 11760, 'left'), (11900, 12080, 'left'), (12600, 12860, 'right'), (13080, 13260, 'right'), (15470, 15748, 'right'), (19700, 19900, 'left'))      # over the passes: a low wall on the falling side


def apply(S, api):
    S['sculptedRock'] = {'file': 'models/hardknott/rock.bin.gz', 'nearM': 230, 'farM': 800, 'reachM': 2600, 'phone': {'_vrachos': .35}}
    S['landPaint'] = {'file': 'textures/land/hardknott.webp', 'box': json.load(open(os.path.join(way.ROOT, 'tools/hardknott/paint.json'))), 'nearM': 4.6}
    # every leg stands on a wall of pale stone with a coping: from the valley the ladder is read by them
    wall = {'color': '#7c817c', 'cope': '#a6a89d', 'offM': 4.0, 'parapetM': .55, 'thickM': .5, 'leanM': .16, 'maxM': 7, 'pierM': 0, 'minDropM': .7, 'verge': '#5f6230', 'earth': True, 'turf': True, 'dry': True, 'stones': ['#6d726f', '#858982', '#5d6362', '#94968b'], 'coursesM': .36, 'nearM': 4.2, 'closeM': 16, 'edgeM': 1.6}
    L, T = steep.LEGS, set(steep.TIPS); S['terraceWalls'] = [{'fromM': a - (4 if a in T else 0), 'toM': b + (4 if b in T else 0), 'side': 'left' if sd < 0 else 'right', **wall} for a, b, sd in L]
    S['terraceWalls'] += [{'fromM': a, 'toM': b, 'side': sd, **wall, 'parapetM': .5, 'maxM': 3.5, 'minDropM': .15} for a, b, sd in KERBS]
    S['groundMesh'] = {**S['groundMesh'], 'fineCells': 48, 'easeM': [4.4, 13], 'abreast': True, 'terraces': [[a + 7, b - 7] for a, b, _ in L], 'wallFeet': True}
    S['hairpinWalls'] = {'minDropM': 1.2, 'parapetM': .10, 'color': '#878d8d', 'courses': True, 'skip': [[0, 24200]]}
    for q in S['streams']:
        q.update(cutM={'River Duddon': 1.0, 'Wrynose Beck': .8, 'Brathay Head': .8}.get(q['name'].rsplit(' ', 1)[0] if q['name'][-2] == ' ' else q['name'], .9), bedM=.35)
        if q['name'].startswith(('River Duddon', 'Wrynose', 'Brathay Head')): q.update(color='#2f3a36', cutM=.95, bedM=.2, belowRoadM=.9)
    # the shower: over the head of the valley when the rider comes over Wrynose, across in front of him, behind the Hardknott while he looks up at the hairpins with the sun at his back; gone over the Scafells before he is down
    a, b = way.latlon(-7200, 4200), way.latlon(-8200, -900); S['farStorm'] = {'from': list(a), 'to': list(b), 'keys': [[11900, 0], [12700, .9], [14200, 1], [16900, 1], [18000, .55], [18900, 0]], 'groundM': 240, 'baseM': 760, 'topM': 3000, 'wideM': 7600, 'bow': .62, 'shadeM': 1500}
    S['qcAccept'] = [{'check': c, 'fromM': p, 'toM': q, 'why': 'the hairpins stand on walls four metres from the middle of the road (scene "terraceWalls"): the land drops straight behind them; looked at from the ride and from above, 28 Dec 2026'} for p, q in ((16580, 17460), (18200, 18980)) for c in ('road-floating', 'verge-step', 'mesh-coarse')]
