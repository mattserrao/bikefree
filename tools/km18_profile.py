#!/usr/bin/env python3
"""[km18 feel, 13 Dec] KM18's road heights from the owner's Strava route, lightly smoothed, no grade cap.

  python3 tools/km18_profile.py           re-profile routes/parks/km18.gpx in place, then print the check
  python3 tools/km18_profile.py --check   print the check only

Only the <ele> values change: the line (and so the road's surfaces, paint, and everything the scene places by metre)
stays exactly as it is. Source: tools/data/km18/virtual-ascenso-km18.gpx ("Virtual - Ascenso KM 18", the owner's
Strava export). Settings live in routes/catalog.json → km18.routing.ele_gpx / ele_opts, which the full builder
(build_park_routes.py) uses too. After a change: `node tools/segments/build_segments.mjs km18`, `npm run routes:build`.

The check compares the drawn profile with the public segment figures riders know (bikeclimbs.com, Strava-derived):
Iglesia → El Saladito 6.5 %, Saladito (CAI) → KM 18 4.8 %, Los Pinos → puente 4.1 %, the zebra amarilla sprint 2.9 %.
"""
import bisect, json, math, os, re, statistics, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
from build_park_routes import profile_from_gpx  # noqa: E402

GPX = os.path.join(ROOT, 'routes', 'parks', 'km18.gpx')
FINISH = 16770
CHURCH = 3357
SEGMENTS = [('Iglesia → El Saladito', CHURCH, CHURCH + 8190, 6.5), ('Saladito (CAI) → KM 18', FINISH - 5460, FINISH, 4.8),
            ('Los Pinos → puente', FINISH - 3210, FINISH, 4.1), ('zebra amarilla, 500 m', FINISH - 530, FINISH, 2.9)]
PT = re.compile(r'(<trkpt lat="([-\d.]+)" lon="([-\d.]+)"><ele>)([-\d.]+)(</ele>)')


def hav(a, b):
    p1, p2 = math.radians(a[0]), math.radians(b[0])
    h = math.sin((p2 - p1) / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(math.radians(b[1] - a[1]) / 2) ** 2
    return 2 * 6371000 * math.asin(math.sqrt(h))


def check(pts, eles):
    d = [0.0]
    for a, b in zip(pts, pts[1:]):
        d.append(d[-1] + hav(a, b))

    def at(x):
        i = min(max(bisect.bisect(d, x), 1), len(d) - 1)
        f = (x - d[i - 1]) / max(d[i] - d[i - 1], 1e-9)
        return eles[i - 1] + f * (eles[i] - eles[i - 1])
    g = [at(x + 100) - at(x) for x in range(0, int(d[-1]) - 100, 100)]
    print(f'length {d[-1]:.0f} m · {eles[0]:.0f} → {eles[-1]:.0f} m · descent {sum(max(0, a - b) for a, b in zip(eles, eles[1:])):.1f} m')
    print(f'100 m grades: spread ±{statistics.pstdev(g):.2f}, min {min(g):.1f} %, max {max(g):.1f} %, '
          f'jumps over 4 points {sum(abs(g[i] - g[i - 1]) > 4 for i in range(1, len(g)))}')
    print('per km:', ' '.join(f'{(at(min(k + 1000, d[-1])) - at(k)) / (min(k + 1000, d[-1]) - k) * 100:.1f}' for k in range(0, int(d[-1]), 1000)))
    for name, a, b, real in SEGMENTS:
        print(f'  {name:24s} game {(at(b) - at(a)) / (b - a) * 100:4.1f} %   public {real} %')


def main():
    text = open(GPX).read()
    pts = [(float(a), float(b)) for _, a, b, _, _ in PT.findall(text)]
    if '--check' not in sys.argv:
        cat = {r['id']: r for r in json.load(open(os.path.join(ROOT, 'routes', 'catalog.json')))}['km18']['routing']
        eles = profile_from_gpx(pts, cat['ele_gpx'], **cat.get('ele_opts', {}))
        it = iter(eles)
        text = PT.sub(lambda m: f'{m.group(1)}{next(it):.1f}{m.group(5)}', text)
        text = text.replace('elevation from AWS Terrain Tiles.', "elevation from the owner's Strava route (Virtual - Ascenso KM 18), lightly smoothed.")
        open(GPX, 'w').write(text)
        print(f'wrote {GPX} ({len(eles)} heights)')
    eles = [float(e) for *_, e, _ in PT.findall(open(GPX).read())]
    check(pts, eles)


if __name__ == '__main__':
    main()
