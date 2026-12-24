"""October gold over a misty lake (the owner's choice, 24 Dec 2026). The engine's own look is in js/engine/routes.js; this is the classic's, which phones use, and the words."""


def apply(S, api):
    S['farLand'] = {'file': 'routes/scenes/ghisallo-far.json', 'nearM': 8200, 'holeM': 5200, 'visibilityM': 60000}; S['water'] = {**S['water'], 'lakeReachM': 9500}
    S['snowLineM'] = 2150
    S['weather']['labels'] = {'clear': 'October gold, mist on the lake', 'clouds': 'Cloud on the Grigne', 'rain': 'Autumn rain'}
