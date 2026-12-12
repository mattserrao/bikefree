"""Long Valley — the timed segments' gantries (11 Dec 2026, owner: "KOMs and sprints"): one landmark (model lv_segarches,
js/world/toolbox/landmarks/longvalley/segment-arches.js) with a gantry over the road at each segment's start and finish,
from routes/cities/longvalley-segments.json (tools/longvalley/segments.py — a build step before heroes.py; computed here
when the file isn't there yet).
"""
import json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))


def _segments():
    path = os.path.join(ROOT, 'routes', 'cities', 'longvalley-segments.json')
    if os.path.exists(path):
        return json.load(open(path, encoding='utf-8')).get('segments', [])
    sys.path.insert(0, os.path.dirname(HERE))
    import segments as SG
    return SG.build()['segments']


def _nodes():
    try: return [(n['lat'], n['lon']) for n in json.load(open(os.path.join(ROOT, 'routes', 'cities', 'longvalley.json'), encoding='utf-8'))['nodes']]
    except Exception: return []


def _off_junction(P, end, nodes, clear=25.0):
    """[cdb polish, 11 Dec] A gantry at a junction stands its legs in the other road (the Pic's summit finish: QC
    cameraClip on Boucle du Pic (ouest)): the line's point `clear` m back from a junction instead (P every ~10 m)."""
    ky, kx = 110540.0, 111320.0 * math.cos(math.radians(44.3))
    at = P[-1] if end == 'finish' else P[0]
    if not any(math.hypot((at[0] - a) * ky, (at[1] - b) * kx) < 12 for a, b in nodes): return at, None
    k = min(len(P) - 3, int(clear / 10))
    return (P[-1 - k], P[-3 - k]) if end == 'finish' else (P[k], P[k + 2])


def arches(segs):
    out = []
    nodes = _nodes()
    for s in segs:
        P = s.get('path') or []
        if len(P) < 4: continue
        L = s.get('lengthM') or 0
        length = f"{L / 1000:.1f} KM" if L >= 1000 else f"{round(L)} M"
        if s['kind'] == 'climb':
            start = ('KOM', f"{s['name']} · {length} · {s.get('avgGradePct', 0):.1f} %")
            finish = ('SOMMET', s['name'])
        else:
            start = ('SPRINT', f"{s['name']} · {length}")
            finish = ('ARRIVÉE', s['name'])
        a0, n0 = _off_junction(P, 'start', nodes); a1, n1 = _off_junction(P, 'finish', nodes)
        out.append({'seg': s['id'], 'kind': s['kind'], 'end': 'start', 'title': start[0], 'sub': start[1], 'at': a0, 'from': a0, 'to': n0 or P[2]})
        out.append({'seg': s['id'], 'kind': s['kind'], 'end': 'finish', 'title': finish[0], 'sub': finish[1], 'at': a1, 'from': n1 or P[-3], 'to': a1})
    return out


def placements(road=None, ll=None, offset_line=None, LY=None):
    a = arches(_segments())
    return [{'label': 'Segment gantries', 'model': 'lv_segarches', 'arches': a}] if a else []
