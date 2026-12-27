"""The map's own buildings near the road stood as blank white blocks: they give way to the Highland houses of places.py.   python3 tools/bealach/none.py   → none.json; then the scene script and  python3 tools/drop_houses.py bealach
And the land cover: what the map calls "built", "farmland" and, on the sea, "meadow" becomes grass and water (run both again whenever the places file is taken from main)."""
import gzip, json, os, struct, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from bealach import ground, way
from citylib.grid_edit import Grid
from far_cover import read, write
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'none.json'); FILE = os.path.join(way.ROOT, 'routes/scenes/bealach-places.bin.gz')


def main():
    magic, H, body = read(FILE); old = json.load(open(OUT)) if os.path.exists(OUT) else []; out = []
    for b in H['buildings']:
        if float(way.near(*way.xz(b[0], b[1]))[0]) < 600: out.append([round(b[0], 6), round(b[1], 6), 2])
    json.dump(sorted(old + [q for q in out if q not in old]), open(OUT, 'w'), separators=(',', ':')); print(len(H['buildings']), 'buildings,', len(out), 'near the road')
    L = H['landcover']; o, n = L['h']['$bin']; C = np.frombuffer(body, np.uint8, n, o).copy().reshape(L['ny'], L['nx']); K = H['landcoverClasses']; J, I = np.mgrid[0:L['ny'], 0:L['nx']]; la, lo = L['north'] - (J + .5) * L['cellM'] / L['mlat'], L['west'] + (I + .5) * L['cellM'] / L['mlon']; h = ground.Land(Grid(ground.PATH)).at(*way.xz(la, lo)); was = C.copy()
    C[np.isin(C, [K.index(k) for k in ('built', 'farmland', 'orchard') if k in K])] = K.index('pasture'); C[(h < -.5) & (C != 0)] = K.index('water'); C[(h >= -.5) & (was == K.index('meadow'))] = K.index('pasture'); q = bytearray(body); q[o:o + n] = C.tobytes(); (C != was).any() and write(FILE, magic, H, bytes(q), 'tools/bealach/none.py'); print(int((C != was).sum()), 'cells of cover')


if __name__ == '__main__': main()
