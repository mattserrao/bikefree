"""The sea's side: the sculpted cliffs, stacks and arches (rock_kit.py), look-outs on the headlands, the swell, the stack that falls, the whales that leap close in."""
import math, re
from apostles.stacks import STACKS, FALL, ARCHES, WRECK, BRIDGE

# a deck out on every headland: (metre, metres left of the road)
LOOKOUTS = [(5300, 128), (6120, 140), (6985, 122), (7745, 122), (8545, 150), (9480, 190), (10120, 216), (13300, 112), (12690, 104), (15625, 122), (16408, 132)]

STAIR = (2779.5, 1236.0, 336)      # (Gibson Steps, x and z on the plan: the near flank of the headland at 6,033, seen all the way from 5,500)


def apply(S, api):
    W, put, pinned = api['way'], api['put'], api['pinned']; head = lambda m: W.head(m)
    S['kits'] = S['kits'] + ['models/apostles/coast.json']; S['sculptedRock'] = {'file': 'models/apostles/rock.bin.gz', 'nearM': 210, 'farM': 760, 'reachM': 4600, 'phone': {'_vrachosbeds': .34}}
    old = re.compile(r'au_(stack[a-c]?|arch|boardwalk|rocks|surfers)$'); S['place'] = [p for p in S['place'] if not old.match(p['asset'])]; P = S['place']
    P += [put('ap_lookout', m, 'left', l, clearM=9, keep=True) for m, l in LOOKOUTS]
    # the timber bridge over the Sherbrooke River (its slab is the scene's own quay), the Loch Ard on her rocks, Gibson Steps on the headland's near face
    S['bridges'] = [{'fromM': BRIDGE[0], 'toM': BRIDGE[1], 'style': 'quay', 'name': 'Sherbrooke River'}]; a, b = BRIDGE
    P += [put('ap_bent', a - 3 + 6 * i, sd, 4.62, roadYM=0, clearM=0, keep=True, overRoad=True, rot=90) for i in range(int((b - a) / 6) + 3) for sd in ('left', 'right')]
    P += [pinned('ap_wreck', *W.at(WRECK[0], WRECK[1]), round(head(WRECK[0]) + 24) % 360, yAbs=2.6, scale=1.6), pinned('ap_stair', *W.ll(*STAIR[:2]), STAIR[2], yAbs=1.2)]
    # the swell: at every stack's seaward foot, on the arches, at the headlands' points
    B = [dict(atM=m, right=round(r - R * .5), y=0, highM=round(H * (.30 + .20 * ((i * .618) % 1))), wideM=round(R * 1.15), everyS=round(8.5 + 3 * ((i * .381) % 1), 1), phase=round((i * .271) % 1, 2), puffs=80, sizeM=round(3.2 + H / 26, 1)) for i, (m, r, H, R, _) in enumerate(STACKS) if m > 0]
    B += [dict(atM=m, right=r - 20, y=0, highM=26, wideM=24, everyS=9.6, phase=.3 * i, puffs=70, sizeM=5) for i, (m, r, *_) in enumerate(ARCHES)]
    B += [dict(atM=m, right=-l, y=0, highM=h, wideM=22, everyS=9.2 + (i % 3), phase=round((i * .37) % 1, 2), puffs=70, sizeM=5.2) for i, (m, l, h) in enumerate(((5320, 176, 30), (6130, 200, 34), (6990, 176, 38), (7750, 180, 38), (8545, 196, 36), (9620, 262, 24), (10130, 266, 24), (12180, 150, 26), (12690, 152, 28), (13260, 160, 32), (13850, 170, 32), (14760, 172, 32), (15625, 190, 36), (16405, 196, 32), (17380, 202, 26)))]
    B += [dict(atM=WRECK[0] + d, right=WRECK[1] - 13, y=0, highM=h, wideM=14, everyS=e, phase=f, puffs=70, sizeM=4) for d, h, e, f in ((-30, 21, 8.4, .1), (18, 26, 9.6, .55))]
    for b in B: b['everyS'] = round(max(b['everyS'], 2 * math.sqrt(2 * b['highM'] / 7.5) + 1.2), 1)      # (all of it down again before the next)
    S['swellBursts'] = B
