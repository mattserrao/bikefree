"""The great sights as the ride shows them: name, the place on the squeezed map, how high and how wide, for the check in tools/polish/ride_check.mjs."""
from jokulsarlon import plan
from jokulsarlon.squeeze import ll


def sights(sight):
    S = lambda n, x, y, h, w, foot: {**sight(n, *[round(float(v), 5) for v in ll(x, y)], heightM=h, wideM=w), 'footM': foot}
    return [S('Svartifoss', *plan.FALL['at'], 28, 100, 26), S('Kvíárjökull', -8330, -7215, 58, 420, 13), S('Fjallsjökull', -6120, -2080, 52, 1500, 9), S('Jökulsárlón', -1100, 330, 22, 1100, 1.8)]
