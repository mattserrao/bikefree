"""Early morning gold (the owner's choice, 23 Dec 2026): the sun low behind the rider's right shoulder, on the stacks' faces. The engine's own look is in js/engine/routes.js; this is the classic's, and the words."""
import finish


def apply(S, api):
    finish.FINISH['apostles'] = finish.F('eucalypt', 'morning', 84, elev=16, ground='#a2946c', sat=1.02)      # (this route's line of the table, for this run of the script: the table is shared)
    S['weather']['labels'] = {'clear': 'Early sun after a night of swell', 'clouds': 'A front coming in', 'rain': 'A Southern Ocean squall'}
    S['description'] = ('The Great Ocean Road where it runs out of land, early, with the sun behind you and a big swell still running. From the pub at Princetown over the hills behind the beach, then out along the top of the cliffs: '
                        'the Twelve Apostles gold in the surf, the gorge where the Loch Ard went down, a river mouth, dairy farms that slope to the sea, and into Port Campbell for a sprint above the bay.')
    W = api['way']; at = lambda m, r: W.at(m, r)
    finish.glances()['apostles'] = [dict(name=n, fromM=a, toM=b, lat=at(m, r)[0], lon=at(m, r)[1], topM=t, maxDeg=d, backM=4, wideDeg=5, easeM=80) for n, a, b, m, r, t, d in (('The Twelve Apostles', 6150, 6700, 7000, -260, 60, 24),)]
    S['sights'] = [dict(name=n, lat=at(m, r)[0], lon=at(m, r)[1], heightM=h, wideM=w, minDeg=7) for n, m, r, h, w in (('Gog and Magog', 5005, -190, 60, 170), ('The first Apostles', 6580, -200, 96, 420), ('The Twelve Apostles', 8100, -200, 110, 400))]
