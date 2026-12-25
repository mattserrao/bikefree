"""Where the rider looks: the camera's turns to the falls, out and home; the still water; the finish on the dam. The sky itself: js/engine/routes.js "hetchhetchy"."""
from . import falls as FL


def apply(S, api):
    W = api['W']; at = lambda q: dict(zip(('lat', 'lon'), (round(v, 6) for v in q))); wap, tue = FL.WAPAMA, FL.TUEEULALA
    look = lambda name, a, b, q, top, **o: dict(name=name, fromM=a, toM=b, **at(q), topM=top, **{**dict(maxDeg=40, backM=4, clearM=80, wideDeg=4, easeM=80), **o})
    S['glances'] = [look('Both falls from the dam', 78, 118, FL.point(wap, -200), 450, maxDeg=30, clearM=0, easeM=34, backM=2), look('Tueeulala Falls', 2300, 2560, FL.point(tue, -170), 250, maxDeg=34), look('Wapama Falls', 2960, 3250, FL.point(wap, -120), 330, maxDeg=40), look('Wapama Falls, looking back', 3480, 3560, FL.point(wap, -120), 330, maxDeg=60, easeM=60),
                    look('Kolana Rock', 5700, 5980, (37.9522, -119.7599), 600, maxDeg=50), look('The bear and her cubs', 6560, 6615, W.at(6640, -11), 1, maxDeg=26, backM=1, clearM=0, easeM=36), look('Deer in the cove', 21660, 21720, W.at(21752, 11), 1, maxDeg=22, backM=1, clearM=0, easeM=36), look('The falls over the water', 24220, 24560, FL.point(wap, -140), 420, maxDeg=36), look('The falls, larger', 25420, 25800, FL.point(wap, -140), 420, maxDeg=36)]
    S['sights'] = [{'name': 'Wapama Falls', **at(FL.point(wap, -161)), 'topM': 1640, 'footM': 1195, 'wideM': 60, 'minDeg': 4}, {'name': 'Tueeulala Falls', **at(FL.point(tue, -172)), 'topM': 1556, 'footM': 1300, 'wideM': 40, 'minDeg': 4}, {'name': 'Kolana Rock', 'lat': 37.9525, 'lon': -119.7594, 'topM': 1800, 'wideM': 500}]
    S['stillLake'] = {'lat': 37.950, 'lon': -119.775, 'fromM': 0, 'toM': 200, 'easeM': 50, 'ripple': 1.6, 'strong': .7, 'whole': True}
    S['finishView'] = {'coastM': 24, 'brakeMps2': 2.8, 'lane': .3, 'turnDeg': 28, 'side': 'right', 'swingS': 6, 'holdS': 4, 'arcM': 8, 'arcUpM': 4, 'liftM': 5, 'summaryDelayS': 30, 'pushM': 14, 'pitchDeg': 1, 'viewDeg': 54, 'bearingDeg': 42}
