"""The wall beside the road before the village: greywacke in beds and joints, and the water that comes down it in one long white thread; the side streams under their bridges."""
from aoraki import way as W


def apply(S, api):
    S['mountainRoad']['waterfalls'] = [{'name': n, **dict(zip(('lat', 'lon'), [round(v, 6) for v in W.at(m, -r)])), 'upM': up, 'downM': 420, 'widthM': w, 'wetM': 20, 'bold': b, 'liftM': 8} for n, m, r, up, w, b in (('Falls by the village', 24905, 330, 190, 26, 1), )]; at = lambda m, r: [round(v, 6) for v in W.at(m, r)]; o = dict(steep=.62, bare=False, merge=.45, bedM=5.4, jointM=15, deepM=2.0, wet=.35, color='#4d4c47', color2='#85827a', rim='#8b897f', stepM=4.5, dip=.10)
    S['cliffFaces'] = [{**o, 'from': at(a, -r0), 'to': at(b, -r1), 'into': round((W.head((a + b) / 2) - 90) % 360, 1), 'reachM': 360, 'low': round(W.ele(a) - 25), 'high': round(W.ele(a) + 236), 'seed': 41 + i} for i, (a, b, r0, r1) in enumerate(((24690, 24872, 205, 215), (24938, 24988, 215, 235), (25034, 25130, 235, 270)))]
