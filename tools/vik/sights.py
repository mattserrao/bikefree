"""The great sights as the ride shows them: name, the place on the squeezed map, how high and how wide, for the check in tools/polish/ride_check.mjs."""
from vik import plan
from vik.squeeze import ll


def sights(sight):
    S = lambda n, x, y, h, w, foot: {**sight(n, *[round(float(v), 5) for v in ll(x, y)], heightM=h, wideM=w), 'footM': foot}
    return [S('Skógafoss', *plan.FOSS['at'], 91, 34, 26), S('Sólheimajökull', -10040, 8260, 90, 500, 37), S('Dyrhólaey', *plan.ARCH['at'], 96, 300, 0), S('Reynisdrangar', *plan.STACKS['at'], 105, 300, 0)]
