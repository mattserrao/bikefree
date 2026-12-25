"""The Buffalo Circuit's hot ground: wild vents on red and yellow crusts (the owner: no pipes), and one that blows as the rider climbs toward it."""
BURST = {'atM': 12850, 'side': 'right', 'lat': 40, 'highM': 78, 'wideM': 30, 'fromM': 12200, 'toM': 12885, 'puffs': 240}
# (the road turns away from the first at km 12.5: this one stands dead ahead for the last bend of the climb)
BURST2 = {'atM': 12990, 'side': 'right', 'lat': 23, 'highM': 58, 'wideM': 20, 'fromM': 12700, 'toM': 13020, 'puffs': 200}


def apply(S, api):
    V = []      # (the crusts round the vents are painted on the ground: paint.py)
    def vent(m, side, lat, high, wide, thick=.6, puffs=9, crust=None):
        V.append({'atM': m, 'side': side, 'lat': lat, 'highM': round(high, 1), 'wideM': round(wide * 1.9, 1), 'thick': thick, 'puffs': puffs})
    for m, s, l, h, w, c in ((11640, 'right', 9.5, 7, 2.6, 'crust_b'), (11960, 'left', 13, 13, 4.4, 'crust_a'), (12040, 'right', 34, 22, 7, 'crust_a'), (12210, 'right', 9, 8, 3, 'crust_b'), (12330, 'left', 24, 18, 6, 'crust_a'), (12420, 'right', 27, 16, 5, 'crust_b'), (12560, 'right', 10, 8, 3, 'crust_b'), (12690, 'left', 22, 24, 7.5, 'crust_a'), (12760, 'right', 24, 14, 4.6, 'crust_b'), (13120, 'left', 26, 26, 8, 'crust_a'), (13290, 'right', 21, 13, 4.4, 'crust_b'), (13450, 'left', 9.5, 8, 3, 'crust_b'), (13640, 'right', 36, 20, 6.5, 'crust_a'), (13860, 'right', 25, 13, 4.4, 'crust_b')): vent(m, s, l, h, w, .75, 20, c)
    for m, s, l, h, w in ((11800, 'right', 130, 40, 13), (12150, 'right', 170, 46, 15), (12500, 'left', 150, 44, 14), (12980, 'left', 190, 52, 17), (13350, 'right', 150, 38, 13), (10900, 'right', 210, 40, 14), (13900, 'left', 170, 34, 12)): vent(m, s, l, h, w, .8, 20)
    S['groundSteam'] = {'vents': V, 'bursts': [BURST, BURST2], 'windDeg': 70, 'sunDeg': [13.5, 88], 'color': '#fffaf2'}
