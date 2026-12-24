"""The high moor from km 31: frailejones in crowds and alone, young and old, down to the road's edge; tussock from the engine (paramo-grass.js); no trees, no ferns, no green shrubs."""
from .forest import loose
OLD, MID, YOUNG = 'frailejon2', 'frailejon0', 'frailejon1'


def apply(S, api):
    END = api['END']; V = S['vegetation']; Z = V['zones']
    S['treeRows'] += [loose(31050, 32100, 6.4, 20, 17, (MID, YOUNG), .2), loose(32100, 33700, 5.8, 15, 7.5, (MID, YOUNG, OLD), .15), loose(32100, 33700, 15, 60, 6.5, (MID, OLD, YOUNG), .1),
                      loose(33700, 35250, 6.0, 20, 9, (MID, YOUNG), .25), loose(33700, 35250, 20, 80, 8, (OLD, MID, MID), .15), loose(35250, 36200, 6.5, 50, 9, (YOUNG, MID), .3),
                      loose(36200, 37100, 5.6, 14, 6, (OLD, MID, YOUNG), .1), loose(36200, 37100, 14, 70, 5.5, (OLD, MID, OLD), .1),      # the old ones' crowd, below the Ruiz
                      loose(37100, 38700, 6.2, 22, 9.5, (MID, YOUNG), .3), loose(37100, 38700, 22, 85, 9, (MID, OLD), .2), loose(38700, END - 330, 8, 50, 16, (MID, YOUNG), .3), loose(END - 110, END, 13, 45, 6, (OLD, MID, YOUNG), .15)]
    Z['alpine'] = {'frailejon': 1}; Z['krummholz'] = {'frailejon': 1} if 'krummholz' in Z else Z.get('krummholz'); Z['roles'] = {**Z['roles'], 'krummholz': ['cojin', 'frailejon1'], 'chute': ['cojin', 'pajonal'], 'openPlant': ['cojin', 'pajonal']}
    if Z.get('krummholz') is None: Z.pop('krummholz', None)
