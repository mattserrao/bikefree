"""What lies where on the way to Iten, metres as ridden (way.py). + is right of the road, − left."""
# where the land breaks away beside the road (right): [from, to, how far down before the slope runs on, m]. The first is hung on the cliff after the terraces, the second opens out of the forest and goes round under Iten's own brink
DROPS = [(18130, 19230, 200), (24330, 25660, 225)]
BRINK = (26380, 26935)      # the last leg before the town: from it one looks down on the road just ridden, and past it into the valley
RED = [(7260, 12380)]      # the red cliffs: the road runs on a ledge
WALL = (19330, 21980)      # the great wall over the farms, left
FALL, FALL_LAT = 20880, 158      # the waterfall's metre, and how far left of the road
TRACK = dict(m=13905, right=-61, straight=78, r=30, lanes=8)      # Tambach's running track, brought to the road
SCHOOL = dict(m=15660, right=-37, along=46, out=24)
TOWN = (14830, 15440)      # Tambach's street
ITEN = (27090, 27670)      # Iten's street
BIRETWO = (190, 540)
PATH = (22120, 24260)      # the red path the thirty run on, right of the road
FIELDS = (16050, 17760)      # maize terraces
PADS = [('biretwo market', 330, 24, 18, 60)]
# red rock beside the road where the land rises: [from, to, side, height m]
ROCK = [(6860, 7190, -1, 20), (7390, 8240, 1, 21), (9345, 9500, -1, 13), (9590, 9720, -1, 20), (9880, 10240, -1, 20), (10480, 10625, -1, 27), (10930, 11200, -1, 28), (11380, 11730, -1, 22), (18270, 18900, -1, 24), (25060, 25420, -1, 15)]
DECKS = (18420, 24690, 26700)      # look-outs: a terrace of stone over the drop, right
# the runners' paths: [from, to, side, m from the road's middle, m wide, how far they wander]
PATHS = [(780, 2260, 'right', 8.0, 2.2, .5), (16080, 16900, 'left', 7.8, 2.0, .3), (19420, 20420, 'right', 8.0, 2.2, .5), (PATH[0], PATH[1], 'right', 8.9, 3.6, .7), (25700, 26000, 'left', 7.8, 2.0, .3)]
STOPS = ((1130, -1), (2960, 1), (4560, -1), (6330, -1), (8610, 1), (8960, 1), (12290, -1), (14560, -1), (17830, -1), (21720, -1), (22040, -1), (24180, -1))      # a shop by itself at the roadside
