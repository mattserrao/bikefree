"""[sleepy hollow, 28 Dec 2026] The chase, in the ride's own metres: where the Horseman is for a cyclist at each metre, and where the camera turns to him. lead: ahead of the cyclist (− behind); lat: right of the road's middle (− left); k: how far hard work leaves him behind that."""
import json, os
from . import land, plan, way
C, B = way.m(plan.CHASE), way.m(plan.BRIDGE)
KEYS = [(C - 330, 66, -30, 0), (C - 250, 60, -23, 0), (C - 90, 44, -19, 0), (C + 25, -12, -17, 0),      # a shape that keeps pace behind the trees, then falls back out of sight
        (C + 90, -12, -2.9, 0), (C + 180, -11, -3.1, 2), (C + 230, 4.2, -3.1, 12), (C + 600, 4.2, -3.1, 12),      # he is on the road: level if the cyclist lets him
        (C + 680, -14, -4.5, 0), (C + 750, -14, 13.5, 0), (C + 850, 15, 10, 7), (C + 1050, 15, 10, 7),      # along the bank on the right, in full view
        (C + 1120, 32, 9.5, 0), (C + 1180, 33, -9.5, 0), (C + 1290, -14, -9.5, 0),      # draws ahead, leaps across the road, reins in and lets the cyclist by
        (C + 1360, 4.2, -3.1, 12), (B - 230, 4.2, -3.1, 12),
        (B - 175, 12, -4.2, 8), (B - 95, 52, -5.4, 0), (B + 190, 60, -5.4, 0)]      # and past every rider, however hard he works, to wait beside the bridge (owner, 28 Dec: "Overtakes and waits")
def apply(S):
    ll = lambda p: dict(zip(('lat', 'lon'), way.ll(*p)))
    S['pursuer'] = {'file': 'models/sleepyhollow/horseman.json', 'scale': 1.2, 'keys': [{'m': round(m, 1), 'lead': a, 'lat': l, 'k': k} for m, a, l, k in KEYS], 'raceLat': 8.5, 'haltM': round(B - 14, 1), 'rearM': round(B - 50, 1), 'step': {'fromM': round(B - 3, 1), 'toM': round(B + 14, 1), 'm': round(B - 5, 1), 'lat': -1.1, 'turnDeg': 38}, 'throwM': round(B + 10, 1), 'burstM': round(B + 12, 1), 'still': {**ll(land.STAND), 'fromM': way.m(plan.SCHOOL) - 100, 'toM': way.m(plan.KNOLL) + 60, 'faceDeg': 200, 'scale': 2.6}, 'lantern': '#ff8a2a', 'lampK': .30, 'poolK': .04}
    G = lambda name, a, b, p, **o: {'name': name, 'fromM': round(a, 1), 'toM': round(b, 1), **ll(p), 'topM': 2, 'maxDeg': 165, 'backM': 1.5, 'wideDeg': 6, 'easeM': 32, 'outM': 32, **o}
    p = lambda m, r: plan.off(m / plan.RIDE, r)
    # (tools/finish.py takes the camera turns from tools/sights/glances.json: only this route's block in it is written)
    L = [G('He is behind you', C + 60, C + 185, p(C + 20, -22)), G('He cannot cross', B - 20, B + 74, p(B - 12, -1), easeM=26, outM=34, wideDeg=-28),
         G('Main Street', way.m(plan.SHORE - 175), way.m(plan.SHORE - 96), (-1330, -2990), topM=0, maxDeg=30, backM=4, liftM=5, downDeg=4, wideDeg=2), *[G(n, way.m(plan.SHORE + a), way.m(plan.SHORE + b), (x, y), **{'topM': 0, 'maxDeg': 120, 'backM': 2, 'liftM': 5.5, 'downDeg': d, 'wideDeg': 4, 'easeM': 44, 'outM': 44, **({'liftM': 5.5, 'downDeg': 8} if d == 11 else {})}) for n, a, b, x, y, d in (('The Hudson', 150, 290, -1290, -2400, 7), ('The evening train', 560, 720, -1080, -1960, 11), ('The river by night', 1040, 1190, -1250, -1460, 7))],
         G('The mill pond', 4070, 4190, (-318, -384), topM=5, maxDeg=100, backM=0, liftM=1.2, downDeg=3, wideDeg=-14, easeM=40, outM=40), G('Somebody waits', 6380, 6462, land.STAND, topM=6, maxDeg=60, backM=2, wideDeg=-32, downDeg=-10, easeM=30, outM=26)]
    L.sort(key=lambda q: q['fromM'])
    f = os.path.join(plan.ROOT, 'tools/sights/glances.json'); T = open(f).read(); D = json.loads(T); mine = json.dumps(L, indent=1, ensure_ascii=False).replace('\n', '\n ')
    if D.get('sleepyhollow') != L:
        if 'sleepyhollow' in D: a = T.index(' "sleepyhollow": ['); b = T.index('\n ]', a) + 3; T = T[:a] + ' "sleepyhollow": ' + mine + T[b:]
        else: T = '{\n "sleepyhollow": ' + mine + ',' + T[1:]
        json.loads(T); open(f, 'w').write(T)
    S['glances'] = L
