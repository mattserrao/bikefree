"""The start in Alto Pance, its walled gardens; Pance as a village street with its church; La Vorágine and El Banqueo with somebody in them."""


def apply(S, api):
    put, P, R = api['put'], S['place'], api['R']; Q = S['roadsidePeople']; N = lambda m, sd, l, n, pose='mixed', along=5, **o: Q.append({'atM': m, 'side': sd, 'lat': l, 'alongM': along, 'count': n, 'pose': pose, **o})
    # ---- the start: a Sunday club ride, its arch, coffee and bicycles
    P += [put('pa_arco_salida', 34, 'right', 0, facing='along', overRoad=True, roadYM=0), put('pa_bicis', 22, 'left', 7.4, clearM=3), put('pa_bicis', 58, 'right', 7.6, clearM=3), put('as_toldo', 46, 'left', 9.2, clearM=4), put('as_kiosko', 74, 'right', 8.8, clearM=4), put('as_mesas', 86, 'right', 9.6, clearM=5), put('co_obleas', 66, 'left', 8.4, clearM=3), put('pa_fonda', 112, 'right', 14.5, clearM=9), put('co_bandera', 14, 'right', 7.4)]
    P += [put('pa_banderines', m, 'right', 0, facing='along', overRoad=True, roadYM=0) for m in (62, 90, 118)]
    N(22, 'left', [8.6, 10.4], 6, 'talk', face='around'); N(46, 'left', [6.6, 8], 6, 'mixed', 3); N(74, 'right', [6.4, 7.6], 5, 'talk', 3); N(86, 'right', [8.4, 11], 7, 'sit', 2.6, face='around'); N(112, 'right', [12, 15], 7, 'sit', 4.5, face='around'); N(110, 'left', [6, 8], 8, 'cheer', 9)
    # ---- Alto Pance: garden walls and gatehouses, big trees behind them, where the pavement ran past open grass
    m, k = 176, 0
    for sd, spans in (('left', ((180, 520), (560, 690), (830, 1240), (1290, 1790), (1840, 2480))), ('right', ((190, 430), (470, 700), (860, 1330), (1380, 1900), (1950, 2540)))):
        for a, b in spans:
            q = a
            while q < b - 8: P.append(put(('pa_muro', 'pa_murob')[(k // 9) % 2], round(q + 4, 1), sd, 9.4, facing='along', rot=90 if sd == 'left' else -90, lean=True, unlessBuilt=2)); q += 8; k += 1
            P.append(put('pa_porteria', round(b + 7, 1), sd, 13, clearM=7, unlessBuilt=3))
    S.setdefault('treeRows', []); row = lambda a, b, lat, sides, sp, every, **o: S['treeRows'].append({'fromM': a, 'toM': b, 'lateralM': lat, 'everyM': every, 'sides': sides, 'species': list(sp), **o})
    row(170, 2560, 14.5, ['left', 'right'], ('saman0', 'guayacan0', 'gualanday0'), 27, scale=.9, gap=.12); row(180, 2540, 22, ['left', 'right'], ('palma0', 'mango0'), 34, scale=1, gap=.2)
    for m, sd in ((781, 'right'), (742, 'left')): N(m, sd, [6.2, 8], 8, 'mixed', 9)
    P += [put('as_toldo', 772, 'right', 9.4, clearM=4), put('as_frutas', 792, 'right', 8.8, clearM=3), put('as_mesas', 744, 'left', 9.6, clearM=5)]; N(744, 'left', [8.4, 11], 6, 'sit', 2.6, face='around')
    # ---- Pance: an arch, a street closed on both sides (old_town in the scene's script), the church on its square, houses in their yards before and after, cane and plantain round them
    P += [put('pa_arco_pance', 2962, 'right', 0, facing='along', overRoad=True, roadYM=0), put('co_iglesiapadua', 3214, 'right', 27, clearM=17, roadYM=.02), put('pa_kiosco', 3196, 'right', 13.5, clearM=4), put('as_banca', 3226, 'right', 11, clearM=2), put('as_banca', 3204, 'right', 11, clearM=2), put('co_obleas', 3238, 'right', 9, clearM=3), put('co_fonda', 3208, 'left', 17, clearM=10), put('co_parador', 3240, 'left', 17, clearM=11), put('co_chiva', 3190, 'left', 7.4, facing='along', clearM=4), put('as_mesas', 3222, 'left', 10.2, clearM=4), put('co_fruta', 2996, 'left', 8.6, clearM=3)]
    P += [put('pa_banderines', m, 'right', 0, facing='along', overRoad=True, roadYM=0) for m in (3036, 3068, 3100, 3132)]
    S.setdefault('paving', []).append({'fromM': 3180, 'toM': 3250, 'reachM': 19, 'color': '#b7a68c', 'pattern': 'slab'}); S['paving'].sort(key=lambda q: q['fromM'])
    S['homes']['villages'] = [{'fromM': 2660, 'toM': 2950, 'setbackM': 11, 'sheds': .2, 'yards': True}, {'fromM': 3262, 'toM': 3640, 'setbackM': 11, 'centre': ['vc_tienda'], 'sheds': .3, 'yards': True}, {'fromM': 7376, 'toM': 7560, 'setbackM': 10, 'sheds': .2, 'yards': True}, {'fromM': 12340, 'toM': 12470, 'setbackM': 10, 'yards': True}]
    for m, sd, l, n, pose, al in ((3020, 'left', [4.8, 6], 5, 'talk', 6), (3052, 'right', [4.8, 6], 6, 'mixed', 9), (3090, 'left', [4.8, 6], 6, 'mixed', 10), (3130, 'right', [4.8, 6], 6, 'talk', 9), (3205, 'right', [9, 15], 12, 'talk', 14), (3222, 'left', [8.8, 11.4], 7, 'sit', 2.6), (3236, 'right', [6.4, 8], 5, 'mixed', 4)): N(m, sd, l, n, pose, al, **({'face': 'around'} if pose in ('sit', 'talk') else {}))
    # ---- La Vorágine: past the bridge, eating houses open to the road, motorbikes in a rank, a chiva from town
    P[:] = [p for p in P if not (7262 <= p.get('atM', 0) <= 7372 and p['asset'].startswith('as_'))]
    P += [put('pa_fonda', 7286, 'right', 13.5, clearM=9), put('pa_fonda', 7318, 'right', 13.5, clearM=9), put('co_parador', 7348, 'right', 17, clearM=11), put('as_kiosko', 7274, 'left', 7.8, clearM=3), put('co_fruta', 7296, 'left', 8.6, clearM=3), put('as_mesas', 7310, 'left', 9.4, clearM=4), put('pa_cometas', 7326, 'left', 7.4, clearM=2), put('co_chiva', 7344, 'left', 7.4, facing='along', clearM=4), put('pa_bicis', 7302, 'right', 7.2, clearM=2)]
    P += [put('as_moto', m, 'right', 6.5, facing='along', rot=68 + (m * 7) % 11) for m in (7271, 7273, 7275, 7277, 7330, 7332, 7334)] + [put('pa_banderines', m, 'right', 0, facing='along', overRoad=True, roadYM=0) for m in (7282, 7306, 7330)]
    for m, sd, l, n, pose, al in ((7100, 'left', [4.8, 6], 5, 'talk', 8), (7130, 'right', [4.8, 6], 7, 'mixed', 10), (7170, 'left', [4.8, 6], 6, 'mixed', 10), (7205, 'right', [4.8, 6], 6, 'talk', 10), (7286, 'right', [11, 14.4], 8, 'sit', 4.6), (7318, 'right', [11, 14.4], 8, 'sit', 4.6), (7302, 'right', [8.2, 10], 6, 'talk', 4), (7274, 'left', [5.6, 6.8], 5, 'mixed', 3), (7296, 'left', [6, 7.2], 5, 'mixed', 3), (7310, 'left', [8, 10.8], 7, 'sit', 2.6), (7326, 'left', [5.4, 6.4], 4, 'mixed', 2)): N(m, sd, l, n, pose, al, **({'face': 'around'} if pose in ('sit', 'talk') else {}))
    # ---- El Banqueo: a few neighbours, the shop's table, a stall after the school
    N(12150, 'right', [4.8, 6], 4, 'talk', 5, face='around'); N(12205, 'left', [4.8, 6], 4, 'mixed', 8); N(12290, 'right', [6.6, 8], 5, 'talk', 4, face='around'); P += [put('co_fruta', 12284, 'right', 9.4, clearM=3), put('as_moto', 12276, 'right', 6.6, facing='along', rot=70), put('as_escuela', 12312, 'left', 13.5, clearM=9)]
