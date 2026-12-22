#!/usr/bin/env python3
"""[new regions 2, 22 Dec 2026] draft"""
from newfive_scenes import *
from newfive_scenes import from_template, region, crowd, boards, climbs, zones
def hunza():
    S, END, FIN, R = from_template('hunza', 'aoraki', 'Hunza', 'Hunza, Pakistan', '', 33001, []); return S
def songkul():
    S, END, FIN, R = from_template('songkul', 'transfagarasan', 'Song-Kul', 'Naryn, Kyrgyzstan', '', 33002, []); return S
SCENES = {'hunza': hunza, 'songkul': songkul}
if __name__ == '__main__': IT.main(SCENES)
