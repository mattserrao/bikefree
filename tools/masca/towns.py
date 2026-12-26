"""The streets: Santiago at the start, Las Portelas where the map has it (km 12.4–13.3), the sliced volcano and El Palmar with its church, Buenavista's close white street. Houses wall to wall on level ground, pavements of dark basalt, palms; vines and walls between the villages."""
import random
from . import build as B, land as L, way as W
from .build import pin, put
from .ravines import terraces
WALL = ['tapia_b', 'tapia_p', 'tapia', 'mc_muro']


def dress(S, a, b, seed, every=17, skip=()):
    R = random.Random(seed); m = a
    while m < b:
        if not any(p < m < q for p, q in skip): put(S, R.choice(('macetas', 'macetas', 'banco', 'aloe', 'buganvilla', 'gato', 'tinaja')), m, R.choice(('left', 'right')), 7.3, y=round(W.ele(m) + .145, 2))
        m += R.uniform(.7, 1.3) * every
    for i, m in enumerate(range(int(a) + 24, int(b), 44)):
        if not any(p < m < q for p, q in skip): put(S, 'farol', m, ('left', 'right')[i % 2], 5.7, y=round(W.ele(m) + .145, 2))


def apply(S, api):
    A = ['casa3', 'casa0', 'casona1', 'casa6', 'casa1', 'casa4', 'casa7', 'mc_casa3', 'casa5']; C = ['casa7', 'casa4', 'casona0', 'casa1', 'casa5', 'casa2', 'mc_casa6', 'casa0', 'casa6']; RUST = ['mc_casa0', 'casa0', 'mc_casa4', 'casa3', 'mc_casa6', 'casa1', 'mc_casa3', 'casa6']
    # Santiago del Teide: the last street before the col
    B.street(S, 2, 326, 'left', 8.6, A, 1, wall=WALL); B.street(S, 2, 326, 'right', 8.6, C, 2, wall=WALL); B.walk(S, 0, 330, ('left', 'right')); dress(S, 10, 326, 3); [B.street(S, a, b, sd, 25, A, 4 + i, gap=(5, 15)) for i, (a, b, sd) in enumerate(((60, 200, 'left'), (60, 200, 'right')))]
    # Las Portelas: two short streets with the village's crowd, the chapel between them
    B.street(S, 12416, 12640, 'left', 8.6, RUST, 11, wall=WALL); B.street(S, 12416, 12640, 'right', 8.6, RUST[3:] + RUST[:3], 12, wall=WALL); B.walk(S, 12412, 12640, ('left', 'right')); dress(S, 12420, 12636, 13)
    CH = 13056; B.street(S, 12936, 13318, 'left', 8.6, RUST[2:] + RUST[:2], 14, wall=WALL); B.street(S, 12936, 13318, 'right', 8.6, RUST, 15, skip=((CH - 13, CH + 13),), wall=WALL); B.walk(S, 12932, 13322, ('left', 'right')); dress(S, 12940, 13316, 16, skip=((CH - 12, CH + 12),))
    put(S, 'ermita', CH, 'right', 20); B.square(S, CH, 3, 1); [put(S, n, CH + d, 'right', l, scale=k, y=round(W.ele(CH + d) + .03, 2)) for n, d, l, k in (('drago', -10, 14, 1.4), ('banco', 8, 12, 1), ('banco', -4.5, 12, 1), ('farol', 11, 15, 1))]
    [B.street(S, a, b, sd, 27, RUST, 21 + i, gap=(6, 18)) for i, (a, b, sd) in enumerate(((12950, 13040, 'left'), (13090, 13300, 'left'), (13090, 13300, 'right')))]
    # between Las Portelas and El Palmar: fields in the cinder, vines, the volcano that the quarry cut like a cake
    x, z, y = L.CUT; pin(S, 'mc_cortada', x, z, y - 1.5, HEAD, foot=False)
    fields(S, 13380, 14960, 31); fields(S, 15240, 15850, 32); fields(S, 16380, 17900, 33); fields(S, 17960, 20400, 34); terraces(S, 12690, 12900, 'right', (12.5, 20.5, 28.5), ('mc_bancalv', 'mc_bancal'), 35); terraces(S, 16700, 17100, 'left', (13, 21), ('mc_bancalv', 'mc_bancalp'), 36); terraces(S, 17870, 18080, 'right', (12.5, 20.5, 28.5), ('mc_bancalv', 'mc_bancal', 'mc_bancalp'), 39); terraces(S, 17480, 17640, 'right', (12.5, 20.5), ('mc_bancal', 'mc_bancalv'), 40); terraces(S, 18450, 18900, 'left', (13, 21), ('mc_bancal', 'mc_bancalv'), 37); terraces(S, 20100, 20380, 'left', (13, 21), ('mc_bancalp', 'mc_bancal'), 38)
    for m, sd, l, n, t in ((13520, 'right', 14, 'casa3', 0), (13980, 'left', 15, 'mc_casa0', 0), (14420, 'left', 16, 'casa7', 0), (14446, 'left', 15, 'mc_pajar', 0), (15330, 'left', 15, 'casona1', 0), (15560, 'left', 14, 'casa1', 0), (15700, 'right', 15, 'mc_casa4', 0), (16520, 'right', 15, 'mc_casa7', 0), (16660, 'left', 15, 'casa5', 0), (16960, 'right', 15, 'mc_casa8', 0), (17460, 'left', 15, 'mc_casa3', 0), (17660, 'left', 15, 'mc_casa8', 0), (17850, 'left', 14, 'casona1', 0), (17260, 'left', 16, 'casa3', 0), (17760, 'right', 16, 'casa4', 0), (18420, 'right', 16, 'mc_casa0', 0), (19080, 'left', 17, 'casona0', 0), (19640, 'right', 17, 'casa7', 0), (20260, 'left', 16, 'casa1', 0)):
        q = B.box(*W.plan(m, (1 if sd == 'right' else -1) * l), W.head(m) - 90 * (1 if sd == 'right' else -1), *B.SIZE[n])
        if B.ROAD.distance(q) > 8: put(S, n, m, sd, l, rot=t, up=.1); put(S, 'drago' if m % 3 else 'chumbera', m + 13, sd, 11, scale=1.4)
    put(S, 'molino', 15620, 'right', 21, rot=-30); put(S, 'carreta', 14700, 'right', 8.6, rot=70); put(S, 'burro', 14716, 'right', 9); put(S, 'barriles', 15574, 'left', 11.5); put(S, 'prensa', 15344, 'left', 12)
    # El Palmar: the church on its square
    PA = 16116; B.street(S, 15890, 16332, 'left', 8.6, C + RUST[:2], 41, wall=WALL); B.street(S, 15890, 16332, 'right', 8.6, A + RUST[2:4], 42, skip=((PA - 24, PA + 24),), wall=WALL); B.walk(S, 15884, 16334, ('left', 'right')); dress(S, 15896, 16328, 43, skip=((PA - 24, PA + 24),))
    B.square(S, PA, 5, 3); put(S, 'iglesia', PA - 2, 'right', 37, y=round(W.ele(PA), 2)); put(S, 'fuente', PA, 'right', 20, y=round(W.ele(PA) + .02, 2), foot=False)
    for d, l, n, k in ((-2, 27, 'mc_parra', 1), (9, 21.5, 'barriles', 1), (12, 27, 'mc_parra', 1), (2, 13, 'cesto', 1.2), (-6, 12.6, 'macetas', 1.3), (-18, 11, 'drago', 1.7), (17, 28, 'drago', 1.3), (-15, 30, 'cardon', 1.8), (-10, 15, 'banco', 1), (10, 15, 'banco', 1), (-10, 26, 'banco', 1), (20, 12, 'farol', 1), (-21, 24, 'farol', 1), (8, 27, 'macetas', 1)): put(S, n, PA + d, 'right', l, scale=k, y=round(W.ele(PA + d) + .03, 2))
    [B.street(S, a, b, sd, 27, A, 44 + i, gap=(6, 18)) for i, (a, b, sd) in enumerate(((15900, 16080, 'left'), (15900, 16070, 'right'), (16160, 16320, 'right')))]
    # Buenavista: white, wall to wall, for more than a kilometre; a plaza with palms half way
    PL = 21440; W1, W2 = 20900, 22074; B.street(S, W1, W2, 'left', 8.6, A + ['casa_l0'][:0], 51, gap=(.2, 1.0), wall=WALL); B.street(S, W1, W2, 'right', 8.6, C, 52, gap=(.2, 1.0), skip=((PL - 26, PL + 26), (21925, 21990)), wall=WALL); B.walk(S, W1 - 6, W2 + 4, ('left', 'right')); dress(S, W1 + 6, W2 - 4, 53, skip=((PL - 26, PL + 26),))
    B.square(S, PL, 5, 3); put(S, 'casona0', PL, 'right', 34); [put(S, n, PL + d, 'right', l, scale=k, y=round(W.ele(PL + d) + .03, 2)) for d, l, n, k in ((-16, 14, 'fuente', 1), (0, 24, 'mc_parra', 1), (12, 24, 'mc_parra', 1), (18, 13, 'drago', 1.6), (-20, 28, 'drago', 1.4), (6, 13, 'banco', 1), (-4, 13, 'banco', 1), (22, 26, 'farol', 1), (-10, 27, 'farol', 1))]
    [B.street(S, a, b, sd, 27, (A, C)[i % 2], 54 + i, gap=(2, 9)) for i, (a, b, sd) in enumerate(((20960, 21380, 'left'), (20960, 21400, 'right'), (21480, 21780, 'right'), (21480, 21780, 'left'), (21820, 22040, 'left'), (21820, 21910, 'right')))]
    row = lambda a, b, e, lat, side, sp='palmizio0', k=.95, to=None: {'fromM': a, 'toM': b, 'everyM': e, 'lateralM': lat, **({'latToM': to} if to else {}), 'sides': side, 'species': [sp], 'scale': k, 'gap': .15}
    S['treeRows'] += [row(PL - 24, PL + 26, 12, 18, 'right'), row(20420, 20850, 16, 8.4, 'left'), row(20420, 20850, 16, 8.4, 'right'), row(CH - 30, CH + 30, 20, 30, 'right'), row(PA - 26, PA + 28, 13, 23, 'right'), row(20980, 22040, 38, 42, 'left', to=90), row(20980, 22040, 38, 42, 'right', to=90), row(12950, 13300, 40, 40, 'left', to=80), row(15900, 16320, 40, 42, 'left', to=80)]


HEAD = 262      # Montaña Cortada's cuts look to the road that comes from the south and passes in the west


def fields(S, a, b, seed):
    """walled fields between the villages: dry-stone walls along the road, vines and maize behind them, open gaps"""
    R = random.Random(seed); m = a
    while m < b:
        L_ = R.choice((48, 60, 72, 90)); sd = R.choice(('left', 'right')); kind = R.choice(('mc_bancalv', 'mc_bancal', 'mc_bancalp', None)); s = 1 if sd == 'right' else -1; q = m
        while q < min(m + L_, b): put(S, 'mc_muro', q, sd, 6.9); q += 6.03 / max(.6, 1 - s * 6.9 * B.bend(q))
        if W.ele(m) < 420: B.bananas(S, m + 2, min(m + L_, b) - 2, sd, int(m))
        else: S['homes']['fields'].append({'fromM': round(m), 'toM': round(min(m + L_, b)), 'side': sd, 'offM': [10, 46], 'asset': ['fm_tuna']})
        m += L_ + R.choice((10, 25, 45))
