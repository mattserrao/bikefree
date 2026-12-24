"""The day (the owner's choice, 24 Dec 2026): mist on the Scheldt, a clear windy day on the hills, low gold over the Markt. The engine's own look is in js/engine/routes.js; this is the classic's, and the words."""


def apply(S, api):
    S['weather']['labels'] = {'clear': 'From river mist to evening gold', 'clouds': 'Low northern sky', 'rain': 'Mud on the stones'}
    S['weather']['mist'] = {'fromM': -2600, 'rampM': 3000, 'toM': 6400, 'fadeM': 3600, 'amount': .62}
    S['description'] = ('The Tour of Flanders’ hills on the Sunday of the race. Out of Oudenaarde in the river mist, along the Scheldt between poplars and pollard willows; then the Oude Kwaremont’s long cobbles through its white village, '
                        'the Paterberg’s wall under the mill, and the Koppenberg, a lane sunk so deep between its banks that the whole of Flanders seems to be leaning over it. The Taaienberg’s setts, brick villages, and home in low gold light to a finish under the town hall.')
