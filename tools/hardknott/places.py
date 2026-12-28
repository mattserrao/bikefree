"""Where people live: slate Ambleside, Clappersgate, Skelwith Bridge, Little Langdale, the farms on the way (Fell Foot, Cockley Beck, Brotherilkeld, Wha House), the inns, Boot. The houses are the Lakeland set (lk_…); the map's own slabs are out (none.json)."""
import json, os
from britain import walls
from . import way


def apply(S, api):
    for b in S.get('boards') or []: b['front'] = True; b['title'] = b['title'].replace('Lakeland Monster', 'Hardknott')
    S['roadStub'] = {'lengthM': 4}; S['paving'] = [];      # (the lane goes on down Eskdale past the finish)
    C = S['raceDay']['crowd'][-1]; C.update(fromM=24040, perM=.6, rows=2); S['raceDay']['barriers'][-1]['fromM'] = 24040
    H = S['homes']; H['slate'] = True; T = walls.kit(S); it = lambda asset, m, sd, lat, **o: T.append({'asset': asset, 'atM': m, 'side': sd, 'lat': lat, **o}); at = lambda a, m, sd, o, **k: {'asset': a, 'atM': m, 'side': sd, 'offM': o, **k}
    S['places'].update(none=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'none.json'))), lanes=False)
    row = ['lk_slate', 'lk_terrace', 'lk_white', 'lk_shop', 'lk_slate', 'lk_cottage']; out = ['lk_cottage', 'lk_white', 'lk_slate']
    H['villages'] = [{'fromM': 24, 'toM': 330, 'setbackM': 4, 'houses': row, 'sheds': 0, 'yards': 0}, {'fromM': 330, 'toM': 520, 'setbackM': 8, 'houses': out}, {'fromM': 1470, 'toM': 1630, 'setbackM': 6, 'houses': out}, {'fromM': 4240, 'toM': 4410, 'setbackM': 6, 'houses': ['lk_slate', 'lk_white']}, {'fromM': 7540, 'toM': 7890, 'setbackM': 6, 'houses': out}, {'fromM': 23800, 'toM': 24110, 'setbackM': 7, 'houses': row}]
    H['place'] = [at('lk_church', 455, 'left', 26), at('lk_inn', 7945, 'right', 15), at('lk_farm', 9866, 'left', 15), at('lk_bankbarn', 9900, 'left', 21), at('lk_farm', 15868, 'left', 17), at('lk_bankbarn', 15905, 'left', 25), at('lk_farm', 20445, 'right', 60), at('lk_bankbarn', 20472, 'right', 74), at('lk_farm', 21660, 'left', 40), at('lk_bankbarn', 21700, 'left', 52),
                  at('lk_inn', 22640, 'left', 10), at('lk_farm', 7085, 'right', 17), at('lk_bankbarn', 7115, 'right', 20), at('lk_cottage', 2915, 'right', 20), at('lk_white', 3700, 'right', 24), at('lk_cottage', 5290, 'right', 22), at('lk_slate', 6985, 'left', 18), at('lk_cottage', 8310, 'right', 18), at('lk_cottage', 21120, 'right', 20), at('lk_church', 23380, 'right', 22), at('lk_cottage', 23000, 'left', 22)]
    # stone barns by themselves in the fields, as they stand all over the dales
    for m, sd, l in ((2700, 'left', 24), (5470, 'right', 34), (8560, 'left', 40), (9240, 'left', 60), (15560, 'right', 30), (20860, 'right', 44), (21900, 'left', 38), (22420, 'left', 52), (23180, 'right', 30)): it('br_barn', m, sd, l, up=-.2)
    it('br_phone', 7705, 'right', 5.0); it('br_postbox', 7716, 'right', 4.8); it('br_phone', 24020, 'left', 5.4); it('br_postbox', 236, 'right', 5.6)
    it('br_phone', 14905, 'left', 7.4, rot=-14)      # the one nobody can explain: a phone box up to its waist in bracken, miles from any house
    it('br_threestone', 12296, 'right', 5.2); it('br_packhorse', 15734, 'right', 11.4, face='along', up=.7)
