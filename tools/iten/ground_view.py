"""The wood stands back along the line from the square at Iten over the brink to the valley (the finish view): a widening lane of clearings."""
import math
from . import way


def view():
    x, z = way.plan(way.END); out = []
    for d in range(520, 1500, 60):
        for b in (92, 98, 104, 110, 116):
            la, lo = way.latlon(x + d * math.sin(math.radians(b)), z - d * math.cos(math.radians(b))); out.append({'lat': la, 'lon': lo, 'widthM': round(26 + d * .055)})
    return out
