#!/usr/bin/env python3
"""The menu's place pictures (routes/places/<id>.webp, js/app/place-hero.js) for the scenic routes, rendered from the
app's own world. [menu pictures, 21 Dec 2026] (owner: "generate the preview photos based on the changes which have
happened in game. These should be higher detail now")

    python3 tools/menu_pictures.py                  every route in tools/menu-pictures.json
    python3 tools/menu_pictures.py amalfi sydney    just these

The spot is drawn twice and the second kept: what a road or a lake mirrors is not all there in a page's first picture. [30 Dec 2026]
Each picture's spot is kept in tools/menu-pictures.json: { "<id>": "<metres>" } for the chase camera behind the rider, or
"<metres>@<lat>:<lon>" to stand on the road there and look at a landmark (the rider hidden), or "engine:<a spot as
tools/showcase/rshoot.mjs reads it>" for a picture from the new engine. Drawn at 1280 × 720 at the
High setting (tools/polish/strip.mjs, which waits for the trees, the crowds and the near detail), then scaled to
960 × 540 WebP: sharp on a laptop's preview pane, under 100 KB (test/place-hero.test.mjs).
"""
import io, json, os, subprocess, sys, tempfile
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SPOTS = os.path.join(ROOT, 'tools', 'menu-pictures.json')
SIZE, MAX_KB = (960, 540), 95
OF = {'pghhighlights': 'pghoakland'}   # a route cut from a longer lap (catalog "cuts"): drawn, and measured, on that lap


def save(img, out):
    """the picture as WebP at the size, the quality stepped down until it fits"""
    img = img.convert('RGB').resize(SIZE, Image.LANCZOS)
    for q in (74, 70, 66, 62, 58, 54):
        b = io.BytesIO(); img.save(b, 'WEBP', quality=q, method=6)
        if b.tell() <= MAX_KB * 1024: break
    open(out, 'wb').write(b.getvalue())
    return b.tell() // 1024, q


def render(rid, spot):
    if spot.startswith('engine:'):      # ([new regions 2, 22 Dec 2026] "engine:s=25200,eye=…,at=…,fov=…": drawn by the new engine, tools/showcase/rshoot.mjs)
        tmp = os.path.join(tempfile.gettempdir(), f'menu-{rid}.jpg'); subprocess.run(['node', 'tools/showcase/rshoot.mjs', OF.get(rid, rid), f'{tmp}:{spot[7:]}', f'{tmp}:{spot[7:]}', '--size', '1280x720'], cwd=ROOT, check=True); return Image.open(tmp)
    tmp = os.path.join(tempfile.gettempdir(), f'menu-{rid}.jpg')
    subprocess.run(['node', 'tools/polish/strip.mjs', rid, tmp, '--at', spot, '--w', '1280', '--cols', '1', '--q', 'high', '--bare'], cwd=ROOT, check=True)
    return Image.open(tmp)


if __name__ == '__main__':
    spots = json.load(open(SPOTS))
    for rid in sys.argv[1:] or list(spots):
        kb, q = save(render(rid, str(spots[rid])), os.path.join(ROOT, 'routes', 'places', f'{rid}.webp'))
        print(f'{rid}: {spots[rid]} → routes/places/{rid}.webp {kb} KB (q {q})')
