"""The trees, each stretch its own: rowans by the crofts of Kishorn, birchwood up to the Russel Burn, none on the hill, thorns bent by the wind along the Allt Beag, big sycamores and ash round Applecross."""


def apply(S, api):
    row = lambda a, b, l, sp, e, sd='both', **o: {'fromM': a, 'toM': b, 'lateralM': l, 'everyM': e, 'species': list(sp), 'gap': .12, **({} if sd == 'both' else {'sides': sd}), **o}
    ASH, BIR, SYC, ROW, THORN = ('ash0',), ('ash1', 'rowan1'), ('beech0',), ('rowan0', 'hawthorn1'), ('hawthorn0',)
    S['treeRows'] = [row(520, 1240, 9.5, ('rowan0', 'ash1', 'rowan0'), 34, 'right'), row(1580, 1780, 8.5, BIR, 13, 'left'), row(1900, 2140, 8.0, ('ash1', 'rowan0'), 14, 'right'), row(2580, 3180, 7.8, BIR, 11, 'right'), row(2600, 3160, 13, ('ash1',), 10, 'right'),
                     row(3240, 4240, 7.6, BIR, 10.5), row(3260, 4220, 13, ('ash1', 'rowan0', 'rowan1'), 11), row(3700, 4200, 19, ('ash1',), 11), row(4300, 4680, 8.2, ('rowan0', 'ash1'), 15), row(4800, 4960, 10, ('rowan0',), 40, 'left'),
                     row(14980, 15420, 13, THORN, 55, 'right'), row(15500, 17100, 11, ('hawthorn0', 'rowan0'), 58), row(17300, 17760, 8.6, ('hawthorn0', 'ash1'), 24, 'left'), row(17880, 18420, 8.8, ('beech0', 'ash0', 'beech0'), 15, 'left'), row(17900, 18400, 16, ('ash0', 'beech0'), 15, 'left'), row(18500, 19060, 9, ('rowan0', 'ash1'), 40, 'left')]
    S['treeTileM'] = 640; S['vegetation'].update(forestDensity=.10, bareAboveM=118, bareKeep=.01, treelineM=135)
    S['viewLanes'] = [{'fromM': 0, 'toM': 1300, 'widthM': 90}, {'fromM': 4700, 'toM': 15000, 'widthM': 160}, {'fromM': 16900, 'toM': 19700, 'widthM': 110}]
