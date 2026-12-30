#!/usr/bin/env python3
"""The home screen's big pictures (routes/places/large/<id>.webp, js/app/hero-pics.js): the menu picture's own spot
(tools/menu-pictures.json) drawn at 1920 x 1080 by the engine and kept at 1600 x 900. For the routes home can suggest.

    python3 tools/home_pictures.py                  every route in js/app/hero-pics.js that has no picture yet
    python3 tools/home_pictures.py amalfi sydney    just these, again

Not in the offline list (sw-assets.js): the 960 x 540 picture stands in until this one is here.
"""
import io, json, os, re, subprocess, sys, tempfile
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT, SIZE, MAX_KB = os.path.join(ROOT, 'routes', 'places', 'large'), (1600, 900), 170


def main(ids):
    spots = json.load(open(os.path.join(ROOT, 'tools', 'menu-pictures.json')))
    os.makedirs(OUT, exist_ok=True)
    for rid in ids:
        spot = spots.get(rid, '')
        if not spot.startswith('engine:'):
            print(rid, 'has no engine spot', flush=True); continue
        tmp = os.path.join(tempfile.gettempdir(), f'home-{rid}.jpg')
        r = subprocess.run(['node', 'tools/showcase/rshoot.mjs', rid, f'{tmp}:{spot[7:]}', f'{tmp}:{spot[7:]}', '--size', '1920x1080'], cwd=ROOT, capture_output=True, text=True)
        if r.returncode or not os.path.exists(tmp):
            print(rid, 'failed', (r.stderr or r.stdout)[-300:], flush=True); continue
        img = Image.open(tmp).convert('RGB').resize(SIZE, Image.LANCZOS)
        for q in (76, 72, 68, 64, 60, 54, 48):
            b = io.BytesIO(); img.save(b, 'WEBP', quality=q, method=6)
            if b.tell() <= MAX_KB * 1024: break
        open(os.path.join(OUT, f'{rid}.webp'), 'wb').write(b.getvalue()); os.remove(tmp)
        print(rid, b.tell() // 1024, 'KB q', q, flush=True)


if __name__ == '__main__':
    src = open(os.path.join(ROOT, 'js', 'app', 'hero-pics.js')).read()
    main(sys.argv[1:] or [i for i in re.findall(r"'([a-z0-9]+)'", src) if not os.path.exists(os.path.join(OUT, f'{i}.webp'))])
