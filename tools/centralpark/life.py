"""What moves and what one finds: geese off the Reservoir, a gust of leaves on Harlem Hill, the bronze cat, sailboats; people at the key places only."""


def apply(S, api):
    pad = api['pad']
    W, END, at, pinned, lanes = (api[k] for k in ('W', 'END', 'at', 'pinned', 'lanes')); P = S['place']; RD = S['raceDay']
    RD['crowd'] = [c for c in RD['crowd'] if c.get('name') != 'Along the drive']      # (owner, 24 Dec: fans at the key places only)
    S['skein'] = [{'atM': 7570, 'side': 'left', 'lat': 46, 'waterM': 29.4, 'count': 34, 'spreadM': 30, 'riseM': 84, 'size': 2.6, 'gapM': 4.3, 'highM': 5}]
    S['leafWaves'] = [{'fromM': 5600, 'toM': 5960, 'count': 4200, 'colors': ['#d98a2b', '#c4562a', '#e2b440', '#a8472a', '#c98a3a'], 'mps': 6.5}]
    # the bronze cat of Cat Hill, over the road past the crowd
    m = 2574; at_, look = W.at(m, -16.6), W.head(m) + 82; P += [pinned('cq_wornrockcat', *at_, W.head(m) + 90, clearM=10, y=-.35, scale=1.0), pinned('cq_cat_bronze', *W.at(m, -15.9), look, clearM=9, y=2.72, scale=1.5)]
    S['viewLanes'] += lanes(*W.at(m, -16), (2500, 2520, 2540, 2560), 13) + [{'lat': a, 'lon': o, 'widthM': 15} for r in (30, 50, 72) for a, o in [W.at(m + r * .55, -r)]]      # (open sky behind it, seen from the climb)
    # the museum's bare park side: its own bays, windows and banners (the wall planes: models/nyc/museums.json, turned 29° with the streets)
    import math
    la, lo = at['The Metropolitan Museum of Art']; k = math.radians(29); put = lambda a, u, v, b=299: P.append(pinned(a, round(la + (math.cos(k) * u + math.sin(k) * v) / 111320, 6), round(lo + (math.sin(k) * u - math.cos(k) * v) / 84300, 6), b, yAbs=28.7))
    S['viewLanes'] += lanes(la, lo, (2690, 2720, 2750, 2790), 12, upto=.6) + lanes(*W.at(2727, 45), (2670, 2690, 2710), 12) + lanes(40.778626, -73.964993, (2590, 2610, 2630, 2650, 2670, 2690), 16); [put('cq_metattic' + a, u, v, b) for a, u, v, b in (('a', -114.5, 60.4, 299), ('a', 114, 61.4, 299), ('a', -141.4, 32, 209), ('a', 140.4, 32, 29), ('b', -88, 49.4, 29), ('b', 87.8, 50.4, 209))]; put('cq_metwallh', -152.2, -25, 209); put('cq_metwallh', -152.2, -80, 209); put('cq_metwalla', -57, 39.5); put('cq_metwallb', 51, 39.7); put('cq_metwallc', 111, 62.4); put('cq_metwalld', -114.5, 61.2); put('cq_metfront', -143.4, 45, 209); put('cq_metwallf', 86.8, 50.5, 209); put('cq_metwallg', 141.4, 43.5, 29)
    # children's sailboats on the Conservatory Water
    # (the pond itself lies 100 m off: its basin stands here beside the drive, level with the lawn, and the boats sail on it)
    m, lat, y = 2166, 43, 15.2; ax = W.head(m); S['sites'] += [pad('view', *W.at(m, lat), 66, 44, angle=round(ax % 180, 1), levelM=y), pad('view', *W.at(m, 21), 60, 12, angle=round(ax % 180, 1), levelM=y)]; P.append(pinned('cq_pondbasin', *W.at(m, lat), ax + 90, clearM=30, yAbs=y + .06, boxM=[56, 34]))
    S['viewLanes'] += lanes(*W.at(m, lat), (2095, 2120, 2145, 2170, 2195), 17); S['_boats'] = [(W.at(m + a, lat + b), h, y + .34) for a, b, h in ((-15, -6, 30), (-7, 3, 80), (0, -5, 130), (8, 4, 200), (14, -3, 250), (19, 2, 320), (-19, 1, 160), (3, 7, 20))]
    # the arches' parapets as one wall each, following the bend; the boards' fronts to the rider
    I = S['street']['items']; arch = sorted({(q['side'], round(q['atM'])) for q in I if q['asset'] == 'parapet'}); I[:] = [q for q in I if q['asset'] != 'parapet']; runs = []
    for sd, m in arch:
        if runs and runs[-1][0] == sd and m - runs[-1][2] <= 4: runs[-1][2] = m
        else: runs.append([sd, m, m])
    S['street']['fences'] += [{'fromM': a - 2, 'toM': b + 2, 'side': sd, 'asset': 'archwall', 'stepM': 2.5, 'least': 2, 'back': .42, 'tight': 1} for sd, a, b in runs]
    for q in S['boards']: q['front'] = True
    # the crowd: behind the barriers at the line, arms down as often as up; the timed sprint ends without a second FINISH arch
    for c in RD['crowd']:
        if c.get('name') == 'Cat Hill': c['toM'] = 2516
        c['cheer'] = round(c['cheer'] * .66, 2)
        if c['perM'] > 1: c['perM'] = 1.0
        if c.get('name') in ('Finish', 'Tavern on the Green'): c['lat'] = [8.3, 6.75]
    S['noGantryM'] = [9500]
    S['road'].update(one=1, summer=1, wear=1.12, damp=.05); S['avenue']['skin'] = 1      # one carriageway from kerb to kerb: no seam between the ridden lane and the next
    # no lamp on the camera's side where it turns to the water
    S['street']['lamps'] = [q for a, b in ((0, 7530), (7800, END)) for q in [{'fromM': a, 'toM': b, 'kind': 'parklamp', 'everyM': 46}]] + [{'fromM': 7530, 'toM': 7800, 'kind': 'parklamp', 'everyM': 46, 'side': 'left'}]
