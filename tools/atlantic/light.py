"""A gale going through, the sun breaking under the cloud on the great bridge (the owner's choice, 23 Dec 2026). The engine's own light is in js/engine/routes.js; this is the classic's, and the words."""
import finish


def apply(S, api):
    finish.FINISH['atlantic'] = finish.F('fjord', 'late', 246, elev=14, snow=.5, sat=1.0)      # (this route's line of the table, for this run of the script: the table is shared)
    S['weather']['labels'] = {'clear': 'A gale, then the sun', 'clouds': 'Low cloud off the sea', 'rain': 'Full storm'}
    S['description'] = ('Out to where the land breaks up, with a gale going through. From the boathouses and beaches of Hustadvika past farms, long inlets and a bare ridge of heather, the land gets lower and wetter until there is only the road, '
                        'hopping from skerry to skerry with the seas breaking beside it. Then the sun comes in under the cloud, and the great bent bridge, Storseisundet, throws you up at the sky and drops you round a corner to Averøy.')
