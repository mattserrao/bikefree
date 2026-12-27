"""Where everything on the Tremola lies, in the ride's own metres (way.py): the ground, the models and the scene read the same numbers. x, y: metres east and north of the start."""
from . import way

BAR, PON, SETT = 5420, 7050, 7000            # Motto Bartola, the bridge at the foot of the valley, where the setts begin
STACK = (7600, 10700)                        # the twenty-four bends
STREET = (0, 760)                            # Airolo's street
MORTI, HOS, END, FIN = 11290, 11750, way.END, way.END - 60
_x, _y = way.xy(way.END); _hx, _hy = float(way.row(way.END)[4]), float(way.row(way.END)[3])      # the last heading: east, north
def past(f, r): return _x + _hx * f + _hy * r, _y + _hy * f - _hx * r      # f metres on past the finish, r metres to the right of it
# the lakes: name, level, circles (x, y, radius) whose union is the water; the road keeps its own bank
LAKES = {'Lago della Piazza': (2085.2, [(*past(75, -128), 98), (*past(-20, -150), 92), (*past(-110, -160), 80), (*past(150, -90), 74), (*past(205, -40), 56)]),
         'Lago dei Morti': (way.h(11290) - 1.9, [(*way.xy(11250, 62), 46), (*way.xy(11310, 78), 62), (*way.xy(11380, 84), 58), (*way.xy(11440, 74), 40)])}
SHORE = 13.                                  # no water nearer to the road's middle than this
HOSPICE = (*past(118, 40), 0)
