"""[patios treatment, 23 Dec 2026] The hour: early on a Sunday, clear, the sun behind the eastern hills' shoulder; a little haze lies on the plain and nowhere else. The sky is js/engine/routes.js "patios"; here is what phones draw."""


def apply(S, api):
    END = api['END']; L = S['lighting']; L['fine'] = {'spanM': 170, 'aheadM': 45, 'zones': [[0, 760], [4985, END]]}
    S['effects']['grade'] = {'saturation': .98, 'contrast': .07, 'warm': .18, 'lift': .02, 'sun': 1.12, 'sky': .96}
    S['streetFurniture'] = False; S.pop('poles', None); S['verge'].update(poles=[], posts=[])
    S['poles'] = {'side': 'left', 'spacingM': 44, 'lateralM': 6.8, 'fromM': 3470, 'toM': 4960}
