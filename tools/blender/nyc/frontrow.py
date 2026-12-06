"""NYC — the Fifth Avenue / Central Park West front row's pre-war limestone co-op kit (models/nyc/frontrow.json), user 5 Dec
2026 (item 3). Pieces for the existing building shells (js/world/toolbox/landmarks/nyc-frontrow.js appends them, instanced along
each shell's own edges — into the building chunk's one mesh):
  nyc_fr_cornice   3 m of bracketed cornice: frieze band, modillion brackets, the overhanging corona and a crown moulding
                   (runs along +X, projects toward +Y, z = 0 the roofline's underside)
  nyc_fr_tank      a rooftop wooden water tank on its steel legs, hooped, a conical cap (origin: the roof, centre)
  nyc_fr_awning    4 m of doorman's canvas canopy over the pavement: a sloped canopy, a valance, two posts (z = 0 the pavement)
  nyc_fr_bulkhead  a rooftop stair/elevator bulkhead with a parapet (origin: roof, centre)
    $BLENDER_PY tools/blender/nyc/frontrow.py
"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kitlib as K

STONE = '#cfc4a8'; STONE_D = '#b8ad92'; WOOD = '#6a5744'; IRON = '#2c3033'; CANVAS = '#33503f'; CAP = '#5a4a3b'


def cornice(L=3.0):
    o = [K.box((L / 2, .06, -.55), (L, .12, 1.0), STONE_D, 'frieze')]
    for k in range(4):
        o.append(K.box((.375 + k * .75, .28, -.2), (.28, .4, .42), STONE, 'bracket'))
    o.append(K.box((L / 2, .45, .1), (L, .9, .22), STONE, 'corona'))
    o.append(K.box((L / 2, .38, .32), (L, .72, .18), STONE_D, 'crown'))
    o.append(K.box((L / 2, .18, .5), (L, .36, .2), STONE, 'parapet'))
    return o


def tank():
    o = [K.cylinder((0, 0, 2.6), 1.55, 3.0, WOOD, 14, name='tank'), K.cylinder((0, 0, 5.6), 1.6, 1.5, CAP, 14, r_top=.08, name='cap')]
    for z in (3.2, 4.4): o.append(K.cylinder((0, 0, z), 1.6, .1, IRON, 14, name='hoop'))
    for sx in (-1, 1):
        for sy in (-1, 1): o.append(K.beam((sx * 1.2, sy * 1.2, 0), (sx * 1.3, sy * 1.3, 2.7), .14, .14, IRON, 'leg'))
    o.append(K.beam((-1.2, -1.2, 1.3), (1.2, 1.2, 1.3), .08, .08, IRON, 'brace')); o.append(K.beam((-1.2, 1.2, 1.3), (1.2, -1.2, 1.3), .08, .08, IRON, 'brace'))
    return o


def awning(L=4.0):
    import bpy
    o = []
    v = [(0, 0, 3.3), (L, 0, 3.3), (L, 2.2, 2.7), (0, 2.2, 2.7)]
    o.append(K.from_pydata(v, [(0, 1, 2, 3), (3, 2, 1, 0)], CANVAS, 'canopy'))
    o.append(K.from_pydata([(0, 2.2, 2.7), (L, 2.2, 2.7), (L, 2.2, 2.35), (0, 2.2, 2.35)], [(0, 1, 2, 3), (3, 2, 1, 0)], tuple(c * .9 for c in K.rgb(CANVAS)), 'valance'))
    for x in (.12, L - .12): o.append(K.cylinder((x, 2.1, 0), .045, 2.7, IRON, 6, name='post'))
    return o


def bulkhead():
    return [K.box((0, 0, 1.6), (5.0, 4.0, 3.2), STONE_D, 'bulk'), K.box((0, 0, 3.3), (5.4, 4.4, .25), '#8a8780', 'cap')]


if __name__ == '__main__':
    K.reset()
    K.export('models/nyc/frontrow.json', {'nyc_fr_cornice': cornice(), 'nyc_fr_tank': tank(), 'nyc_fr_awning': awning(), 'nyc_fr_bulkhead': bulkhead()}, lods=(1.0, .5, .2), scale=100, note='NYC front-row co-op kit (tools/blender/nyc/frontrow.py)')
