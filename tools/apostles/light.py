"""Early morning gold (the owner's choice, 23 Dec 2026): the sun low behind the rider's right shoulder, on the stacks' faces. The engine's own look is in js/engine/routes.js; this is the classic's, and the words."""
import finish


def apply(S, api):
    finish.FINISH['apostles'] = finish.F('eucalypt', 'morning', 84, elev=16, ground='#a2946c', sat=1.02)      # (this route's line of the table, for this run of the script: the table is shared)
    S['weather']['labels'] = {'clear': 'Early sun after a night of swell', 'clouds': 'A front coming in', 'rain': 'A Southern Ocean squall'}
    S['description'] = ('The Great Ocean Road where it runs out of land, early, with the sun behind you and a big swell still running. From the pub at Princetown over the hills behind the beach, then out along the top of the cliffs: '
                        'the Twelve Apostles gold in the surf, the gorge where the Loch Ard went down, a river mouth, dairy farms that slope to the sea, and into Port Campbell for a sprint above the bay.')
    W = api['way']; at = lambda m, r: W.at(m, r)
    finish.glances()['apostles'] = [dict(name=n, fromM=a, toM=b, lat=at(m, r)[0], lon=at(m, r)[1], topM=t, maxDeg=d, backM=4, wideDeg=5, easeM=80) for n, a, b, m, r, t, d in (
        ('The Twelve Apostles', 5120, 5520, 6350, -190, 40, 18), ('The Twelve Apostles', 6720, 7020, 7170, -160, 40, 34), ('The Twelve Apostles', 7590, 7900, 8240, -300, 40, 36), ('The Twelve Apostles', 8120, 8520, 8640, -420, 50, 42), ('Loch Ard Gorge', 9560, 9900, 10086, -734, 30, 40), ('Sherbrooke River', 10770, 10990, 11060, -200, 4, 36), ('Rutledge Creek', 12540, 12840, 12700, -760, 4, 44), ('Sentinel Rock', 15820, 16080, 16130, -84, 40, 9))]
    S['sights'] = [dict(name='The great stacks', lat=at(8702, -533)[0], lon=at(8702, -533)[1], heightM=130, wideM=300, minDeg=7), dict(name='The Twelve Apostles', lat=at(7480, -150)[0], lon=at(7480, -150)[1], heightM=66, wideM=600, minDeg=7), dict(name='The first Apostles', lat=at(6350, -170)[0], lon=at(6350, -170)[1], heightM=66, wideM=260, minDeg=7), dict(name='Loch Ard Gorge', lat=-38.6490, lon=143.0680, heightM=68, wideM=160, minDeg=3)]
