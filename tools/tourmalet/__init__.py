"""[tourmalet treatment, 26 Dec 2026] The Col du Tourmalet's own parts, called at the end of tourmalet() in tools/newfive_scenes.py: each file has apply(S, api). Clear July light all the way: slate-roofed Luz, the gorge of the Bastan, the spa street of Barèges, the last woods under their avalanche walls, a bare valley with the upper bends ahead, a flock before the Pic du Midi, race day on the last bends, the pass.
way.py: the road as the ride counts it (road.json: tools/road_rows.mjs tourmalet). plan.py: every place and measure. peak.py: the Pic, 1.2 km nearer than in life. ground.py: the land, shaped once from main's own files. looks.py: the camera's turns. kit.py → models/tourmalet/street.json, summit.json. The engine's side: the "tourmalet" block in js/engine/routes.js."""
import importlib

BENDS = (70, 4055, 4210, 5455, 5540, 6595, 6680, 6800, 7075, 7380, 10635, 10875, 11145, 11420, 12620, 12745, 14145, 14635, 15070, 15260, 15445, 15580, 16600, 16930, 17275, 17955, 18330, 18715)
PARTS = ('village', 'gorge', 'woods', 'valley', 'wall', 'summit', 'life')


def dress(S, api):
    for p in PARTS: importlib.import_module(f'{__name__}.{p}').apply(S, api)
    from . import way
    for q in S['roadKit']['items']:      # (their place on the map as well: the ride check counts what it finds there)
        if 'll' not in q and not q['asset'].startswith(('tm_trottoir', 'tm_muret', 'tm_parapet', 'tm_passerelle', 'sv_bachfels', 'sv_wimpel')): q['ll'] = [round(float(v), 7) for v in way.at(q['atM'], q['lat'] if q['side'] == 'right' else -q['lat'])]
    return S
