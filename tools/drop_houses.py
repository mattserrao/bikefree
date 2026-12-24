#!/usr/bin/env python3
"""Takes the map's buildings out of a route's built places where the scene says so ("places": { "none": [[lat, lon, radius m], …] }), without building the places again: tools/build_places.py does the same from the
downloaded map and land cover, which a fresh workspace hasn't got. A building goes when its middle lies in a circle. [flanders treatment, 24 Dec 2026]      python3 tools/drop_houses.py <route id>"""
import gzip, json, math, os, struct, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def drop(rid):
    S = json.load(open(os.path.join(ROOT, 'routes/scenes', f'{rid}.json'))); none = S.get('places', {}).get('none') or []; p = os.path.join(ROOT, S['placesFile']); raw = gzip.decompress(open(p, 'rb').read()); n = struct.unpack('<I', raw[4:8])[0]; H = json.loads(raw[8:8 + n]); body = raw[8 + n + (4 - (8 + n) % 4) % 4:]
    far = lambda b: all(math.hypot((b[0] - la) * 111320, (b[1] - lo) * 111320 * math.cos(math.radians(la))) > r for la, lo, r in none); was = len(H['buildings']); H['buildings'] = [b for b in H['buildings'] if far(b)]
    gone = S.get('places', {}).get('lanes') is False and len(H.get('streets') or []); gone and H.update(streets=[])      # ("lanes": false — the map's side lanes too: in open land only their first metres were ever drawn)
    js = json.dumps(H, separators=(',', ':'), ensure_ascii=False).encode(); head = raw[:4] + struct.pack('<I', len(js)) + js; head += b'\0' * ((4 - len(head) % 4) % 4); (gone or was != len(H['buildings'])) and open(p, 'wb').write(gzip.compress(head + body, 9, mtime=0)); print(f'{rid}: {was} buildings, {was - len(H["buildings"])} taken out')


if __name__ == '__main__': [drop(r) for r in sys.argv[1:]]
