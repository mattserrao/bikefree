"""The wall, where the ride looks at it, and the hour: out of the dark towards summits that catch fire, the sun up behind the rider by km 4, a clear gold morning in El Chaltén."""
from chalten import massif


def apply(S, api):
    la, lo = massif.HERE; T = massif.latlon(*massif.en(-3560, 200)); S['place'] = [p for p in S['place'] if p['asset'] != 'pt_macizofitz'] + [api['pinned']('ch_muro', la, lo, 0, yAbs=0, scale=20, clearM=0)]
    S['sights'][0].update(lat=la, lon=lo, topM=massif.HEAD, wideM=1900); S['sights'][1].update(lat=round(T[0], 5), lon=round(T[1], 5), topM=massif.TORRE, wideM=700, minDeg=3)
    S['palette'].update(grass='#b89c6c', meadow='#c4a877', hay='#c8b080', farmland='#bba072', shrub='#8c7c54', forest='#6d6a45', canopy='#645f3c')      # (straw, not lawn)
    S['viewLanes'] = [{'fromM': a, 'toM': b, 'widthM': w} for a, b, w in ((0, 14200, 60), (14200, 16480, 8), (16480, 22300, 60), (22300, api['END'], 18))]
    # first light: on the heads of the spires at the start, at their feet by km 3, gone into the sun's own light by km 6
    S['summitLight'] = {'azDeg': 88, 'upDeg': 8, 'color': '#ff5a30', 'softM': 170, 'assets': 'ch_muro', 'keys': [[0, 2250, 4.2], [1300, 1900, 4.6], [3300, 950, 4.0], [4700, 620, 1.9], [6800, 560, 0]]}
    S['mountainRoad']['guardwalls'] = [{'fromM': a, 'toM': b, 'style': 'wbeam', 'dropM': 6, 'openAtBuildingsM': 14, 'tidy': True, 'minRunM': 60} for a, b in ((22000, 22300),)]      # (rails nowhere else: they stood before the valley and laid a dark band on the road)
    S['mountainRoad'].pop('culverts', None)      # (their concrete lay as grey strips over the grass)
    S['noGantryM'] = [{'start': 4000}, {'start': 13020}, {'start': 19140}, 16250]      # (no arch before the wall: not at the lake, the climb's foot, the crest or the river)
