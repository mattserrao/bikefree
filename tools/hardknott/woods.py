"""The trees by the road, each stretch its own: big park oaks by the Brathay, mossy oakwood arched over the lane at Colwith, birch and rowan where it thins, thorns white with may over Eskdale's walls, sycamores round every farm."""


def apply(S, api):
    row = lambda a, b, l, sp, e, sd='both', **o: {'fromM': a, 'toM': b, 'lateralM': l, 'everyM': e, 'species': list(sp), 'gap': .10, **({} if sd == 'both' else {'sides': sd}), **o}
    OAK, ASH, SYC, BIR, THORN = ('oak0', 'oak1'), ('ash0', 'ash1'), ('beech0', 'beech0'), ('ash1', 'rowan1'), ('hawthorn0', 'hawthorn1')
    S['treeRows'] = [row(620, 1440, 10.5, OAK, 19), row(1660, 2360, 10, ('oak0', 'beech0'), 21, 'right'),
                     # (open to the river from 2380 to 3000: hay meadow, a barn, Herdwicks)
                     row(3020, 3460, 7.8, ('beech0', 'beech1'), 13), row(3560, 4160, 7.4, ('hawthorn0', 'hawthorn1', 'hawthorn0'), 17), row(4480, 5180, 7.4, OAK, 9.5), row(4490, 5170, 13.5, ('oak1', 'oak0'), 11),
                     row(5290, 5760, 7.2, ('ash1',), 8), row(5290, 5760, 13, ('ash1', 'rowan0'), 9), row(5880, 6320, 7.4, ('alarch0',), 8), row(5880, 6320, 13.5, ('alarch0',), 9), row(6390, 7420, 7.2, OAK, 9), row(6400, 7400, 13, ('oak1', 'ash1', 'oak0'), 10.5),
                     row(8000, 8600, 7.6, ('ash0', 'hawthorn0', 'oak0'), 31, 'right'), row(9100, 9360, 7.6, BIR, 15), row(9960, 10560, 8.5, ('ash1', 'rowan0', 'hawthorn1'), 23),
                     row(12900, 13800, 15, ('hawthorn1', 'rowan0'), 95), row(16040, 16560, 13, ('hawthorn1', 'rowan0'), 70, 'right'), row(17480, 17900, 14, ('hawthorn1',), 110), row(18990, 19280, 15, ('hawthorn1', 'rowan0'), 65, 'left'), row(19440, 19950, 12, ('rowan0', 'hawthorn1', 'ash1'), 48),
                     row(20520, 21240, 7.4, ('hawthorn0', 'ash0', 'hawthorn0', 'oak0'), 19), row(22120, 22540, 7.4, ('hawthorn0', 'oak0', 'hawthorn1', 'ash0'), 24, 'right'), row(22120, 22540, 7.6, ('oak0', 'ash0'), 22, 'left'), row(22760, 23760, 7.4, ('oak0', 'hawthorn0', 'beech0', 'ash0'), 17), row(22760, 23700, 14, OAK, 15, 'left')]
    S['treeTileM'] = 640; S['vegetation'].update(forestDensity=.62, bareAboveM=135, bareKeep=.02, treelineM=205, coverBoost=1.5)      # (the open fell begins at Fell Foot; what the version for phones plants stops there too)
    # Eskdale's middle kilometre is open: hay meadows and the river, no wood beside the road
    S['viewLanes'] = [{'fromM': 2430, 'toM': 2970, 'widthM': 44}, {'fromM': 21380, 'toM': 22060, 'widthM': 46}, *(S.get('viewLanes') or []), {'fromM': 10750, 'toM': 15300, 'widthM': 150}, {'fromM': 16050, 'toM': 19680, 'widthM': 150}]      # (no wood on the open fell: the version for phones grew oaks over the gather and the fort)
