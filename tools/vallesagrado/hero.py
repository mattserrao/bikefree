"""The great steps of Ollantaytambo dead ahead of the last street, the white mountain over the valley's end, the salt pans and the terraces beside the road: where they stand."""
import json, os
from . import city, land, peak, way
HERE = os.path.dirname(os.path.abspath(__file__))


def pin(asset, x, z, y, **o): la, lo = way.latlon(x, z); return {'asset': asset, 'lat': la, 'lon': lo, 'rot': 0, 'pinned': True, 'overRoad': True, 'yAbs': round(y, 2), 'clearM': 0, **o}


def apply(S, api):
    P = S['place']; gone = ('an_fortaleza', 'an_colcas', 'an_maiz', 'an_quinua', 'an_barbecho', 'an_muroinca', 'an_portada'); P[:] = [q for q in P if q['asset'] not in gone]; S['kits'] = S['kits'] + ['models/vallesagrado/city.json', 'models/vallesagrado/peak.json']
    P += [pin('vs_olla' + t, *city.MID, land.BASE) for t in ('', '_ashlar', '_cesped')] + [pin('vs_mantas', *city.MID, land.BASE)]
    for n in land.FLIGHTS: mid, y0 = city.flight(n)[:2]; P += [pin(a, *mid, y0) for a in (['vs_sal'] if n == 'sal' else [f'vs_{n}_ashlar', f'vs_{n}_cesped'])]
    P += [pin('vs_' + k, x, z, y - .02, rot=yaw) for _, x, z, y, yaw, k in json.load(open(os.path.join(HERE, 'beds.json')))]
    P.append(pin('vs_nevado_wornrock', peak.PX, peak.PZ, peak.MIDY, scale=peak.K))
    S['placeReachM'] = {**S.get('placeReachM', {}), 'vs_nevado_wornrock': 40000, 'vs_mantas': 4200, 'vs_sal': 4000, **{'vs_olla' + t: 5200 for t in ('', '_ashlar', '_cesped')}, **{f'vs_{n}{t}': 1500 for n in ('maizal', 'pachar') for t in ('_ashlar', '_cesped')}, **{'vs_' + k: 620 for k in ('maiz', 'quinua', 'kiwicha', 'papa')}}
    # what the map has standing on these places goes (python3 tools/drop_houses.py vallesagrado)
    N = S['places']['none']; N.clear(); N += [[*land.latlon(u, v), r] for u, v, r in ((55, -15, 95), (150, -20, 125), (230, 40, 140), (200, 130, 110))]
    for n, (a, b, sd, off, *_) in land.FLIGHTS.items(): N += [[*way.at(m, sd * (off + d)), 34] for m in range(int(a) - (40 if n == 'sal' else 0), int(b) + (41 if n == 'sal' else 1), 40) for d in (30, 80, 140, 200, 250)[:5 if n == 'sal' else 2]]
    S['relief'] = {'amount': 0, 'drama': .3, 'sharpen': .8, 'gullyM': 420, 'depth': .2}
