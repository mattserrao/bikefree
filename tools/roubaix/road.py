"""The road under the wheels: five sectors of old stones, patched asphalt between them, the boulevard, the concrete of the track; kerbs and pavements in the towns."""
from .plan import CANAL_M, CH, END, IN, SECT, C
STONE = {'haveluy': .78, 'arenberg': .92, 'mons': 1.02, 'arbre': 1.10, 'hem': 1.16}


def apply(S, api):
    m = api['m']; Z = [{'fromM': 0, 'toM': api['END'], 'surface': 'worn', 'tone': 1.15, 'warm': .05, 'edges': False, 'centre': 0}]
    for a, b in ((C[4], SECT['haveluy'][0]), (SECT['haveluy'][1], SECT['arenberg'][0]), (SECT['arenberg'][1], SECT['mons'][0]), (SECT['mons'][1], CH['village'][0] + 230), (CH['village'][1] - 160, SECT['arbre'][0]), (SECT['arbre'][1], SECT['hem'][0]), (SECT['hem'][1], C[22] + 380)): Z.append({'fromM': m(a), 'toM': m(b), 'surface': 'worn', 'tone': 1.15, 'warm': .05, 'edges': False, 'centre': .7})      # (countryside: the middle line only)
    for k, (a, b) in SECT.items(): Z.append({'fromM': m(a), 'toM': m(b), 'surface': 'cobble', 'tone': STONE[k], 'warm': .1, 'edges': False, 'centre': 0, 'pavedM': 5.2})
    S['road'] = {'markings': 'fr', 'surface': 'worn', 'one': 1, 'summer': 1, 'sett': [.21, .15], 'settRough': .62, 'pave': 1, 'middle': True, 'wear': 1.0, 'damp': [[0, .42], [m(SECT['haveluy'][0]), .62], [m(CH['forest'][0]), .78], [m(CH['forest'][1]), .72], [m(C[8]), .6], [m(C[10]), .5], [m(CH['village'][1]), .2], [m(CH['gold'][0]), .02], [api['END'], 0]], 'zones': Z}
    S['bridges'] = [{'fromM': m(CANAL_M - 14.5), 'toM': m(CANAL_M + 14.5), 'name': 'Canal de Roubaix', 'style': 'placed', 'halfM': 5}]
    flat = lambda a, b, l=3.5, r=3.5, wl=3.2, wr=3.2, by='none': {'fromM': m(a), 'toM': m(b), 'left': l, 'right': r, 'walkL': wl, 'walkR': wr, 'beyond': by}
    S['avenue'] = {'one': 1, 'summer': 1, 'smooth': 1, 'openEnd': 1, 'asphalt': '#86827c', 'walk': '#9b9184', 'kerb': '#b9b2a4', 'stone': '#9b9184', 'junctions': [], 'crossings': [], 'streets': [], 'stretches': [flat(8.2, C[4] - 40), flat(CH['village'][0] + 230, CH['village'][1] - 160), flat(CANAL_M + 60, C[24] - 60), flat(C[24] - 60, IN - 66, 5.4, 5.4, 4.6, 4.6)]}
