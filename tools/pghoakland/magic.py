"""[pittsburgh showcase, second polish, 22 Dec 2026] The decorations and the surprises, the whole lap. apply(S, api) after the area files: S the scene so far, api as theirs (tools/pittsburgh_oakland_scenes.py).
Its things: magic_kit.py; the great tree js/world/toolbox/city/great-tree.js, fireworks and the sleigh in js/world/toolbox/effects."""


def apply(S, api):
    T = S['street']; T.setdefault('kits', []).append('models/pittsburgh/magic.json'); items = T['items']; LAP = api['END']
    # ---- the great tree on PPG Place, and its younger sisters at Penn Avenue, on the lawns, on the North Shore, at Station Square: full firs in place of the kit's
    trees = []
    for q in [q for q in items if q['asset'] == 'greattree']:
        items.remove(q); k = q.get('scale', 1); at_ = {'xz': q['xz']} if q.get('xz') else {'atM': q['atM'], 'side': q['side'], 'lat': q['lat']}
        if q['atM'] < 100: trees.insert(0, {**at_, 'h': 36, 'r': 9.4, 'up': .06, 'seed': 7, 'moment': {'wakeM': LAP - 50, 'topM': LAP + 14, 'holdM': 330, 'seconds': 7}})
        else: trees.append({**at_, 'h': round(20 * k + 2, 1), 'r': round(5.6 * k + .4, 1), 'seed': 11 + len(trees) * 3, 'k': .5, 'gifts': k > .6})
    S['greatTrees'] = trees
    # nothing hangs before the tree from the last corner on
    F = S['festive']; items[:] = [q for q in items if not (q['asset'] == 'mk_canopy' and (q['atM'] > LAP - 44 or q['atM'] < 100))]
    F['zones'] = [q for q in F['zones'] if not (q['dress'] == 'plaza' and q['fromM'] < 60)] ; F['zones'] = [{**q, 'toM': LAP - 40} if q['dress'] == 'plaza' and q['toM'] > LAP - 40 else q for q in F['zones']]
    S['fireworks'] = {'atM': 58, 'side': 'right', 'lat': 21.5, 'reachM': [38, 190], 'minM': 24, 'seconds': 26}
    S['skySleigh'] = {'fromM': 18205, 'atM': 18290, 'path': [[250, -240, 30], [170, -110, 40], [150, 40, 52], [240, 230, 86]], 'seconds': 12, 'scale': 3.2}
