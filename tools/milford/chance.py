"""Things set down by chance, always the same chance."""


def scatter(R, a, b, step, lat, rot=(0, 360), scale=(1, 1), sides=('left', 'right')):
    """One about every step metres, side, distance, turn and size by chance → [(atM, side, lateralM, rot, scale)]"""
    m, out = a + step * R.random(), []
    while m < b: out.append((round(m), R.choice(sides), round(R.uniform(*lat), 1), round(R.uniform(*rot)), round(R.uniform(*scale), 2))); m += step * R.uniform(.55, 1.45)
    return out
