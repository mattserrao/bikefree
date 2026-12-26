"""Writes what sails (and the train) as a kit of placed models, the form scene "rideBoats" reads."""
import json, os


def save(kinds):
    from amalfi import kit as AM
    root = AM.ROOT; A = {}
    for n, f in kinds.items():
        for l, tail in ((0, ''), (1, '-lod1'), (1, '-lod2')): A[n + tail] = AM.pack(f(l))
    p = os.path.join(root, 'models/haivan/sea.json'); json.dump({'format': json.load(open(os.path.join(root, 'models/falls/bush.json')))['format'], 'positionScale': AM.SCALE, 'note': 'Hải Vân Pass: fishing boats, the train by the sea (tools/haivan/street_kit.py)', 'assets': A}, open(p, 'w'), ensure_ascii=False, separators=(',', ':')); print(len(A) // 3, 'on the water', os.path.getsize(p) // 1024, 'KB')
