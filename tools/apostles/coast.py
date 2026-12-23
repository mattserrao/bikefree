"""The sea's side: the stacks, the arch, look-outs, the swell, what swims and floats."""
import math, re
from apostles.stacks import STACKS

LOOKOUTS = [5650, 6290, 6420, 7640, 10230, 12040, 15180, 16010]


def apply(S, api):
    W, put, pinned = api['way'], api['put'], api['pinned']
    S['kits'] = S['kits'] + ['models/apostles/coast.json']
    old = re.compile(r'au_(stack[a-c]?|arch|boardwalk|rocks|surfers)$'); surfers = [p for p in S['place'] if p['asset'] == 'au_surfers']; S['place'] = [p for p in S['place'] if not old.match(p['asset'])]; P = S['place']
    P += [dict(asset=q['model'], atM=q['atM'], side='left', lateralM=-q['right'], yAbs=-.2, rot=(i * 137) % 360, scale=q['scale'], clearM=0, overRoad=True) for i, q in enumerate(STACKS)]
    # the arches off Loch Ard Gorge and at the Sentinel, broadside to the road, where the map has them
    P += [pinned('ap_arch', -38.6490, 143.0680, 306, yAbs=-.2, scale=2.5), pinned('ap_arch', -38.6292, 143.0222, 290, yAbs=-.2, scale=2.7)]
    P += [put('ap_lookout', m, 'left', 18, roadYM=-1.3, clearM=9, keep=True) for m in LOOKOUTS]
    P += surfers[:3]
    P += [dict(asset='ap_whale', atM=m, side='left', lateralM=l, yAbs=.1, rot=r, scale=1.8, clearM=0, overRoad=True) for m, l, r in ((5420, 430, 60), (15830, 640, 80), (15900, 690, 95))]
    P += [put('ap_anchor', 10190, 'left', 12, rot=180, clearM=3, scale=1.1), put('ap_echidna', 14330, 'left', 4.9, rot=70, scale=2, y=.2, clearM=1, overRoad=True)]
    # the swell: at the stacks' feet as the rider passes, on the reef at Loch Ard, and the blowhole in the headland by Sentinel Rock
    B = [dict(atM=q['atM'], right=round(q['right'] + q['r'] * .35), y=0, highM=round(q['h'] * (.62 + .25 * ((i * .618) % 1))), wideM=round(q['r'] * 1.9), everyS=round(8.5 + 3 * ((i * .381) % 1), 1), phase=round((i * .271) % 1, 2), puffs=90, sizeM=round(3 + q['h'] / 13, 1)) for i, q in enumerate(STACKS)]
    B += [dict(atM=10480, right=-560, y=0, highM=22, wideM=26, everyS=9, phase=.3, puffs=34, sizeM=5), dict(atM=16130, right=-84, highM=27, wideM=9, everyS=7.5, phase=.2, puffs=110, sizeM=2.6), dict(atM=15560, right=-200, y=0, highM=34, wideM=24, everyS=10, phase=.7, puffs=70, sizeM=5.5), dict(atM=16560, right=-215, y=0, highM=36, wideM=26, everyS=9.4, phase=.1, puffs=70, sizeM=5.5)]
    B += [dict(atM=m, right=-l, y=.8, highM=10, wideM=3, everyS=11, phase=f, puffs=22, sizeM=2.4) for m, l, f in ((5420, 437, .5), (15830, 647, .15), (15900, 697, .55))]
    for b in B: b['everyS'] = round(max(b['everyS'], 2 * math.sqrt(2 * b['highM'] / 7.5) + 1.2), 1)      # (all of it down again before the next)
    S['swellBursts'] = B
    P += [put('au_rocks', m, 'left', l, clearM=2, scale=s, keep=True) for m, l, s in ((16123, 78, 1.6), (16139, 88, 1.3), (16120, 92, 1.2), (13260, 13, 1), (12780, 12, 1.2), (11780, 14, 1), (15650, 13, 1.1), (16420, 15, 1.2), (8950, 14, 1))]
