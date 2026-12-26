"""The scene's groundwork: which files it reads, its ground, water, towers, the cave, the light of an early golden morning. Metres of the plan become the ride's own with way.m()."""
from . import layout, plan, surface, towers, way as W
m = W.m


def apply(S, api):
    END = api['END']; S['terrainBuild'] = {'note': 'built by tools/ninhbinh/land.py'}; S['places'] = {'buildingsM': 60, 'liftsM': 0, 'powerM': 0, 'landcoverCellM': 20, 'trimM': 5.4}; S.pop('osm', None); S.pop('relief', None); S['shoreCellM'] = 5
    S['palette'].update(water='#4f7468', shallowWater='#7f9a86', grass='#6c8a3a', meadow='#87a048', rock='#96948a', cliff='#9c998e'); S['landPaint'] = {'file': 'textures/land/ninhbinh.webp', 'box': surface.BOX, 'plots': True}
    S['groundMesh'] = {**S.get('groundMesh', {}), 'fineCells': 32, 'easeM': [6, 12]}; S['homes'].update(villages=[], place=[], fields=[], map=False); S['place'] = []; S['rocks'] = {**S['rocks'], 'crags': 0, 'amount': .3}; S['noHerds'] = True; S['poles'] = {'side': 'left', 'spacingM': 44, 'lateralM': 6.4, 'gaps': [[0, END]]}; S['streetFurniture'] = False
    S['karstTowers'] = {'footY': plan.WATER, 'list': [[*W.place(t['x'], t['y']), t['h'], t['w'], *((t.get('turn'), t.get('wood', 1), t['kind']) if 'kind' in t else ())] for t in towers.LIST] + [[*W.place(t['x'], t['y']), t['h'], t['w'], t.get('turn'), t['wood'], t['kind'], True] for t in towers.RIDGE_ROCK], 'massif': {'fromM': m(plan.CAVE[0]), 'toM': m(plan.CAVE[1]), 'halfM': 150, 'highM': 128, 'seed': 5}}
    S['karstTowers']['list'] += under_feet(api)
    a, b = (m(v) for v in plan.CAVE); L = b - a
    S['riverCave'] = {'fromM': a, 'toM': b, 'side': 'left', 'waterY': plan.WATER, 'leadM': 95, 'seed': 3, 'halls': [[round(a + L * .36, 1), 9, 13, 62, ['#ff6a44', '#ffa060', '#ffc878', '#f0604a', '#ffdca8']], [round(a + L * .74, 1), 5, 8, 46, ['#ffe9c8', '#ffd9a0', '#fff2dc', '#bfe6d2']]],
                      'boats': [{'atM': round(a + L * k, 1), 'lat': -lat, 'mps': v} for k, lat, v in ((.04, 12, 1.1), (.13, 9.6, -1.0), (.24, 15, 1.2), (.33, 10.2, 1.0), (.40, 18, -1.1), (.52, 11.5, 1.15), (.63, 15.5, -1.0), (.74, 10, 1.1), (.85, 13.5, -1.1), (.95, 10.8, 1.0))]}
    S['weather'] = {'presets': ['clear', 'clouds', 'rain'], 'labels': {'clear': 'Gold on the water', 'clouds': 'Grey over the towers', 'rain': 'Rain on the rice'}}; S['timeOfDay'] = 'morning'; S['lighting'] = {'baked': 'morning', 'sun': {'elev': 14, 'az': 80}, 'windowM': 6000, 'tune': {**S['lighting']['tune'], 'top': '#5486bd', 'horizon': '#f3dcb4', 'sun': '#ffd9a0', 'sunI': 1.5}}
    S['atmosphere'].update(fogNearM=1500, fogFarM=22000, haze=.42); S['road']['zones'] = [{'fromM': 0, 'toM': END, 'surface': 'worn', 'tone': 1.08, 'warm': .05, 'pavedM': 5.8, 'centre': .5, 'edges': False}]
    S['farLand'] = {'file': 'routes/scenes/ninhbinh-far.json', 'nearM': 5600, 'holeM': 4200, 'visibilityM': 60000}; S['vegetation'].update(forestDensity=.9)
    S['bridges'] = [{'fromM': m(a_), 'toM': m(b_), 'name': n, 'style': 'placed', 'halfM': 5.2} for a_, b_, n in ((plan.UNDER[0][0] - 2, plan.UNDER[0][1] + 2, 'Cầu Đá'), (plan.UNDER[1][0] - 8, plan.UNDER[1][1] + 8, 'Cầu Tràng An'), (plan.UNDER[2][0] - 2, plan.UNDER[2][1] + 2, 'Cầu Bến'))]
    S['paving'] = []; S['treeRows'] = rows(m); S['keepClear'] = True; S['viewLanes'] = [{'fromM': round(a - 6), 'toM': round(b + 6), 'widthM': 60}, {'fromM': round(m(plan.TOP - 420)), 'toM': round(m(plan.CREST[1] + 60)), 'widthM': 110}, {'fromM': round(m(plan.FOOT + 60)), 'toM': round(m(plan.TOP - 420)), 'widthM': 16}]
    S['coastRocks'] = False; from .water import mist, spans
    x, y = plan.at(4600, 60); la, lo = W.place(x, y); S['stillLake'] = {'lat': la, 'lon': lo, 'fromM': spans()[0][0], 'toM': spans()[-1][1], 'spans': spans(), 'easeM': 90, 'ripple': .8, 'strong': .92, 'whole': True}
    S['waterMist'] = {'spots': mist(), 'y': plan.WATER, 'color': '#d9dcd6', 'gold': '#ffd9a2', 'sunDeg': 80, 'reachM': 1700, 'nearM': 20}


def rows(m):
    """palms and bamboo that somebody planted: beside the home road, before Hoa Lư, on the way to the lotus; their long shadows lie over the road"""
    R = lambda a, b, side, sp, every, lat, scale=1., gap=.12: {'fromM': round(m(a)), 'toM': round(m(b)), 'everyM': every, 'lateralM': lat, 'species': sp, 'sides': side, 'scale': scale, 'gap': gap}; A, B = ['areca0', 'areca1'], ['guadua0', 'guadua1']
    return [R(620, 1000, 'right', A, 13, 8.2), R(10010, 10420, 'right', A, 11, 7.4), R(10040, 10400, 'left', A, 11, 7.4), R(11700, 12060, 'right', B, 24, 10.5), R(12120, 12800, 'left', A, 12, 7.6), R(12380, 12760, 'right', B, 30, 11), R(19560, 19980, 'left', A, 12, 7.6), R(20300, 20680, 'right', A, 12, 7.6), R(20480, 20900, 'left', B, 34, 11), R(21000, 21480, 'left', A, 12, 7.6), R(21560, 21740, 'right', B, 26, 9.5), R(10850, 11050, 'left', A, 12, 9), R(10850, 11050, 'right', A, 12, 9), R(11215, 11425, 'left', A, 12, 9), R(11215, 11425, 'right', A, 12, 9), R(1090, 1330, 'right', B, 38, 18), R(2370, 2540, 'left', A, 13, 8), R(21780, 22060, 'left', A, 13, 7.6), R(21790, 22060, 'right', A, 13, 7.6)]


def under_feet(api):
    """a rock under each of the stone dragon's feet, as high as the foot (places.py sets the dragon down; its feet: kit.FEET)"""
    from . import kit; import math; kit.FEET[:] = []; kit.rong(False); x0, y0 = plan.DRAGON; th = math.radians(90 - plan.head(plan.TOP + 128)); y = dragon_y(api); out = []
    for i, (fx, fy, fz) in enumerate(kit.FEET):
        e, n = 1.5 * (fx * math.cos(th) + fz * math.sin(th)), 1.5 * (fx * math.sin(th) - fz * math.cos(th)); g = api['ground'](x0 + e, y0 + n); h = y + 1.5 * fy - .5 - g; out.append([*W.place(x0 + e, y0 + n), round(float(h), 1), round(float(max(5.5, h * .72)), 1), 60 * i, .1, 0, True])
    return out


def dragon_y(api): return max(float(api['ground'](*plan.at(plan.TOP + 128 + q, -29))) for q in (-40, -20, 0, 20, 40)) + 1.6
