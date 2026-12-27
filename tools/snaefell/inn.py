"""Kate's Cottage and the inn at Creg-ny-Baa on an evening of old motorbikes: rows of them in the yard and along the verge, lamps on strings, tables, a few still riding in."""
import random
from britain import walls
from . import way


def apply(S, api):
    T = walls.kit(S); R = random.Random(4); it = lambda asset, m, sd, lat, **o: T.append({'asset': asset, 'atM': m, 'side': sd, 'lat': lat, **o}); M = ('sn_motoa', 'sn_motob', 'sn_motoc', 'sn_motod')
    it('sn_cat', 16330, 'right', 5.4, up=1.32, rot=20)      # on the wall across from Kate's Cottage
    # one after another along the verge before the inn, their lamps on, then whole rows
    for k in range(20): it(M[(k * 3) % 4], 16905 + k * 4.6, 'left' if k % 2 else 'right', 7.4 if k % 2 else 7.7, face='along', rot=180 + R.randrange(-12, 12)) if k * 4.6 + 16905 < 16998 else None
    for m, sd, l, rt in ((17182, 'right', 13, 0), (17192, 'right', 17.5, 4), (17204, 'right', 13.2, -3), (17214, 'right', 17.8, 0), (17228, 'right', 13, 5), (17196, 'left', 16, 0), (17207, 'left', 16.4, 3)): it('sn_motorow', m, sd, l, rot=rt)
    it('sn_sidecar', 17171, 'right', 11, rot=30); it('sn_sidecar', 17242, 'right', 12, rot=-25); it('sn_innsign', 17150, 'left', 8.6, face='along', rot=180 - 24)
    for m, sd, l, rt in ((17186, 'right', 10.2, 0), (17195.6, 'right', 10.2, 0), (17205.2, 'right', 10.2, 0), (17214.8, 'right', 10.2, 0), (17224.4, 'right', 10.2, 0), (17190, 'right', 21, 0), (17199.6, 'right', 21, 0), (17209.2, 'right', 21, 0), (17218.8, 'right', 21, 0), (17192, 'left', 12.6, 0), (17201.6, 'left', 12.6, 0), (17211.2, 'left', 12.6, 0)): it('sn_bulbs', m, sd, l, rot=rt)
    for m, sd, l in ((17199, 'left', 10.4), (17205, 'left', 10.6), (17212, 'left', 10.2), (17198, 'right', 24), (17206, 'right', 24.5), (17215, 'right', 24), (17223, 'right', 23.6)): it('sn_table', m, sd, l, rot=R.randrange(-20, 20))
