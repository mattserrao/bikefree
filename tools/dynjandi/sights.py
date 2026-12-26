"""The great sights as the ride shows them, for the check in tools/polish/ride_check.mjs: name, the place on the squeezed map, how high and how wide."""
from dynjandi import land, plan
from dynjandi.squeeze import ll


def sights(sight):
    x, y = land.fall_xy(70, 0); la, lo = ll(x, y); return [{**sight('Dynjandi', round(float(la), 5), round(float(lo), 5), heightM=162, wideM=150), 'footM': 52}]
