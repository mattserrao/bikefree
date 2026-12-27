"""La Vega on its market morning: cider, apples and bread on the pavements, tables, the man who pours; walls and orchards at its end."""
from .base import adder, people


def apply(S, api):
    it = adder(S); L = 5.6
    for m, sd, a in ((120, 'right', 'an_puestu0'), (126, 'right', 'an_puestu1'), (132, 'right', 'an_puestu2'), (238, 'left', 'an_puestu1'), (244, 'left', 'an_puestu0'), (356, 'right', 'an_puestu2'), (362, 'right', 'an_puestu1'), (428, 'left', 'an_puestu0')): it(a, m, sd, L + .3, foot=False)
    it('an_escanciador', 140, 'right', L + .2, foot=False)
    for m, sd in ((146, 'right'), (150, 'right'), (250, 'left'), (254, 'left'), (300, 'right'), (370, 'right'), (434, 'left')): it('sv_tisch', m, sd, L + .4, rot=m % 90, foot=False)
    for m, sd in ((60, 'left'), (90, 'right'), (180, 'left'), (205, 'right'), (276, 'left'), (320, 'left'), (398, 'right'), (452, 'left'), (462, 'right')): it('sv_trog', m, sd, L - .4, rot=90, foot=False)
    people(S, (128, 'right', [4.6, 6.4], 22, 12, 'talk', 'around'), (243, 'left', [4.6, 6.4], 20, 11, 'talk', 'around'), (360, 'right', [4.6, 6.4], 20, 9, 'mixed', 'around'), (430, 'left', [4.6, 6.4], 16, 7, 'mixed', 'road'), (300, 'left', [4.6, 6.2], 30, 8, 'cheer', 'road'))
