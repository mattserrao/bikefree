"""Where everything lies on the Bealach na Bà, in metres of the ride (way.py) or on the plan (x east, z south of the route's middle): one list for the ground (ground.py), the rock (rock_kit.py), Skye (skye.py) and the scene."""
import numpy as np

# ---- the corrie: red sandstone in level beds. Bands of rock, each a ledge of grass and a wall over it, cut into both sides of the valley by height alone
BED = 56.            # from one ledge to the next (m)
LEDGE = .60          # the share of a band's width that is ledge
RISE = .20           # the share of its height the ledge climbs
DIP = (.020, -.012)  # the beds lean a little: metres down per metre east, south
CORRIE = (6750, 9560)      # the stretch of road between the walls
# how far the hill on each side is drawn nearer (metres of the ride, metres nearer)
NEAR_LEFT = [(6700, 0), (7000, 150), (7350, 240), (8000, 250), (8350, 240), (8700, 130), (9100, 60), (9500, 0)]
NEAR_RIGHT = [(6750, 0), (7050, 50), (7500, 55), (7800, 30), (8000, 0), (8550, 0), (8750, 70), (9050, 80), (9300, 45), (9480, 0)]
TALL_LEFT = 1.42      # Meall Gorm stands this much taller over the valley floor

# ---- the hairpins: the bends' tips
TIPS = (9705, 9885, 9995, 10220)
STACK = (9440, 10420)

# ---- the loch under the buttress, drawn down to the road (its shore on the plan), and its level
LOCH = [(3905, 1086), (3985, 1078), (4008, 1010), (3960, 900), (3885, 760), (3800, 600), (3720, 420), (3600, 280), (3400, 90), (3270, 60), (3200, 180), (3230, 330), (3330, 480), (3480, 640), (3620, 790), (3720, 920), (3800, 1030), (3860, 1078)]
LOCH_Y = 112.0

# ---- Skye, brought to about 14 km from the pass (the owner's choice): the ridge from north to south, (x, z, height, how far its top is level)
SKYE_X = (-15080, -11300); SKYE_Z = (-7400, 6600)

# ---- where the land beside the road is let down for the view: from, to, side, how far over the road it may stand, how it falls away (m per m), out to how many metres
OPEN = [(4780, 4990, 'right', 0., .06, 260), (10960, 11330, 'left', -.2, .05, 520), (11330, 12120, 'left', .2, .05, 420), (12120, 12560, 'left', .2, .09, 420), (12560, 14900, 'left', .2, .04, 380), (16900, 18520, 'left', .6, .02, 260), (16900, 19100, 'right', 0., .05, 420), (19240, 19720, 'left', .4, .0, 90)]
# and straight ahead: metre, compass bearing, half its width in degrees, how far, how fast the line falls
LINES = [(11180, 268, 34, 2600, .045), (12480, 282, 20, 2500, .05), (12900, 268, 26, 2500, .05), (13480, 276, 24, 2600, .035), (13900, 285, 18, 2600, .035), (17000, 262, 26, 2200, .035), (17900, 256, 26, 2200, .035), (18700, 254, 24, 1500, .03)]
