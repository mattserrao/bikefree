"""Late sun into sunset (the owner's choice, 28 Dec 2026): gold along the cliffs from behind the rider's left shoulder, then round and down into the sea at Port Campbell. The engine's own look is in js/engine/routes.js; this is the classic's, and the words."""
import finish


def apply(S, api):
    finish.FINISH['apostles'] = finish.F('eucalypt', 'late', 200, elev=14, ground='#a2946c', sat=1.02)      # (this route's line of the table, for this run of the script: the table is shared)
    S['weather']['labels'] = {'clear': 'Late sun into sunset', 'clouds': 'A front coming in', 'rain': 'A Southern Ocean squall'}
    S['description'] = ('The Great Ocean Road where it runs out of land, late in the day, with the cliffs and the surf brought right up to the road. From the pub at Princetown between the marsh and the dunes, then along the edge: forty stacks of golden limestone standing taller than life in the swell, '
                        'one that comes down as you ride past, the gorge where the Loch Ard went down, whales under the cliff, dairy farms above the sea, and into Port Campbell as the sun goes under.')
    W = api['way']; at = lambda m, r: W.at(m, r)
    S['sights'] = [dict(name=n, lat=at(m, r)[0], lon=at(m, r)[1], heightM=h, wideM=w, minDeg=7) for n, m, r, h, w in (('Gog and Magog', 5005, -190, 60, 170), ('The first Apostles', 6580, -200, 96, 420), ('The Twelve Apostles', 8100, -200, 110, 400))]
