"""[pittsburgh showcase, third polish, 23 Dec 2026] The city's third round: game night at the ballpark, the mills at work, houses that keep out of the streets, a few landmarks made again. apply(S, api) last of the area files.
Its things: city_kit.py; what hangs in the air: js/world/toolbox/atmosphere/city-haze.js."""
import math
from pghoakland.buildings import Way
from pghoakland import buildings as B_


class Frame:
    """A thing's own metres on the map: x along its front, z behind it, turned by yaw (degrees, three's y)."""
    def __init__(s, x, z, yaw, y): a = math.radians(yaw); s.x, s.z, s.c, s.s, s.yaw, s.y = x, z, math.cos(a), math.sin(a), yaw, y
    def __call__(s, x, z): return (s.x + x * s.c + z * s.s, s.z + z * s.c - x * s.s)


def apply(S, api):
    B_.ROOT = api['ROOT']; W = Way(api['ROOT']); T = S['street']; T.setdefault('kits', []).append('models/pittsburgh/city.json'); S['cityHaze'] = {'glows': [], 'beams': [], 'steam': []}
    ballpark(S, W); sisters(S, W)


def put(S, F, asset, x=0, z=0, y=0, rot=0, m=1500, **o):
    X, Z = F(x, z); S['street']['items'].append({'asset': asset, 'atM': m, 'side': 'left', 'lat': 0, 'r': .1, 'xz': [round(X, 2), round(Z, 2)], 'yaw': round(F.yaw + rot, 2), 'y': round(F.y + y, 2), **o})


def ballpark(S, W):
    """The ballpark by the Clemente Bridge, its open side to the river: the bowl in like pieces, the lit field, the front on Federal Street; masts, their glow and beams, and all of it in the river."""
    from pghoakland.city_kit import MOD, X1, Z1, IN, RC, FRONT
    F = Frame(-2640, -1095, 13.13, 224.0); C, H = S['cityBlocks'], S['cityHaze']; C['baked']['skip'].append('pnc-park'); C['baked'].get('lamps', {}).pop('pnc-park', None); p = lambda asset, *a, **o: put(S, F, asset, *a, **o); c = IN + RC
    for k in range(round((X1 - c) / MOD)): p(f'bp_seat{k % 2 + 1}', c + (k + .5) * MOD, IN)
    for k in range(round((Z1 - c) / MOD)): p(f'bp_seat{k % 2 + 1}', IN, c + (k + .5) * MOD, rot=90)
    [p('bp_corner', c, c, rot=k * 18) for k in range(5)]; p('bp_endx', X1, IN); p('bp_endz', IN, Z1); p('bp_field'); p('bp_left', y=.5); X, z0, z1, n = FRONT; w = (z1 - z0) / n
    for k in range(n): p('bp_gate' if abs(k - n // 2) < 2 else 'bp_bay', X, z0 + (k + .5) * w, y=.5, rot=-90)
    for name, x, z, y, h in (('bp_side1', 126.5, 40.5, .5, 14.5), ('bp_side2', -84, 80, 0, 31)):      # the two rotundas
        for k in range(12): a = math.radians(k * 30); p(name, x - math.sin(a) * 10.5, z - math.cos(a) * 10.5, y=y, rot=k * 30)
        p('bp_cap', x, z, y=y + h + 1)
    p('bp_board', 44, -92, y=52, rot=180 - 24)
    M = [(-102, -8), (-102, 48), (-79, -79), (4, -101), (70, -101), (128, -46), (100, 54)]; at = lambda x, z, y: [round(v, 1) for v in (F(x, z)[0], F.y + y, F(x, z)[1])]
    for i, (x, z) in enumerate(M):
        rot = math.degrees(math.atan2(-(18 - x), -(18 - z))); p('bp_tower', x, z, rot=rot, y=.4 if x > 90 else 0); d = math.hypot(18 - x, 18 - z); ux, uz = (18 - x) / d, (18 - z) / d; top = at(x + ux * 2.4, z + uz * 2.4, 51.5)
        H['glows'] += [[*top, 26, '#dfeaff', .62], [*top, 9, '#fff6e2', .8]]; H['beams'].append([*top, *at(x + ux * d * .92, z + uz * d * .92, 3), 4.5, 30, '#c9dcff', .20])
    H['glows'] += [[*at(20, 10, 14), 118, '#a8c8ea', .26], [*at(-40, -40, 34), 86, '#ffd9a0', .16]]
    # the map's own sheds and trees in its grounds go; the bar street's houses to the north-east stay
    C['areas'].append({'pts': [W.ll(*F(x, z)) for x, z in ((-140, -112), (99, -112), (99, -36), (143, -36), (143, 60), (70, 112), (-140, 112))], 'drop': True})
    rect = lambda x0, x1, z0, z1: [[round(v, 1) for v in F(x, z)] for x, z in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))]; A = C['riverLights'].setdefault('add', [])
    A += [{'pts': rect(-96, -52, -96, 80), 'top': 262, 'color': [1, .80, .52], 'k': .75}, {'pts': rect(-52, 92, -96, -52), 'top': 262, 'color': [1, .84, .60], 'k': .8}, {'pts': rect(30, 58, -100, -88), 'top': 282, 'color': [1, .74, .36], 'k': 1}, {'pts': rect(116, 138, -36, 52), 'top': 239, 'color': [1, .74, .42], 'k': .9}] + [{'pts': rect(x - 7, x + 7, z - 7, z + 7), 'top': 276, 'color': [1, .97, .92], 'k': 1} for x, z in M]


def sisters(S, W):
    """The third of the Three Sisters, upriver: the Warhol Bridge's own model again in her place, with the same lights; the two ridden ones without the old lanterns inside the new."""
    B = S['cityBlocks']['baked']; B['skip'].append('bridge-rachel-carson-bridge'); B['lanterns'] = ['bridge-roberto-clemente-bridge', 'bridge-andy-warhol-bridge']; la, lo = 40.446667 - .5 * 7.5 / 111320, -79.99975 + 1.3 / 84700
    turn = math.atan2(17.55, 64.38) * 0 + math.atan2(48.9, 129.2) - math.atan2(35.1, 128.75); dy = 1.6; B.setdefault('repeat', {})['bridge-andy-warhol-bridge'] = [{'at': [round(la, 6), round(lo, 6)], 'turn': round(turn, 4), 'k': 1.03, 'dy': dy}]
    x, z = W.to(la, lo); F = Frame(x, z, math.degrees(math.atan2(48.9, 129.2)) - 90, 221.8 + dy); m = 2045      # (x along the bridge)
    for q in (-1, 1):
        put(S, F, 'sis_chain2', 0, q * 7.0, m=m, scale=1.03)
        for t in (-68.7, 68.7): put(S, F, 'sis_tower', t, q * 7.15, m=m, scale=1.03)
        for k in range(10):
            s = -123.6 + 27.16 * k
            if min(abs(s - 68.7), abs(s + 68.7)) > 5: put(S, F, 'sis_lamp', s, q * 9.86, rot=180 if q < 0 else 0, m=m)
