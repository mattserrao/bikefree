"""[18 Dec 2026, route polish 4b] What the scene scripts (tools/*_scenes.py) read from outside, kept small in the repository (tools/sources/), so that a
scene can be rebuilt anywhere, offline, and comes out the same (tools/check_scene_scripts.py).

    features(rid)      the map features a scene script asks for: tools/sources/osm-<rid>.json (worship buildings, named rivers, moats), taken out of the
                       whole corridor extract (tools/.cache/osm-<rid>/features.json, 10–60 MB a route); None where there is neither
    height(z, gx, gy)  a height-model pixel (as citylib/dem.py's px) from tools/sources/heights.bin.gz, or None

    python3 tools/citylib/sources.py <rid> …        takes the map extract again, after tools/fetch_osm_corridor.py <rid> (look at the scene's diff!)
    BIKEFREE_RECORD=1 python3 tools/<row>_scenes.py  adds the heights that the script reads to heights.bin.gz (needed when a script places things anew)
Data © OpenStreetMap contributors (ODbL); heights: AWS Terrain Tiles, for Japan GSI.
"""
import atexit, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DIR = os.path.join(ROOT, 'tools', 'sources')
HEIGHTS = os.path.join(DIR, 'heights.bin.gz')
RECORD = os.environ.get('BIKEFREE_RECORD', '') not in ('', '0')
_h, _new = {}, {}


def _full(rid): return os.path.join(ROOT, 'tools', '.cache', f'osm-{rid}', 'features.json')


def features(rid):
    small = os.path.join(DIR, f'osm-{rid}.json')
    for p in (small, _full(rid)):
        if os.path.exists(p): return json.load(open(p))
    return None


def crossing(rid, half, work):
    """The mapped buildings that reach into the road (colombia_scenes.py crossing()): the kept answer, or worked out from the whole map extracts (`work`) and kept.
    Delete tools/sources/crossing-<rid>.json after fetching the maps again, or after moving the road."""
    p = os.path.join(DIR, f'crossing-{rid}.json'); kept = json.load(open(p)) if os.path.exists(p) else {}
    if str(half) not in kept: kept[str(half)] = work(); open(p, 'w').write(json.dumps(kept, separators=(',', ':')) + '\n')
    return kept[str(half)]


def take(rid):
    F = json.load(open(_full(rid))); T = lambda t, *ks: {k: t[k] for k in ks if k in t}
    worship = lambda t: t.get('building') in ('church', 'chapel', 'cathedral') or t.get('amenity') == 'place_of_worship'
    out = {'buildings': [{'ring': b['ring'], 'tags': T(b['tags'], 'building', 'amenity')} for b in F['buildings'] if worship(b['tags'])],
           'areas': [{'ring': a['ring'], 'tags': T(a['tags'], 'name', 'natural', 'water', 'waterway')} for a in F['areas'] if '濠' in (a['tags'].get('name') or '')],
           'lines': [{'pts': a['pts'], 'tags': T(a['tags'], 'name', 'waterway')} for a in F['lines'] if a['tags'].get('waterway') == 'river' and a['tags'].get('name')]}
    os.makedirs(DIR, exist_ok=True); p = os.path.join(DIR, f'osm-{rid}.json')
    open(p, 'w').write('{' + ',\n'.join(f'"{k}": [' + ',\n'.join(json.dumps(x, ensure_ascii=False, separators=(',', ':')) for x in v) + ']' for k, v in out.items()) + '}\n')
    print(f'{rid}: ' + ', '.join(f'{len(v)} {k}' for k, v in out.items()) + f' · {os.path.getsize(p) / 1e3:.0f} kB')


def _load():
    """heights.bin.gz: a JSON line (tiles: [z, x, y, how many]), then for each tile its pixels' places (uint16, counted on) and heights (int32, 256ths)."""
    import array, gzip
    if not os.path.exists(HEIGHTS): return {}
    B = gzip.open(HEIGHTS).read(); n = B.index(b'\n'); at = n + 1; out = {}
    for z, x, y, k in json.loads(B[:n]):
        I = array.array('H', B[at:at + 2 * k]); at += 2 * k; V = array.array('i', B[at:at + 4 * k]); at += 4 * k; out[z, x, y] = dict(zip(I, V))
    return out


def height(z, gx, gy):
    """→ the pixel's height in metres (kept as whole 256ths), or None."""
    if not _h: _h.update(_load() or {0: {}})
    t = _h.get((z, int(gx) // 256, int(gy) // 256)); v = t and t.get(int(gy) % 256 * 256 + int(gx) % 256)
    return None if v is None else v / 256


def note(z, gx, gy, h):
    if not RECORD: return
    if not _new: atexit.register(_write)
    _new.setdefault((z, int(gx) // 256, int(gy) // 256), {})[int(gy) % 256 * 256 + int(gx) % 256] = round(h * 256)


def _write():
    import array, gzip
    old = _load()
    for k, v in _new.items(): old.setdefault(k, {}).update(v)
    keys = sorted(old); out = [json.dumps([[*k, len(old[k])] for k in keys]).encode() + b'\n']
    for k in keys: I = sorted(old[k]); out += [array.array('H', I).tobytes(), array.array('i', [old[k][i] for i in I]).tobytes()]
    os.makedirs(DIR, exist_ok=True); open(HEIGHTS, 'wb').write(gzip.compress(b''.join(out), 9, mtime=0))
    print(f'{os.path.basename(HEIGHTS)}: {sum(map(len, old.values()))} heights in {len(old)} tiles')


if __name__ == '__main__':
    import sys
    for r in sys.argv[1:]: take(r)
