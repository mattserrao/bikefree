"""What the parts share: the kit, who stands beside the road, a level spot for a thing."""
from . import way as W
KIT, BRITAIN = 'models/angliru/street.json', 'models/britain/fellroad.json'


def kit(S): return S.setdefault('roadKit', {'kit': KIT, 'kits': [BRITAIN], 'walls': True, 'lie': {}, 'shadow': {'none': []}, 'items': []})['items']
def adder(S):
    T = kit(S); return lambda a, m, sd, lat, **o: T.append({'asset': a, 'atM': round(float(m), 1), 'side': sd, 'lat': round(float(lat), 1), **o})
def people(S, *Q):      # (metre, side, lat [from, to], along, how many, pose, face)
    S.setdefault('roadsidePeople', []).extend({'atM': round(m, 1), 'side': sd, 'lat': l, 'alongM': a, 'count': n, 'pose': p, 'face': f, 'look': {'shorts': .5, 'caps': .3, 'packs': .3 if m > 5000 else .05}} for m, sd, l, a, n, p, f in Q)
def putter(S):
    it = adder(S)
    def put(a, m, sd, l, r=4, most=2.0, reach=40, out=10, **o):
        for s in (sd, 'left' if sd == 'right' else 'right') if o.pop('either', False) else (sd,):
            q = W.level(m, s, l, r, reach, most, out)
            if q: it(a, q[0], s, q[1], **o); return (*q, s)
        print('no level ground for', a, m, sd)
    return put
