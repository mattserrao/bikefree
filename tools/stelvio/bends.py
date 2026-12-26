"""The forty-eight bends: at each a number stone that looks at whoever comes up, on a platform its wall swings out round; and at every second or third of them one thing no other bend has."""
import math
from . import way, BENDS
from .towns import kit, people
GEIER = ((17420, 52, 9, 2.4), (20800, 50, 10, -2.2), (22680, 56, 10, 2.2))      # (metre, how far out over the drop, height over the road, turns a minute)


def turn(m, r=20): return sum((way.head(m + a + 2) - way.head(m + a) + 180) % 360 - 180 for a in range(-r, r, 2))      # (+: to the right; step by step: a hairpin turns about half way round)
OUTER = {48 - k: 'left' if turn(m) > 0 else 'right' for k, m in enumerate(BENDS)}; AT = {48 - k: m for k, m in enumerate(BENDS)}
# how far the platform reaches from the road's middle and how long it is, each way: the bends of the wall; none where two legs lie close
WIDE = {n: (13.5, 11) for n in OUTER if AT[n] > 11600}; WIDE.update({n: (18, 15) for n in (14, 11, 8, 5)})
def _room(m, sd, out, half):      # as far as it can swing out without coming near another leg
    import numpy as np
    s = np.arange(len(way.A)) * way.STEP; k = np.abs(s - m) > 48; X = way.XY[k]
    while out > 7:
        P = [way.at(m + a, (l if sd == 'right' else -l)) for a in range(-half - 8, half + 9, 4) for l in (out * .5, out * .75, out)]; d = min(np.hypot((lo - way.LO0) * way.KX - X[:, 0], (la - way.LA0) * way.K - X[:, 1]).min() for la, lo in P)
        if d > 8.4: return out
        out -= .5
    return 0
WIDE = {n: (o, h) for n, (o, h) in ((n, (_room(AT[n], OUTER[n], o, h), h)) for n, (o, h) in WIDE.items()) if o}
BAYS = [(AT[n], OUTER[n], half, out) for n, (out, half) in WIDE.items()]


def sat(S, la, lo, y, deg): people(S, (0, 'left', 12, .05, 1, 'sit', 'road')); q = S['roadsidePeople'][-1]; del q['atM'], q['side']; q.update(at=[la, lo], yM=round(y, 2), faceDeg=round(deg % 360, 1), lat=[11.95, 12.05], seatM=.38, kids=0)


def facing(m): return -(way.head(m) + 180)      # its front down the road, at whoever comes up


def spot(n, along, lat):
    lat = min(lat, max(6.2, WIDE.get(n, (8,))[0] - 2.4)) if AT[n] > 11600 else lat; m = AT[n] + along; la, lo = way.at(m, lat if OUTER[n] == 'right' else -lat); return {'atM': round(m, 1), 'll': [la, lo]}


def apply(S, api):
    from . import snow
    T = kit(S); P = S['place']; P[:] = [p for p in P if p['asset'] not in ('ic_tornante', 'al_geroell', 'al_marmot', 'al_steinmann', 'al_fraese') and not (p['asset'] in ('al_benk', 'al_motorrad', 'al_bil', 'al_bilb', 'al_holz') and p['atM'] > 11000)]; S['boards'] = [b for b in S['boards'] if not b['title'].startswith('Tornante')]
    def put(n, a, along, lat, rot=0, **o): T.append({'asset': a, **spot(n, along, lat), 'yaw': round(facing(AT[n] - 26) + rot, 1), **o})
    def pin(n, a, along, lat, rot=0, up=0., **o): q = spot(n, along, lat); P.append({'asset': a, 'lat': q['ll'][0], 'lon': q['ll'][1], 'pinned': True, 'overRoad': True, 'unlessBuilt': 0, 'rot': round(facing(AT[n] - 26) + rot, 1), 'yAbs': round(way.h(AT[n] + along) - .12 + up, 2), 'clearM': 2, **o})
    def folk(n, along, lat, k, pose='cheer', face='road'): n in WIDE and lat + 3 < WIDE[n][0] and people(S, (AT[n] + along, OUTER[n], [lat, lat + 2.4], 5, k, pose, face))
    for n in OUTER: put(n, f'sv_nr{n:02d}', -2, 6.7 if n in WIDE else 5.9, scale=1.18)
    # the first six, still among the meadows
    put(47, 'sv_trog', 7, 6.6); pin(46, 'gk_stoss', 8, 10, 10); put(45, 'sv_kuebel', 5, 6.2); put(45, 'sv_kuebel', 7, 6.4)
    # the woods
    pin(44, 'al_benk', 6, 9, 0); put(43, 'sv_fels1', 7, 9, 40); put(43, 'sv_fels0', 9.5, 8, 90); pin(42, 'gk_stoss', 5, 10, 8); put(41, 'sv_fernrohr', 5, 9.6, 180); folk(41, 8, 8, 2, 'talk', 'away'); pin(41, 'gk_crag', 6, 10, 30, -.2, scale=1.1); pin(38, 'al_benk', 5, 9); put(36, 'sv_trog', -6, 7); put(34, 'sv_trog', -7, 7.4)
    pin(36, 'gk_steinbock', 6, 9.6, 70, .02, scale=1.2); pin(34, 'al_benk', 4, 9); put(34, 'sv_fels1', 8, 9.5, 40); folk(33, 6, 8, 5); put(33, 'sv_wimpel', 0, 11)
    # Weisser Knott to Franzenshöhe: stone pine, chamois, the first snow
    put(31, 'sv_fels2', 7, 10, 10); pin(30, 'gk_steinbock', 5, 9.8, 60, .02, scale=1.2); pin(30, 'gk_steinbockb', 9, 9, -30, .02, scale=1.1); put(29, 'sv_fernrohr', 6, 9.8, 180); put(28, 'sv_schneefels1', 7, 9.6); put(27, 'sv_schnee', 6, 8.6); folk(26, 7, 8, 4); put(25, 'sv_schneefels0', 6, 8.8); put(25, 'sv_schnee', 8.5, 10)
    # the wall
    folk(23, 6, 8, 5); pin(24, 'gk_schneemann', 6, 8.4, 0, .05, scale=1.25); put(21, 'sv_schneefels2', 6, 10); put(21, 'sv_schnee', 2, 10.6)
    [put(20, 'sv_stange', a, 11.8) for a in (-6, -2, 2, 6)]; folk(19, 6, 8, 5); put(18, 'sv_schneefels1', 7, 9.4); pin(18, 'gk_steinbockb', 3, 8.6, 40, .0, scale=1.25)
    put(15, 'sv_walze', 4, 10.4, -52, up=-.25, foot=False, scale=1.12); put(15, 'sv_schnee', 9, 10.5); put(15, 'sv_schnee', -2, 10.8)
    pin(17, 'gk_ski', 3, 8, 0, .05); put(14, 'sv_baecker', 6, 13, 20, scale=1.1); put(14, 'sv_tisch', -4, 13.6, 30); put(14, 'sv_tisch', 1, 15.4, -10); folk(14, 9, 8, 6, 'talk', 'around'); folk(14, -8, 8, 5)
    [put(11, 'sv_liege', a, l, 200 + 14 * i) for i, (a, l) in enumerate(((-6, 12), (-3.5, 13.4), (-.8, 14.4), (2.4, 14.4), (5.2, 13.2), (7.6, 11.6)))]; [sat(S, *spot(11, a, l)['ll'], way.h(AT[11]), way.head(AT[11]) + 200) for a, l in ((-6, 12), (-.8, 14.4), (2.4, 14.4), (7.6, 11.6))]
    put(10, 'sv_schneefels2', 6, 10); put(9, 'sv_schnee', 7, 9.4); pin(9, 'al_benk', 3, 9.6); put(8, 'sv_wimpel', -2, 15); put(8, 'sv_wimpel', 5, 14.6, 24); folk(8, -7, 9, 7); folk(8, 7, 9, 7); put(7, 'sv_schneefels1', 6, 9.6)
    put(5, 'sv_fernrohr', 1, 14.6, 180); put(5, 'sv_fernrohr', 4.5, 14.2, 170); folk(5, 6, 11, 5, 'talk', 'away')
    # bend 4: the blower at work; what it throws
    pin(4, 'gk_fraese', -5, 8.2, 180 + 30, .03, scale=1.2); sg = 1 if OUTER[4] == 'right' else -1; S['snowPlume'] = [{'atM': AT[4] - 7, 'right': sg * 10.2, 'upM': 3.5, 'outM': sg * 16, 'alongM': 3, 'highM': 7.5, 'wideM': 6.5, 'puffs': 260}]
    folk(1, 5, 8, 9); folk(1, -7, 8, 8); put(1, 'sv_wimpel', 0, 12)
    # marmots up on the cut snow, looking down at the rider; and the bearded vulture on its rounds over the drop
    for m, k in ((16480, 0), (18700, 1), (19415, 1), (20660, 1)):
        sd = way.uphill(m); l = 6.1 if k else 8; y = way.h(m) - .12 + (snow.lerp(m, 1) if k else 0)
        for a, r, s in ((0, -10, 1.6),): la, lo = way.at(m + a, l if sd == 'right' else -l); P.append({'asset': 'al_marmot', 'lat': la, 'lon': lo, 'pinned': True, 'overRoad': True, 'unlessBuilt': 0, 'rot': round(-way.head(m) + (90 if sd == 'right' else -90) + r, 1), 'yAbs': round(y, 2), 'clearM': 0, 'scale': s})
    for m, l, up, rpm in GEIER: T.append({'asset': 'sv_geier', 'atM': m, 'side': 'left' if way.uphill(m) == 'right' else 'right', 'lat': l, 'y': round(way.h(m) + up, 2), 'foot': False, 'spin': {'rpm': rpm, 'axis': 'y'}})
