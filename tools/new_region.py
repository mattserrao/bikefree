#!/usr/bin/env python3
"""A new region of country routes, from the first file to the last registration. [region toolbox, 18 Dec 2026]

    python3 tools/new_region.py start andes2 "Northern Chile" atacama,lauca …    writes tools/andes2_scenes.py (four scenes to fill in, on tools/region_kit.py)
    python3 tools/new_region.py check paine chalten castillo ushuaia             what is still missing anywhere in the app, one line each (--all: every route that is out)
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


# One route with a folder of its own (start --single): the script on tools/route_scene.py, and the folder's parts, which do nothing yet but run.
SINGLE = {
    '{id}_scenes.py': '''#!/usr/bin/env python3
"""Writes the scene of {doc} (routes/scenes/{id}.json). Its parts are in tools/{id}/, its chapters in tools/{id}/plan.py.

    python3 tools/{id}/kit.py            the models
    python3 tools/{id}_scenes.py         the scene"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import route_scene as RS


def {id}():
    S = RS.base({id!r}, {name!r}, {region!r}, '', {seed})
    from {id} import scene
    return scene.dress(S)


SCENES = {{{id!r}: {id}}}
if __name__ == '__main__': RS.main(SCENES)
''',
    '{id}/__init__.py': '''"""{doc}: the route's own parts. plan.py says what comes where, scene.py puts the parts together."""
''',
    '{id}/plan.py': '''"""{doc} by the metre: its chapters, and the road they lie on."""
import functools

CHAPTERS = [(0, 'Start')]      # (from which metre, its name), in the order ridden


@functools.cache
def way():
    """The road as the app draws it (tools/route_line.py): way().END, way().right(m, lat) … Taken when first asked for, so this file loads before there is a road."""
    from route_line import Line
    return Line({id!r})


def chapter(m): return [name for a, name in CHAPTERS if m >= a][-1]
''',
    '{id}/scene.py': '''"""The scene of {doc}, part by part: each has apply(S, api)."""
from . import ground, kit, life, light, plan

PARTS = (ground, kit, life, light)


def dress(S):
    api = {{'way': plan.way, 'chapter': plan.chapter}}      # (api['way']() is the road)
    for part in PARTS: part.apply(S, api)
    return S
''',
    '{id}/ground.py': '''"""The ground of {doc}: the land's colours, and what grows on it."""
PALETTE = {{}}      # (grass, meadow, rock, sand, water, forest …: over the base scene's own)


def apply(S, api): S['palette'] = {{**S.get('palette', {{}}), **PALETTE}}
''',
    '{id}/kit.py': '''"""The models of {doc}, in the placed models' form, three levels each.      python3 tools/{id}/kit.py      → models/{id}/{id}.json"""
import json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(ROOT, 'tools'))
from pittsburgh_kit import M      # noqa: F401 (what a model is drawn on)
from kitlib.mesh import SCALE, hue, lump, pack, person      # noqa: F401 (the shared helpers; for street kits: kitlib.forms)

FILE = 'models/{id}/{id}.json'
KIT = {{}}      # a model's name: f(far), which draws it on an M and gives that back; far is 0 near by, 1 and 2 farther off


def apply(S, api): S['kits'] = [*S.get('kits', []), *([FILE] if KIT else [])]


def main():
    if not KIT: sys.exit('KIT is empty: nothing to write')
    A = {{n + tail: pack(f(far)) for n, f in KIT.items() for far, tail in enumerate(('', '-lod1', '-lod2'))}}; out = os.path.join(ROOT, FILE); os.makedirs(os.path.dirname(out), exist_ok=True)
    fmt = json.load(open(os.path.join(ROOT, 'models/southern/falls.json')))['format']
    json.dump({{'format': fmt, 'positionScale': SCALE, 'note': 'tools/{id}/kit.py', 'assets': A}}, open(out, 'w'), ensure_ascii=False, separators=(',', ':')); print(FILE, len(KIT), 'models,', os.path.getsize(out) // 1024, 'KB')


if __name__ == '__main__': main()
''',
    '{id}/life.py': '''"""What stands and lives beside the road of {doc}."""
PLACE = []      # ({{'asset', 'atM', 'side', 'lateralM' …}}: see the "place" of any scene)


def apply(S, api): S['place'] = [*S.get('place', []), *PLACE]
''',
    '{id}/light.py': '''"""The light and the weather of {doc}."""
LIGHT = {{}}      # ('timeOfDay', 'lighting', 'weather' …: over the base scene's own)


def apply(S, api): S.update(LIGHT)
''',
}


def start(row, name, ids):
    f = f'tools/{row}_scenes.py'
    if os.path.exists(f): sys.exit(f'{f} exists already')
    open(f, 'w').write(f'#!/usr/bin/env python3\n"""Writes the {name} row\'s scenes: {", ".join(ids)}."""\nimport math, os, random, sys\nsys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))\nfrom region_kit import *\n\n'
        "GROUND = {}      # (grass, meadow, rock, sand, water, snow, forest, canopy …: see another row)\n"
        "RG = Region('PACK', board='STYLE', words=[], shirts=[], cars=(), trees={}, crowns={}, roles={}, swap={}, under=[], alpine={}, grasses=[], cover=())      # region_kit.Region says what each is\n"
        + ''.join(SCENE.format(id=i, ID=i.title(), row=row, seed=20001 + k) for k, i in enumerate(ids)) + '\n\nSCENES = {' + ', '.join(f"'{i}': {i}" for i in ids) + "}\nif __name__ == '__main__': RG.main(SCENES)\n")
    print(f'wrote {f}. Next: the roads (tools/trace_osm.py → routes/catalog.json → tools/build_park_routes.py), then: python3 tools/new_region.py check {" ".join(ids)}')


def start_single(id, name, region='', root=ROOT):
    """start --single <id> "<Name>" ["Region, Country"]: one route, tools/<id>_scenes.py and the folder tools/<id>/. It never writes over a file."""
    import zlib
    if not re.fullmatch('[a-z][a-z0-9]*', id): sys.exit(f'{id}: an id is small letters and digits, a letter first')
    doc = name.replace('\\', '').replace('"', "'"); files = {os.path.join(root, 'tools', f.format(id=id)): t.format(id=id, name=name, doc=doc, region=region, seed=10000 + zlib.crc32(id.encode()) % 90000) for f, t in SINGLE.items()}
    there = [f for f in [*files, os.path.join(root, 'tools', id + '.py')] if os.path.exists(f)]      # (tools/<id>.py would be hidden by the folder)
    if there: sys.exit(f'{", ".join(os.path.relpath(f, root) for f in there)} exists already; nothing written')
    os.makedirs(os.path.join(root, 'tools', id), exist_ok=True)
    for f, t in files.items(): open(f, 'x').write(t)
    print(f'wrote tools/{id}_scenes.py and tools/{id}/. Next: the road (tools/trace_osm.py → routes/catalog.json → tools/build_park_routes.py), then: python3 tools/new_region.py check {id}')


# What the app itself knows of the routes, asked of its own modules (so this cannot go stale as a copy of their lists would). route-browser.js and flags.js
# need a page to load, so their tables are read from their text: if one is renamed there, this stops with an error instead of saying all is well.
APP = r"""
import fs from 'node:fs'; import { pathToFileURL } from 'node:url';
const mod = (f) => import(pathToFileURL(f).href), text = (f) => fs.readFileSync(f, 'utf8'), json = (f) => JSON.parse(text(f));
const cut = (f, re) => { const m = re.exec(text(f)); if (!m) throw new Error(`${f}: ${re} is not there any more (tools/new_region.py check reads it)`); return m[1]; }, val = (s) => new Function(`return (${s})`)();
const { ENGINE_ROUTES, CLASSIC_ONLY } = await mod('js/engine/routes.js'), { kindOf, WINTER } = await mod('js/engine/species.js'), { KEY_SPOTS } = await mod('js/ride-photo-spots.js'), { PLACE_HEROES } = await mod('js/app/place-hero.js'), { BIG_PICS } = await mod('js/app/hero-pics.js');
const { countryOf } = await mod('js/app/place-map.js'), { KIT_ITEMS } = await mod('js/kit/catalog.js'), { TOURS } = await mod('js/race/tours.js'), { MAPS } = await mod('tools/segments/maps.mjs');
const RB = 'js/app/route-browser.js', CC = val(cut(RB, /^const CC = (\{.*?\});/m)), REGION_OF = val(cut(RB, /^const REGION_OF = (\{.*?\});/m)), REGION_NAMES = val(cut(RB, /^export const REGION_NAMES = (\{.*?\});/m)), HOME = val(cut(RB, /const country = (\/.*?\/)\.test\(/));
const flags = [...text('js/app/flags.js').matchAll(/\{ code: '(\w+)', name: '/g)].map((m) => m[1]), passport = json('routes/general-achievements.json').countries, parks = new Map(json('routes/parks/index.json').map((p) => [p.id, p])), out = {};
if (!flags.length) throw new Error('js/app/flags.js: no flags found (tools/new_region.py check reads them)');
const kits = KIT_ITEMS.flatMap((k) => (k.unlock || []).flatMap((u) => u.ids || [])), tours = JSON.stringify(TOURS);
for (const r of json('routes/catalog.json')) {
  const id = r.id, own = ENGINE_ROUTES[id], p = parks.get(id) || r, f = r.scene || `routes/scenes/${id}.json`, s = fs.existsSync(f) ? json(f) : {};
  const country = HOME.test(`${p.park} ${p.name}`) ? 'United States' : countryOf(`${p.park || ''} ${p.name || ''}`), cc = CC[country] || (country === 'Abroad' ? 'US' : country.slice(0, 2).toUpperCase()), region = country === 'Hawaii' ? 'hawaii' : REGION_OF[cc];      // (route-browser.js factNow)
  const swap = { ...(s.suite?.kit === 'common' ? { ...s.suite.trees, ...own?.trees } : {}), ...own?.swap }, named = new Set(), bare = (n) => n.replace(/\d+$/, '');      // (trees.js _entry, world.js)
  const walk = (o) => { for (const [k, v] of Object.entries(o || {})) if (v && typeof v === 'object') { if (['mix', 'wet', 'town', 'broadleaf', 'conifer', 'alpine'].includes(k) && !Array.isArray(v)) Object.keys(v).forEach((n) => named.add(n)); else walk(v); } }; walk(s.vegetation?.zones);
  const drawn = (n) => kindOf(n) || (s.winterTrees && WINTER[bare(n)]) || Object.keys(swap).some((k) => (k === n || bare(k) === n) && kindOf(swap[k]));
  out[id] = { engine: !!own, classic: CLASSIC_ONLY.has(id), photo: id in KEY_SPOTS, hero: PLACE_HEROES.includes(id), big: BIG_PICS.has(id), kit: kits.some((k) => k.startsWith(`${id}-`)), tour: tours.includes(`"builtin-park-${id}"`), segments: id in MAPS,
    country, cc, region: !!REGION_NAMES[region], flag: flags.includes(passport[id]), passport: passport[id] || null, lost: [...named].filter((n) => !drawn(n)), odd: Object.entries(own?.trees || {}).filter(([, k]) => !kindOf(k)).map(([n, k]) => `${n}: '${k}'`) };
}
console.log(JSON.stringify(out));
"""

# Real gaps in routes that are out already, found on 1 Jan 2027 and left for the owner (putting them right changes what a rider sees): printed as notes, not
# counted. Take a line out once its route is put right; a new route never goes in here.
KNOWN = {
    ('monza', 'the menu reads its country as US, not IT'): 'its "park" text ends in "Lombardy": the globe has it in the United States',
    ('goingtothesun', 'trees the engine cannot draw: whemlock'): '0.3 of the wood below 1030 m: the engine has no such kind and leaves those trees out',
    ('hetchhetchy', 'no kit to win here'): 'js/kit/catalog.js has nothing for it',
    ('hetchhetchy', 'not in the turns test'): 'never measured in test/smooth-turns.test.mjs',
    ('bigsur', 'not in the turns test'): 'never measured in test/smooth-turns.test.mjs',
    ('alpedhuez', 'no text for the menu'): 'its description is a maker\'s note, which tools/build_route_about.mjs leaves out: its card has no words',
    ('km18', 'no text for the menu'): 'its description is a maker\'s note, which tools/build_route_about.mjs leaves out: its card has no words',
    ('cocora', 'no sights named'): 'neither sights nor glances',
}


def check(ids):
    """What is still missing anywhere in the app. It only reads. "missing" counts (exit code 1); "note" is for what a route may do without."""
    cat = {r['id']: r for r in json.loads(read('routes/catalog.json'))}; park = {p['id']: p for p in json.loads(read('routes/parks/index.json'))}; miss, notes = [], []
    r = subprocess.run(['node', '--input-type=module', '-e', APP], capture_output=True, text=True)
    if r.returncode: sys.exit('the app\'s own lists could not be read:\n' + r.stderr[-1500:])
    app = json.loads(r.stdout); pics, spots, about, glances = (json.loads(read(f)) for f in ('tools/menu-pictures.json', 'tools/polish/spots.json', 'routes/about.json', 'tools/sights/glances.json')); turns = read('test/smooth-turns.test.mjs')
    note = lambda i, what, how: notes.append((i, 'note: ' + what, how))
    def no(i, what, how): note(i, 'known: ' + what, KNOWN[i, what]) if (i, what) in KNOWN else miss.append((i, what, how))
    if ids == ['--all']: ids = [i for i, c in cat.items() if (c.get('scene') or os.path.exists(f'routes/scenes/{i}.json')) and not c.get('retired') and not app[i]['classic']]      # (a scene's file without the "scene" key counts too: that is the trap)
    for i in ids:
        if i not in cat or i not in park: no(i, 'no road', 'routes/catalog.json, then python3 tools/build_park_routes.py ' + i); continue
        A = app[i]; f = cat[i].get('scene') or f'routes/scenes/{i}.json'; base = f[:-5]; s = json.loads(read(f) or '{}')
        if not cat[i].get('scene'): no(i, 'no "scene" in the catalogue', f'routes/catalog.json: "scene": "{f}" (without it the engine never loads), then python3 tools/build_park_routes.py {i}')
        elif park[i].get('scene') != f: no(i, 'routes/parks/index.json has another scene', 'python3 tools/build_park_routes.py ' + i)
        far = f'python3 tools/far_terrain_route.py {i} --snow a,b --cellM 300'
        if s and not s.get('farLand'): note(i, 'no far land', far + ' (a city or a closed valley may do without)')
        for g, how in ((f, 'the scene script'), (f'{base}-places.bin.gz', 'python3 tools/build_places.py ' + i), (f'{base}-terrain.grid.bin.gz', 'python3 tools/build_terrain_grid.py ' + i), *([((s['farLand']['file']), far)] if (s.get('farLand') or {}).get('file') else []),
                       (f'routes/places/{i}.webp', 'the menu picture: a spot in tools/menu-pictures.json, then python3 tools/menu_pictures.py ' + i)):
            if not os.path.exists(g): no(i, f'no {g}', how)
        # (settle.py leaves no mark in a scene, and a route may set its things by a plan of its own in tools/<id>/: so never more than a note, and only where the scene has things it could move)
        if any(q.get('atM') is not None and q.get('side') and q.get('yAbs') is None for q in s.get('place') or []) and not os.path.exists(f'tools/sources/settle/{i}.json'): note(i, 'its placed things were not settled', f'python3 tools/settle.py {i}, unless tools/{i}/ sets them itself')
        if not s.get('sights'): (note if s.get('glances') else no)(i, 'no sights named', 'scene(sights=[sight(…)]): ride_check.mjs measures them')      # (only the tools read them; older routes name theirs in their glances)
        for k in s.get('kits', []):
            k = k if isinstance(k, str) else k['file']
            if not os.path.exists(k): no(i, f'no {k}', 'the Blender kit')
        if A['lost']: no(i, 'trees the engine cannot draw: ' + ', '.join(A['lost']), "a kind in js/engine/species.js or more-trees.js, or the route's trees: { name0: 'kind' } in js/engine/routes.js")
        if A['odd']: note(i, 'trees swapped for an unknown kind: ' + ', '.join(A['odd']), 'js/engine/routes.js trees (the scene\'s own kind is drawn instead)')
        if not A['engine'] and not A['classic']: no(i, 'not in ENGINE_ROUTES', 'js/engine/routes.js')
        if not A['hero']: no(i, 'not in PLACE_HEROES', 'js/app/place-hero.js')
        if i not in pics: no(i, 'no spot for the menu picture', 'tools/menu-pictures.json')
        if not A['photo']: no(i, 'no ride photo spot', 'tools/menu-pictures.json or tools/ride-photos.json, then npm run routes:build (js/ride-photo-spots.js)')
        if not A['big']: note(i, 'no big picture for the home screen', f'js/app/hero-pics.js BIG_PICS, then python3 tools/home_pictures.py {i} (the menu picture stands in)')
        elif not os.path.exists(f'routes/places/large/{i}.webp'): no(i, f'no routes/places/large/{i}.webp', 'python3 tools/home_pictures.py ' + i)
        if s.get('glances') and i not in glances and not any('glances' in read(q) for q in glob.glob(f'tools/{i}/*.py')): no(i, 'its glances are not kept', 'tools/sights/glances.json (or a script of its own in tools/<id>/): tools/finish.py takes them out of the scene again')
        elif not s.get('glances'): note(i, 'no glances at its sights', f'tools/sights/wishes.json, then node tools/sights/write.mjs {i}')
        if not A['tour']: note(i, 'in no tour', 'js/race/tours.js')
        if not re.search(rf'^\s*{i}: \{{ maxStep', turns, re.M): no(i, 'not in the turns test', 'test/smooth-turns.test.mjs CASES')
        if not A['segments']: no(i, 'no segments or achievements', 'tools/segments/maps.mjs, then npm run segments')
        elif not os.path.exists(f'routes/cities/{i}-achievements.json'): no(i, 'segments not built', 'npm run segments')
        if i not in spots: no(i, 'no photo spots', 'python3 tools/polish/score.py (all routes: with an id it only prints)')
        if i not in about: no(i, 'no text for the menu', 'a description in the scene, then node tools/build_route_about.mjs (routes/about.json)')
        if not A['kit']: no(i, 'no kit to win here', 'js/kit/catalog.js')
        if not A['passport']: no(i, 'earns no flag', 'routes/general-achievements.json countries')
        elif not A['flag']: no(i, f"no flag {A['passport']}", 'js/app/flags.js FLAGS')
        if A['passport'] and A['cc'] != A['passport']: no(i, f"the menu reads its country as {A['cc']}, not {A['passport']}", 'name the country in the catalogue\'s "park" text, or its word in js/app/place-map.js COUNTRIES and js/app/route-browser.js CC')
        if not A['region']: no(i, f"{A['country']} has no region on the globe", 'js/app/route-browser.js: CC, REGION_OF, REGION_NAMES')
    for i, a, b in miss + notes: print(f'{i:14} {a:52} → {b}')
    print(f'{len(miss)} missing, {len(notes)} note{"" if len(notes) == 1 else "s"} ({len(ids)} route{"" if len(ids) == 1 else "s"})'); return not miss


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
    if a[:2] == ['start', '--single']: start_single(*a[2:]) if len(a) in (4, 5) else sys.exit(start_single.__doc__)
    elif len(a) > 3 and a[0] == 'start': start(a[1], a[2], a[3].split(','))
    elif len(a) > 1 and a[0] == 'check': sys.exit(0 if check(a[1:]) else 1)
    elif len(a) > 1 and a[0] == 'build': build(a[1:])
    else: print(__doc__)
