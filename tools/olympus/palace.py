"""Km 17.8 to 21: the white road. Columns with fire on them in pairs, a rail where the spur falls away, the twelve gods on the last straight, the gate of the gods over the line."""
from olympus import plan, way as W
from olympus.place import off_road


def apply(S, api):
    G = api['G']; put = G.put; FIN = api['FIN']
    for m in range(17880, 20480, 78): [put('kion', m, sd, 7.9, gap=.1) for sd in ('left', 'right') if (m, sd) not in ((18816, 'right'), (18894, 'right'), (19518, 'left'))]
    for k in range(12): put(f'theos{(0, 1, 4, 5, 2, 3, 6, 7, 8, 10, 9, 11)[k]}', FIN - 66 - 62 * (5 - k // 2), ('left', 'right')[k % 2], 11.2, face='back', rot=(-38, 38)[k % 2], check=False)
    for m in range(20590, FIN - 60, 62): [put('fotia', m, sd, 7.0, gap=.1) for sd in ('left', 'right')]
    for a, sd in (('pylonas_r', 'left'), ('pylonas_l', 'right')): put(a, plan.NEWROAD + 3, sd, 7.6, face='back', check=False, y=round(W.ele(plan.NEWROAD + 3) + .1, 2))      # (its front to whoever comes: x runs on across the road)
    put('aetos', 18930, 'right', 20, face='back', rot=22, check=False); put('tholos', 19560, 'left', 21, check=False)
    m = plan.NEWROAD + 4.
    while m < W.END - 2: [put('kraspedo', m, sd, 3.60, check=False, y=round((W.ele(m - 2) + 2 * W.ele(m) + W.ele(m + 2)) / 4 - .05, 3), foot=False, lean=round((W.ele(m + 4) - W.ele(m - 4)) / 8 * e, 4)) for sd, e in (('left', -1), ('right', 1))]; m += 2.0
    for m in range(17918, 20480, 156): [put('lekani', m, sd, 7.6, gap=.1) for sd in ('left', 'right')]
    m = plan.NEWROAD + 10
    while m < FIN - 30: [put('kagkelo', m, sd, 10.4 if m < 20480 else 17.5, gap=-.5, lane=6) for sd in ('left', 'right') if W.bend(m, 20) < 60]; m += 4.05
    put('propylo', FIN, 'right', 0, face='back', check=False, up=-.2)
    I = G.items; I.append(off_road('exedra', W.END - 1, 0, W.head(W.END - 4), y=round(W.ele(W.END - 1) - .02, 2)))
    G.bare.extend([[W.END - 1, r, 24] for r in (-9, 0, 9)])
    # past the line: a round terrace over the clouds
    for d in range(0, 40, 9): [put('kion', W.END - 6, sd, 15 + d * .9, check=False) for sd in ('left', 'right')] if d in (0, 18) else None
