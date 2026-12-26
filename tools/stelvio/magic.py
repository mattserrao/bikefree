"""The two great moments (the owner's choice, 25 Dec 2026): ice breaks off under the Ortler's cap as the road comes up from Trafoi, and at Franzenshöhe the fans light coloured smoke bend by bend, up the whole wall."""
import math
from . import ortler, way


def apply(S, api):
    la, lo, _ = ortler.PEAK; at = lambda x, y: [round(la + y / way.K, 6), round(lo + x / way.KX, 6)]
    S['cloudFall'] = [{'path': [at(*p) for p in ((-255, 560), (-250, 690), (-235, 860), (-228, 1080), (-250, 1330), (-290, 1600), (-330, 1900), (-350, 2150))], 'widthM': [260, 760], 'count': 480, 'sizeM': [70, 210], 'mps': 26, 'deepM': 140, 'liftM': 70, 'amount': .92, 'seed': 77,
                       'keys': [[11290, 0], [11330, 1], [11690, 1], [11900, 0]], 'front': [[11300, 0], [11620, 1]]}]
    # torches all along the upper legs, lit from the lowest leg up while the rider comes toward them: the smoke draws the whole zigzag; rose at its foot, gold at the top
    cols = ['#ff5fa2', '#ff6a84', '#ff7d5e', '#ff9a48', '#ffbc48', '#ffd75c']; A, B, out = 19260, 23960, []
    for m in range(A, B, 13):
        u = (m - A) / (B - A); near = min(1, (m - 18700) / 1800); out.append({'atM': m, 'right': 6.5 if way.uphill(m) == 'left' else -6.5, 'color': cols[min(5, int(u * 6))], 'highM': round(8 + 5 * near), 'wideM': round(13 + 7 * near), 'puffs': 9, 'onM': [round(18160 + 170 * u), 18780], 'farM': 3200})
    S['fanSmoke'] = out
    # what the hill swallows or leaves hanging (tools/polish/place_check.py), taken out
    gone = {'al_stadel': (2780, 3500), 'gk_heu': (4950,), 'gk_crag': (11010, 12770, 13560), 'gk_cragb': (5320, 8890), 'al_marmot': (16480,), 'gk_steinbock': (13280,)}
    S['place'] = [p for p in S['place'] if not any(abs((way.metre(p['lat'], p['lon'])[0] if 'lat' in p and 'lon' in p else p['atM']) - m) < 25 for m in gone.get(p['asset'], ()))]
    S['description'] = S['description'].replace('Out of Prato beside the stream', 'Out of Prato at first light, beside the stream').replace('with June’s last snow cut through at the top. A clear early-summer morning, 2,757 metres.', 'deep in snow, and then you ride it. The last thing you see from the pass is every bend you came up by. 2,757 metres.')
