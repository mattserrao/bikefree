#!/usr/bin/env python3
"""Any graph map — the road surfaces' lint (11 Dec 2026, the map review: Out West's US 89 had dirt runs, its BLM 32B
dune track an asphalt one). Reads the built map (routes/cities/<id>.json, its -city.json's edge surface runs) and the
map's rules (tools/city/<id>.json surfaceByKind, unpavedNames: tools/citylib/surface_rules.py).

    python3 tools/qc_surfaces.py --map outwest          # list the problems; exit 1 if any
    python3 tools/qc_surfaces.py --map outwest --fix    # apply the map's rules to the built -city.json (as a rebuild would)
    python3 tools/qc_surfaces.py --all                  # every graph map with a source config
"""
import argparse, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from citylib import surface_rules as SR

R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')


def run(map_id, fix=False):
    cfg = json.load(open(os.path.join(R, f'tools/city/{map_id}.json')))
    G = json.load(open(os.path.join(R, f'routes/cities/{map_id}.json')))
    cp = os.path.join(R, G.get('cityData') or f'routes/cities/{map_id}-city.json')
    if not os.path.exists(cp): return []
    C = json.load(open(cp))
    probs, changed = [], 0
    for e in G['edges']:
        rec = C['edges'].get(e['id'], {})
        n = len(e['lat'])
        runs = rec.get('s')
        if fix:
            new = SR.apply(runs, n, e['name'], e['kind'], cfg)
            new = None if new == [[0, n - 1, 0]] else new
            if new != runs:
                changed += 1
                if new is None: rec.pop('s', None)
                else: rec['s'] = new
                if rec: C['edges'][e['id']] = rec
            runs = new
        probs += [f'{e["id"]} {p}' for p in SR.problems(runs, n, e['name'], e['kind'])]
    if fix and changed:
        txt = open(cp).read()
        # (the file's own layout: compact JSON as tools/pgh_city.py writes it)
        json.dump(C, open(cp, 'w'), separators=(',', ':') if '\n' not in txt.strip() else (', ', ': '))
        print(f'{map_id}: {changed} edges\' surfaces fixed in {os.path.relpath(cp, R)}')
    return probs


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--map'); ap.add_argument('--all', action='store_true'); ap.add_argument('--fix', action='store_true')
    a = ap.parse_args()
    ids = [m['id'] for m in json.load(open(os.path.join(R, 'routes/cities/graph-cities.json'))) if os.path.exists(os.path.join(R, f"tools/city/{m['id']}.json"))] if a.all or not a.map else [a.map]
    bad = 0
    for m in ids:
        p = run(m, a.fix)
        for q in p[:40]: print(f'  {m}: {q}')
        print(f"{'✗' if p else '✓'} {m}: {len(p)} surface problems")
        bad += len(p)
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
