"""The great sights as the ride shows them: name, the place on the squeezed map, how high and how wide, for the check in tools/polish/ride_check.mjs."""
from jokulsarlon import plan
from jokulsarlon.ice import xy
from jokulsarlon.squeeze import ll


def sights(sight):
    S = lambda n, x, y, h, w, foot: {**sight(n, *[round(float(v), 5) for v in ll(x, y)], heightM=h, wideM=w), 'footM': foot}
    return [S('Svartifoss', *plan.FALL['at'], 28, 100, 26), S('Kvíárjökull', *xy(5905, -45), 40, 420, 13), S('Fjallsjökull', -6120, -2080, 52, 1500, 9), S('Jökulsárlón', *xy(17500, -110), 21, 700, 1.8)]
