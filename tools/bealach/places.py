"""Where people live: Kishorn along its loch, the house at Tornapress, the crofts and the white shore of Applecross; the boats, the pier, the inn. The houses are the Highland set (hl_…); the map's own blocks are out (none.json)."""
import json, os
from britain import walls
from . import way
NONE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'none.json')


def apply(S, api):
    END, FIN = api['END'], api['FIN']; T = walls.kit(S); it = lambda asset, m, sd, lat, **o: T.append({'asset': asset, 'atM': m, 'side': sd, 'lat': lat, **o}); at = lambda a, m, sd, o, **k: {'asset': a, 'atM': m, 'side': sd, 'offM': o, **k}
    for b in S.get('boards') or []: b['front'] = True; b['title'] = b['title'].replace('Tour of the Isles', 'Bealach na Bà')
    if os.path.exists(NONE): S['places'].update(none=json.load(open(NONE)), lanes=False)
    H = S['homes']; H['villages'] = []; H['yardFlat'] = 1.6
    H['place'] = [at('hl_croft', 72, 'right', 16), at('hl_terrace', 132, 'right', 17), at('hl_low', 196, 'right', 19), at('hl_croft', 262, 'right', 24), at('hl_byre', 316, 'right', 30), at('hl_lodge', 372, 'right', 22), at('hl_croft', 470, 'right', 20), at('hl_low', 566, 'right', 26), at('hl_croft', 690, 'right', 21), at('hl_blackhouse', 800, 'right', 25), at('hl_croft', 905, 'right', 23), at('hl_byre', 960, 'right', 30), at('hl_croft', 1130, 'right', 22), at('hl_boatshed', 150, 'left', 24), at('hl_low', 640, 'left', 22),
                  at('hl_inn', 1500, 'right', 24), at('hl_byre', 1452, 'right', 30), at('hl_boatshed', 2364, 'left', 15), at('hl_croft', 2470, 'right', 20), at('hl_low', 3420, 'right', 20), at('hl_croft', 3560, 'left', 24), at('hl_byre', 3610, 'left', 32), at('hl_blackhouse', 4470, 'right', 18), at('hl_byre', 15700, 'right', 20), at('hl_blackhouse', 16330, 'left', 20),
                  # the crofts of Applecross, then the shore
                  at('hl_croft', 17420, 'left', 20), at('hl_byre', 17470, 'left', 30), at('hl_low', 17660, 'right', 22), at('hl_croft', 17800, 'left', 19), at('hl_croft', 18060, 'right', 20), at('hl_byre', 18110, 'right', 29), at('hl_blackhouse', 18270, 'left', 20), at('hl_kirk', 18440, 'left', 24), at('hl_croft', 18690, 'left', 18), at('hl_low', 18770, 'right', 20), at('hl_croft', 18860, 'left', 20), at('hl_terrace', 18960, 'left', 17), at('hl_croft', 19040, 'left', 17),
                  at('hl_croft', 19330, 'left', 16), at('hl_low', 19372, 'left', 16), at('hl_shop', 19430, 'left', 15), at('hl_terrace', 19480, 'left', 14), at('hl_croft', 19528, 'left', 14), at('hl_terrace', 19570, 'left', 13.5), at('hl_low', 19612, 'left', 13.5), at('hl_inn', 19664, 'left', 14), at('hl_boatshed', 19520, 'right', 17)]
    # the road goes on along the shore past the finish
    S['roadStub'] = {'lengthM': 4}; S['paving'] = []
    # the shore: boats drawn up, creels, the pier
    for a, m, sd, l, r in (('be_boata', 108, 'left', 13, 70), ('be_creels', 164, 'left', 10, 0), ('be_boatb', 330, 'left', 20, 40), ('be_boatc', 345, 'left', 24, 65), ('be_creels', 600, 'left', 10, 0), ('be_boata', 2350, 'left', 11, 30), ('be_creels', 2392, 'left', 7.5, 0), ('be_peats', 806, 'right', 14, 0), ('be_peats', 4486, 'right', 9, 0), ('be_peats', 18262, 'left', 11, 0), ('be_creels', 19498, 'right', 8.5, 0), ('be_boatb', 19546, 'right', 12.5, 30), ('be_boata', 19558, 'right', 14, 55), ('be_boatc', 19590, 'right', 9.4, 10), ('be_creels', 19632, 'right', 7.0, 0)): it(a, m, sd, l, rot=r)
    it('br_phone', 19440, 'left', 7.2); it('br_postbox', 19452, 'left', 6.6); it('br_phone', 402, 'right', 7.4); it('be_seat', 19676, 'right', 7.0, face='away')
    # afloat (pinned to the sea: their keels lie under it)
    sea = lambda a, x, z, yaw, y=0: T.append({'asset': a, 'll': [round(float(v), 7) for v in way.latlon(x, z)], 'yaw': yaw, 'y': y, 'foot': False})
    for a, m, l, yaw in (('be_yacht', 160, -210, 30), ('be_creelboat', 420, -170, 100), ('be_yacht', 620, -150, 60), ('be_boata', 760, -110, 20), ('be_creelboat', 2560, -120, 200), ('be_yacht', 2700, -210, 40), ('be_yacht', 3050, -260, 70), ('be_boatc', 2440, -62, 130)): sea(a, *way.plan(m, l), yaw, {'be_yacht': -.42, 'be_creelboat': -.55}.get(a, -.14))
    px, pz = way.plan(19640, 13); T.append({'asset': 'be_pier', 'atM': 19640, 'side': 'right', 'lat': 13, 'face': 'away', 'y': 2.6, 'foot': False})
    for a, m, l, yaw in (('be_creelboat', 19652, 52, 60), ('be_yacht', 19600, 150, 20), ('be_yacht', 19560, 230, 35), ('be_creelboat', 19520, 120, 150), ('be_boatb', 19672, 60, 110), ('be_boata', 19626, 70, 80), ('be_yacht', 19690, 260, 10)): sea(a, *way.plan(m, l), yaw, {'be_yacht': -.42, 'be_creelboat': -.55}.get(a, -.14))
    # ---- the race: crowds at the start, on the pass and at the shore
    C = [c for c in S['raceDay']['crowd'] if c.get('name') != 'The hairpins']; S['raceDay']['crowd'] = C; C[-1].update(fromM=FIN - 90, toM=END - 2, perM=.8, rows=2); S['raceDay']['barriers'] = [{'fromM': 0, 'toM': 140}, {'fromM': 11190, 'toM': 11262}, {'fromM': FIN - 90, 'toM': END - 2}]
    for c in C:
        if c.get('name') == 'The summit': c.update(fromM=11190, toM=11262, perM=.5, rows=1)
    S['finishView'] = {**S['finishView'], 'coastM': 22, 'bearingDeg': 262, 'side': 'right', 'pushM': 6, 'liftM': 7, 'pitchDeg': 0, 'arcM': 8, 'arcUpM': 3}
    S['preview'] = {'positionM': 9150, 'camera': 'chase'}
