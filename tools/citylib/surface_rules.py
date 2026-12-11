"""A graph map's surface rules (11 Dec 2026, the map review: Out West's US 89 had dirt runs and its BLM 32B dune track an
asphalt one — OSM's surface tags at the nearest way, one sample at a time). Used by tools/pgh_city.py when it writes the
edges' surface runs, and by tools/qc_surfaces.py (the lint, and --fix on a built map).

Config keys (tools/city/<map>.json):
  surfaceByName   {name: surface}   every sample of the edges of that name (the older rule, pgh_city.py's own too)
  surfaceByKind   {kind: surface}   every sample of an edge of that kind (Out West: "primary": "asphalt" — the highway)
  pavedKinds      [kind]            [11 Dec] an edge of that kind keeps its own surfaces but its unpaved runs become asphalt
                                    (PGH: OSM's stray dirt/gravel tags on Penn Ave and River Rd; its brick and concrete kept)
  unpavedNames    regex             an edge whose name matches is never asphalt: its asphalt samples take the edge's own
                                    unpaved surface (its commonest), else gravel (Out West's BLM tracks and trails)
Runs are [first, last, code] over an edge's samples; codes index SURF (tools/pgh_city.py).
"""
import re
from collections import Counter

SURF = ['asphalt', 'brick', 'sett', 'concrete', 'paving', 'gravel', 'dirt', 'wood', 'pave']
PAVED = {0, 1, 2, 3, 4, 8}
UNPAVED = {5, 6}


def merge(runs):
    out = []
    for r in runs:
        if out and out[-1][2] == r[2] and out[-1][1] + 1 >= r[0]: out[-1][1] = r[1]
        else: out.append(list(r))
    return out


def apply(runs, n, name, kind, cfg):
    """The edge's runs with the map's rules applied (runs None: all asphalt)."""
    runs = [list(r) for r in (runs or [[0, n - 1, 0]])]
    by_name = (cfg.get('surfaceByName') or {}).get(name)
    if by_name: return [[0, n - 1, SURF.index(by_name)]]
    by_kind = (cfg.get('surfaceByKind') or {}).get(kind)
    if by_kind: return [[0, n - 1, SURF.index(by_kind)]]
    if kind in (cfg.get('pavedKinds') or []): runs = [[a, b, 0 if k in UNPAVED else k] for a, b, k in runs]
    rx = cfg.get('unpavedNames')
    if rx and name and re.search(rx, name):
        c = Counter()
        for a, b, k in runs:
            if k in UNPAVED: c[k] += b - a + 1
        un = c.most_common(1)[0][0] if c else 5
        runs = [[a, b, un if k == 0 else k] for a, b, k in runs]
    return merge(runs)


def problems(runs, n, name, kind, min_len=3):
    """Lint: a highway (primary/secondary) with unpaved runs, a BLM track or a named trail with asphalt ones."""
    out = []
    for a, b, k in runs or [[0, n - 1, 0]]:
        if b - a + 1 < min_len: continue
        if kind in ('primary', 'secondary') and k in UNPAVED: out.append(f'{kind} {name}: {SURF[k]} on samples {a}–{b}')
        if kind in ('path', 'track') and k == 0 and name and re.search(r'^BLM\b|\bTrack\b', name): out.append(f'{kind} {name}: asphalt on samples {a}–{b}')
    return out
