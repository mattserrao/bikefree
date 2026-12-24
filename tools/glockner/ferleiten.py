"""Ferleiten: the toll hall across the road, a forecourt with clean kerbs, the inn's garden, the bus platform, a paddock for the horses."""
from . import way

MAUT = 7078


def pin(asset, m, right, rot=0, up=0, **o): la, lo = way.at(m, right); return {'asset': asset, 'lat': la, 'lon': lo, 'pinned': True, 'rot': round(rot, 1), 'yAbs': round(way.h(m) + up, 2), 'overRoad': True, 'unlessBuilt': 0, **o}
def yaw(m): return -way.head(m)      # a model whose front looks up the road (−z = north at 0, turned left +)


def apply(S, api):
    S['kits'] = [*S['kits'], 'models/glockner/road.json']
    drop = {'al_maut'}; P = [p for p in S['place'] if p['asset'] not in drop and not (p.get('atM') and 6900 < p['atM'] < 7200)]
    P = [p for p in P if not (p['asset'] == 'al_gasthof' and p.get('lat') == 47.16904)]
    A = yaw(MAUT)
    P += [pin('gk_platz', MAUT, 0, 0), pin('gk_maut', MAUT, 0, A + 180, .02)]
    P += [pin('al_gasthof', 7042, 27.5, A + 90, -.05), pin('gk_garten', 7033, 13.3, A + 8, .14), pin('gk_garten', 7050, 13.6, A - 6, .14)]
    P += [pin('gk_trog', m, r, A + 90, .14) for m, r in ((7024, 11.3), (7041, 11.3), (7060, 11.3), (7030, -11.0), (7058, -11.0))]
    P += [pin('al_flaggat', m, r, A + 90, .1) for m, r in ((7019, 11.6), (7019, -11.6), (7124, 9.8), (7124, -9.8))] + [pin('al_benk', m, -12.4, A - 90, .14) for m in (7036, 7044, 7052)] + [pin('al_brunnen', 7042, 16, A + 90, .14)]
    S['place'] = P
    S['paving'] = [q for q in S['paving'] if not (q['fromM'] < 7070 < q['toM'])] + [{'fromM': 7012, 'toM': 7142, 'reachM': 11, 'pattern': 'plain', 'color': '#8b8780', 'mesh': False, 'town': False}, {'fromM': 7022, 'toM': 7062, 'reachM': 18, 'pattern': 'plain', 'color': '#8b8780', 'mesh': False, 'town': False}]      # (nothing grows through it)
    S['boards'] = [q for q in S['boards'] if not (6950 < q['atM'] < 7300)]
    for c in S['raceDay']['crowd']:
        if c['name'] == 'Ferleiten': c.update(fromM=6930, toM=6998, perM=.6)
