"""Weisser Knott opposite the ice, Franzenshöhe with its old hotel, and the pass: hotels along the road, stalls, tables in the sun, flags; at the finish the eye goes back over every bend."""
from . import way
from .bends import sat
from .towns import kit, people


def apply(S, api):
    T = kit(S); P = S['place']; it = lambda a, m, sd, lat, **o: T.append({'asset': a, 'atM': m, 'side': sd, 'lat': lat, **o})
    pin = lambda a, m, right, rot=0., up=0., **o: P.append({'asset': a, 'lat': way.at(m, right)[0], 'lon': way.at(m, right)[1], 'pinned': True, 'overRoad': True, 'unlessBuilt': 0, 'rot': round(-way.head(m) + (90 if right > 0 else -90) + rot, 1), 'yAbs': round(way.h(m) - .1 + up, 2), 'clearM': 12, **o})
    # ---- Weisser Knott: a terrace over the drop
    P[:] = [p for p in P if not (p['asset'] in ('al_gasthof', 'al_stand', 'ic_maglie', 'al_flaggat', 'al_alphorn', 'ic_stele') and p.get('atM', way.metre(p['lat'], p['lon'])[0] if 'lat' in p else 0) > 14000) and not p['asset'].startswith(('ic_passhotel', 'ic_tibet', 'ic_franzen'))]
    [p.update(lateralM=7.6) for p in P if p['asset'] == 'al_madonna' and p.get('atM', 0) > 14400]
    S['paving'] = [q for q in S['paving'] if q['toM'] < 14000]
    pin('al_gasthof', 14572, -21, 0); [it('sv_tisch', 14530 + 5 * i, 'left', l, rot=30 * i) for i, l in enumerate((12, 15, 11.5, 14.5, 12))]; [it('sv_trog', m, 'left', 7.4) for m in (14524, 14532, 14540, 14548)]; it('sv_fernrohr', 14516, 'left', 14, rot=180); it('sv_wimpel', 14536, 'left', 18.5)
    people(S, (14538, 'left', [10, 15], 14, 7, 'talk', 'around'), (14514, 'left', [12, 14], 3, 2, 'talk', 'away'))
    S['roadKit']['bare'] = [[m, -15, 15] for m in (14470, 14492, 14514, 14536, 14558, 14580, 14600)]
    # the last old snow in the grass, thicker as the road climbs
    [it('sv_schnee', m, way.uphill(m), 8.6 + (m // 10) % 4, rot=m % 360, scale=round(.7 + .5 * (m - 16000) / 1200, 2), up=-.05) for m in (16060, 16230, 16340, 16470, 16590, 16660, 16760, 16850, 16930, 17010, 17080, 17160)]
    # ---- Franzenshöhe
    pin('ic_franzen', 17914, -18.5, 0, 0, clearM=14); [it('sv_tisch', 17868 + 5 * i, 'left', l, rot=25 * i) for i, l in enumerate((13, 16.5, 12.5, 16, 13))]; [it('sv_liege', 17940 + 3 * i, 'left', 13.5, rot=180 + 8 * i) for i in range(6)]; it('sv_schneefels1', 17968, 'left', 18); [sat(S, *way.at(17940 + 3 * i, -13.5), way.h(17940 + 3 * i), way.head(17940) - 90) for i in (0, 1, 3, 5)]
    [pin('al_flaggat' if False else 'gk_stange', m, -9.2) for m in (17860, 17884, 17920, 17950)]; it('sv_wimpel', 17872, 'left', 9.6); it('sv_wimpel', 17930, 'left', 9.6); it('sv_baecker', 17858, 'left', 11, rot=-10); people(S, (17884, 'left', [10.5, 15], 18, 9, 'talk', 'around'), (17934, 'left', [8, 10], 8, 6, 'cheer', 'road'))
    # ---- the pass
    for a, m, r, t in (('ic_passhotelc', 24072, 27, 0), ('ic_passhotel', 24108, 29, 4), ('ic_passhotelb', 24146, 28, -3), ('ic_passhotelc', 24178, 27, 2), ('ic_passhotelb', 24214, 28, 0)): pin(a, m, r, t, 0, clearM=16)
    pin('ic_tibet', 24226, 62, 0, way.beside(24226, 62) - 1.2)      # (over the pass, on its knoll)
    for m, a, r in ((24064, 'ic_maglie', 14.5), (24084, 'al_stand', 14.5), (24124, 'ic_maglie', 14.5), (24160, 'al_stand', 14.5), (24196, 'ic_maglie', 14.5)): pin(a, m, r, clearM=5)
    pin('al_alphorn', 24138, 13); pin('ic_stele', 24186, -9.4, clearM=4); it('sv_baecker', 24104, 'right', 13.4); it('sv_brunnen', 24176, 'right', 14)
    [it('sv_tisch', 24092 + 6 * i, 'right', 17.5 + (i % 2) * 2.4, rot=20 * i) for i in range(10)]; [it('sv_wimpel', m, 'right', 11.6, up=.6) for m in range(24066, 24226, 20)]; [it('sv_schneefels1', m, 'right', 44) for m in (24060, 24130, 24190)]
    [pin('al_flaggat', m, 12.4, clearM=1) for m in ()]
    people(S, (24078, 'right', [15, 19], 14, 8, 'talk', 'around'), (24116, 'right', [15, 20], 16, 10, 'talk', 'around'), (24152, 'right', [15, 20], 14, 8, 'mixed', 'road'), (24190, 'right', [15, 20], 14, 8, 'talk', 'around'), (24100, 'left', [7.4, 9], 8, 5, 'talk', 'away'), (24150, 'left', [7.4, 9], 8, 5, 'talk', 'away'))
    # the other side: the summer ski school's flags and skis in the snow, the first hut's tables, people on the snow
    [it('sv_wimpel', m, 'left', l, rot=r) for m, l, r in ((24072, 19, 12), (24098, 23, -8), (24150, 21, 6), (24206, 20, -14))]; [it('sv_stange', m, 'left', 15 + 2.2 * (k % 3)) for k, m in enumerate(range(24066, 24230, 9))]; [it('sv_schneefels2', m, 'left', l) for m, l in ((24086, 30), (24134, 34), (24190, 31))]; [it('sv_liege', 24112 + 3.2 * i, 'left', 17 + (i % 2), rot=170 + 9 * i) for i in range(8)]
    pin('gk_ski', 24128, -13); pin('gk_schneemann', 24168, -15, scale=1.4); people(S, (24112, 'left', [13, 20], 16, 9, 'talk', 'around'), (24176, 'left', [13, 21], 18, 10, 'mixed', 'road'))
    S['paving'] += [{'fromM': 24054, 'toM': way.END, 'reachM': 12, 'color': '#8f8b84', 'pattern': 'plain', 'mesh': False, 'town': False}]; S['paving'].sort(key=lambda q: q['fromM'])
    S['finishView'] = {**{k: v for k, v in S['finishView'].items() if k != 'viewDeg'}, 'coastM': 26, 'bearingDeg': 62, 'side': 'left', 'pushM': 26, 'liftM': 34, 'pitchDeg': -15, 'arcM': 8, 'arcUpM': 5}
