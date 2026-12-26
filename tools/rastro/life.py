"""Animals of the place, the race, the boards, open lines of sight."""
import math
from . import plan as P, way as W
from .base import adder, sg


def apply(S, api):
    it = adder(S); END, FIN = api['END'], api['FIN']; S['life'].update(birds={'low': 'gallinazo', 'high': 'gallinazo'}, eagles=0, ravens=3)
    for j, (m, sd) in enumerate(((13648, 'right'), (15262, 'right'), (17106, 'left'))): (it('toco', m, sd, 6.6, foot=False, rot=0), it('tucano', m, sd, 6.1, up=1.52, foot=False))
    for m in (16962, 20235):      # coatis along the parapet
        sd = 'left' if W.uphill(m, 12) == 'right' else 'right'; [it(f'quati{j % 2}', m + 1.5 * j, sd, 4.55, up=0, y=round(W.ele(m + 1.5 * j) + .74, 2), face='along', rot=(-20, 160, 10, -60)[j], foot=False) for j in range(4)]
    S['noHerds'] = True; R = S['raceDay']; C = R['crowd'][0]; mk = lambda a, b, per, rows, cheer, name, **o: {**C, 'fromM': a, 'toM': b, 'perM': per, 'rows': rows, 'cheer': cheer, 'name': name, **o}
    R.update(crowd=[mk(4, 116, .9, 2, .9, 'Lauro Müller'), mk(16246, 16322, .8, 1, .92, 'Pé da Serra', barrier=False), mk(FIN - 92, END - 14, 1.2, 1, .98, 'Mirante da Serra')], barriers=[{'fromM': 0, 'toM': 120}, {'fromM': FIN - 94, 'toM': END - 12}], finishM=FIN, kom=[{'atM': 16300, 'title': 'Pé da Serra'}], startM=30, kmToGo=[10, 5], flammeRouge=False, helicopter=False, paint=[{'fromM': 0, 'toM': 200, 'perKm': 28, 'words': .85}, {'fromM': 16200, 'toM': 16330, 'perKm': 28, 'words': .85}])
    S['noGantryM'] = [FIN - 1000, FIN - 2000]; S['verge']['markers']['climbs'] = [{'name': 'Serra do Rio do Rastro', 'fromM': 16300, 'toM': FIN}]
    S['boards'] = [b for b in S['boards'] if b['atM'] < 200 or 15000 < b['atM'] < 17000] + [{'atM': 4950, 'kind': 'town', 'style': None, 'title': 'Guatá', 'lines': []}, {'atM': END - 118, 'kind': 'col', 'style': None, 'title': 'Mirante da Serra', 'alt': 1420, 'lines': [], 'side': 'right'}]
    for b in S['boards']: b['front'] = True
    # ---- trees by height; none of the highland's in the valley, none in the lines of sight (cover.py)
    V = S['vegetation']; Z = V['zones']; foot = {'guamo': .3, 'roble': .22, 'mango': .16, 'yarumo': .14, 'platano': .1, 'encenillo': .08}; wet = {'roble': .3, 'guamo': .24, 'sarro': .2, 'yarumo': .12, 'encenillo': .14}; high = {'encenillo': .54, 'roble': .37, 'guayacan': .09}; top = {'araucaria': .9, 'encenillo': .1}
    Z.update(bands=[{'maxM': 520, 'mix': foot}, {'maxM': 1080, 'mix': wet}, {'maxM': 1330, 'mix': high}, {'mix': top}], town={'mango': .4, 'guamo': .6}); Z['broadleaf'] = wet; V['forestDensity'] = .9; V.pop('windows', None); S['treeTileM'] = 640
    S['viewLanes'] = [{'fromM': 17150, 'toM': 17330, 'widthM': 40}, {'fromM': 17640, 'toM': 17960, 'widthM': 46}, {'fromM': P.STACK[0], 'toM': P.STACK[1], 'widthM': 17}, {'fromM': 23380, 'toM': END, 'widthM': 60}] + [{'lat': W.at(P.FALL + a, -b)[0], 'lon': W.at(P.FALL + a, -b)[1], 'widthM': w} for a, b, w in ((0, 14, 34), (-14, 20, 26), (14, 20, 26), (0, 30, 30), (-34, 9, 16), (32, 10, 14), (-34, 26, 24), (-52, 18, 26), (-74, 14, 20))] + [{'lat': W.at(m, -l)[0], 'lon': W.at(m, -l)[1], 'widthM': w} for m, l, w in ((670, 12, 26), (700, 14, 30), (735, 16, 26), (700, 30, 26))]
    ex, ey = W.pos(END); hd = math.radians(W.head(END - 6)); S['viewLanes'] += [{'lat': la, 'lon': lo, 'widthM': 36} for la, lo in (W.ll(ex + f * math.sin(hd), ey + f * math.cos(hd)) for f in (6, 20))]      # (nor up through the terrace)
    S['preview'] = {'positionM': 17790, 'camera': 'chase'}; S['placeReachM'] = {**S.get('placeReachM', {}), 'bz_placa': 400}
