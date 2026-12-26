"""Where the large things stand: (model, metre, side, how far its middle lies from the road's middle, half its width, half its depth, degrees turned, scale). ground.py levels a seat under each; the chapters' scripts put them there."""
from . import way
from .kit import WIDE

FRONT = 8.4      # the shops' front wall
STORE = 18873


def rowof(names, m0, m1, side):
    """shops wall to wall along the bend, from m0 on, none past m1 → [(name, metre, side)]"""
    import math
    w = way(); s = 1 if side == 'right' else -1; out = []; m = m0; prev = None; k = 0
    while True:
        n = names[k % len(names)]
        if prev:
            need = (WIDE[prev] + WIDE[n]) / 2 + .02; p = w.xy(out[-1][1], s * FRONT); m = out[-1][1] + 2
            while math.hypot(w.xy(m, s * FRONT)[0] - p[0], w.xy(m, s * FRONT)[1] - p[1]) < need or m - out[-1][1] < 3: m += .1
        if m + WIDE[n] / 2 > m1: return out
        out.append((n, round(m, 1), side)); prev = n; k += 1


SHOPS = rowof(['ca', 'cb', 'cc', 'cd', 'ce', 'cf', 'cg'], 40, 146, 'right') + rowof(['ce', 'cf', 'cg', 'cb', 'ca', 'cd', 'cc'], 34, 160, 'left')
# closing the view at the end of each short street: model, from metre, so far straight on, right of that line, half width, half depth, turn, scale
ENDS = [('church', 150, 46, 5, 7, 11, 0, 1), ('gristmill', 236, 62, 4, 8.5, 7, 0, 1), ('warehouse', 344, 44, 1, 9, 9, 0, 1)]
BIG = [
    ('blacksmith', 292, 'right', 31, 6, 8, 20, 1), ('octagon', 452, 'right', 23, 8, 9, 0, 1), ('cobblehouse', 520, 'left', 19, 7, 6, 0, 1), ('templehouse', 640, 'right', 28, 15, 11, 0, 1), ('cobblehouse', 1010, 'right', 20, 7, 6, 0, 1), ('templehouse', 1290, 'left', 30, 15, 11, 0, 1), ('dairybarn', 1640, 'right', 44, 14, 18, 40, .9),
    # the towpath: the festival's meadow, the lock keeper's house
    ('giantpumpkin', 2196, 'right', 14.5, 4, 3, 0, 1), ('marquee', 2310, 'right', 24, 12, 6, 0, 1.15), ('lockhouse', 4078, 'right', 17, 6, 5, 0, 1),
    # Newport and Warners
    ('cobblehouse', 5690, 'right', 20, 7, 6, 0, 1), ('church', 6210, 'left', 26, 7, 12, 0, 1), ('feedmill', 7996, 'right', 24, 15, 7, 0, 1),
    # the farm hills
    ('dairybarn', 8620, 'right', 40, 14, 18, 36, .95), ('silos', 8648, 'right', 60, 9, 5, 0, 1), ('dairybarn', 10980, 'left', 42, 14, 18, 40, 1), ('silos', 11010, 'left', 62, 9, 5, 0, 1), ('ciderbarn', 12690, 'left', 23, 6, 8, 0, 1.15), ('dairybarn', 13560, 'left', 44, 14, 18, -36, .9), ('silos', 13534, 'left', 62, 9, 5, 0, .95),
    ('church', 14760, 'left', 28, 7, 12, 0, .95), ('amboymill', 14912, 'left', 21, 8.5, 7, 0, .95),
    # the canal park; the road below the aqueduct; the hill
    ('store', STORE, 'right', 17.6, 10, 8, 0, 1), ('dairybarn', 20632, 'left', 50, 14, 18, 30, .9), ('silos', 20660, 'left', 66, 9, 5, 0, .95), ('dairybarn', 21330, 'right', 42, 14, 18, 40, .9), ('silos', 21358, 'right', 60, 9, 5, 0, .95), ('sugarhouse', 21730, 'left', 23, 6, 8, 14, 1.1)]
_h = lambda side, *q: [(m, side, n, o) for m, n, o in q]
HOMES = _h('left', (292, 'ne_colonial', 12.5), (328, 'ne_victorian', 12.5), (360, 'ne_farmhouse', 12.5), (416, 'ne_victorian', 13), (450, 'ne_colonial', 14), (484, 'ne_farmhouse', 13), (556, 'ne_capecod', 13), (590, 'ne_victorian', 14), (626, 'ne_colonial', 15), (662, 'ne_farmhouse', 14), (700, 'ne_victorian', 14), (740, 'ne_capecod', 14), (782, 'ne_colonial', 15), (826, 'ne_farmhouse', 14), (870, 'ne_victorian', 14), (916, 'ne_colonial', 15), (964, 'ne_capecod', 14), (1016, 'ne_victorian', 14), (1070, 'ne_farmhouse', 15), (1130, 'ne_colonial', 15), (1196, 'ne_victorian', 15), (1370, 'ne_farmhouse', 16), (1450, 'ne_colonial', 17)) + \
    _h('right', (492, 'ne_victorian', 13), (530, 'ne_farmhouse', 13), (570, 'ne_colonial', 14), (700, 'ne_capecod', 14), (742, 'ne_victorian', 14), (788, 'ne_farmhouse', 14), (836, 'ne_colonial', 15), (886, 'ne_victorian', 14), (940, 'ne_capecod', 14), (1072, 'ne_colonial', 15), (1132, 'ne_farmhouse', 15), (1200, 'ne_victorian', 15), (1270, 'ne_capecod', 15), (1350, 'ne_colonial', 16), (1590, 'ne_farmhouse', 18)) + \
    _h('left', (5470, 'ne_colonial', 14), (5510, 'ne_victorian', 14), (5552, 'ne_farmhouse', 14), (5640, 'ne_capecod', 14), (5700, 'ne_colonial', 15), (5860, 'ne_victorian', 15), (5930, 'ne_farmhouse', 14), (5974, 'ne_colonial', 14), (6016, 'ne_victorian', 14), (6058, 'ne_capecod', 14), (6100, 'ne_store', 11), (6300, 'ne_colonial', 14), (6342, 'ne_victorian', 14), (6386, 'ne_farmhouse', 14), (6440, 'ne_capecod', 15)) + \
    _h('right', (5490, 'ne_capecod', 14), (5532, 'ne_farmhouse', 14), (5610, 'ne_victorian', 14), (5780, 'ne_colonial', 15), (5950, 'ne_victorian', 14), (5994, 'ne_farmhouse', 14), (6040, 'ne_colonial', 14), (6086, 'ne_store', 11), (6180, 'ne_store', 11), (6250, 'ne_victorian', 14), (6320, 'ne_farmhouse', 14), (6366, 'ne_colonial', 14), (6420, 'ne_victorian', 14)) + \
    _h('left', (6900, 'ne_farmhouse', 18), (7440, 'ne_colonial', 18), (8960, 'ne_capecod', 18), (9720, 'ne_victorian', 18), (10920, 'ne_farmhouse', 19), (11900, 'ne_colonial', 18), (12740, 'ne_farmhouse', 18), (13630, 'ne_farmhouse', 19), (14240, 'ne_victorian', 18), (14600, 'ne_colonial', 14), (14646, 'ne_victorian', 14), (14694, 'ne_farmhouse', 14), (15010, 'ne_capecod', 14), (15056, 'ne_victorian', 14), (15110, 'ne_colonial', 15), (15470, 'ne_farmhouse', 16), (20580, 'ne_farmhouse', 19), (21470, 'ne_capecod', 18)) + \
    _h('right', (7180, 'ne_victorian', 18), (8560, 'ne_farmhouse', 19), (9560, 'ne_colonial', 19), (11560, 'ne_farmhouse', 18), (14010, 'ne_capecod', 18), (14620, 'ne_farmhouse', 14), (14668, 'ne_capecod', 14), (14720, 'ne_store', 12), (14990, 'ne_colonial', 14), (15036, 'ne_farmhouse', 14), (15086, 'ne_victorian', 14), (15260, 'ne_colonial', 16), (21270, 'ne_farmhouse', 19))
CREEK = 14874      # where the road crosses Nine Mile Creek, under the covered bridge
LOCK, LOW = 4060, 3560
