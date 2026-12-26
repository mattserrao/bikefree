"""Oberwald's street kept, its torn ends closed; and Gletsch: a grand hotel alone in an empty valley, the station of the steam line, a chapel, the young Rhône, and the stones that say how far the ice once came."""
from . import plan, water, way
from .things import beside, folk, item, people, stand

HOTEL = (6387, 33.5)      # metre, metres right of the road


def apply(S, api):
    it = lambda *a, **o: item(S, *a, **o); P = S['place']
    gone = ('al_grandhotel', 'al_belvedere', 'al_eistor', 'al_dampfbahn', 'al_bus', 'al_bil', 'al_stand', 'al_kapelle', 'al_brunnen', 'al_flaggch', 'al_benk', 'al_alphorn', 'al_motorrad', 'al_steinmann', 'al_marmot', 'al_holz', 'al_chalet', 'al_stadel'); P[:] = [p for p in P if not p['asset'].startswith(gone)]
    S['kits'] = [k for k in S['kits'] if k != 'models/alpen/furka.json']
    # the map's own houses: none in Gletsch, on the ice, or by the Belvédère
    c = lambda x, y, r: [*[round(v, 6) for v in way.ll(x, y)], r]; S['places']['none'] = [c(2690, 4958, 24), c(-280, 172, 15), c(*way.xy(3385, 26), 34), c(740, 3230, 330), c(1000, 3500, 300), c(2790, 4850, 120), c(way.xy(way.END)[0], way.xy(way.END)[1], 260)] + [c(x, y, h + 90) for x, y, h, _ in plan.ICE['Rhonegletscher'][3:]]; S['places']['lanes'] = False
    S['andenes']['zones'] = []; S['paving'] = [{'fromM': 0, 'toM': 300, 'reachM': 6.6, 'color': '#a09584', 'pattern': 'slab', 'mesh': False}]
    # ---- Oberwald
    for k, m in enumerate(range(34, 300, 24)): it(('sv_trog', 'sv_kuebel')[k % 2], m, ('left', 'right')[k // 2 % 2], 5.7)
    for k, m in enumerate(range(26, 330, 36)): it('sv_laterne', m, ('left', 'right')[k % 2], 4.7)
    it('sv_brunnen', 318, 'left', 9.5); it('fu_wegweiser', 326, 'left', 6.6); [it('sv_wimpel', m, 'right', 6.2, up=1.2) for m in (90, 210)]; people(S, (314, 'left', [6.5, 9], 8, 5, 'talk', 'around'), (210, 'left', [5, 6.2], 6, 3, 'cheer', 'road'))
    # ---- Gletsch: the hotel inside the great loop, its front to the road; terrace, parasols, the mail coach at the door
    m, r = HOTEL; x, y = way.xy(m, r); look = way.head(6362) - 90; beside(S, 'fu_glacierhotel', m, r, look - (way.head(m) - 90), -.55, clearM=30); S['placeReachM'] = {**S.get('placeReachM', {}), 'fu_glacierhotel': 5200, 'fu_belvedere': 6500}
    [it('fu_schirm', 6352 + 7 * k, 'right', l, y=round(way.h(6390) - .62, 2), foot=False) for k, l in enumerate((16.5, 19, 16, 18.6, 15.6, 18.2, 15.4, 18.4, 15.8, 18.6))]; it('fu_kutsche', 6346, 'right', 9.8, face='along', rot=8, scale=1.12); it('sv_brunnen', 6400, 'right', 9.4); [it('sv_trog', q, 'right', 7.4) for q in (6428, 6434)]; [it('sv_laterne', q, 'right', 6.0) for q in (6352, 6378, 6410)]
    people(S, (6372, 'right', [14, 20], 24, 12, 'talk', 'around'), (6404, 'right', [13, 19], 18, 9, 'talk', 'around'), (6350, 'right', [7.2, 8.6], 6, 3, 'talk', 'around'))
    # the stones of the ice: where its edge lay in 1600 and in 1856 (the marks stand in Gletsch, by the map)
    it('fu_eis1600', 6436, 'left', 10.5, face='road', rot=0, scale=1.25); it('fu_eis1856', 6512, 'left', 58, face='road', rot=20, scale=2.1); people(S, (6434, 'left', [7.5, 9], 3, 2, 'talk', 'away'))
    beside(S, 'fu_chapel', 6530, -26, 12, -.35); beside(S, 'fu_station', 6668, 30, 0, -3.05); [it('sv_zaun', q, 'left', 7.2, foot=False) for q in range(6500, 6562, 4)]; it('fu_wegweiser', 6496, 'left', 7); it('sv_fernrohr', 6426, 'left', 8.6, rot=180)
    S['bridges'] = S['bridges'] + [{'fromM': water.CROSS - 9, 'toM': water.CROSS + 9, 'style': 'haunch', 'joined': True}]
    # the race's gates stand clear of the picture: Gletsch's prize line keeps its metre, its arch is left out
    S['noGantryM'] = [6410]; S['boards'] = [{**b, 'atM': 6210} if b['title'] == 'Gletsch' else b for b in S['boards'] if b['title'] not in ('Rhonegletscher',)]
