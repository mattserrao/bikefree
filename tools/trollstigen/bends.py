"""The hairpins: bare rock where the road is cut into the wall, low stone parapets over the drop. The line, the gradient and the names of the bends stay as they were."""
CUTS = [(13870, 14160, 'left'), (14470, 14700, 'left'), (14780, 14950, 'left'), (15020, 15262, 'right'), (15275, 15760, 'left'), (15800, 15995, 'right'), (16060, 16312, 'left'), (16368, 16470, 'left'), (16500, 16612, 'right'), (16622, 16985, 'left'),
        (17045, 17400, 'right'), (17440, 18140, 'left'), (18200, 18880, 'right')]


def apply(S, api):
    P = S['place']; wall = ('no_mur', 'no_murb', 'no_murc', 'no_murlinje', 'no_bergvegg'); P[:] = [q for q in P if not (q['asset'] in wall and 13850 < q.get('atM', 0) < 18900)]
    S['rockCuts'] = [dict(fromM=a, toM=b, side=s, color='#26292b', color2='#3f4445', deepM=1.0, bedM=1.15, maxM=11 if a < 18000 else 6, wet=.62 if a > 15300 and a < 17500 else .4, seed=i) for i, (a, b, s) in enumerate(CUTS)]
