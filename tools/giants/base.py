"""What holds for the whole ride: no freeway's leftovers, no map houses, a wood that keeps clear of what is to be seen."""


def apply(S, api):
    S['treeRows'] = []; S['homes'] = {'set': 'redwoodtown', 'seed': 7}; S['keepClear'] = True
    S['sky'] = {'shafts': 1, 'flare': 1}
    S['sound'] = {'note': 'hush; a varied thrush, needles under the tyres, the Eel over its stones', 'base': {'woods': .6, 'open': .1}}
