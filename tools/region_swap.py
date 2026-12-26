#!/usr/bin/env python3
"""[toolbox regions, 21 Dec 2026] A route that borrowed another region's plants gets its own: the region's pack in "packs", the borrowed
models renamed to the pack's own (trees, shrubs, grass, flowers, rocks: in vegetation, treeRows, scrub, streetTrees), the zones' flowers
from the pack, and each new tree drawn as its grown species (suite.trees). Plain data, safe to run twice.

    python3 tools/region_swap.py                 the routes kept by hand (Pittsburgh, Big Sur, Hetch Hetchy): in place
    python3 tools/region_swap.py <id> …          these routes, in place
    python3 tools/region_swap.py --list          what each route gets

The rows' scene scripts call apply() last (tools/italy_scenes.py main), so a script run keeps it. A new route of one of these regions:
add a line to SWAPS. The packs: js/world/toolbox/packs/<pack>.js; their grown trees: upstate-trees.js REGION_SPECIES, endless-trees.js EXTRA.
"""
import json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SC = os.path.join(ROOT, 'routes', 'scenes')

# each pack's tree stand-ins → the grown species the engine draws
GROWN = {
    'iberia': {'carballo': 'carballo', 'haya': 'beech', 'alcornoque': 'alcornoque', 'encina': 'leccio', 'castano': 'castagno', 'pinocarrasco': 'aleppo'},
    'hellas': {'elatos': 'greekfir', 'pefko': 'aleppo', 'platanos': 'platane', 'prinari': 'prinari', 'dryos': 'roverella', 'kyparissi': 'cipresso', 'elia': 'olivo'},
    'pyrenees': {'hetre': 'beech', 'bouleau': 'birch', 'sapin': 'fir', 'pincrochet': 'uncinata', 'pinsylv': 'ponderosa'},
    'carpathia': {'fag': 'beech', 'paltin': 'paltin', 'mesteacan': 'birch', 'molid': 'alpspruce', 'brad': 'fir', 'zada': 'summerlarch'},
    'lowland': {'knotwilg': 'knotwilg', 'eik': 'carballo', 'els': 'older'},
    'appalachia': {'tulip': 'tuliptree', 'sycamore': 'sycamoreA', 'aoak': 'redoak', 'amaple': 'sugarmaple', 'awalnut': 'blackwalnut', 'aredbud': 'redbud', 'ahemlock': 'hemlock'},
    'sierra': {'sequoiaS': 'sequoia', 'redwoodS': 'redwood', 'sugarpineS': 'sugarpine', 'incenseS': 'incense', 'blackoakS': 'blackoak', 'liveoakS': 'liveoak'},
    'northern-rockies': {'espruce': 'alpspruce', 'subfir': 'fir', 'lodgepole': 'shorepine', 'aspen': 'birch'},
}

SPAIN_N = {'roverella': 'carballo', 'beech': 'haya', 'castagno': 'castano', 'broom': 'tojo', 'alpenrose': 'brezo', 'haygrass': 'pasto', 'marguerite': 'jaramago', 'lavender': 'cantueso', 'gentian': 'amapola'}
GREEK = {'leccio': 'prinari', 'macchia': 'schinos', 'rosmarino': 'thymari', 'ginestra': 'astivida', 'oleandro': 'pikrodafni', 'malva': 'anemoni', 'papavero': 'paparouna', 'margherita': 'chamomili'}
ALPS_LOW = {'haygrass': 'pasto'}
PYRENEES = {'aspruce': 'sapin', 'afir': 'sapin', 'alarch': 'pincrochet', 'arolle': 'pincrochet', 'blackpine': 'pincrochet', 'scots': 'pinsylv', 'beech': 'hetre',
            'alpenrose': 'rhodo', 'ajuniper': 'genevrierP', 'haygrass': 'gispet', 'gentian': 'gentianeP', 'campanula': 'irisP', 'marguerite': 'lisP', 'willowherb': 'chardon'}
CARPATHIA = {'aspruce': 'molid', 'afir': 'brad', 'alarch': 'zada', 'beech': 'fag', 'fieldmaple': 'paltin', 'alpenrose': 'smirdar', 'pinmugo': 'jneapanita', 'ajuniper': 'jneapan',
             'hazel': 'alun', 'gentian': 'ghintura', 'campanula': 'clopotel', 'marguerite': 'margareta', 'haygrass': 'iarba'}
ROCKIES = {'aspruce': 'espruce', 'afir': 'subfir', 'alarch': 'subfir', 'arolle': 'lodgepole', 'scots': 'lodgepole', 'blackpine': 'lodgepole', 'beech': 'aspen', 'ash': 'aspen',
           'fieldmaple': 'aspen', 'oak': 'aspen', 'walnut': 'aspen', 'alpenrose': 'huckleberry', 'ajuniper': 'juniper', 'greenalder': 'alder', 'pinmugo': 'krummholz',
           'haygrass': 'bunchgrass', 'shortgrass': 'meadowgrass', 'marguerite': 'aster', 'gentian': 'arnica', 'campanula': 'lupine', 'willowherb': 'fireweed',
           'alog': 'log', 'astump': 'stump0', 'amoss': 'mossmat0', 'abranch': 'branch0', 'astone': 'stone0', 'awillow': 'willow', 'hazel': 'serviceberry', 'ascree': 'talus',
           'broom': 'thimbleberry', 'lavender': 'aster', 'adrygrass': 'drygrass'}
LOWLAND = {'saule': 'knotwilg', 'oak': 'eik', 'haygrass': 'weidegras', 'marguerite': 'boterbloem'}
PITTSBURGH = {'beech': 'tulip', 'oak': 'aoak', 'fieldmaple': 'amaple', 'ash': 'sycamore', 'fir': 'ahemlock'}

# route → (packs: added first, dropped), names (old → new, a numbered model keeps its number, up to the new one's variants), the zones' pack,
#          suite (model → grown species, for routes whose trees aren't renamed)
SWAPS = {
    'jaizkibel': dict(add=['iberia'], names=SPAIN_N, zones='iberia'),
    'angliru': dict(add=['iberia'], names=SPAIN_N, zones='iberia'),
    'sacalobra': dict(add=['iberia'], names={'pinodom': 'pinocarrasco', 'leccio': 'encina', 'macchia': 'lentisco', 'ginestra': 'retama', 'agave': 'palmito'}, zones='iberia'),
    'madrid': dict(add=['iberia'], names={'marguerite': 'jaramago', 'shortgrass': 'pasto'}, zones='iberia'),
    'santorini': dict(add=['hellas'], names={**GREEK, 'pinodom': 'pefko'}, zones='hellas'),
    'meteora': dict(add=['hellas'], names=GREEK, zones='hellas'),
    'olympus': dict(add=['hellas'], names={**GREEK, 'afir': 'elatos'}, zones='hellas'),
    'athens': dict(add=['hellas'], names={**GREEK, 'pinodom': 'pefko'}, zones='hellas'),
    'tourmalet': dict(add=['pyrenees'], names=PYRENEES, zones='pyrenees'),
    'transfagarasan': dict(add=['carpathia'], names=CARPATHIA, zones='carpathia', suite={'fag0': 'psugar', 'fag1': 'predoak', 'paltin0': 'pginkgo', 'paltin1': 'pelm', 'mesteacan0': 'pginkgo', 'mesteacan1': 'pginkgo', 'zada0': 'pginkgo', 'zada1': 'pginkgo'}),      # (October)
    'icefields': dict(add=['northern-rockies'], drop=['alps'], names=ROCKIES, zones='northern-rockies'),
    'roubaix': dict(add=['lowland'], names=LOWLAND, zones='lowland'),
    'flanders': dict(add=['lowland'], names=LOWLAND, zones='lowland'),
    'alpedhuez': dict(suite={'oak0': 'roverella'}),      # (hand-kept: the desert oak's autumn red in midsummer; finish.py does it for the rows)
    'bigsur': dict(suite={'broadleaf0': 'liveoak', 'broadleaf1': 'liveoak', 'fir0': 'redwood', 'fir1': 'redwood'},
                   homes={'set': 'california', 'seed': 92, 'villages': [{'fromM': 120, 'toM': 700, 'setbackM': 12}, {'fromM': 32600, 'toM': 33300, 'setbackM': 12, 'centre': ['ca_store', 'ca_chapel']}]}),
    'goingtothesun': dict(homes={'set': 'rockies', 'seed': 51, 'villages': [{'fromM': 80, 'toM': 420, 'setbackM': 13, 'sheds': .3}, {'fromM': 13150, 'toM': 13500, 'setbackM': 14, 'centre': ['rk_lodge'], 'sheds': .2},
                                                                              {'fromM': 66180, 'toM': 66480, 'setbackM': 14, 'centre': ['rk_station'], 'sheds': .2}, {'fromM': 75000, 'toM': 75400, 'setbackM': 13, 'centre': ['rk_station', 'rk_lodge']}]}),
    'hetchhetchy': dict(suite={'fir0': 'incense', 'fir1': 'sugarpine', 'pine1': 'incense', 'broadleaf0': 'blackoak', 'broadleaf1': 'liveoak'}),
    **{rid: dict(add=['appalachia'], drop=['alps'], names=PITTSBURGH) for rid in ('pittsburgh', 'pittsburgh-allegheny', 'pittsburgh-westend', 'pittsburgh-oakland', 'pittsburgh-polish',
                                                                                   'pittsburgh-homestead', 'pittsburgh-northside', 'pittsburgh-eastend', 'pittsburgh-slopes', 'pittsburgh-subway')},
}
# a renamed tree's crown in the zones' "crowns" ([radius, crown foot] in metres), where it differs from the kind it replaced
CROWNS = {'prinari': [3, .8], 'pefko': [3.4, 5], 'pinocarrasco': [3.4, 5], 'elatos': [2.6, 2], 'carballo': [6.5, 4], 'eik': [6.5, 4], 'knotwilg': [3.2, 3], 'pincrochet': [1.9, 1.5], 'sapin': [2.8, 2]}
FIELDS = ('vegetation', 'treeRows', 'streetTrees')      # (not "scrub": its kinds are the scrub kit's, vegetation/scrub.js)
VARIANTS = 2      # every [toolbox regions] pack tree has two (0, 1)


def _rename(names):
    pat = re.compile(r'(?<![A-Za-z])(' + '|'.join(sorted(map(re.escape, names), key=len, reverse=True)) + r')(\d*)(?![A-Za-z])')
    def one(m):
        new = names[m.group(1)]; d = m.group(2)
        return new + (str(min(int(d), VARIANTS - 1)) if d else '')
    def walk(v):
        if isinstance(v, str): return pat.sub(one, v)
        if isinstance(v, list): return [walk(x) for x in v]
        if isinstance(v, dict):
            out = {}
            for k, x in v.items():
                k2 = pat.sub(one, k); x2 = walk(x)
                if k2 in out and isinstance(out[k2], (int, float)) and isinstance(x2, (int, float)): out[k2] = round(out[k2] + x2, 4)   # two old kinds onto one: their shares add
                else: out[k2] = x2
            return out
        return v
    return walk


def apply(rid, S):
    q = SWAPS.get(rid)
    if not q: return S
    packs = [p for p in (S.get('packs') or []) if p not in q.get('drop', ())]
    S['packs'] = list(dict.fromkeys(q.get('add', []) + packs))
    names = q.get('names') or {}
    if names:
        walk = _rename(names)
        for f in FIELDS:
            if f in S: S[f] = walk(S[f])
    z = (S.get('vegetation') or {}).get('zones')
    if q.get('zones') and isinstance(z, dict): z['pack'] = q['zones']
    if isinstance(z, dict) and isinstance(z.get('crowns'), dict):
        for k in z['crowns']:
            if k in CROWNS and k in names.values(): z['crowns'][k] = CROWNS[k]
    if q.get('homes') and not S.get('homes'): S['homes'] = json.loads(json.dumps(q['homes']))      # (a hand-kept route with no map buildings: villages at its real settlements)
    suite = (S.get('suite') or {}).get('trees')
    if isinstance(suite, dict):
        text = json.dumps([S.get(f) for f in FIELDS])
        grown = {k: v for p in q.get('add', []) for k, v in GROWN.get(p, {}).items()}
        for old, new in names.items():
            for k in [k for k in suite if re.fullmatch(re.escape(old) + r'\d*', k)]:      # a model no longer planted: its grown kind isn't built
                if not re.search(r'(?<![A-Za-z])' + re.escape(k) + r'(?![A-Za-z0-9])', text): del suite[k]
            if new in grown:
                for v in range(VARIANTS): suite[f'{new}{v}'] = grown[new]
        suite.update(q.get('suite', {}))
    return S


def main():
    if '--list' in sys.argv:
        for rid, q in SWAPS.items(): print(f"{rid}: packs +{q.get('add', [])} -{q.get('drop', [])}; {len(q.get('names', {}))} names; suite {q.get('suite', {})}")
        return
    ids = [a for a in sys.argv[1:] if not a.startswith('-')] or ['alpedhuez', 'bigsur', 'hetchhetchy', 'goingtothesun'] + [r for r in SWAPS if r.startswith('pittsburgh')]
    for rid in ids:
        path = os.path.join(SC, f'{rid}.json'); raw = open(path).read(); S = json.loads(raw)
        S = apply(rid, S)
        O = json.loads(raw)
        if not re.search(r'^    ', raw, re.M) and not re.search(r'^ "', raw, re.M):      # the rows' one-key-a-line layout
            items = list(S.items()); out = ['{'] + [f'  {json.dumps(k)}: {json.dumps(v, ensure_ascii=False)}' + (',' if i < len(items) - 1 else '') for i, (k, v) in enumerate(items)] + ['}']
            text = '\n'.join(out) + '\n'
        else:      # a hand-kept file in its own indent and escaping
            fmt = next(((ind, asc) for ind in (2, 1) for asc in (False, True) if json.dumps(O, indent=ind, ensure_ascii=asc) + '\n' == raw or json.dumps(O, indent=ind, ensure_ascii=asc) == raw), (2, False))
            text = json.dumps(S, indent=fmt[0], ensure_ascii=fmt[1]) + ('\n' if raw.endswith('\n') else '')
        if text != raw: open(path, 'w').write(text); print(f'{rid}: swapped')
        else: print(f'{rid}: already')


if __name__ == '__main__': main()
