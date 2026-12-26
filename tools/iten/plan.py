"""What lies where on the way to Iten, metres as ridden (way.py). + is right of the road, − left."""
# where the land breaks away beside the road (right): [from, to, how far down before the slope runs on, m]. The first is hung on the cliff after the terraces, the second opens out of the forest and goes round under Iten's own brink
DROPS = [(18130, 19230, 200), (24330, 25660, 225)]
BRINK = (26380, 26935)      # the last leg before the town: from it one looks down on the road just ridden, and past it into the valley
RED = [(7260, 12380)]      # the red cliffs: the road runs on a ledge
WALL = (19330, 21980)      # the great wall over the farms, left
FALL, FALL_LAT = 20880, 130      # the waterfall's metre, and how far left of the road
TRACK = dict(m=13905, right=-61, straight=78, r=30, lanes=8)      # Tambach's running track, brought to the road
SCHOOL = dict(m=15660, right=-37, along=46, out=24)
TOWN = (14830, 15440)      # Tambach's street
ITEN = (27090, 27670)      # Iten's street
BIRETWO = (190, 540)
PATH = (22120, 24260)      # the red path the thirty run on, right of the road
FIELDS = (16050, 17760)      # maize terraces
PADS = ((12540, 13, 18, 12), (12664, 21, 16, 14), (13320, -19, 26, 18), (16330, 19, 26, 18), (22880, -19, 26, 18), (3520, 21, 20, 16), (12842, 17, 20, 14))      # even ground under a farm: metre, m right of the road, along, out
# red rock beside the road where the land rises: [from, to, side, height m]
ROCK = [(6860, 7190, -1, 20), (7390, 8240, 1, 21), (9345, 9500, -1, 13), (9590, 9720, -1, 20), (9880, 10240, -1, 20), (10480, 10625, -1, 27), (10930, 11200, -1, 28), (11380, 11730, -1, 22), (18270, 18900, -1, 24), (25060, 25420, -1, 15)]
DECKS = (18420, 24690, 26700)      # look-outs: a terrace of stone over the drop, right
# the runners' paths: [from, to, side, m from the road's middle, m wide, how far they wander]
PATHS = [(780, 2260, 'right', 8.0, 2.2, .5), (16080, 16900, 'left', 7.8, 2.0, .3), (19420, 20420, 'right', 8.0, 2.2, .5), (PATH[0], PATH[1], 'right', 8.9, 3.6, .7), (25700, 26000, 'left', 7.8, 2.0, .3)]
SANDS = ((2680, 21), (5380, 15))      # rivers of sand that cross under the road
TRACKS = [(700, 1, 90, 12), (1236, -1, 70, 8), (1900, 1, 80, -10), (3300, 1, 90, 14), (4230, -1, 60, -8), (12420, 1, 70, 10), (12700, 1, 60, -12), (12990, -1, 60, 8), (13180, 1, 70, 6), (16320, 1, 40, 8), (17320, 1, 50, 10), (19700, 1, 80, -12), (20140, 1, 60, 8), (22860, -1, 60, 10), (24030, -1, 50, -8), (25760, -1, 60, 10), (26150, -1, 50, -10), (27307, -1, 88, 0, 5.0), (27307, 1, 88, 0, 5.0), (15316, -1, 60, 4, 4.0)]      # (metre, side, how far out, degrees it is turned)
STOPS = ((1130, -1), (2960, 1), (4560, -1), (6330, -1), (8610, 1), (8960, 1), (12290, -1), (14560, -1), (17830, -1), (21720, -1), (22040, -1), (24180, -1))      # a shop by itself at the roadside
