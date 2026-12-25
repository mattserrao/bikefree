"""The open land: how the mountains are cut, what is taken off the old scene."""


def apply(S, api):
    # the real shape of the ridges and valleys, but no ribs drawn on them: those were the combed plaster on every hillside
    S['relief'] = {'amount': 0, 'drama': .3, 'sharpen': .75, 'gullyM': 420, 'depth': .2, 'clearM': [45, 260]}
