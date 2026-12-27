"""The pass: two lakes, ice-worn granite between them, the chapel of the dead, the customs house, the hospice on the shore and Pizzo Lucendro over it."""
import math, random
from . import lucendro as G, plan, way
from .things import folk, item, people, spot, beside


def bearing(a, b): return math.degrees(math.atan2(b[0] - a[0], b[1] - a[1]))
def apply(S, api):
    R = random.Random(1237); it = lambda *a, **o: item(S, *a, **o); la, lo, top = G.PEAK; E = way.xy(way.END)
    S['place'].append({'asset': 'tr_lucendro_wornrock', 'lat': la, 'lon': lo, 'rot': G.ROT, 'pinned': True, 'overRoad': True, 'unlessBuilt': 0, 'yAbs': G.MIDY, 'scale': G.shape.K, 'clearM': 0}); S['placeReachM'] = {'tr_lucendro_wornrock': 30000}
    hx, hy, _ = plan.HOSPICE; look = bearing((hx, hy), way.xy(way.END - 60)); spot(S, 'tr_ospizio', hx, hy, look, y=round(way.h(way.END) - .1, 2), foot=False)
    S['sights'] = [{'name': 'Pizzo Lucendro', 'lat': la, 'lon': lo, 'topM': top, 'wideM': 2200}, {'name': 'The Gotthard hospice', 'lat': way.ll(hx, hy)[0], 'lon': way.ll(hx, hy)[1], 'heightM': 20, 'wideM': 27, 'minDeg': 5, 'share': .008}]
    it('tr_dogana', 11765, 'right', 13, y=round(way.h(11765) - .12, 2), foot=False); q = way.level(11020, 'left', 22, 4, 90, 3, 20); q and it('tr_cappella', q[0], 'left', round(q[1], 1), foot=False)
    # the alp above the bends: a cross on the edge of the pass, cairns, a dairy
    it('tr_casa1', 11537, 'right', 12.5, y=round(way.h(11537) - .1, 2), foot=False); it('tr_catasta', 11549, 'right', 9.6, foot=False)
    for a, m, sd, l, z in (('tr_croce', 11165, 'left', 9.5, 1.5), ('al_steinmann', 11235, 'right', 8, 1.7), ('al_steinmann', 11400, 'left', 7.2, 1.5)): it(a, m, sd, l, foot=False, scale=z) if a[0] == 't' else beside(S, a, m, l if sd == 'right' else -l, scale=z, clearM=3)
    # granite the ice has ground smooth, on both sides, never before the water
    k = 0
    for m in range(10760, 11720, 46):
        sd = 'left' if 11150 < m < 11470 or k % 2 else 'right'; s = R.uniform(.8, 1.5); q = way.level(m, sd, 10 + 4 * s, 3 * s, 30, 1.7 * s, 16, wide=5.4 * s); k += 1
        if q and way.beside(q[0], q[1] * (1 if sd == 'right' else -1)) < 1.3: it(f'fu_buckel{k % 3}', q[0], sd, round(q[1], 1), face='along', rot=R.randrange(-30, 30), scale=round(s, 2), up=round(-.55 * s, 2), foot=False)
    # stones on the shores
    for name, (level, C) in plan.LAKES.items():
        for _ in range(90):
            x, y, r = R.choice(C); a = R.uniform(0, 6.283); px, py = x + math.cos(a) * r, y + math.sin(a) * r
            if min(math.hypot(px - u, py - v) - w for u, v, w in C) < -1.5: continue
            if way.metre(*way.ll(px, py))[1] < 14: continue
            spot(S, f'sv_bachfels{R.randrange(3)}', px, py, R.randrange(360), y=round(max(level - .1, way.ground(*way.ll(px, py))) - .25, 2), foot=False, scale=round(R.uniform(.6, 1.6), 2))
    people(S, (11790, 'right', [6, 10], 20, 9, 'talk', 'around'))
    [it('tr_vessilli', m, sd, 6.4) for m, sd in ((11716, 'left'), (11742, 'right'), (11800, 'left'), (11836, 'right'), (11872, 'left'), (11908, 'right'), (11940, 'left'))]
    S['stillLake'] = {'lat': way.ll(*plan.LAKES['Lago della Piazza'][1][0][:2])[0], 'lon': way.ll(*plan.LAKES['Lago della Piazza'][1][0][:2])[1], 'fromM': 11690, 'toM': way.END + 40, 'easeM': 50, 'ripple': .7}
    S['finishView'] = {'coastM': 24, 'brakeMps2': 4, 'lane': -.28, 'turnDeg': 70, 'side': 'left', 'swingS': 6, 'holdS': 4, 'arcM': 8, 'arcUpM': 5, 'liftM': 8, 'summaryDelayS': 30, 'pushM': 10, 'pitchDeg': 5, 'bearingDeg': G.BEARING + 2}
