"""[london treatment, 23 Dec 2026] London: the light part, last. apply(S, api). The sky is js/engine/ride-light.js (js/engine/routes.js "london"): late gold out to the Tower, the blue hour home. Here is what the city does with it: lamps and windows that come on, the river
that mirrors them, the roofs beyond the streets that are ridden, the finish that looks at the palace."""
import math
import numpy as np
from london.ground import M


def apply(S, api):
    END = api['END']; CB = S['cityBlocks']
    CB.update(streetLight=1.0, nightGlow=.42, lightHighM=[8, 90], treeLight=.65, litK=1.6, roadFill={'min': .3, 'r': 13, 'color': '#ffe2c4'})
    CB['lightSpots'] = [{'lat': la, 'lon': lo, 'r': r, 'p': p} for la, lo, r, p in ((*M.ll(-1138, 622), 70, .6), (*M.ll(-1385, -200), 80, .5), (*M.ll(-2290, 505), 85, .65), (*M.ll(2216, -218), 110, .45), (*M.ll(604, -790), 80, .45))]
    box = lambda x, z, w, d, H, c, k=.8: {'pts': [M.ll(x + i * w / 2, z + j * d / 2)[:2] for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))], 'H': H, 'color': c, 'k': k}
    N, W = M.ll(-1300, -640)[:2]; Z, E = M.ll(1500, 960)[:2]
    CB['riverLights'] = {'box': [N, W, Z, E], 'cellM': 6, 'level': 1.2, 'sky': ['#16295a', '#5d5b80'], 'day': ['#6d8fae', '#cdc6b2'], 'k': 1, 'soft': True, 'banks': [box(-1138, 622, 16, 16, 118, [1, .84, .55], 1), box(-1112, 790, 30, 250, 27, [1, .8, .5], .8), box(-1100, 900, 26, 26, 86, [1, .8, .5], .7), box(-800, 330, 14, 130, 138, [.86, .93, 1], .55), box(-660, 420, 90, 60, 30, [1, .82, .56], .8)]}
    # the city beyond: a field of plain blocks from the land-cover map (tools/build_far_city.py london), under the haze
    S['farCity'] = {'box': [-.185, 51.482, -.045, 51.535], 'cellM': 92, 'clearM': 440, 'file': 'routes/scenes/london-farcity.json', 'storeys': [4, 7], 'mansard': False, 'floorM': 5, 'maxBlocks': 5200, 'tiers': ['balanced', 'high'], 'lowBlocks': 1400, 'walls': ['#cfc8b8', '#b9a58c', '#c8b9a2', '#a98a76', '#d8d0bf'], 'keepOut': [[*M.ll(604, -850)[:2], 170], [*M.ll(-1385, -240)[:2], 180], [*M.ll(-2350, 560)[:2], 190]]}
    CB['far'] = {'file': 'routes/scenes/london-farcity.json', 'kind': 'gb-bankside', 'storeys': [4, 7], 'floorM': 5, 'maxBlocks': 1900, 'tallM': 14}
    S['description'] = 'Roads closed for one evening, and the whole postcard on both sides. Out in late gold down the Mall’s red road, under Admiralty Arch and along Whitehall to Big Ben, then fast beside the Thames to the Tower, where Tower Bridge opens for a tall ship. Home by lamplight: the wheel, the bridges and Big Ben lit across the water, and the sprint at the Palace. Two laps.'
    S['weather'] = {'presets': ['clear', 'clouds', 'rain'], 'labels': {'clear': 'Gold, then lamplight', 'clouds': 'Grey over the river', 'rain': 'London rain'}}
    S['sky'] = {'shafts': 1, 'flare': 2}; S['grade'] = {'contact': 0, 'bloom': .12, 'temperature': .02, 'saturation': .98, 'highlights': [.53, .51, .48]}
    S['atmosphere'].update(fogNearM=1500, fogFarM=16000, airDensity=.00016); S['vista']['haze'].update(strength=.22, rangeM=9000)
    S['finishView'] = {'coastM': 24, 'brakeMps2': 3.4, 'side': 'left', 'bearingDeg': 243, 'pushM': 10, 'liftM': 5, 'pitchDeg': 3, 'arcM': 4, 'arcUpM': 1.5, 'swingS': 5, 'holdS': 4, 'summaryDelayS': 30}
    S['noGantryM'] = [1300, 5700]
    from london.ground import shared
    R = S['raceDay']; R['tentSide'] = 'right'; R['paint'] = [q for q in R['paint'] if not shared((q['fromM'] + q['toM']) / 2)]      # (where the ride comes home on its own way out, words for one pass lie upside down for the other)
