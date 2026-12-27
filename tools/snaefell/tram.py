"""The mountain tram: a car waits at its first halt where the cloud lets the sea through, climbs beside the rider and draws in at the Bungalow. Poles and wire beside the rails."""
from britain import walls
from . import way
from .ground import TRAM

A, B, LAT = TRAM


def apply(S, api):
    S['linesideTrain'] = {'fromM': A + 6, 'toM': B - 6, 'side': 'left', 'lat': LAT, 'inM': 1, 'inLat': LAT, 'outM': 1, 'outLat': LAT, 'gaugeM': 1.07, 'setOutM': 9330, 'standM': 9392, 'leaveM': 11470, 'leadM': 34, 'maxMps': 15, 'cars': [['sn_tramcar', 11.4], ['sn_tramcar', 11.4]], 'smoke': False, 'slope': '#59592c', 'bed': '#86827a', 'sleeper': '#4f3d2e', 'rail': '#b5b1a8'}
    T = walls.kit(S); it = lambda asset, m, sd, lat, **o: T.append({'asset': asset, 'atM': m, 'side': sd, 'lat': lat, **o})
    for m in range(A + 20, B - 10, 30): it('sn_pole', m, 'left', LAT + 2.6, foot=False)
    it('sn_station', 11402, 'left', LAT + 10.6, up=1.1, scale=1.4)
    for k in range(5): it('sn_bulbs', 11404 + k * 9.6, 'left', LAT + 14.5 if k > 5 else 8.4, rot=0) if k in (0, 1, 3, 4) else None
    it('sn_table', 11398, 'left', 9.2); it('sn_table', 11452, 'left', 9.0, rot=8)
