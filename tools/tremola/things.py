"""Small helpers for the parts of this ride: the street kit's list, models stood by hand, people."""
from . import way
KIT = 'models/tremola/street.json'


def kit(S): return S.setdefault('roadKit', {'kit': KIT, 'lie': {'sv_zaun': 4, 'sv_wimpel': 8, 'tr_secco': 5}, 'items': []})['items']
def item(S, a, m, sd, lat, **o): kit(S).append({'asset': a, 'atM': m, 'side': sd, 'lat': lat, **o})
def spot(S, a, east, north, look, **o): kit(S).append({'asset': a, 'atM': round(way.metre(*way.ll(east, north))[0], 1), 'll': [round(v, 7) for v in way.ll(east, north)], 'yaw': round(-look % 360, 1), **o})      # on the map; look: the compass way its front faces
def stand(S, a, x, y, look, h=None, **o): la, lo = way.ll(x, y); S['place'].append({'asset': a, 'lat': la, 'lon': lo, 'pinned': True, 'overRoad': True, 'unlessBuilt': 0, 'rot': round(-look, 1), **({} if h is None else {'yAbs': round(h, 2)}), 'clearM': 10, **o})
def beside(S, a, m, right, turn=0., up=0., **o): x, y = way.xy(m, right); stand(S, a, x, y, way.head(m) + (-90 if right > 0 else 90) + turn, way.h(m) - .1 + up, **o)      # its front to the road, on ground made level with it
def people(S, *Q):      # (metre, side, lat [from, to], along, how many, pose, face); in Airolo's street they stand on its flags
    S.setdefault('roadsidePeople', []).extend({'atM': m, 'side': sd, 'lat': l, 'alongM': a, 'count': n, 'pose': p, 'face': f, **({'roadYM': .095} if m < 704 or 5380 < m < 5460 else {}), 'look': {'shorts': .15, 'caps': .3, 'packs': .3}} for m, sd, l, a, n, p, f in Q)
def folk(S, x, y, h, look, n=1, pose='cheer', spread=1.2, **o): la, lo = way.ll(x, y); S.setdefault('roadsidePeople', []).append({'at': [round(la, 7), round(lo, 7)], 'yM': round(h, 2), 'faceDeg': round(look % 360, 1), 'side': 'right', 'lat': [12 - spread, 12 + spread], 'alongM': spread * 2, 'count': n, 'pose': pose, 'face': 'road', 'look': {'shorts': .1, 'caps': .3, 'packs': .3}, **o})
