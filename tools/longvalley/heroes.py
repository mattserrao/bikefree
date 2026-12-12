#!/usr/bin/env python3
"""Long Valley's landmarks (routes/cities/longvalley-heroes.json): the waters drawn as ribbons (the canal under its
towpath, the rivers in their cuts — js/world/toolbox/landmarks/cny-landmarks.js 'canal'), and the hero models placed along
the roads (js/world/toolbox/city/longvalley-landmarks.js: lv_*). A build step of tools/build_map.mjs longvalley (after
the graph: hero placements that ride a way carry its edge id).

    python3 tools/longvalley/heroes.py
"""
import json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import layout as LY

LAT0, LON0 = LY.ORIGIN
KY = 110540.0
KX = 111320.0 * math.cos(math.radians(LAT0))


def ll(x, y): return [round(LAT0 + y / KY, 7), round(LON0 + x / KX, 7)]


def road(name):
    r = [r_ for r_ in LY.ROADS if r_[0] == name][0]
    return LY.sample_road(r)


def offset_line(P, off, i0=0, i1=None, step=2):
    """A line beside a road's samples: `off` m to the right of travel (negative: left)."""
    i1 = len(P) - 1 if i1 is None else i1
    out = []
    for i in range(max(1, i0), min(len(P) - 1, i1), step):
        x, y, z = P[i]; dx, dy = P[i + 1][0] - P[i - 1][0], P[i + 1][1] - P[i - 1][1]; L = math.hypot(dx, dy) or 1
        o = off(x) if callable(off) else off   # (an offset by the road's x: layout.canal_off)
        out.append((x + dy / L * o, y - dx / L * o, z))
    return out


def main():
    out = {'format': 'bikefree-pgh-heroes-1', 'note': 'Long Valley landmarks (tools/longvalley/heroes.py)', 'heroes': [], 'buildings': [], 'landmarks': []}
    # the canal: 12 m right of the towpath (south), the aqueduct's trunk left to its model
    name, kind, surf, P, spans, s = road('Chemin de Halage')
    a0, a1 = [(a, b) for a, b, k, n in spans if k == 'bridge'][0]
    def level(x):   # (the pound's water level at towpath x; None past the canal's head)
        return next((lv for x0, x1, lv in LY.POUNDS if x0 <= x < x1), None)
    for i0, i1 in ((0, a0 - 4), (a1 + 4, len(P) - 1)):
        line = [p for p in offset_line(P, LY.CANAL_OFF, i0, i1) if level(p[0]) is not None]
        if len(line) < 2: continue
        # ([2 Dec] its levels: each pound flat at its own level, a step at each lock — not the ground's height across
        #  it, which on the towpath's ramps put the water over the road's edge)
        out['landmarks'].append({'label': 'Canal des Lanternes', 'model': 'canal', 'path': [ll(x, y) for x, y, _ in line], 'widthM': 13,
                                 'levels': [level(x) for x, _, _ in line],
                                 # ([cdb polish 2, 12 Dec] owner: "the water reads as a flat black rectangle") a slate green-blue
                                 'murk': ['#3a4f55', '#36494f', '#3d5358', '#33464c', '#384c52'], 'murkEdge': '#25343a',
                                 'headsOnly': 1})   # (its water the full width along the pounds: cny-landmarks.js canal)
    # the rivers (creeks: ribbons on their beds)
    out['landmarks'].append({'label': 'la Brume', 'model': 'canal', 'creek': 1, 'widthM': 12, 'path': [ll(x, y) for x, y in LY.RIVER[1:]]})
    out['landmarks'].append({'label': 'la Vive', 'model': 'canal', 'creek': 1, 'widthM': 7, 'path': [ll(x, y) for x, y in LY.VIVE[1:]]})
    out['landmarks'].append({'label': 'la Bonne', 'model': 'canal', 'creek': 1, 'widthM': 4, 'path': [ll(x, y) for x, y in LY.BONNE[1:]]})
    out['landmarks'].append({'label': 'la Brumette', 'model': 'canal', 'creek': 1, 'inChannel': 1, 'widthM': 5.5, 'path': [ll(x, y) for x, y, _ in LY.BRUMETTE]})   # ([7 Dec] route B: the gorge's stream)
    # the hero placements (built by longvalley-landmarks.js; each with what its builder needs)
    for spec in placements():
        out['landmarks'].append(spec)
    # the Blender kits the models use (tools/blender/longvalley/<area>.py → models/longvalley/<area>.json)
    kd = os.path.join(ROOT, 'models', 'longvalley')
    out['kits'] = [f'models/longvalley/{f}' for f in sorted(os.listdir(kd)) if f.endswith('.json') and not f.startswith('desert-')] if os.path.isdir(kd) else []   # ([10 Dec] the desert's kits: fetched by the desert when the rider comes near — placements/desert.py 'kits')
    path = os.path.join(ROOT, 'routes', 'cities', 'longvalley-heroes.json')
    json.dump(out, open(path, 'w'), separators=(',', ':'), ensure_ascii=False)
    print(f"  wrote routes/cities/longvalley-heroes.json: {len(out['landmarks'])} landmarks")


def placements():
    """The hero models' spots (Wave 1 agents add theirs here: tools/longvalley/placements/*.json are merged in)."""
    out = []
    folder = os.path.join(HERE, 'placements')
    if os.path.isdir(folder):
        for f in sorted(os.listdir(folder)):
            if f.endswith('.py'):
                import importlib.util
                spec = importlib.util.spec_from_file_location(f[:-3], os.path.join(folder, f))
                m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
                out += m.placements(road=road, ll=ll, offset_line=offset_line, LY=LY)
    return out


if __name__ == '__main__':
    main()
