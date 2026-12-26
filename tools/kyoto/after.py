"""Last: the squares' own light, once everything stands."""
def apply(S, api):
    from . import plan
    for p, r, k, col in api.get('spots', []):
        m = plan.find(*p); u = plan.way(m); d = (p[0] - plan.at(m)[0]) * u[1] - (p[1] - plan.at(m)[1]) * u[0]; S['cityBlocks']['lightSpots'].append({'atM': api['m'](m), 'side': 'left' if round(float(d), 1) < 0 else 'right', 'lat': round(abs(float(d)), 1), 'r': r, 'p': k, 'color': col})
