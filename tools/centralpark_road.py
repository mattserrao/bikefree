#!/usr/bin/env python3
"""[central park, 19 Dec 2026] The Park Drive loop as a road: tools/sources/drive-centralpark.json → routes/parks/centralpark.gpx.

The source is the drive as the old NYC map had it (OpenStreetMap ways, its heights matched to the real park's: Harlem Hill, Cat Hill), one point
about every 10 m, counter-clockwise as bikes ride it. Owner, 19 Dec: "finish at TOG like marathon": the line stands 60 m after the GPX's
first point, at West 67th Street beside Tavern on the Green.   python3 tools/centralpark_road.py"""
import json, math, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); P = lambda *a: os.path.join(ROOT, *a)
LINE = (40.77235, -73.97712)                       # the finish line
KX, KY = 111320 * math.cos(math.radians(40.782)), 111320


def main():
    pts = [((lo + 73.97) * KX, (la - 40.78) * KY, e) for la, lo, e in json.load(open(P('tools/sources/drive-centralpark.json')))['points']]
    if math.dist(pts[0][:2], pts[-1][:2]) < 1: pts.pop()
    def walk(p, n):                                # n even steps round the closed line
        q = p + [p[0]]; d = [0]
        for a, b in zip(q, q[1:]): d.append(d[-1] + math.dist(a[:2], b[:2]))
        out, j = [], 0
        for i in range(n):
            s = d[-1] * i / n
            while d[j + 1] < s: j += 1
            t = (s - d[j]) / max(1e-9, d[j + 1] - d[j]); out.append(tuple(q[j][k] + (q[j + 1][k] - q[j][k]) * t for k in range(3)))
        return out, d[-1]
    fine, L = walk(pts, 5000)
    def soft(p, w, ks):                            # a Gaussian round the loop, w samples wide
        K = [math.exp(-.5 * (i / w) ** 2) for i in range(-3 * w, 3 * w + 1)]; s = sum(K); n = len(p)
        return [tuple(sum(K[i + 3 * w] * p[(j + i) % n][k] for i in range(-3 * w, 3 * w + 1)) / s if k in ks else p[j][k] for k in range(3)) for j in range(n)]
    fine = soft(soft(fine, 5, (0, 1)), 17, (2,))   # the line 10 m, the height 34 m
    n = round(L / 10); x, y = (LINE[1] + 73.97) * KX, (LINE[0] - 40.78) * KY
    i = min(range(len(fine)), key=lambda j: math.dist(fine[j][:2], (x, y))); back = round(60 / (L / len(fine))); i = (i - back) % len(fine)
    road, L = walk(fine[i:] + fine[:i], n); road.append(road[0])
    g = ''.join(f'<trkpt lat="{40.78 + b / KY:.6f}" lon="{-73.97 + a / KX:.6f}"><ele>{e:.1f}</ele></trkpt>\n' for a, b, e in road)
    open(P('routes/parks/centralpark.gpx'), 'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<gpx version="1.1" creator="bikefree" xmlns="http://www.topografix.com/GPX/1/1">\n<metadata><name>Central Park</name><desc>The Park Drive loop, New York. Map data © OpenStreetMap contributors (ODbL); elevation from AWS Terrain Tiles, matched to the park.</desc></metadata>\n'
        f'<trk><name>Central Park</name><trkseg>\n{g}</trkseg></trk>\n</gpx>\n')
    up = sum(max(0, b[2] - a[2]) for a, b in zip(road, road[1:])); gr = [(b[2] - a[2]) / 10 * 100 for a, b in zip(road, road[1:])]
    print(f'{L:.0f} m, {len(road)} points, +{up:.0f} m, grade {min(gr):.1f} to {max(gr):.1f} %')


if __name__ == '__main__': main()
