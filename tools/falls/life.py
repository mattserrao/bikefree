"""What lives there, seen if you look: a lyrebird showing his tail, wombats at the verge, white cockatoos going over the road; people only where people would be."""


def scatter(R, a, b, step, lat, rot, scale):
    """One about every step metres, side, distance, turn and size by chance → [(atM, side, lateralM, rot, scale)]"""
    m, out = a, []
    while m < b: out.append((round(m), R.choice(('left', 'right')), round(R.uniform(*lat), 1), round(R.uniform(*rot)), round(R.uniform(*scale), 2))); m += step * R.uniform(.55, 1.45)
    return out


def apply(S, api):
    put, up, dn, R, END, FIN = (api[k] for k in ('put', 'up', 'dn', 'R', 'END', 'FIN')); P = S['place']
    P += [put('fc_lyrebird', m, up(m), 6.4, rot=o, clearM=3, scale=1.35, unlessBuilt=2) for m, o in ((5330, 20), (17460, -20))]
    P += [put('fc_wombat', m, sd, 6.2, rot=o, clearM=2, scale=1.15, unlessBuilt=2) for m, sd, o in ((11850, up(11850), 60), (24620, up(24620), -40), (26980, up(26980), 30))]
    P += [put('au_koala', m, up(m), 8.5, clearM=3, unlessBuilt=3) for m in (2300, 12500)]
    # crowds at the towns and the finish; the ash forest and Howmans Gap are left to themselves
    S['raceDay']['crowd'] = [c for c in S['raceDay']['crowd'] if c.get('name') not in ('The ash', 'Howmans Gap')]
    S['life'] = {**S['life'], 'smallBirds': {'fromM': 16300, 'toM': 21400, 'flocks': 2, 'perFlock': 9, 'hummers': 0, 'flock': 'gull', 'scale': .8}}      # (white birds over the road: cockatoos)
