"""Where the stacks stand: metres along, metres to the right of the road (− left), the model, its scale. None higher than what stood in its place before the treatment, only better made.
H, R: each model's height and foot (kit.py)."""
H = dict(a=45, b=37, c=50, d=41, e=33); R = dict(a=15, b=19, c=13, d=14, e=17)
Q = lambda m, right, k, s: dict(atM=m, right=right, model=f'ap_stack{k}', scale=s, r=R[k] * s, h=H[k] * s)
STACKS = [Q(6080, -140, 'c', .95), Q(6350, -190, 'a', 1.15), Q(6480, -118, 'b', 1.35), Q(6700, -235, 'd', 1.45), Q(6860, -135, 'a', 1.3), Q(7030, -190, 'e', 1.6), Q(7170, -112, 'c', 1.25), Q(7340, -265, 'd', 1.7),
          Q(7480, -150, 'b', 1.7), Q(7660, -112, 'c', 1.4), Q(7850, -215, 'a', 1.6), Q(8010, -132, 'd', 1.55), Q(8230, -170, 'c', 1.35), Q(8420, -125, 'e', 1.55), Q(8640, -225, 'b', 1.7),
          # the great ones farther out, ahead of the rider from km 7 on, and Gog and Magog off Gibson Beach
          Q(8462, -560, 'c', 2.45), Q(8518, -470, 'a', 2.25), Q(8702, -533, 'd', 3.3), Q(9258, -493, 'a', 2.9), Q(9268, -625, 'b', 2.5), Q(9432, -585, 'd', 3.0), Q(5994, -185, 'a', 1.6), Q(6034, -265, 'd', 1.5)]
