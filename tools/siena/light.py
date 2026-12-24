"""An early summer morning: the words, the phones' light and the far land. The engine's own look is in js/engine/routes.js."""


def apply(S, api):
    S['farLand'] = {'file': 'routes/scenes/siena-far.json', 'nearM': 8200, 'holeM': 5200, 'visibilityM': 60000}
    S['weather']['labels'] = {'clear': 'White dust and ripe wheat', 'clouds': 'Clouds from the west', 'rain': 'After the rain'}
    S['palette'].update(grass='#96934f', meadow='#c3a75c', farmland='#c0a052', hay='#cfb164', forest='#5c6238', canopy='#4e5733', sand='#e0cda6', soil='#b8a586')
    S['treeTileM'] = 1280; S['buildings'] = {**S['buildings'], 'chunkM': 3000}
    for z in S['road']['zones']:      # (the phones' road takes its warmth from here; the engine's own is ground.gravel in routes.js)
        if z['surface'] == 'sterrato': z.update(tone=1.18, warm=.95)
    for b in S['boards']: b['front'] = True
