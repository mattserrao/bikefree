"""[transfagarasan treatment, 26 Dec 2026] The Transfăgărășan's own parts, called at the end of transfagarasan() in tools/newfive_scenes.py: each file has apply(S, api). Early autumn, valley mist to a clear afternoon: a Saxon street, the river, four woods, the Bâlea fall under its chalet, the whole ladder of bends, the lake.
way.py: the road as the ride counts it (road.json: tools/road_rows.mjs transfagarasan). plan.py: every place and measure. ground.py: the land, shaped once from main's own files. looks.py: the camera's turns. kit.py → models/transfagarasan/street.json. The engine's side: the "transfagarasan" block in js/engine/routes.js."""
import importlib

BENDS = (7610, 8890, 9140, 9440, 9570, 9880, 10090, 10320, 11060, 11970, 12770, 13540, 17570, 19660, 24100, 24220, 24440, 24600, 25120, 25300, 25750, 25880, 26130, 26530, 26790, 27100, 27560, 27980, 28100, 28900, 29030, 29690, 30240, 30410, 30470)
PARTS = ('village', 'river', 'woods', 'cascade', 'ladder', 'lake', 'life')


def dress(S, api):
    for p in PARTS: importlib.import_module(f'{__name__}.{p}').apply(S, api)
    from . import way
    side = lambda q: q['lat'] if q['side'] == 'right' else -q['lat']
    def stands(q):      # boulders and heaps only where the slope lets them sit, barns and houses clear of every leg of the road
        if 'll' in q: return True
        if q['asset'].startswith('tf_stanca'): r = (1.2, 1.9, 2.8)[int(q['asset'][-1])] * q.get('scale', 1); k, near = way.rise(q['atM'], side(q), r); return k < .95 * r and near > r + 5.2
        if q['asset'] == 'tf_sura': return min(way.metre(*way.at(q['atM'] + a, side(q) + b))[1] for a in (-9, 0, 9) for b in (-1, 10)) > 24
        return True
    S['roadKit']['items'] = [q for q in S['roadKit']['items'] if stands(q)]
    for q in S['roadKit']['items']:      # (their place on the map as well: the ride check counts what it finds there)
        if 'll' not in q and not q['asset'].startswith(('tf_trotuar', 'tf_pod', 'tf_gard', 'tf_nuiele', 'tf_tarc', 'tf_scara', 'sv_bachfels')): q['ll'] = [round(float(v), 7) for v in way.at(q['atM'], q['lat'] if q['side'] == 'right' else -q['lat'])]
    return S
