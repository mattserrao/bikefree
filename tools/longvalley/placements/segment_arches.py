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


def arches(segs):
    out = []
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
        out.append({'seg': s['id'], 'kind': s['kind'], 'end': 'start', 'title': start[0], 'sub': start[1], 'at': P[0], 'from': P[0], 'to': P[2]})
        out.append({'seg': s['id'], 'kind': s['kind'], 'end': 'finish', 'title': finish[0], 'sub': finish[1], 'at': P[-1], 'from': P[-3], 'to': P[-1]})
    return out


def placements(road=None, ll=None, offset_line=None, LY=None):
    a = arches(_segments())
    return [{'label': 'Segment gantries', 'model': 'lv_segarches', 'arches': a}] if a else []
