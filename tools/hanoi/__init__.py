"""[hanoi treatment, 23 Dec 2026] Hanoi, part by part: each file has apply(S, api), called at the end of hanoi() in tools/nextregions_scenes.py.
road.py (surface, kerbs, side streets, the lakes' ground) · city.py (every house) · dress.py (what stands in the streets, people) · lake.py (the shores, the sights) · light.py (the evening). Models: kit.py → models/hanoi/street.json.
After a change to the lakes: python3 tools/build_terrain_grid.py hanoi. Side streets: python3 tools/city_lap.py hanoi → junctions.json"""
GUOM, TRUC, TAY = 16.3, 8.9, 9.0      # the lakes' heights (the survey's own are up to 7 m under the streets round them)


def lap():
    """the lap in the engine's metres (tools/city_lap.py), and spot(m, right): [lat, lon] beside it"""
    from city_lap import city
    M = city('hanoi').Lap(); M.geo = M.ll; M.spot = lambda m, right=0: M.ll(*M.off(m, right)); return M
