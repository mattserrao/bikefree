"""What moves and what one finds: geese off the Reservoir, a gust of leaves on Harlem Hill, the bronze cat, sailboats; people at the key places only."""


def apply(S, api):
    W, END, at, pinned, lanes = (api[k] for k in ('W', 'END', 'at', 'pinned', 'lanes')); P = S['place']; RD = S['raceDay']
    RD['crowd'] = [c for c in RD['crowd'] if c.get('name') != 'Along the drive']      # (owner, 24 Dec: fans at the key places only)
    S['skein'] = [{'atM': 7600, 'side': 'left', 'lat': 62, 'waterM': 29.4, 'count': 34, 'spreadM': 34, 'riseM': 95}]
    S['leafGust'] = [{'fromM': 5600, 'toM': 5960, 'count': 4200, 'colors': ['#d98a2b', '#c4562a', '#e2b440', '#a8472a', '#c98a3a'], 'mps': 6.5}]
    # the bronze cat of Cat Hill, over the road past the crowd
    m = 2645; at_, look = W.at(m, -14.6), W.head(m) + 128; P += [pinned('cq_cat', *at_, look, clearM=9, y=2.45, scale=1.3), pinned('cq_wornrocks', *at_, look + 20, clearM=9, y=-.2)]
    # children's sailboats on the Conservatory Water
    pond = [(2096, 78), (2112, 92), (2130, 84), (2150, 98), (2168, 86), (2120, 106)]
    for i, (m, lat) in enumerate(pond): P.append(pinned(('cq_sail', 'cq_sailb', 'cq_sailc')[i % 3], *W.at(m, lat), 40 + 47 * i, yAbs=12.8, scale=1.15, clearM=2))
    from newyork_scenes import shore
    for m in (2092, 2140): st, ln, _ = shore(m, 'Conservatory Water', 64); S['sites'] += st; S['viewLanes'] += ln
    S['viewLanes'] += lanes(*W.at(2130, 90), (2070, 2095, 2120, 2145), 13)
    # the arches' parapets as one wall each, following the bend; the boards' fronts to the rider
    I = S['street']['items']; arch = sorted({(q['side'], round(q['atM'])) for q in I if q['asset'] == 'parapet'}); I[:] = [q for q in I if q['asset'] != 'parapet']; runs = []
    for sd, m in arch:
        if runs and runs[-1][0] == sd and m - runs[-1][2] <= 4: runs[-1][2] = m
        else: runs.append([sd, m, m])
    S['street']['fences'] += [{'fromM': a - 2, 'toM': b + 2, 'side': sd, 'asset': 'archwall', 'stepM': 2.5, 'least': 2, 'back': .42, 'tight': 1} for sd, a, b in runs]
    for q in S['boards']: q['front'] = True
