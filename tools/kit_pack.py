"""A street kit made smaller for the web, any route's: pack(kit) → the same kit with its corners ("i") and places ("p") kept as steps from one number to the next ("j", "q"), which a server's zip likes far better.
js/world/toolbox/city/tokyo-street.js loadStreetKit reads both. [hanoi treatment, 23 Dec 2026; tools/paris/pack.py does the same to Paris's files where they lie]"""
import base64
import numpy as np
b64 = lambda a: base64.b64encode(a.tobytes()).decode()


def pack(kit):
    out = {**kit, 'assets': {}}
    for name, lods in kit['assets'].items():
        out['assets'][name] = []
        for L in lods:
            L = dict(L)
            if 'p' in L: L['q'] = b64(np.diff(np.frombuffer(base64.b64decode(L.pop('p')), np.int16).reshape(-1, 4)[:, :3].astype(np.int32), axis=0, prepend=0).astype(np.int16).T.copy())
            if 'i' in L: L['j'] = b64(np.diff(np.frombuffer(base64.b64decode(L.pop('i')), np.uint16).astype(np.int32), prepend=0).astype(np.uint16))
            if L.get('u') and not any(base64.b64decode(L['u'])): del L['u']
            out['assets'][name].append(L)
    return out
