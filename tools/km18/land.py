#!/usr/bin/env python3
"""One point of the baked ground stood 100 m over its neighbours (3.4993, -76.5930): a black tent on the skyline ahead at km 13.6. This lays it down to a rounded top.
Also the slope below the lookout at km 6.45, steeper than it was, so that the cloud begins close under the balustrade (the road and the level ground by it stay).
  python3 tools/km18/land.py      (run once on a grid that was built again; a second run changes nothing)"""
import os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(ROOT, 'tools'))
from citylib.grid_edit import Grid
import sea_slope
LAT, LON, TOP = 3.499284, -76.593045, 2122

if __name__ == '__main__':
    G = Grid(os.path.join(ROOT, 'routes', 'scenes', 'km18-terrain.grid.bin.gz')); n = [0]
    def fn(h, la, lo):
        r = np.hypot((la - LAT) * 111319, (lo - LON) * 111112); cap = np.where(r < 220, TOP - r * r / 900, 1e9); n[0] += int((h > cap + .5).sum()); return np.minimum(h, cap)
    G.each(fn)
    if n[0]: G.save('km18: the spike at 3.4993, -76.5930 rounded off (tools/km18/land.py)')
    print(n[0], 'points')
    if 'tools/sea_slope.py km18' not in G.H.get('provenance', {}).get('edits', []): sea_slope.run('km18', slopes=[dict(fromM=6330, toM=6610, side='right', startM=18, fall=1.0, floorM=1120, reachM=1100, easeM=70)])
