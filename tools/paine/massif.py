"""The Towers and the Horns as heights over the plan: rock(x, y) → (height above the sea, which rock it is), metres east and north of the Horns' great summit.
One surface without an underside or a loose edge, sunk deep into the land all round, so nothing can gape (the old skin of the whole range had torn open where its rim was pushed under the hills: black holes on the snow).
Larger than life, as the owner wants them: about one and a half times their height, and broad. The Towers' row is turned across the road's line of sight, so all three stand apart in every view of the ride."""
import math
import numpy as np

HORNS = (-50.9796, -73.0215); TOWERS = (-50.9535, -72.9905); K = 6378137 * math.pi / 180; KX = K * math.cos(math.radians(HORNS[0]))
xy = lambda la, lo: ((lo - HORNS[1]) * KX, (la - HORNS[0]) * K)
latlon = lambda x, y: (HORNS[0] + y / K, HORNS[1] + x / KX)
TX, TY = xy(*TOWERS); A = (.669, .743); B = (.85, .527)      # A: along the Horns' front; B: along the Towers' row (east-north-east)
at = lambda s, d=0.: (A[0] * s - A[1] * d, A[1] * s + A[0] * d)      # s to the right as the rider sees them, d behind
to = lambda s, d=0.: (TX + B[0] * s - B[1] * d, TY + B[1] * s + B[0] * d)
# profiles: share of the half width → how far down from the top to the foot
PILLAR = ([0, .30, .42, .48, .55, .65, .78, .92, 1.08, 1.45, 2.0], [0, .015, .05, .14, .32, .52, .71, .84, .92, 1.0, 1.12])      # (blunt head, sheer walls)
BLOCK = ([0, .55, .74, .80, .86, .93, 1.0, 1.35, 1.9], [0, .05, .11, .30, .52, .72, .84, 1.0, 1.14])      # (a broad buttress: a shoulder, a wall)
HORN = ([0, .10, .17, .30, .44, .58, .76, 1.0, 1.5], [0, .035, .13, .27, .47, .72, .89, 1.0, 1.16])      # (shoulders on the way down: not a cone)      # (a bull's horn: sharp, but not a cone)
FLANK = ([0, .20, .42, .60, .72, .80, .90, 1.0, 1.35, 1.9], [0, .04, .12, .24, .44, .62, .76, .85, 1.0, 1.14])      # (the same, but its top slopes away to all sides)
# (x, y), top, half width, squash (depth to width), turn, foot, profile, corners (2 round, 4 square), lean of the head (m), kind, slant of the cut across the head
PINK, PALE, DARK, SPUR = 0, 1, 2, 3
def _rocks():
    a, b = math.atan2(A[1], A[0]), math.atan2(B[1], B[0]); q = []
    for (s, d), top, w, sq, tn, lean, cut in (((-960, 40), 4020, 620, .80, .12, (60, 0), (-.55, .1)), ((30, -60), 4300, 590, .86, -.18, (-50, 10), (.62, -.1)), ((980, 90), 3720, 560, .84, .24, (40, 0), (.75, .15))): q.append((to(s, d), top, w, sq, b + tn, 1700, PILLAR, 3.6, lean, PINK, cut))
    N = (0, 0); q.append((to(-1860, 260), 2880, 640, .8, b, 1600, BLOCK, 2.6, N, SPUR, (.35, 0))); q.append((to(1800, 260), 2700, 600, .8, b, 1500, BLOCK, 2.6, N, SPUR, (.4, 0)))      # (the dark shoulders either side)
    q.append((at(0, 0), 3330, 1330, .62, a, 1500, FLANK, 2.8, N, PALE, N)); q.append((at(420, 40), 3980, 900, .60, a + .1, 2400, HORN, 2.9, (240, 0), PALE, (.8, .1))); q.append((at(-500, 20), 3600, 760, .66, a - .1, 2400, HORN, 2.9, (-210, 0), PALE, (-.75, .1)))
    q.append((at(1700, 60), 2820, 760, .74, a + .1, 1450, FLANK, 2.8, N, PALE, N)); q.append((at(1760, 80), 3400, 620, .74, a, 2050, HORN, 2.8, (190, 0), PALE, (.7, 0)))
    q.append((at(-1720, 120), 2760, 760, .7, a, 1450, FLANK, 2.8, N, PALE, N)); q.append((at(-1660, 140), 3080, 600, .8, a, 2100, HORN, 2.3, (-120, 0), PALE, N))
    return q
ROCKS = _rocks(); PH = np.random.default_rng(11).uniform(0, math.tau, (len(ROCKS), 6))
tri = lambda v: np.abs((v / math.pi) % 2 - 1) * 2 - 1


def rock(x, y):
    """(height, kind, how deep in a crack 0–1, share of the way up) of the rock over each point; −1e9 where none is near"""
    x, y = np.asarray(x, float), np.asarray(y, float); H = np.full(x.shape, -1e9); kind = np.zeros(x.shape, int); crack = np.zeros(x.shape); up = np.zeros(x.shape)
    for (c, top, w, sq, tn, foot, prof, n, lean, kd, cut), p in zip(ROCKS, PH):
        dx, dy = x - c[0], y - c[1]; u, v = dx * math.cos(tn) + dy * math.sin(tn), (dy * math.cos(tn) - dx * math.sin(tn)) / sq; r0 = np.hypot(u, v) / w; near = r0 < 2.4
        hd = np.exp(-(r0 / .45) ** 2); u, v = u - lean[0] * hd, v - lean[1] * hd      # (the head leans, the foot stays)
        th = np.arctan2(v, u); d = (np.abs(u / w) ** n + np.abs(v / w) ** n) ** (1 / n); big, small = tri(th * 3 + p[0]), tri(th * 8 + p[1] + d * .5); rib = 1 + (.085 * big + .055 * small + .03 * tri(th * 19 + p[2])) * np.clip(d * 2.4, 0, 1); t = d * rib + .012 * np.sin(d * 23 + p[3])
        drop = np.interp(t, *prof); drop = drop + np.where(prof is HORN, 0, .035 * np.clip(1 - d / .5, 0, 1) * (1 + np.cos(th - p[4]))) + .016 * np.sin(u / 61 + p[5]) * np.sin(v / 47 + p[2]) * np.clip(1.2 - t, 0, 1); h = top - (top - foot) * drop
        if cut != (0, 0): h = np.minimum(h, top - np.maximum(0, cut[0] * u + cut[1] * v + .10 * w * abs(cut[0])) * 1.5)      # (the head sliced off aslant along one joint)
        h = np.where(near, h, -1e9); q = h > H
        H = np.where(q, h, H); kind = np.where(q, kd, kind); crack = np.where(q, np.clip(-small - .25, 0, 1) * np.clip(t * 3 - 1, 0, 1), crack); up = np.where(q, 1 - drop, up)
    return H, kind, crack, up


def shoulders(x, y, h):
    """The land under and before them: raised under each sight, so the walls grow out of a mountain; the summit in front (Almirante Nieto) lowered, so the Towers stand clear over it."""
    x, y, h = np.asarray(x, float), np.asarray(y, float), np.asarray(h, float); bump = lambda c, r, p=1.35: np.exp(-(np.hypot(x - c[0], y - c[1]) / r) ** p)
    nx, ny = xy(-50.9775, -72.9585); ex, ey = xy(-50.966, -72.972); k = np.maximum(np.exp(-(((x - nx) / 2500) ** 2 + ((y - ny) / 2500) ** 2) ** 1.6), np.exp(-(((x - ex) / 1900) ** 2 + ((y - ey) / 1700) ** 2) ** 1.6)); low = 620 + (h - 620) * .27; h = np.where(h > 620, h + (low - h) * k, h)
    sx, sy = xy(-51.0030, -73.0180); k = np.exp(-(((x - sx) / 2500) ** 2 + ((y - sy) / 1850) ** 2) ** 1.7); h = np.where(h > 560, h + (560 + (h - 560) * .30 - h) * k, h)      # (the spur south of the Horns, which hid their walls and the Towers from the finish)
    rib = lambda c, n, ph: 1 + .13 * np.sin(np.arctan2(y - c[1], x - c[0]) * n + ph)
    for c, top, r, n, ph in ((at(0, 60), 1980, 1180, 7, 1.), (at(1650, 80), 1720, 900, 6, 2.), (at(-1650, 100), 1950, 1050, 6, .4), (to(0, 60), 2050, 1500, 7, 2.6), (to(-1700, 260), 1800, 900, 5, .2), (to(1700, 260), 1950, 950, 5, 1.2)):
        d = np.hypot(x - c[0], y - c[1]) / r * rib(c, n, ph); h = h + np.maximum(0, top - h) * np.exp(-d ** 1.7 * 1.05)
    px, py = xy(-50.9925, -73.0930); d = np.hypot((x - px) / 1.25, y - py) / 1700 * rib((px, py), 6, .8); return h + np.maximum(0, 3350 - h) * np.exp(-d ** 1.25 * 1.15)      # (Paine Grande, the great white mass at the left)
