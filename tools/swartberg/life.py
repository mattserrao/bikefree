"""What moves: ostriches that race the rider over the plain, cloud that pours over Die Top; people only where people would stand."""
import math
from . import way as W


def apply(S, api):
    END, FIN = api['END'], api['FIN']; ex, ey = W.pos(W.END)
    S['stampede'] = [{'fromM': 5080, 'toM': 5560, 'side': 'right', 'kind': ['ostrich'], 'count': 22, 'lat': 7.6, 'wideM': 10, 'longM': 26, 'leadM': 7, 'awayM': 120, 'dust': '#c9b18e', 'scale': 1.4, 'stays': True}]
    S['herdSpots'] = [{'atM': m, 'side': s, 'lat': l, 'kind': [k], 'count': n, 'spreadM': d} for m, s, l, k, n, d in ((2940, 'left', 19, 'sheep', 14, 9), (4120, 'left', 26, 'springbok', 9, 16), (5130, 'right', 40, 'sheep', 12, 8), (6860, 'left', 30, 'springbok', 11, 18), (17150, 'left', 28, 'springbok', 8, 14), (19060, 'right', 26, 'springbok', 7, 12))]
    p = lambda b, d: W.ll7(ex + math.sin(math.radians(b)) * d, ey + math.cos(math.radians(b)) * d)
    S['cloudFall'] = [{'path': [p(94, 1500), p(84, 1050), p(72, 780), p(62, 800), p(54, 960), p(48, 1160)], 'widthM': [460, 300], 'count': 230, 'sizeM': [90, 200], 'mps': 9, 'deepM': 46, 'amount': .95, 'keys': [[15600, 0], [16300, 1]]},
                      {'path': [p(252, 1100), p(256, 720), p(262, 470), p(272, 330), p(286, 330)], 'widthM': [360, 180], 'count': 170, 'sizeM': [80, 170], 'mps': 8, 'deepM': 40, 'amount': .9, 'seed': 77, 'keys': [[15600, 0], [16300, 1]]}]
    C = S['raceDay']['crowd']; base = C[-1]; mk = lambda a, b, per, rows, cheer, name, **o: {**base, 'fromM': a, 'toM': b, 'perM': per, 'rows': rows, 'cheer': cheer, 'name': name, **o}
    S['raceDay']['crowd'] = [mk(0, 160, .7, 2, .8, 'Prince Albert'), mk(7186, 7228, .5, 1, .8, 'Grond', barrier=False), mk(15868, 15910, .6, 1, .88, 'Teeberg', barrier=False), mk(18742, 18782, .6, 1, .86, 'Ou Tol', barrier=False), mk(20196, 20232, .7, 1, .94, 'Die Top', barrier=False), mk(FIN - 40, END, 1.2, 2, .97, 'Finish')]
    S['raceDay']['barriers'] = [{'fromM': 0, 'toM': 160}, {'fromM': FIN - 40, 'toM': END}]; S['raceDay'].pop('flammeRouge', None); S['noStartGantryM'] = [9620]; S['noGantryM'] = [8000, 9000, 9620, 10000, FIN - 1000, FIN - 2000]
    S['place'] += [api['put']('za_kraam', 70, 'right', 11.5, clearM=6, unlessBuilt=0), api['put']('za_kraam', 15900, 'left', 13, clearM=5, unlessBuilt=0), api['put']('za_kraam', FIN - 30, 'right', 12.5, clearM=5, unlessBuilt=0)] + [api['put']('za_vlag', m, s, 8.2, unlessBuilt=0) for m, s in ((22, 'left'), (230, 'right'), (FIN - 12, 'right'))]
