"""Hardly anyone: mountain bikers at three of the viewpoints, a few people where there is a village, condors below the wheels."""
from . import way
from .places import DECKS


def apply(S, api):
    ride = {'shorts': .8, 'packs': .4, 'caps': .1, 'kids': 0}; deck = lambda m, n, pose, face='away': {'atM': m, 'side': 'right', 'lat': [4.6, 6.6], 'alongM': 3.8, 'count': n, 'pose': pose, 'face': face, 'roadYM': .05, 'kids': 0, 'look': ride}
    S['roadsidePeople'] = [deck(DECKS[0], 5, 'photo'), deck(DECKS[2], 5, 'talk', 'around'), deck(DECKS[5], 6, 'photo'), deck(DECKS[3], 2, 'mixed'), {'atM': 2871, 'side': 'left', 'lat': [4.7, 5.7], 'alongM': 3.5, 'count': 4, 'pose': 'talk', 'face': 'around', 'kids': .3}]
    over = lambda m, l: list(way.at(m, l))
    S['life']['movers'] = [{'kind': 'gliders', 'kit': 'mv_condor', 'label': 'condors below the road', 'center': over(m, l), 'altAbs': round(way.ele(m) + h), 'count': n, 'alt': [-5, 9], 'r': [20, 36], 'spread': 16, 'speed': 9, 'bob': 3, 'bank': .3, 'scale': 1.9, 'when': 'day'} for m, l, h, n in ((9080, 95, -12, 2), (12560, 80, -10, 2), (18420, 85, -10, 2), (25150, 85, -8, 3))]
    S['company'] = 3
