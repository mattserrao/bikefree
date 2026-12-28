#!/usr/bin/env python3
"""[18 Dec 2026, route polish 4b] Does each scene script still write the scene that the game has? A scene file changed by hand is lost the next time its
script runs: this finds it before that.

    python3 tools/check_scene_scripts.py                 every row's script, offline, in a copy; the differences, one line each; exit 1 when there are any
    python3 tools/check_scene_scripts.py norway alps     these rows only
    python3 tools/check_scene_scripts.py --keep          …and writes the scripts' scenes into routes/scenes (look at git diff)

What to do about a difference: put the change into the script (tools/<row>_scenes.py), then run this again. The scripts read the map features and the
heights kept in tools/sources (citylib/sources.py), so nothing is downloaded. Scenes with no script (Long Valley, Alpe d'Huez, the free-ride maps …)
are kept by hand: the last line counts them.
"""
import glob, json, os, shutil, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def diff(a, b, path=''):
    if isinstance(a, dict) and isinstance(b, dict):
        for k in {**a, **b}:
            if k not in b: yield f'{path}.{k}: only in the game ({json.dumps(a[k], ensure_ascii=False)[:90]})'
            elif k not in a: yield f'{path}.{k}: only from the script ({json.dumps(b[k], ensure_ascii=False)[:90]})'
            else: yield from diff(a[k], b[k], f'{path}.{k}')
    elif isinstance(a, list) and isinstance(b, list) and len(a) == len(b):
        for i, (x, y) in enumerate(zip(a, b)): yield from diff(x, y, f'{path}[{i}]')
    elif isinstance(a, list) and isinstance(b, list): yield f'{path}: {len(a)} in the game, {len(b)} from the script'
    elif a != b: yield f'{path}: {json.dumps(a, ensure_ascii=False)[:70]} in the game, {json.dumps(b, ensure_ascii=False)[:70]} from the script'


def main():
    want = [a for a in sys.argv[1:] if not a.startswith('-')]; keep = '--keep' in sys.argv; bad = 0; made = set()
    scripts = sorted(glob.glob(os.path.join(ROOT, 'tools', '*_scenes.py')) + [os.path.join(ROOT, 'tools', f'{n}_scene.py') for n in ('km18', 'picodeaguila')]); name = lambda p: os.path.basename(p).rsplit('_', 1)[0]
    with tempfile.TemporaryDirectory() as tmp:
        for d in ('tools', 'routes'): shutil.copytree(os.path.join(ROOT, d), os.path.join(tmp, d), ignore=shutil.ignore_patterns('.cache', 'out', 'snapshots', '__pycache__', '*-terrain*.gz', '*-places*.gz', 'node_modules'))
        for f in [q for r in ('apostles', 'jebeljais', 'nuwaraeliya', 'buttevalley', 'capepoint', 'angliru', 'tremola', 'songkul', 'rastro', 'swartberg', 'alpedhuez', 'lemmon', 'dades', 'timanfaya', 'icefields', 'paris', 'sydney', 'cartagena', 'ventoux', 'atlantic', 'tokyo', 'castillo', 'athens', 'denali', 'centralpark', 'chalten', 'hunza', 'aoraki', 'tichka', 'haleakala', 'glockner', 'trecime', 'wuling', 'goingtothesun', 'madrid', 'hetchhetchy', 'deathroad', 'mapileng', 'bigsur', 'rio', 'kigali', 'jokulsarlon', 'hardknott', 'meteora', 'marrakech', 'machupicchu', 'vallesagrado', 'vik', 'stelvio', 'dynjandi', 'giants', 'haivan', 'sacalobra', 'transfagarasan', 'tourmalet', 'dalsnibba', 'fuji', 'furka', 'merzouga') for q in glob.glob(os.path.join(ROOT, f'routes/scenes/{r}-*.gz'))]: shutil.copy(f, os.path.join(tmp, 'routes/scenes'))      # (Paris stands its things on its own ground and beside its own houses: tools/paris/, tools/sydney/, tools/cartagena/)
        for d in ('js', 'vendor', 'models', 'node_modules', 'package.json'):      # (…which it reads off the game's own code: tools/polish/world.mjs)
            if os.path.exists(os.path.join(ROOT, d)): os.symlink(os.path.join(ROOT, d), os.path.join(tmp, d))
        os.makedirs(os.path.join(tmp, 'docs'), exist_ok=True); SC = os.path.join(tmp, 'routes', 'scenes'); read = lambda: {f: open(os.path.join(SC, f)).read() for f in os.listdir(SC) if f.endswith('.json')}; game = read()
        for p in scripts:
            if want and name(p) not in want: continue
            t0 = {f: os.stat(os.path.join(SC, f)).st_mtime_ns for f in game}
            r = subprocess.run([sys.executable, os.path.join(tmp, 'tools', os.path.basename(p))], cwd=tmp, capture_output=True, text=True, env={**os.environ, 'BIKEFREE_OFFLINE': '1', 'BIKEFREE_RECORD': '', 'PYTHONDONTWRITEBYTECODE': '1'})
            if r.returncode: bad += 1; print(f'✗ {name(p)}: the script fails: {(r.stderr.strip().splitlines() or ["?"])[-1]}'); continue
            mine = [f for f in game if os.stat(os.path.join(SC, f)).st_mtime_ns != t0[f]]; made |= set(mine)
            for f in mine:
                new = open(os.path.join(SC, f)).read(); lines = list(diff(json.loads(game[f]), json.loads(new)))
                if lines: bad += 1; print(f'✗ {name(p)}: {f}: {len(lines)} difference{"s" * (len(lines) > 1)}'); [print(f'    {x}') for x in lines[:8]]
                if lines and keep: open(os.path.join(ROOT, 'routes', 'scenes', f), 'w').write(new)
                open(os.path.join(SC, f), 'w').write(game[f])   # (the next script starts from the game's scenes)
            print(f'  {name(p)}: {len(mine)} scenes checked')
    if not want: print(f'{len(made)} scenes come from scripts; {len([f for f in game if f not in made])} files in routes/scenes do not')
    sys.exit(1 if bad else 0)


if __name__ == '__main__': main()
