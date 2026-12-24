"""Who is about on a Sunday morning: neighbours on the pavements of the three barrio streets and at a few corners, children with kites; no crowd, nobody cheering, nothing that drives."""
SKIN = ['#c98f5e', '#b57a4c', '#8a5a3c', '#d6a070', '#6f4630', '#dcab7c']
SHIRTS = ['#f4f1e8', '#e0b23c', '#2f6fa8', '#c23b2e', '#3f9a6a', '#e79aa6', '#23262d', '#5b8f7a', '#7fb0c9', '#8a5aa0']


def crowds(S):
    """The same crowds at the same places, cut so that they do come: the engine drops a stretch whose length divides by 6 m (js/engine/route-race.js add), which had left San Ignacio's bend and El Saladito empty.
    Before the painted wall nobody stands on the wall's side; past the last shop the right side is left to the chiva."""
    out = []; odd = lambda a, b: b + 1 if (b - a) % 6 == 0 else b
    for c in S['raceDay']['crowd']:
        a, b = c['fromM'], c['toM']; cut = [(a, 2866, None), (2866, 3015, 'right'), (3015, b, None)] if c['name'] == 'La curva de San Ignacio' else [(a, 10424, None), (10424, b, 'left')] if c['name'] == 'El Saladito' else [(a, b, None)]
        out += [{**c, 'fromM': u, 'toM': odd(u, v), **({'sides': s} if s else {})} for u, v, s in cut]
    for c in out:
        if c['name'] == 'La curva de San Ignacio': c.update(rows=2, perM=.7)
        elif c.get('perM', 0) >= .9 and c.get('rows', 1) >= 3: c['perM'] = .7      # (three rows deep: nobody counts them, the graphics card does)
    S['raceDay']['crowd'] = out
    for q in S['raceDay']['paint']:      # fewer words: they lay on top of each other
        if q['perKm'] > 20: q['perKm'] = 15


def spot(m, side, lat, clip='idle', turn=0, **o): return {'atM': m, 'side': side, 'lat': lat, 'clip': clip, **({'turn': turn} if turn else {}), **o}


def apply(S):
    from . import put, STREETS
    crowds(S)
    P = S['place']; Z = [{'fromM': a, 'toM': b, 'per100': 13, 'walk': [.8, 1.7]} for a, b in STREETS]
    Z += [{'fromM': 640, 'toM': 1370, 'per100': 2.4, 'walk': [.5, .9]}, {'fromM': 1860, 'toM': 2640, 'per100': 2, 'walk': [.5, .9]}, {'fromM': 3510, 'toM': 4280, 'per100': 1.6, 'walk': [1.4, 2.2]}, {'fromM': 4490, 'toM': 5480, 'per100': 1.4, 'walk': [1.4, 2.2]}]
    s = []
    for a, b in STREETS:      # at the doors: two talking, one leaning by a wall, a child on the step
        m, i = a + 14, 0
        while m < b - 10:
            sd = 'left' if i % 2 else 'right'
            s += [[spot(m, sd, 5.25, 'chat', 90, along=-.45), spot(m, sd, 5.25, 'chat', -90, along=.45)], [spot(m, sd, 5.5, 'crossed')], [spot(m, sd, 5.3, 'chat', 70, along=-.5), spot(m, sd, 5.45, 'hips', -60, along=.4), spot(m, sd, 5.35, 'look', kid=True, along=1.3)], [spot(m, sd, 5.5, 'phone', 25)]][i % 4]; m += 27 + (i * 11) % 14; i += 1
    # the lookout: those who got off to see
    s += [{**q, 'upM': .1} for q in (spot(6436, 'right', 8.9, 'photo', 180), spot(6444, 'right', 8.8, 'look', 170), spot(6445, 'right', 8.8, 'look', 195), spot(6462, 'right', 8.9, 'photo', 160), spot(6474, 'right', 8.6, 'chat', 90, along=-.45), spot(6474, 'right', 8.6, 'chat', -90, along=.45), spot(9372, 'right', 8.0, 'photo', 175), spot(9374, 'right', 8.0, 'look', 185))]
    # beside the chiva; the children with their kites on the slope past the school
    s += [spot(10446, 'right', 5.6, 'chat', 90, along=-.45), spot(10446, 'right', 5.6, 'chat', -90, along=.45), spot(10462, 'right', 5.7, 'hips', 20)]
    # the pitch, the stands, the forest's restaurants on a Sunday
    s += [spot(4541, 'right', 8.6, 'jog', 90, kid=True), spot(4545, 'right', 7.4, 'jog', -60, kid=True), spot(4547, 'right', 9.6, 'jog', 120, kid=True), spot(4550, 'right', 8.2, 'jog', -90, kid=True), spot(4556, 'right', 9.0, 'hips', -90, kid=True), spot(4538, 'right', 9.0, 'crossed', 90, kid=True), spot(4546, 'right', 5.7, 'clap', 180)]
    s += [spot(7557, 'right', 5.5, 'chat', 160), spot(7562, 'right', 5.5, 'look', 185)]
    for m, sd, l in ((13350, 'right', 8.6), (14330, 'right', 7.4), (15640, 'right', 9.5)): s += [spot(m - 3, sd, l, 'chat', 90, along=-.45), spot(m - 3, sd, l, 'chat', -90, along=.45), spot(m + 2.5, sd, l + .4, 'idle', 15), spot(m + 4.4, sd, l, 'phone', -20)]
    K = [(5944, 7.0, 15, 2.3), (5951, 7.8, 10, 2.0), (5966, 7.2, 19, 2.4), (5976, 8.0, 13, 2.1), (5990, 7.4, 17, 2.3)]
    S['kites'] = [{'atM': m, 'side': 'right', 'lat': l, 'upM': u, 'awayM': 20, 'toDeg': 28, 'sizeM': z} for m, l, u, z in K]; s += [spot(m, 'right', l, 'wave', 180, kid=i % 2 == 0) for i, (m, l, u, z) in enumerate(K)]
    S['streetPeople'] = {'seed': 18, 'smooth': 1, 'zones': Z, 'spots': s, 'look': {'skin': SKIN, 'shirts': SHIRTS, 'hairs': [0, 0, 1, 1, 3, 2], 'jackets': .03, 'sleeves': .15, 'skirts': .26, 'caps': .16, 'packs': .08, 'hoodies': 0}}
    S['people'] = {'region': 'colombia', 'tempC': 23}
    # what they gather at, against the houses
    P += [put('kv_domino', 1512, 'left', 5.0, roadYM=.16, keep=True), put('kv_musica', 1604, 'right', 5.3, roadYM=.16, keep=True), put('kv_tinto', 1700, 'left', 5.0, roadYM=.16, keep=True), put('kv_arepas', 4362, 'left', 5.0, roadYM=.16, keep=True), put('kv_domino', 4432, 'right', 5.0, roadYM=.16, keep=True), put('kv_musica', 5560, 'left', 5.3, roadYM=.16, keep=True), put('kv_tinto', 5660, 'right', 5.0, roadYM=.16, keep=True), put('kv_domino', 5766, 'left', 5.0, roadYM=.16, keep=True)]
