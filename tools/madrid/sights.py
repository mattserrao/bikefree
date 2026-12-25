"""What one rides towards. Larger than life and nearer the road on purpose (owner, 24 Dec: "Larger sights, narrower squares"): the white palace and the fountain of Cibeles seen down Recoletos, from Alcalá and at the finish. Models: sights_kit.py. The names on
the Gran Vía's roofs are invented; they come on ahead of the rider (js/world/toolbox/city/sign-wave.js): the evening's moment, with the fountain that rises for the last straight (js/world/toolbox/effects/fountain-jets.js)."""
import math
import numpy as np
from . import lap

CIB, PAL, NEP, COL, GLO, STA = (415.0, -267.0), (478.0, -221.0), (325.0, 186.0), (637.5, -914.0), (505.0, 903.0), (507.0, 990.0)      # metres east and south of the map's middle
PALK, CIBK = 1.12, 1.15
GONE = ('es_cibeles', 'es_palacio', 'es_neptuno', 'es_capitol', 'es_prado', 'es_atocha', 'es_colon', 'es_biblioteca')
KEEP = ('es_puerta', 'es_metropolis', 'es_telefonica', 'es_bandera')


def apply(S, api):
    M = lap(); T, CB = S['street'], S['cityBlocks']; items = T['items']; T['kits'].append('models/madrid/sights.json'); ll = lambda x, z: list(M.ll(x, z))[:2]
    S['kits'] = ['models/madrid/older.json']; S['place'][:] = [q for q in S['place'] if q['asset'] in KEEP]
    for q in S['place']:
        if q['asset'] == 'es_bandera': q['lat'], q['lon'] = M.spot(846, 20)
    def put(asset, x, z, bearing, y, s, k=1.0, **o): items.append({'asset': asset, 'atM': s, 'side': 'right', 'lat': 0, 'r': .1, 'xz': [round(float(x), 2), round(float(z), 2)], 'yaw': round(-bearing % 360, 1), 'y': round(float(y), 2), 'scale': k, 'foot': False, **o})      # (bearing: the way its front looks)
    look = lambda s, sd: (math.degrees(math.atan2(*(M.right(s) * -sd * np.array([1, -1])))) + 360) % 360      # the bearing from beside the road back to it
    def by(asset, s, lat, k=1.0, turn=0, up=.12): p = M.off(s, lat); put(asset, *p, look(s, 1 if lat > 0 else -1) + turn, M.y(s) + up, s, k)
    drop = CB['areas']; round_ = lambda x, z, r: drop.append({'drop': True, 'pts': [ll(x + math.sin(a) * r, z - math.cos(a) * r) for a in np.arange(0, 6.28, .4)]})
    # ---- Cibeles: the palace looks at the fountain, the fountain down Alcalá and half towards the finish
    y = float(M.y(150)); put('mm_palacio', *PAL, 268, y + .1, 100, PALK); round_(505, -205, 92); put('mm_cibeles', *CIB, 222, y + .2, 150, CIBK)
    put('mm_neptuno', *NEP, 262, float(M.y(4193)) + .2, 4193, 1.1); put('mm_colon', *COL, 196, float(M.y(900)) + .15, 900, .8); round_(*COL, 30)
    by('mm_biblioteca', 690, 38, .92); round_(*M.off(690, 60), 72)
    by('mm_museo', 5600, 46, .92); round_(*M.off(5600, 70), 110); round_(*M.off(5520, 70), 60); round_(*M.off(5680, 70), 60)
    put('mm_estacion', *STA, 0, float(M.y(4985)) + .1, 4985, 1.0); round_(530, 1022, 95); round_(470, 1005, 40); put('mm_glorieta', *GLO, 340, float(M.y(4950)) + .2, 4950, 1.0)
    # ---- Callao: the bow of the great block straight ahead, a domed cinema on one hand, a brick tower on the other
    c = float(M.y(2700)) + .1; put('mm_proa', -699, -379, 92, c, 2700, 1.05); put('mm_ladrillo', -668, -440, 168, c, 2650, .92); put('mm_cine', -668, -316, 14, c, 2760, .9); round_(-700, -379, 62); round_(-668, -440, 34); round_(-668, -310, 34)
    by('mm_verde', 4718, 13.4); drop.append({'drop': True, 'pts': [M.spot(4700, 8), M.spot(4736, 8), M.spot(4736, 40), M.spot(4700, 40)]}); by('mm_invernadero', 5330, 34)
    for q in S.get('sights', []):
        if 'asset' in q: q.pop('asset')
    # ---- water that moves
    ring = lambda n, r, to, high, thick=.16, **o: {'n': n, 'r': r, 'to': to, 'high': high, 'thick': thick, **o}; la = lambda p: dict(zip(('lat', 'lon'), ll(*p)))
    S['fountainJets'] = [{**la(CIB), 'yM': round(y + .75, 2), 'rings': [ring(40, 15.4, 11.2, 3.0), ring(20, 9.9, 7.4, 2.6), ring(4, 8.4, 8.4, 5.0, .3, turn=45)], 'color': '#ffd08a', 'show': {'fromM': 5820, 'toM': 170, 'high': 2.5}},
                         {**la(NEP), 'yM': round(float(M.y(4193)) + .7, 2), 'rings': [ring(26, 11.2, 7.2, 2.8), ring(3, 5.0, 5.0, 5.0, .26, turn=20)], 'color': '#ffdca0'}, {**la(GLO), 'yM': round(float(M.y(4950)) + .6, 2), 'rings': [ring(28, 8.6, 5.0, 3.4)], 'color': '#ffdca0'},
                         {**la(COL), 'yM': round(float(M.y(900)) + .8, 2), 'rings': [ring(4, 6.6, 6.6, 3.6, .2, turn=45)], 'color': '#ffdca0'}]
    # ---- the signs. Roofs of the Gran Vía's rows: letters over the front; blades on the walls; the theatres' boards over their doors
    H = {'mdtorre': 26.4, 'mdcine': 24.6, 'mdcolumnas': 28, 'mdmiradores': 29, 'mddeco': 32, 'mdloggia': 29, 'mdhotel': 27, 'mdgaleria': 26.6}
    R, A, B, G, P, W = '#ff4a34', '#ffb23c', '#4fb4ff', '#4fe08a', '#ff6ab4', '#fff0d0'; L = []
    def roof(s, text, col, w=11, h=3.4, y=24.5, lat=9.4, face='back', **o): L.append({'atM': s, 'side': 'right', 'lat_': lat, 'y': y, 'w': w, 'h': h, 'text': text, 'color': col, 'face': face, 'both': True, **o})
    def blade(s, text, col, y=6.4, h=11.5, w=2.3, **o): L.append({'atM': s, 'side': 'right', 'lat_': 8.35, 'y': y, 'w': w, 'h': h, 'text': text, 'look': 'blade', 'color': col, 'both': True, **o})
    def board(s, text, sub, col, y=6.6, w=9.5, h=3.4, **o): L.append({'atM': s, 'side': 'right', 'lat_': 9.55, 'y': y, 'w': w, 'h': h, 'text': text, 'sub': sub, 'look': 'board', 'color': col, 'color2': W, 'face': 'road', **o})
    for q in ((2032, 'AURORA', R, 12), (2148, 'LUZ Y SOMBRA', A, 14), (2262, 'ALBÉNIZTAR', B, 13), (2438, 'MERIDIANA', G, 13), (2560, 'CAFÉ SOL', R, 12), (2850, 'ESTRELLA', A, 12), (2968, 'EL MIRLO', P, 11), (3078, 'VERBENA', R, 12), (3196, 'ATLÁNTICO', B, 13), (3312, 'NOCHE DE SAN JUAN', A, 15), (3430, 'LA GOLONDRINA', G, 14)): roof(*q)
    for q in ((1996, 'HOTEL', B), (2088, 'TEATRO', R), (2206, 'CINE', A), (2330, 'BAILE', P), (2492, 'TEATRO', G), (2606, 'CINE', R), (2816, 'TEATRO', A), (2918, 'HOTEL', B), (3034, 'CINE', R), (3150, 'BAILE', P), (3262, 'TEATRO', G), (3376, 'HOTEL', B), (3462, 'CINE', A)): blade(*q)
    for i, s in enumerate((2016, 2052, 2116, 2160, 2186, 2234, 2282, 2352, 2382, 2414, 2466, 2520, 2546, 2582, 2836, 2888, 2940, 2984, 3052, 3098, 3120, 3172, 3212, 3286, 3334, 3356, 3400, 3444)):      # (smaller ones between: a lit street is thick with them)
        blade(s, ('BAR', 'SALA', 'CAFÉ', 'DISCOS', 'BAILE', 'MODA', 'CINE', 'JOYAS', 'LIBROS', 'CLUB')[i * 3 % 10], (A, B, R, W, P, G)[i % 6], y=(5.6, 10.5)[i % 2], h=(6.4, 7.6)[i % 2], w=1.5)
    # Callao's own: high on the bow, round the cinema, on the tower
    at = lambda x, z, bearing, y, text, col, w, h, on, **o: L.append({**dict(zip(('lat', 'lon'), ll(x, z))), 'y': round(c + y, 1), 'w': w, 'h': h, 'text': text, 'color': col, 'face': bearing, 'onM': on, **o})
    at(-686.4, -379.4, 92, 47.2, 'CALLAO', R, 13, 4.4, 2480, both=True); at(-687.0, -379.4, 92, 8.4, 'PALACIO DEL CINE', A, 15, 3.6, 2520, look='board', sub='HOY · LA ÚLTIMA ETAPA', color2=W); at(-668.6, -323.4, 14, 15.2, 'VARIEDADES', P, 14, 4.4, 2600, look='board', sub='FUNCIÓN DE NOCHE', color2=W); at(-668, -430, 168, 44.6, 'LA PRENSA', B, 12, 3.4, 2560, both=True)
    S['signWave'] = {'leadM': 130, 'fromM': 1900, 'items': L}; S['noGantryM'] = [120, 900, 2690, 3480, {'start': 1700}]
    S['cityBlocks']['sights'] = [{'atM': 1400, **la(PAL), 'halfDeg': 6, 'underDeg': 3}, {'atM': 5950, **la(PAL), 'halfDeg': 8, 'underDeg': 3}]
    S['viewLanes'] = [{'fromM': 0, 'toM': 240, 'widthM': 22}, {'fromM': 1940, 'toM': 3500, 'widthM': 24}, {'fromM': 2620, 'toM': 2800, 'widthM': 60}, {**la(PAL), 'widthM': 130}, {**la(CIB), 'widthM': 46}, {**la(NEP), 'widthM': 36}, {**la(COL), 'widthM': 40}, {**la(GLO), 'widthM': 34}, {**la(STA), 'widthM': 90}]
