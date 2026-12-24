"""[shimanami treatment, 24 Dec 2026] The great bridges: their cables end where their deck ends; the tide race under the long span (owner, 24 Dec: "Both"), a great whirlpool and its children, the camera climbing over the rail to look down on them; ships keep clear of it. Glances: tools/sights/glances.json."""
from shimanami import lap

GREAT = (19590, 205)      # metre, right of the deck
WHIRLS = [(*GREAT, 92, 1, 1.0, 1), (19440, 300, 46, -1, 1.2, .9), (19700, 330, 40, 1, 1.3, .85), (19400, 170, 26, 1, 1.5, .8), (19720, 120, 24, -1, 1.5, .8), (19270, 250, 34, 1, 1.3, .75), (19560, 390, 30, -1, 1.4, .7), (18250, 620, 60, 1, 1, .8), (18420, 520, 30, -1, 1.3, .7), (20700, -640, 58, 1, 1, .8), (20560, -540, 28, -1, 1.4, .7)]


def apply(S, api):
    M = lap(); P = S['place']
    for b in S['bridges']:
        if b.get('name', '').startswith('Kurushima'): b['anchors'][-1] = 21452
        if b.get('style') == 'strait': b['paint'] = {'steel': '#a3b6b6', 'cable': '#d2d8d2'}      # (a shade deeper: they were lost against the bright sky)
    S['cables'] = {**S.get('cables', {}), 'power': False}      # (the map's power line hung across the first view of the bridges)
    for q in P:
        if q['asset'] in ('jp_jitensha', 'jp_jitenshab'): q['roadYM'] = .035
    S['tideRace'] = {'whirls': [{'lat': q[0], 'lon': q[1], 'r': r, 'spin': sp, 'speed': v, 'k': k} for s, l, r, sp, v, k in WHIRLS for q in (M.spot(s, l),)]}
    la, lo = M.spot(19560, 250)[:2]; S['stillWater'] += [{'lat': la, 'lon': lo, 'r': 330}]
    # the ships give the whirlpool room
    near = lambda q: q['asset'] in ('jp_naiko', 'jp_feri', 'jp_tanka', 'jp_gyosenw') and any(((q['lat'] - a) * 111320) ** 2 + ((q['lon'] - o) * 92200) ** 2 < 300 ** 2 for a, o in (M.spot(19560, 260)[:2],))
    S['place'] = [q for q in P if not ('lat' in q and near(q)) and q['asset'] != 'jp_uzu'] + [api['pinned']('jp_uzu', *M.spot(s, l)[:2], 40, yAbs=0, clearM=0, scale=round(r / 31, 2)) for s, l, r, *_ in WHIRLS]      # (the rings that phones draw; js/engine/routes.js leaves them out)
