"""Where everything on the Tremola lies, in the ride's own metres (way.py): the ground, the models and the scene read the same numbers. x, y: metres east and north of the start."""
from . import way

BAR, PON, SETT = 5420, 7050, 7000            # Motto Bartola, the bridge at the foot of the valley, where the setts begin
STACK = (7600, 10700)                        # the twenty-four bends
STREET = (0, 760)                            # Airolo's street
MORTI, HOS, END, FIN = 11290, 11750, way.END, way.END - 60
_x, _y = way.xy(way.END); _hx, _hy = float(way.row(way.END)[4]), float(way.row(way.END)[3])      # the last heading: east, north
def past(f, r): return _x + _hx * f + _hy * r, _y + _hy * f - _hx * r      # f metres on past the finish, r metres to the right of it
# the lakes: name, level, circles (x, y, radius) whose union is the water; the road keeps its own bank
LAKES = {'Lago della Piazza': (2079.6, [(*past(70, -112), 98), (*past(-20, -118), 96), (*past(-78, -112), 70), (*past(150, -78), 72), (*past(205, -36), 50)]),
         'Lago dei Morti': (2041.4, [(*way.xy(11300, 62), 44), (*way.xy(11350, 78), 60), (*way.xy(11410, 84), 58), (*way.xy(11460, 76), 40)])}
SHORE = 13.                                  # no water nearer to the road's middle than this
HOSPICE = (*past(104, 49), 0)
