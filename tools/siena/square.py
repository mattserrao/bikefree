"""The Campo's plan on the map: u metres north-east along the town hall's front, f metres out from it (kit.py's own axes)."""
import math
PIN, TURN = (43.318082, 11.332053), 50.6; _a = math.radians(TURN); OUT, ALONG = (-math.sin(_a), math.cos(_a)), (math.cos(_a), math.sin(_a)); R = 6378137 * math.pi / 180; KX = R * math.cos(math.radians(PIN[0]))      # (east, north)
def loc(u, f): return round(PIN[0] + (u * ALONG[1] + f * OUT[1]) / R, 7), round(PIN[1] + (u * ALONG[0] + f * OUT[0]) / KX, 7)
def plan(la, lo): e, n = (lo - PIN[1]) * KX, (la - PIN[0]) * R; return e * ALONG[0] + n * ALONG[1], e * OUT[0] + n * OUT[1]
