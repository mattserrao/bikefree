"""Rock: the hoodoos, domes and heaps (rock_kit.py), and the long golden beds of Molino and Bear Canyon beside the road."""
from lemmon import plan, way as W

def bed(a, b, side, hi, seed, **o): return {'fromM': a, 'toM': b, 'side': side, 'color': '#a98556', 'color2': '#cda976', 'maxM': hi, 'minM': 1.5, 'footM': 7.2, 'backM': 9, 'bedM': 1.9, 'jointM': 8.5, 'deepM': 1.3, 'wet': .22, 'phone': .3, 'plain': True, 'wander': .5, 'seed': seed, **o}


def apply(S, api):
    S['sculptedRock'] = {'file': 'models/lemmon/rock.bin.gz', 'nearM': 150, 'farM': 620, 'reachM': 4200, 'phone': {'_wornrock': .3}}
    S['rockCuts'] = [bed(a + 25, b - 25, 'left' if sg < 0 else 'right', hi, 3 + i) for i, (a, b, sg, hi) in enumerate(plan.CUTS)]
    q = plan.FALL; z = W.ele(q['at']); la, lo = W.at(q['at'], q['off'] + 3); S['stepFalls'] = [{'name': 'Bear Canyon', 'at': [la, lo], 'bearing': round((W.head(q['at']) - 90) % 360, 1), 'bedM': 2.1, 'jointM': 7, 'deepM': 1.1, 'seed': 8, 'color': '#8a6c48', 'color2': '#c09a68', 'pool': '#5f7f70', 'foam': .85, 'foamM': 12, 'flood': .7,
        'line': [[-70, z + 30, 2.6, 9, 9, 0], [-24, z + 24.4, 3.2, 22, 22, 3], [-16, z + 23.6, 4.0, 32, 32, 5], [-13.6, z + 12.4, 5.0, 36, 36, 5], [-8, z + 11.6, 5.0, 36, 36, 5], [-5.6, z + .6, 6.2, 36, 36, 4], [3, z - .7, 5.4, 16, 16, 1], [9, z - 1.1, 3.6, 8, 8, 0], [14, z - 1.5, 2.4, 5, 5, 0]],
        'spray': [{'along': -4, 'y': z + 1.2, 'across': 0, 'wide': 12, 'n': 8, 'size': 4.2, 'rise': 6, 'rate': .09, 'thick': .06, 'drift': [3, 2]}, {'along': -11, 'y': z + 12.6, 'across': 0, 'wide': 8, 'n': 5, 'size': 3.0, 'rise': 4, 'rate': .09, 'thick': .05, 'drift': [2, 1]}]}]
