"""Last: what stands beside the road finds the most level ground near its place, or isn't built."""
from . import way

SIZE = {'no_varde': 1.6, 'no_hytte': 6, 'no_stabbur': 3, 'no_bil': 2.4, 'no_bilb': 2.4, 'no_benk': 1.2, 'no_bom': 2.4, 'no_flagg': .5, 'no_postkasse': .4, 'no_vaffel': 2.4, 'db_blokka_wornrock': 1.8, 'db_blokkb_wornrock': 1.5, 'db_troll': 1.6}


def apply(S, api):
    out = []
    for q in S['place']:
        r = SIZE.get(q['asset'])
        if r is None or 'atM' not in q or q.get('facing') == 'along' and q['asset'] == 'db_bil': out.append(q); continue
        r *= q.get('scale', 1); lat = q['lateralM']; ways = [q['side']] + ([] if q['asset'] in ('no_bom',) else ['left' if q['side'] == 'right' else 'right'])
        if q['asset'] in ('no_bil', 'no_bilb', 'no_bom', 'no_postkasse', 'no_flagg'): s = 1 if q['side'] == 'right' else -1; ok = way.rise(q['atM'], s * lat, r)[0] < (1.4 if r > 1 else 1.0) and abs(way.beside(q['atM'], s * lat)) < 1.6; (out.append(q) if ok or q['asset'] == 'no_bom' else None); continue
        for sd in ways:
            f = way.level(round(q['atM']), sd, lat, round(r, 1), 36 if r < 3 else 60, .9 if r < 3 else 2.2, 12)
            if f: out.append({**q, 'atM': f[0], 'side': sd, 'lateralM': round(f[1], 1)}); break
        else: r > 2.5 and print('   nowhere level for', q['asset'], round(q['atM']))
    S['place'] = out
