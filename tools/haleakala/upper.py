"""Km 7–14.5: the red cone at Halemauʻu, ribs of old lava, the window at Leleiwi, silverswords about Kalahaku."""


def apply(S, api):
    put, up, dn, R = (api[k] for k in ('put', 'up', 'dn', 'R')); P = S['place']
    P += [put('hk_rail', 7062, 'left', 13, clearM=5, keep=True), put('hk_nene', 8180, 'left', 9, clearM=3, keep=True, scale=1.25)]
    # below the red cone what it threw out lies about
    for k, m in enumerate(range(7700, 9500, 190)): sd = ('left', 'right', 'right')[k % 3]; P.append(put('hk_rock', m, sd, 10 + (k * 7) % 17, clearM=4, unlessBuilt=3, rot=(k * 67) % 360, scale=round(.65 + .28 * (k % 4), 2)))
    # ribs of old lava standing out of the slope, close by the road on its uphill side
    for m, a, l, s, r in ((9720, 'hk_crag', 16, 1.0, 4), (9905, 'hk_cragb', 19, 1.05, -8), (10130, 'hk_cragc', 13, 1.15, 10), (10290, 'hk_cragb', 18, 1.2, 3), (10530, 'hk_crag', 15, 1.2, -6), (10760, 'hk_cragc', 14, 1.0, 12), (10940, 'hk_cragb', 20, 1.1, -4), (11130, 'hk_crag', 16, .9, 7), (12010, 'hk_crag', 16, 1.0, -7), (12260, 'hk_cragb', 19, 1.0, 6), (12620, 'hk_cragc', 14, 1.2, 0), (9480, 'hk_cragc', 15, 1.3, 5), (9600, 'hk_cragb', 22, 1.2, -4), (10030, 'hk_crag', 15, 1.1, 6), (11030, 'hk_cragb', 17, 1.25, 0), (11760, 'hk_cragc', 15, 1.3, 6), (11880, 'hk_cragb', 20, 1.15, -5), (12140, 'hk_cragc', 13, 1.35, 4), (12420, 'hk_cragb', 18, 1.1, 2), (12730, 'hk_crag', 16, 1.15, -6), (13460, 'hk_cragc', 16, 1.2, 4)):
        P.append(put(a, m, up(m), round(8.4 + {'hk_crag': 8.5, 'hk_cragb': 12, 'hk_cragc': 5.5}[a] * s, 1), clearM=6, unlessBuilt=4, facing='along', rot=2 * r, scale=s, keep=True))      # (each runs down the slope towards the road, its toe a few metres from it)
    for k, m in enumerate(range(9560, 13000, 260)): P.append(put('hk_rockb', m, dn(m) if k % 3 else up(m), 9.5 + (k * 5) % 12, clearM=4, unlessBuilt=3, rot=(k * 83) % 360, scale=round(.6 + .25 * (k % 3), 2)))
    # the silversword hillside, thick enough to be seen from the saddle, some of them in flower
    k = 0
    for a, b, step in ((13230, 13540, 6), (13560, 14560, 4.5)):
        for m in (a + step * j for j in range(int((b - a) / step))):
            k += 1; sd = up(m) if k % 4 else dn(m); P.append(put(('ha_silver', 'ha_silverb', 'ha_silver')[k % 3], m, sd, round(7.6 + ((k * 37) % 100) / 100 * 17, 1), rot=(k * 71) % 360, clearM=1, unlessBuilt=2, scale=round(1.15 + .4 * ((k * 3) % 5) / 4, 2)))
    P += [put('hk_bloom', m, up(m) if i % 3 else dn(m), l, clearM=2, keep=True, rot=(i * 97) % 360, scale=s) for i, (m, l, s) in enumerate(((13330, 8.0, 1.6), (13620, 8.2, 1.7), (13660, 12, 1.4), (13700, 9, 1.6), (13840, 8, 1.8), (13880, 11, 1.5), (13990, 8.2, 1.7), (14060, 10, 1.5), (14130, 8.0, 1.8), (14200, 12, 1.5), (14260, 8.2, 1.6), (14330, 9.5, 1.7), (14470, 8.4, 1.6), (15560, 8.5, 1.5), (15860, 8.5, 1.6)))]
    for k, m in enumerate(range(13100, 14600, 210)): P.append(put('hk_rock', m, ('left', 'right')[k % 2], 11 + (k * 9) % 16, clearM=4, unlessBuilt=3, rot=(k * 53) % 360, scale=round(.7 + .3 * (k % 3), 2)))
