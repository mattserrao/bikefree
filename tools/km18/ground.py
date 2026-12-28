"""The ground beside the road: no apron or side street laid in folds over a bank, no gate or wall of a yard hung on the bank below its house."""


def apply(S):
    S['andenes'].update(apronFlat=.16, maxGrade=.2, forecourts=[], streetsM=0)      # (between the streets grass runs to the doors: the gravel fronts and the first metres of the alleys lay about as loose brown slabs)
    S['homes'].update(yardFlat=1.2, yardRoadM=1.9)      # (yardRoadM: San Ignacio's road is as wide as its kerbs, a garden gate stood on it)
    # the asphalt of each street runs into the country road over 50 m, not at a line across it
    Z = S['road']['zones']; near = lambda s: next(z for z in Z if z['fromM'] <= s <= z['toM']); add = []
    for i, z in enumerate(Z[:]):
        if z['tone'] >= 1: continue
        z['tone'] = 1.02
        for o, d in ((Z[i - 1], -1), (Z[i + 1], 1)):
            edge = z['fromM'] if d < 0 else z['toM']
            for k in range(6): u = (k + .5) / 6; a, b = sorted((edge + d * k * 9, edge + d * (k + 1) * 9)); add.append({**o, 'fromM': a, 'toM': b, 'surface': 'fresh' if o['surface'] == 'fresh' or k < 2 else 'worn' if k < 4 else o['surface'], 'tone': round(z['tone'] + (o['tone'] - z['tone']) * u, 3), 'warm': round(z['warm'] + (o['warm'] - z['warm']) * u, 3)})
    Z += add
