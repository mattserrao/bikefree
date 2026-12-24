#!/usr/bin/env python3
"""A new region of country routes, from the first file to the last registration. [region toolbox, 18 Dec 2026]

    python3 tools/new_region.py start andes2 "Northern Chile" atacama,lauca …    writes tools/andes2_scenes.py (four scenes to fill in, on tools/region_kit.py)
    python3 tools/new_region.py check paine chalten castillo ushuaia             what is still missing anywhere in the app, one line each
    python3 tools/new_region.py build paine …                                    every step after the scene script, in order, then the automatic checks

The whole way, with what each step is for: ROUTES.md, "A new region".
"""
import glob, json, os, re, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT); read = lambda p: open(p).read() if os.path.exists(p) else ''

SCENE = '''

# ====================================================================================== {ID}
def {id}():
    # 1 the facts by metre: python3 tools/fetch_osm_corridor.py {id}; python3 tools/polish/facts.py {id}
    S, END, FIN, R = RG.scene('{id}', '{ID}', 'Province, Country', 'What the rider sees, in four sentences.', {seed}, ['models/{row}/{id}.json'],
        light='clear', air='clear', snow=(1500, 1000), palette=GROUND,      # light: clear sunrise golden gaps evening · air: crystal clear soft
        sights=[sight('The great sight', 0, 0, topM=1000, wideM=800)])       # (what people come for; ride_check measures it)
    S['sound'] = {{'note': '', 'base': {{'woods': .3, 'open': .4}}}}
    RG.plant(S, [{{'maxM': 900, 'mix': {{}}}}, {{'mix': {{}}}}], {{}}, {{}}, forestDensity=.8)
    S['viewLanes'] = open_view(); S['buildingKit'] = kit([{{'preset': 'PRESET'}}]); S['paving'] = []; S['lookouts'] = []
    S['raceDay'] = RG.race(FIN, END, [(0, 150, .6, 2, .85, 'Start'), (FIN - 110, END, 1.4, 3, .97, 'Finish')], [], {seed}, [])
    S['boards'] = []; P = S['place']
    P += things('xx_house', [])                                              # what stands near which metre; tools/settle.py finds the exact spots
    RG.fill(S, [], 170)                                                      # [(from, to, [(asset, lateral, clear)])]: no empty stretch, no two alike
    S['preview'] = {{'positionM': 1000, 'camera': 'chase'}}; return S
'''


def start(row, name, ids):
    f = f'tools/{row}_scenes.py'
    if os.path.exists(f): sys.exit(f'{f} exists already')
    open(f, 'w').write(f'#!/usr/bin/env python3\n"""Writes the {name} row\'s scenes: {", ".join(ids)}."""\nimport math, os, random, sys\nsys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))\nfrom region_kit import *\n\n'
        "GROUND = {}      # (grass, meadow, rock, sand, water, snow, forest, canopy …: see another row)\n"
        "RG = Region('PACK', board='STYLE', words=[], shirts=[], cars=(), trees={}, crowns={}, roles={}, swap={}, under=[], alpine={}, grasses=[], cover=())      # region_kit.Region says what each is\n"
        + ''.join(SCENE.format(id=i, ID=i.title(), row=row, seed=20001 + k) for k, i in enumerate(ids)) + '\n\nSCENES = {' + ', '.join(f"'{i}': {i}" for i in ids) + "}\nif __name__ == '__main__': RG.main(SCENES)\n")
    print(f'wrote {f}. Next: the roads (tools/trace_osm.py → routes/catalog.json → tools/build_park_routes.py), then: python3 tools/new_region.py check {" ".join(ids)}')


def check(ids):
    park = {p['id']: p for p in json.loads(read('routes/parks/index.json'))}; miss = []; no = lambda i, what, how: miss.append((i, what, how))
    for i in ids:
        if i not in park: no(i, 'no road', 'routes/catalog.json, then python3 tools/build_park_routes.py ' + i); continue
        s = json.loads(read(f'routes/scenes/{i}.json') or '{}')
        for f, how in ((f'routes/scenes/{i}.json', 'the scene script'), (f'routes/scenes/{i}-places.bin.gz', 'python3 tools/build_places.py ' + i), (f'routes/scenes/{i}-terrain.grid.bin.gz', 'python3 tools/build_terrain_grid.py ' + i), (f'routes/scenes/{i}-far.json', f'python3 tools/far_terrain_route.py {i} --snow a,b --cellM 300'),
                       (f'routes/places/{i}.webp', 'the menu picture: a spot in tools/menu-pictures.json, then python3 tools/menu_pictures.py ' + i), (f'tools/sources/settle/{i}.json', 'python3 tools/settle.py ' + i)):
            if not os.path.exists(f): no(i, f'no {f}', how)
        if not s.get('sights'): no(i, 'no sights named', 'scene(sights=[sight(…)])')
        for k in s.get('kits', []):
            k = k if isinstance(k, str) else k['file']
            if not os.path.exists(k): no(i, f'no {k}', 'the Blender kit')
        for f, what in (('js/app/place-hero.js', 'the place picture list'), ('js/race/tours.js', 'a tour'), ('test/smooth-turns.test.mjs', 'the turns test')):
            if not re.search(rf"\b(builtin-park-)?{i}\b", read(f)): no(i, f'not in {f}', what)
        if not re.search(rf"^  {i}: \{{", read('tools/segments/maps.mjs'), re.M): no(i, 'no segments or achievements', 'tools/segments/maps.mjs, then npm run segments')
        elif not os.path.exists(f'routes/cities/{i}-achievements.json'): no(i, 'segments not built', 'npm run segments')
        if f'"{i}"' not in read('tools/polish/spots.json'): no(i, 'no photo spots', 'python3 tools/polish/score.py (all routes: with an id it only prints)')
        if f'"{i}"' not in read('routes/about.json'): no(i, 'no text for the menu', 'routes/about.json')
        if not re.search(rf"ids: \['{i}-", read('js/kit/catalog.js')): no(i, 'no kit to win here', 'js/kit/catalog.js')
        land = park[i]['park'].split(',')[-1].strip()
        if f"'{land}'" not in read('js/app/place-map.js'): no(i, f'{land} not known', 'js/app/place-map.js')
        if f'{land}:' not in read('js/app/route-browser.js') and f"'{land}':" not in read('js/app/route-browser.js'): no(i, f'{land} has no region on the globe', 'js/app/route-browser.js: CC, REGION_OF, REGION_NAMES')
        if f"name: '{land}'" not in read('js/app/flags.js'): no(i, f'no flag of {land}', 'js/app/flags.js')
    for i, a, b in miss: print(f'{i:14} {a:52} → {b}')
    print(f'{len(miss)} missing'); return not miss


def build(ids):
    snow = {i: next((m[1] for f in glob.glob('tools/*_scenes.py') if (m := re.search(rf'\b{i} (\d+,\d+)', read(f)))), '1500,1900') for i in ids}
    for i in ids:
        for c in ([sys.executable, 'tools/settle.py', i], [sys.executable, 'tools/build_places.py', i], [sys.executable, 'tools/build_terrain_grid.py', i], [sys.executable, 'tools/settle.py', i], [sys.executable, 'tools/far_terrain_route.py', i, '--snow', snow[i], '--cellM', '300']):
            if ('build_terrain_grid' in c[1] or 'far_terrain' in c[1]) and '"given"' in read(f'routes/scenes/{i}.json'): continue      # ("terrainBuild": { "given": true }: invented country, its ground comes with it: tools/kanab_source.py)
            r = subprocess.run(c, capture_output=True, text=True, env={**os.environ, 'BIKEFREE_RECORD': '1'}); out = (r.stdout + r.stderr).strip().split('\n'); print(f"{i}: {' '.join(c[1:3])}: {'FAILED ' if r.returncode else ''}{out[-1][:150]}"); [print('   ', l) for l in out if '!!' in l]
    for c in (['npm', 'run', '-s', 'routes:build'], ['node', 'tools/asset_catalog.mjs'], ['npm', 'run', '-s', 'lint:scenes']): print(subprocess.run(c, capture_output=True, text=True).stdout.strip().split('\n')[-1])
    for i in ids: print('\n'.join(l for l in subprocess.run(['node', 'tools/qc_course.mjs', i, '--strict'], capture_output=True, text=True).stdout.split('\n') if re.search('fail|FAIL|WARN', l))); print(i, 'placed models:', subprocess.run([sys.executable, 'tools/polish/place_check.py', i], capture_output=True, text=True).stdout.strip().split('\n')[-1])
    print(subprocess.run(['node', 'tools/polish/ride_check.mjs', *ids], capture_output=True, text=True).stdout)


if __name__ == '__main__':
    a = sys.argv[1:]
    if len(a) > 3 and a[0] == 'start': start(a[1], a[2], a[3].split(','))
    elif len(a) > 1 and a[0] == 'check': sys.exit(0 if check(a[1:]) else 1)
    elif len(a) > 1 and a[0] == 'build': build(a[1:])
    else: print(__doc__)
