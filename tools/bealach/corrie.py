"""The corrie: the sculpted rock of both walls (rock_kit.py), Skye in the same file, the narrow lane, the four hairpins held up by pale coped walls."""
import math
from . import plan as P, way


def apply(S, api):
    L = lambda x, z: way.latlon(x, z)
    S['sculptedRock'] = {'file': 'models/bealach/rock.bin.gz', 'nearM': 230, 'farM': 800, 'reachM': 4200, 'phone': {'_vrachosbeds': .3, '_skye': .6}}
    S['place'] = [q for q in S['place'] if q['asset'] not in ('gb_buttress', 'gb_grid', 'gb_kerb', 'gb_snowpole', 'gb_passing')]
    S['road']['narrow'] = {'k': .58, 'keep': [[0, 1560], [way.END - 330, way.END]], 'easeM': 120}; S['groundMesh'] = {**S['groundMesh'], 'easeM': [4.4, 13]}; S['mountainRoad']['guardwalls'] = []
    c, s_ = L(1900, 700), L(-14090, -300); S['sights'] = [{'name': 'Sgùrr a’ Chaorachain', 'lat': c[0], 'lon': c[1], 'topM': 760, 'wideM': 1300}, {'name': 'Skye', 'lat': s_[0], 'lon': s_[1], 'topM': 1010, 'wideM': 8000, 'minDeg': 3}]
