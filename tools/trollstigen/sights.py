"""What the ride looks at: Bispen, Kongen and the troll teeth (one model on the land raised for them), and Stigfossen (foss.py)."""
import math
from . import foss, peaks, way


def apply(S, api):
    P = S['place']; P[:] = [q for q in P if q['asset'] not in ('no_bispen', 'no_kongen', 'no_trolltind')]; S['kits'] = S['kits'] + ['models/trollstigen/troll.json']
    P.append(api['pinned']('tr_troll_crag', *way.latlon(*peaks.BISPEN), 0, yAbs=0, scale=20, clearM=0))
    S['stepFalls'] = [foss.scene()]; S['mountainRoad']['waterfalls'] = [f for f in S['mountainRoad']['waterfalls'] if f['name'] != 'Stigfossen' and math.hypot(*(a - b for a, b in zip(way.xz(f['lat'], f['lon']), foss.HEAD))) > 700 and not (way.xz(f['lat'], f['lon'])[0] < -900)]
    S['mountainRoad']['waterfalls'] = [{**f, 'widthM': round(f['widthM'] * 1.9, 1)} for f in S['mountainRoad']['waterfalls'][::3]]      # (few and broad: many thin ones read as scratches)
    # (no ribbon beside the great one)
    sight = lambda name, at, **o: dict(name=name, lat=way.latlon(*at)[0], lon=way.latlon(*at)[1], **o)
    S['sights'] = [sight('Bispen', peaks.BISPEN, topM=1840, wideM=700), sight('Kongen', peaks.KONGEN, topM=1960, wideM=800), sight('Trolltindene', (610., 2240.), topM=2100, wideM=700), sight('Stigfossen', foss.plan(-120, 0), topM=705, footM=455, wideM=70)]
