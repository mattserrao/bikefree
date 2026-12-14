#!/usr/bin/env python3
"""Fetch open building footprints and land cover along a route, where OpenStreetMap is thin.

  python3 tools/fetch_open_landdata.py km18            # both sources, corridor from the scene's "places.buildingsM"
  python3 tools/fetch_open_landdata.py km18 --offline  # the cache only

[km18, 12 Dec] Written for KM 18 (Cali, Colombia): OSM maps the road and a few hundred houses, while the hillside
barrios of Terrón Colorado hold thousands. Two open sources fill the gap; build_places.py merges them when the
scene asks ("places": { "footprints": ["osm", "ms"], "landcover": "worldcover" }).

Writes  tools/.cache/open-<id>/ms-footprints.json   Microsoft Global ML Building Footprints within the corridor:
          [{ ring: [[lat, lon], …] }]      (ODbL; github.com/microsoft/GlobalMLBuildingFootprints)
        tools/.cache/open-<id>/worldcover.png        ESA WorldCover 2021 v200 classes, 10 m, the corridor box
        tools/.cache/open-<id>/worldcover.json       its bounds  (CC BY 4.0; © ESA WorldCover project 2021)

Needs   rasterio (pip install rasterio) for the WorldCover window read; the footprints need nothing extra.
"""
import gzip, io, json, math, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
from citylib import net, offline  # noqa: E402
from fetch_osm_corridor import route_points, RouteIndex  # noqa: E402

LINKS = 'https://minedbuildings.z5.web.core.windows.net/global-buildings/dataset-links.csv'
WC = 'https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_{tile}_Map.tif'


def quadkey(lat, lon, z=9):
    n = 2 ** z
    x = int((lon + 180) / 360 * n)
    y = int((1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n)
    return ''.join(str((1 if x & (1 << (i - 1)) else 0) + (2 if y & (1 << (i - 1)) else 0)) for i in range(z, 0, -1))


def wc_tile(lat, lon):
    la, lo = math.floor(lat / 3) * 3, math.floor(lon / 3) * 3
    return f'{"N" if la >= 0 else "S"}{abs(la):02d}{"E" if lo >= 0 else "W"}{abs(lo):03d}'


def main():
    rid = sys.argv[1]
    scene = json.load(open(os.path.join(ROOT, 'routes', 'scenes', f'{rid}.json')))
    reach = scene.get('places', {}).get('buildingsM', 400)
    corridor = scene.get('osm', {}).get('corridorM', 1500)
    pts = route_points(rid)
    idx = RouteIndex(pts)
    folder = os.path.join(ROOT, 'tools', '.cache', f'open-{rid}')
    os.makedirs(folder, exist_ok=True)
    lat0 = sum(p[0] for p in pts) / len(pts)
    mlat, mlon = 110540.0, 111320.0 * math.cos(math.radians(lat0))
    n = max(p[0] for p in pts) + corridor / mlat; s = min(p[0] for p in pts) - corridor / mlat
    e = max(p[1] for p in pts) + corridor / mlon; w = min(p[1] for p in pts) - corridor / mlon

    # ---- footprints: the quadkey-9 files the corridor touches
    out = os.path.join(folder, 'ms-footprints.json')
    if not os.path.exists(out):
        links = net.http_get(LINKS, timeout=120).decode()
        keys = {quadkey(la, lo) for la, lo in pts[::10]}
        rows = [l.split(',') for l in links.splitlines()[1:] if l]
        rings = []
        for r in rows:
            if r[1] not in keys: continue
            print(f'  footprints {r[0]} {r[1]} {r[3]}')
            raw = gzip.decompress(net.http_get(r[2], timeout=600))
            for line in raw.decode().splitlines():
                g = json.loads(line)
                ring = g['geometry']['coordinates'][0]
                la = sum(p[1] for p in ring) / len(ring); lo = sum(p[0] for p in ring) / len(ring)
                if not (s < la < n and w < lo < e): continue
                st, d = idx.near(la, lo, 3)
                if st is None or d > reach: continue
                rings.append({'ring': [[round(p[1], 7), round(p[0], 7)] for p in ring]})
        json.dump({'source': 'Microsoft Global ML Building Footprints (ODbL)', 'buildings': rings}, open(out, 'w'))
        print(f'{rid}: {len(rings)} footprints within {reach} m')

    # ---- [ascenso polish, 12 Dec] the side streets and stair alleys that meet the road (OSM, Overpass): their geometry, for
    # roadside/andenes.js (the first stretch of each off the main road)
    sp = os.path.join(folder, 'osm-streets.json')
    if not os.path.exists(sp):
        import urllib.parse
        pts_q = ','.join(f'{a:.5f},{b:.5f}' for a, b in pts[::8])
        q = (f'[out:json][timeout:120];way(around:25,{pts_q})["highway"~"^(residential|service|steps|footway|living_street|'
             f'unclassified|track|path|pedestrian|tertiary)$"];out tags geom;')
        raw = None
        for ep in ('https://maps.mail.ru/osm/tools/overpass/api/interpreter', 'https://overpass-api.de/api/interpreter', 'https://overpass.private.coffee/api/interpreter'):
            try:
                raw = net.http_post(ep, ('data=' + urllib.parse.quote(q)).encode(), timeout=180) if hasattr(net, 'http_post') else None
                if raw is None:
                    import urllib.request
                    offline.guard(ep)
                    raw = urllib.request.urlopen(urllib.request.Request(ep, data=('data=' + urllib.parse.quote(q)).encode(), headers=net.UA), timeout=180).read()
                json.loads(raw); break
            except Exception as err:   # (one endpoint busy or down: the next)
                print(f'  overpass {ep}: {err}'); raw = None
        streets = []
        for el in (json.loads(raw)['elements'] if raw else []):   # ([colombia, 13 Dec] not `e`: that is the box's east edge, read below)
            g = el.get('geometry') or []
            if len(g) < 2: continue
            hw = el['tags'].get('highway')
            streets.append({'kind': 'steps' if hw == 'steps' else 'footway' if hw in ('footway', 'path', 'pedestrian') else 'street',
                            'name': el['tags'].get('name', ''), 'pts': [[round(p['lat'], 7), round(p['lon'], 7)] for p in g]})
        json.dump({'source': 'OpenStreetMap contributors (ODbL), Overpass', 'streets': streets}, open(sp, 'w'))
        print(f'{rid}: {len(streets)} side streets and alleys touching the road')

    # ---- land cover: one window of the WorldCover tile
    png = os.path.join(folder, 'worldcover.png')
    if not os.path.exists(png):
        import rasterio
        from rasterio.windows import from_bounds
        from PIL import Image
        offline.guard(WC)
        ca = os.path.expanduser('~/.ccr/ca-bundle.crt')
        env = {'GDAL_DISABLE_READDIR_ON_OPEN': 'EMPTY_DIR', **({'GDAL_CURL_CA_BUNDLE': ca, 'CURL_CA_BUNDLE': ca} if os.path.exists(ca) else {})}
        tile = wc_tile(lat0, sum(p[1] for p in pts) / len(pts))
        with rasterio.Env(**env), rasterio.open('/vsicurl/' + WC.format(tile=tile)) as src:
            win = from_bounds(w, s, e, n, src.transform)
            a = src.read(1, window=win)
            t = src.window_transform(win)
        Image.fromarray(a).save(png)
        json.dump({'source': 'ESA WorldCover 10 m 2021 v200 (CC BY 4.0)', 'tile': tile, 'west': t.c, 'north': t.f,
                   'dx': t.a, 'dy': t.e, 'nx': a.shape[1], 'ny': a.shape[0]}, open(os.path.join(folder, 'worldcover.json'), 'w'))
        print(f'{rid}: WorldCover {a.shape[1]}×{a.shape[0]} from {tile}')


if __name__ == '__main__':
    main()
