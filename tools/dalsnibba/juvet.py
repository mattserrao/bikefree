"""Flydalsjuvet, at the bend where the road runs straight at the fjord (km 3.4; in life the platform lies 270 m further on): a tongue of rock out over the drop with people on it, a railing, a lay-by, the fans on the hill's side."""
from . import way

AT = 3432


def apply(S, api):
    P = S['place']; put = api['put']; P[:] = [q for q in P if not (3500 < q.get('atM', 0) < 3800 and q['asset'] in ('no_vaffel', 'no_benk', 'no_bil', 'no_bilb', 'no_bobil'))]
    la, lo = way.at(AT, 12.5); y = way.h(AT) + .15; b = 318; P.append({'asset': 'db_juvet_wornrock', 'lat': la, 'lon': lo, 'pinned': True, 'overRoad': True, 'rot': -b, 'yAbs': round(y, 2), 'clearM': 6, 'keep': True, 'scale': 1.15}); S['placeReachM']['db_juvet_wornrock'] = 1500
    P.append({**P[-1], 'asset': 'db_juvetfolk'}); S['placeReachM']['db_juvetfolk'] = 900
    q = way.level(3560, 'right', 14, 4, 40, 2.6, 10)
    if q: P += [put('no_vaffel', round(q[0]), 'right', round(q[1], 1), clearM=6, keep=True), put('no_benk', round(q[0]) + 8, 'right', round(q[1], 1), keep=True)]
