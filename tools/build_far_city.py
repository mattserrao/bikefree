#!/usr/bin/env python3
"""
[ascenso polish, 12 Dec 2026] The far city: a block field for a distant city seen from a route's climb (Ascenso: Cali
from the Vía al Mar; owner: "build the far view of Cali").

Reads ESA WorldCover 2021 v200 (CC BY 4.0) over the scene's `farCity.box` [west, south, east, north], keeps the
built-up class (50) on a coarse grid, drops cells within `clearM` of the route (the detailed town draws there), and
writes one record per kept cell: lat, lon, footprint and height class. Heights: low (1–3 storeys) almost everywhere,
taller toward the scene's `farCity.cores` (downtown, the north), a few towers there.

    python3 tools/build_far_city.py km18          → routes/scenes/km18-farcity.json

Needs rasterio (the WorldCover window read, decimated on read) and the GPX for the route clearance.
"""
import json, math, os, re, sys, random

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WC = 'https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_{tile}_Map.tif'


def wc_tile(lat, lon):
    la = math.floor(lat / 3) * 3
    lo = math.floor(lon / 3) * 3
    return f"{'N' if la >= 0 else 'S'}{abs(la):02d}{'E' if lo >= 0 else 'W'}{abs(lo):03d}"


def main():
    rid = sys.argv[1] if len(sys.argv) > 1 else 'km18'
    scene = json.load(open(os.path.join(ROOT, 'routes/scenes', f'{rid}.json')))
    fc = scene['farCity']
    w, s, e, n = fc['box']
    cell = fc.get('cellM', 110)
    clear = fc.get('clearM', 1500)
    gpx = open(os.path.join(ROOT, 'routes/parks', f'{rid}.gpx')).read()
    route = [(float(a), float(b)) for a, b in re.findall(r'lat="([-\d.]+)" lon="([-\d.]+)"', gpx)][::10]
    lat0 = (s + n) / 2
    my, mx = 111320.0, 111320.0 * math.cos(math.radians(lat0))
    nx, ny = int((e - w) * mx / cell), int((n - s) * my / cell)

    import rasterio
    from rasterio.windows import from_bounds
    from rasterio.enums import Resampling
    ca = os.path.expanduser('~/.ccr/ca-bundle.crt')
    env = {'GDAL_DISABLE_READDIR_ON_OPEN': 'EMPTY_DIR', **({'GDAL_CURL_CA_BUNDLE': ca, 'CURL_CA_BUNDLE': ca} if os.path.exists(ca) else {})}
    with rasterio.Env(**env), rasterio.open('/vsicurl/' + WC.format(tile=wc_tile(lat0, (w + e) / 2))) as src:
        win = from_bounds(w, s, e, n, src.transform)
        a = src.read(1, window=win, out_shape=(ny, nx), resampling=Resampling.mode)

    rnd = random.Random(1859)
    cores = fc.get('cores', [])
    out = []
    for j in range(ny):
        lat = n - (j + .5) * (n - s) / ny
        for i in range(nx):
            if a[j, i] != 50:
                continue
            lon = w + (i + .5) * (e - w) / nx
            near = min(math.hypot((lat - p[0]) * my, (lon - p[1]) * mx) for p in route)
            if near < clear:
                continue
            if any(math.hypot((lat - k[0]) * my, (lon - k[1]) * mx) < k[2] for k in fc.get('keepOut', [])):
                continue   # ([france] a monument's own ground: [[lat, lon, m], …])
            if fc.get('storeys'):   # ([france] one cornice line: [least, most], blocks filling their cell, turned to a few street grids)
                lo, hi = fc['storeys']; g = int((lat * 400) % 3 + (lon * 260) % 3)
                out.append([round(lat, 6), round(lon, 6), round(cell * (.72 + rnd.random() * .16), 1), lo + int(rnd.random() * (hi - lo + 1)), round(.2 + g * .37 + rnd.random() * .08, 2)])
                continue
            core = max([max(0.0, 1 - math.hypot((lat - c[0]) * my, (lon - c[1]) * mx) / c[2]) for c in cores] or [0])
            r = rnd.random()
            # storeys: 1–3 almost everywhere; in a core, 4–8 and the odd tower of 15–30
            st = 1 + int(r * 2.6) if r > core * .8 else 4 + int(rnd.random() * 5)
            if core > .4 and rnd.random() < core * .12:
                st = 15 + int(rnd.random() * 16)
            fw = cell * (.55 + rnd.random() * .3) if st < 4 else cell * (.25 + rnd.random() * .2)
            out.append([round(lat, 6), round(lon, 6), round(fw, 1), st, round(rnd.random() * 3.14, 2)])
    json.dump({'source': 'ESA WorldCover 10 m 2021 v200 (CC BY 4.0), built-up class, resampled', 'cellM': cell,
               'blocks': out}, open(os.path.join(ROOT, 'routes/scenes', f'{rid}-farcity.json'), 'w'), separators=(',', ':'))
    print(f'{rid}: {len(out)} far blocks ({nx}×{ny} cells of {cell} m)')


if __name__ == '__main__':
    main()
