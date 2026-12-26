"""The trees, each stretch its own: rowans by the crofts of Kishorn, birchwood up to the Russel Burn, none on the hill, thorns bent by the wind along the Allt Beag, big sycamores and ash round Applecross."""


def apply(S, api):
    row = lambda a, b, l, sp, e, sd='both', **o: {'fromM': a, 'toM': b, 'lateralM': l, 'everyM': e, 'species': list(sp), 'gap': .12, **({} if sd == 'both' else {'sides': sd}), **o}
    ASH, BIR, SYC, ROW, THORN = ('ash0',), ('ash1', 'rowan1'), ('beech0',), ('rowan0', 'hawthorn1'), ('hawthorn0',)
    PINE, LOW = ('scots0',), ('hawthorn1', 'rowan1')
    S['treeRows'] = [row(520, 1240, 9.5, ('rowan0', 'rowan1', 'hawthorn1'), 30, 'right'), row(1580, 1780, 8.5, ('rowan1', 'ash1'), 13, 'left'), row(1900, 2140, 8.0, ('rowan1', 'hawthorn1', 'rowan0'), 12, 'right'), row(2580, 3180, 7.6, LOW, 7.5, 'right'), row(2600, 3160, 12, ('rowan1', 'ash1'), 9, 'right'), row(2600, 3170, 18, ('ash1', 'rowan1'), 10, 'right'),
                     row(3240, 3690, 7.6, ('rowan1', 'hawthorn1', 'ash1'), 9), row(3260, 3680, 13, ('ash1', 'rowan1'), 9), row(3740, 4240, 9.5, PINE, 17), row(3750, 4230, 15, ('scots0', 'rowan1', 'scots0'), 13), row(3760, 4200, 7.4, ('hawthorn1',), 15), row(4300, 4680, 8.2, ('rowan0', 'hawthorn1', 'rowan1'), 13), row(4800, 4960, 10, ('scots0',), 70, 'left'),
                     row(5400, 5540, 9.5, PINE, 24, 'right'), row(6070, 6260, 11, PINE, 30, 'left'), row(15920, 16010, 11, ('rowan0',), 40, 'right'), row(14980, 15420, 13, THORN, 48, 'right'), row(15500, 17100, 11, ('hawthorn0', 'hawthorn1', 'hawthorn0'), 46), row(17300, 17760, 8.6, ('hawthorn0', 'rowan1'), 24, 'left'), row(17880, 18420, 8.8, ('beech0', 'scots0', 'ash0', 'beech0'), 14, 'left'), row(17900, 18400, 16, ('scots0', 'beech0', 'ash0'), 13, 'left'), row(18500, 19060, 9, ('rowan0', 'rowan1'), 40, 'left')]
    S['treeTileM'] = 640; S['vegetation'].update(cover=['faiyr', 'rennagh', 'freoagh', 'faiyr', 'moor', 'aittin', 'faiyr', 'moor'], forestDensity=.10, loneTrees=0, bareAboveM=118, bareKeep=.01, treelineM=135)
    S['viewLanes'] = [{'fromM': 0, 'toM': 1300, 'widthM': 90}, {'fromM': 4700, 'toM': 15000, 'widthM': 160}, {'fromM': 16900, 'toM': 19700, 'widthM': 110}]
