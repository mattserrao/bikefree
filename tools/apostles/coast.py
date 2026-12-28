"""The sea's side: the sculpted cliffs, stacks and arches (rock_kit.py), look-outs on the headlands, the swell, the stack that falls, the whales that leap close in."""
import math, re
from apostles.stacks import STACKS, FALL, ARCHES

# a deck out on every headland: (metre, metres left of the road)
LOOKOUTS = [(5300, 128), (6120, 140), (6985, 122), (7745, 122), (8545, 150), (9480, 190), (10120, 216), (13480, 132), (15625, 122), (16408, 132)]


def apply(S, api):
    W, put, pinned = api['way'], api['put'], api['pinned']; head = lambda m: W.head(m)
    S['kits'] = S['kits'] + ['models/apostles/coast.json']; S['sculptedRock'] = {'file': 'models/apostles/rock.bin.gz', 'nearM': 210, 'farM': 760, 'reachM': 4600, 'phone': {'_vrachosbeds': .34}}
    old = re.compile(r'au_(stack[a-c]?|arch|boardwalk|rocks|surfers)$'); S['place'] = [p for p in S['place'] if not old.match(p['asset'])]; P = S['place']
    P += [put('ap_lookout', m, 'left', l, clearM=9, keep=True) for m, l in LOOKOUTS]
    # the swell: at every stack's seaward foot, on the arches, at the headlands' points
    B = [dict(atM=m, right=round(r - R * .5), y=0, highM=round(H * (.30 + .20 * ((i * .618) % 1))), wideM=round(R * 1.15), everyS=round(8.5 + 3 * ((i * .381) % 1), 1), phase=round((i * .271) % 1, 2), puffs=80, sizeM=round(3.2 + H / 26, 1)) for i, (m, r, H, R, _) in enumerate(STACKS) if m > 0]
    B += [dict(atM=m, right=r - 20, y=0, highM=26, wideM=24, everyS=9.6, phase=.3 * i, puffs=70, sizeM=5) for i, (m, r, *_) in enumerate(ARCHES)]
    B += [dict(atM=m, right=-l, y=0, highM=h, wideM=22, everyS=9.2 + (i % 3), phase=round((i * .37) % 1, 2), puffs=70, sizeM=5.2) for i, (m, l, h) in enumerate(((5320, 176, 30), (6130, 200, 34), (6990, 176, 38), (7750, 180, 38), (8545, 196, 36), (9620, 262, 24), (10130, 266, 24), (12430, 172, 26), (13640, 182, 32), (14760, 172, 32), (15625, 190, 36), (16405, 196, 32), (17380, 202, 26)))]
    for b in B: b['everyS'] = round(max(b['everyS'], 2 * math.sqrt(2 * b['highM'] / 7.5) + 1.2), 1)      # (all of it down again before the next)
    S['swellBursts'] = B
