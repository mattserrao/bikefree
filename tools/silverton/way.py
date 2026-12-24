"""The road of Silverton in metres, for every part: at(m, lat) → (lat, lon) of a point lat metres right of the road (− left). One earth for all: the engine's (js/world/toolbox/core/geo.js)."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from japan_scenes import line

KY = 6378137 * math.pi / 180
L = line('silverton'); LAT0 = sum(p[0] for p in L) / len(L); KX = KY * math.cos(math.radians(LAT0)); END = (len(L) - 1) * 10
XY = [((p[1] - L[0][1]) * KX, (p[0] - L[0][0]) * KY) for p in L]      # (east, north of the start, in metres)


def heading(m):
    i = min(len(XY) - 1, max(0, int(m / 10))); a, b = XY[max(0, i - 2)], XY[min(len(XY) - 1, i + 3)]; n = math.hypot(b[0] - a[0], b[1] - a[1]); return (b[0] - a[0]) / n, (b[1] - a[1]) / n
def xy(m, lat=0):
    q = max(0, min(END - .01, m)) / 10; i = int(q); t = q - i; fx, fy = heading(m); x, y = (XY[i][k] + (XY[i + 1][k] - XY[i][k]) * t for k in (0, 1)); return x + fy * lat + fx * (m - max(0, min(END, m))), y - fx * lat + fy * (m - max(0, min(END, m)))
def geo(x, y): return L[0][0] + y / KY, L[0][1] + x / KX
def at(m, lat=0): return geo(*xy(m, lat))
def high(m): q = max(0, min(END - .01, m)) / 10; i = int(q); return L[i][2] + (L[i + 1][2] - L[i][2]) * (q - i)
