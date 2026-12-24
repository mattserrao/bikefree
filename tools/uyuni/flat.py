"""The salt itself, km 4.6 to the turn and home again: every model stands on the crust at one height (LEVEL), so that nothing floats or sinks in either version of the game."""
LEVEL = 3657.16
BALLOONS = [      # (metres of the road out: the way home passes them from the last to the first)
    (8200, 'right', 150, 44, 10.5, ['#d8432f', '#f4efe2', '#2f5f9a']), (7850, 'left', 95, 30, 9.5, ['#f0b429', '#e8743a']), (7500, 'right', 62, 17, 9.2, ['#2f8f8a', '#f4efe2']), (7120, 'left', 190, 62, 11.5, ['#7a3f9a', '#f0b429', '#f4efe2']),
    (6720, 'left', 27, 0, 9, ['#c8322f', '#f0b429']), (6430, 'right', 110, 36, 10, ['#3f7fc4', '#f4efe2', '#d8432f']), (5980, 'left', 70, 22, 9.2, ['#e8743a', '#f4efe2']), (5640, 'right', 200, 70, 12, ['#2f8f5a', '#f0b429'])]


def apply(S, api):
    put, pinned, TURN, R = api['put'], api['pinned'], api['TURN'], api['R']; P = S['place']; on = lambda *a, **o: P.append(put(*a, yAbs=LEVEL, **o))
    # the shore: crust pushed up where it meets the plain, then the word, to be read going out and coming home
    on('uy_escombro', 4850, 'right', 10, rot=20); on('uy_escombro', 4905, 'left', 14, rot=-35); on('uy_letras', 5025, 'left', 16, rot=-58, scale=1.15)
    # the raking: cones in rows, right up to the tracks, people and a lorry among them
    for m, sd, k in ((5092, 'left', 'a'), (5104, 'right', 'b'), (5120, 'left', 'b'), (5131, 'right', 'a'), (5147, 'left', 'a'), (5158, 'right', 'b'), (5174, 'left', 'b'), (5296, 'left', 'a'), (5310, 'right', 'b'), (5324, 'left', 'b'), (5337, 'right', 'a'), (5351, 'left', 'a'), (5364, 'right', 'b'), (5392, 'right', 'a'), (5474, 'right', 'b'), (5500, 'right', 'a'), (5510, 'left', 'b'), (5537, 'left', 'a')): on(f'uy_conos{k}', m, sd, round(15.5 + R.uniform(-1, 1.5), 1), rot=round(R.uniform(-5, 5), 1), scale=round(R.uniform(1.42, 1.62), 2))
    on('an_salineros', 5268, 'right', 10.5, scale=1.15); on('an_camionsal', 5212, 'right', 8.5, facing='along', rot=6); on('an_salineros', 5432, 'left', 11.5, rot=-10, scale=1.15)
    # the cutting: a bed opened in the crust, blocks set up to dry, stacks for the lorry
    on('uy_bloques', 5590, 'left', 10, rot=8, scale=1.25); on('uy_corte', 5645, 'right', 14, scale=1.3, overRoad=True); on('an_camionsal', 5672, 'right', 9, facing='along', rot=184); on('uy_bloques', 5712, 'left', 9.5, rot=-14, scale=1.25); on('uy_bloques', 5738, 'right', 11, rot=30)
    # the springs, and the birds that come to them
    on('uy_ojo', 6190, 'left', 15.5, scale=1.4); on('an_flamencos', 6240, 'left', 15); on('uy_ojo', 6275, 'right', 17, rot=140, scale=1.35); on('an_flamencos', 6312, 'right', 15, rot=60)
    # open salt: marks of blocks along the way, a stairway into the sky, the photograph everybody takes, a table laid for lunch
    for k, m in enumerate(range(5950, 11500, 370)):
        if m in (8910, 9650): continue      # (the tents, the island's hut)
        on('uy_hito', m + (0 if k % 3 else 25), 'left' if k % 2 else 'right', 7.2 + (k % 3) * .7, rot=k * 47)
    on('an_fotos', 6768, 'right', 12); on('uy_escalera', 7260, 'left', 13, rot=-24, scale=1.25); [on('uy_escombro', m, sd, l, rot=r, scale=k) for m, sd, l, r, k in ((7400, 'left', 14, 30, 1.2), (7455, 'right', 10, -20, 1), (7490, 'left', 9.5, 10, 1.5), (7535, 'right', 13, 35, 1.7), (7580, 'left', 18, -40, 1.6), (7625, 'right', 9.5, 5, 1.2), (7660, 'right', 19, 60, 1.8), (7745, 'left', 11, -15, 1.4), (7770, 'right', 12, 25, 1.3))];      # (a stretch where the sheets have pushed each other up)
    on('an_jeeps', 7690, 'left', 9, facing='along', rot=-4); on('an_picnic', 7985, 'right', 9.5)
    # the island: Incahuasi lies 60 km further on; here it is passed at its foot, its cacti running ahead of it
    on('an_cardones', 8330, 'left', 16.5, rot=130); on('an_cardones', 8480, 'right', 14, scale=1.2); on('an_cardones', 8650, 'left', 18, rot=60, scale=1.3); on('an_isla', 8900, 'right', 63, scale=1.5); on('an_cabana', 8900, 'right', 63, scale=1.5, overRoad=True); on('an_jeeps', 8806, 'right', 9.5, facing='along', rot=176); on('an_picnic', 8905, 'left', 12); on('an_cardones', 9030, 'left', 15, rot=200, scale=1.2)
    on('uy_escombro', 9330, 'left', 10, rot=25); on('an_campamento', 9640, 'right', 9.5, scale=1.1); on('uy_ojo', 10085, 'left', 15, rot=80, scale=1.1); on('an_flamencos', 10120, 'left', 14); on('an_cardones', 10160, 'right', 15, rot=90, scale=.9)
    on('an_cardones', 10390, 'left', 15, rot=30); on('an_isla', 10520, 'left', 62, scale=1.05); on('an_cabana', 10520, 'left', 62, scale=1.05, overRoad=True); on('an_jeeps', 10960, 'right', 9, facing='along', rot=3); on('uy_conosa', 11330, 'right', 17, scale=1.5); on('uy_conosb', 11364, 'right', 17, scale=1.5); on('an_salineros', 11390, 'left', 10, scale=1.1)
    # the turn: the monument, the flags, the old salt hotel; and the volcano over the north shore, 8 km off in place of 80
    on('an_monumento', TURN - 20, 'right', 15, rot=35, scale=1.6, clearM=8); on('an_banderas', TURN - 50, 'left', 15, scale=1.25, clearM=9); on('an_picnic', TURN - 82, 'left', 10); on('an_jeeps', TURN - 84, 'right', 9.5, facing='along', rot=14); on('uy_bloques', TURN - 118, 'right', 9, rot=20); on('an_fotos', TURN - 160, 'left', 12)
    P += [pinned('an_hotelsal', -20.33062, -67.04705, 80, yAbs=LEVEL, clearM=16), pinned('an_tunupa', -20.3171, -67.1216, 0, yAbs=3650, scale=10)]
    S['balloons'] = {'homeOnly': True, 'riseM': [11500, 9700], 'glow': .5, 'y': LEVEL, 'list': [{'atM': m, 'side': sd, 'latM': l, 'upM': u, 'r': r, 'paints': c} for m, sd, l, u, r, c in BALLOONS]}
