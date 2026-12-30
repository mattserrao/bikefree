"""[fidelity budget, 30 Dec 2026] London: the ground below St Paul's, km 4.1-4.3 left and km 8.06-8.31 right (the same slope, seen on the way out and on the way home): terraced gardens (tools/london/garden_kit.py) in place of a bare dark field. apply(S, api)."""
from london.ground import M

FOOT = (604., -604.)      # the foot of the steps, in line with the cathedral's south door


def apply(S, api):
    T, CB = S['street'], S['cityBlocks']; T['kits'].append('models/london/garden.json'); x, z = FOOT
    T['items'].append({'asset': 'lg_garden', 'atM': 4262, 'side': 'left', 'lat': 0, 'r': .1, 'xz': [x, z], 'yaw': 0, 'y': 0})
    for P in (((x - 158, z + 6), (x + 66, z + 6), (x + 64, z - 90), (x - 124, z - 90)), ((x - 112, z - 88), (x + 114, z - 88), (x + 114, z - 192), (x - 112, z - 192))): CB['areas'].append({'pts': [M.ll(*p)[:2] for p in P], 'drop': True})
    # a walk from the pavement to the steps; no tree in its line
    door = lambda q: abs(float(M.off(q['fromM'], (1 if q['sides'] == 'right' else -1) * q['lateralM'])[0]) - x) < 11 and 8040 < q['fromM'] < 8330
    S['treeRows'][:] = [q for q in S['treeRows'] if not door(q)]
    S['avenue'].setdefault('lawns', []).append({'fromM': 8062, 'toM': 8306, 'side': 'right', 'lat': [24, 82], 'onGround': True})
