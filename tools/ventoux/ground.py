"""The road's own colours: warm and worn below, pale and cool on the white mountain."""


def apply(S, api):
    ESTEVE, REYNARD, END = api['ESTEVE'], api['REYNARD'], api['END']
    for z in S['road']['zones']:
        if z['fromM'] >= REYNARD + 400: z.update(tone=1.62, warm=.04)
        elif z['toM'] <= REYNARD - 100 and z['fromM'] >= ESTEVE: z.update(tone=1.3, warm=.12)
