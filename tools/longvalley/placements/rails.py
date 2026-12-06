"""The parapets along the drops (tools/longvalley/qc_longvalley.mjs --write-rails → tools/longvalley/rails.json): one
lv_rails landmark with every run (js/world/toolbox/landmarks/longvalley/common.js builds them)."""
import json, os


def placements(road, ll, offset_line, LY):
    p = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'rails.json')
    if not os.path.exists(p): return []
    runs = json.load(open(p)).get('rails', [])
    return [{'label': 'Parapets', 'model': 'lv_rails', 'runs': [{'side': r['side'], 'hw': r['hw'], 'name': r['name'], 'path': r['path']} for r in runs]}]
