"""tmp"""
KEEP = ('es_cibeles', 'es_palacio', 'es_neptuno', 'es_puerta', 'es_metropolis', 'es_telefonica', 'es_capitol', 'es_prado', 'es_atocha', 'es_colon', 'es_bandera', 'es_biblioteca')
def apply(S, api):
    S['place'][:] = [q for q in S['place'] if q['asset'] in KEEP]
