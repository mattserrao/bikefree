"""Which of the map's houses stay: the quay opened towards the fjord, the bend at km 3.4 cleared for the view; the scene names them in places.none and tools/drop_houses.py takes them out."""
import gzip, json, os, struct
from . import way

QUAY = ((62.101087, 7.20524), (62.101498, 7.20516), (62.101317, 7.206756), (62.10134, 7.206384), (62.101619, 7.206179), (62.101734, 7.206288), (62.102244, 7.205474), (62.102698, 7.204933), (62.102278, 7.205157), (62.101906, 7.206315), (62.101948, 7.206264), (62.101804, 7.206276), (62.101905, 7.205953), (62.102078, 7.205935), (62.102034, 7.206178), (62.101318, 7.207158), (62.10134, 7.206384))
BEND = [(62.092667, 7.226171), (62.092505, 7.226096), (62.092624, 7.225435), (62.092331, 7.225222), (62.092253, 7.224888), (62.092911, 7.224982), (62.092457, 7.223953), (62.092472, 7.221582), (62.092059, 7.223617), (62.09231, 7.224304), (62.092047, 7.224048), (62.093036, 7.225812), (62.092982, 7.225755)]
# beside the road at km 0.2–0.6, on the fjord's side: the low view over the bay
BAY = [(62.100755, 7.206881), (62.10067, 7.2069), (62.100592, 7.206677), (62.100479, 7.206569), (62.100391, 7.206463), (62.100321, 7.20632), (62.100071, 7.206196), (62.099932, 7.206043), (62.099894, 7.205722), (62.099789, 7.206155)]
LODGE = [(62.031013, 7.275462)]      # (its corner stood a metre from the road at Djupvatnet, the balcony over the rider)
NONE = [[la, lo, 4] for la, lo in (*QUAY, *BEND, *BAY, *LODGE)]


def standing():
    raw = gzip.decompress(open(os.path.join(way.ROOT, 'routes/scenes/dalsnibba-places.bin.gz'), 'rb').read()); n = struct.unpack('<I', raw[4:8])[0]; B = json.loads(raw[8:8 + n])['buildings']
    return [b for b in B if not any(abs(b[0] - la) * 111000 < r and abs(b[1] - lo) * 52000 < r for la, lo, r in NONE)]


def apply(S, api): S['places']['none'] = S['places']['none'] + NONE; S['places']['lanes'] = False
