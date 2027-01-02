"""The rider's body: MakeHuman's man (CC0, tools/people/mh_body.py) sat on the bike in the rig's rest pose. [riders and fans, 1 Jan 2027]
(owner: the avatar does "not look good at all"; a review of our own: limbs as smooth tubes, balloon shoulders, a neck pushed forward — the body was metaball blobs.)

    R = rider_body(J, HC=…, LB=…, NB=…, HEADC=…, head_up=…, shape=…)      J: tools/build_rider.py's joints (Blender axes: X the rider's right, Y forward, Z up)
    R.v        the corners in the pose          R.faces[piece]   quads of 'trunk' (with the arms and the neck), 'head', 'legR', 'legL'
    R.bones    [{bone: share}] per corner, for the app's bones (pelvis, chest, head, upperArm/forearm/hand L R, thigh/shin/foot L R)
    R.body     the Body, R.moves the moves that made the pose (for a second shape on the same corners: R.again(shape) → corners)

The legs end inside the shoes and the arms inside the gloves, which stay as they were.
"""
import numpy as np
from mh_body import Body, aim, blend, at, pinned, unit, PARTS

X = np.array([1., 0, 0])
# [second round] (owner's reference for the cyclists, 1 Jan 2027) every face a little stylised, so it reads from a saddle away: larger, more open eyes, fuller lips with the
# corners up, soft cheeks and jaw, a touch younger. MakeHuman's own detail targets (tools/people/mh/extract.py 'x-…').
STYLE = {'x-eye-big': .85, 'x-eye-open': .45, 'x-eye-nobag': .6, 'x-lips-full': .45, 'x-mouth-up': .55, 'x-smile': .18, 'x-cheek-full': .30, 'x-young': .40, 'x-jaw-soft': .25}
MAN = {'male-young': 1, 'male-max-avg': .30, 'male-avg-min': .30, **STYLE}          # a racing cyclist: lean, some muscle
WOMAN = {'female-young': .85, 'male-young': .15, 'female-max-avg': .30, 'female-avg-min': .40, **STYLE, 'x-lips-full': .85, 'x-eye-big': 1.1, 'x-eye-open': .6, 'x-jaw-soft': .75, 'x-oval': .5, 'x-young': .6, 'x-cheek-full': .45}      # (her face her own: a narrower jaw, larger eyes, fuller lips)      # (a racing cyclist too: leaner than MakeHuman's young woman)
# builds, on top of either: slim (less muscle, less weight), strong (more muscle, a little more weight)
BUILD = {'slim': {'{s}-min-avg': .45, '{s}-avg-min': .40}, 'strong': {'{s}-max-avg': .60, '{s}-avg-max': .12}}
def with_build(shape, sex, build):
    out = dict(shape)
    for k, x in BUILD[build].items(): k = k.format(s=sex); out[k] = out.get(k, 0) + x
    return out
# the app's bone for each part, as shares (the neck goes over from the chest to the head; the loins from the pelvis to the chest)
BONE = {'pelvis': {'pelvis': 1}, 'sp5': {'pelvis': .8, 'chest': .2}, 'sp4': {'pelvis': .4, 'chest': .6}, 'sp3': {'chest': 1}, 'sp2': {'chest': 1}, 'sp1': {'chest': 1},
        'neck1': {'chest': .8, 'head': .2}, 'neck2': {'chest': .5, 'head': .5}, 'neck3': {'chest': .15, 'head': .85}, 'head': {'head': 1}}
for s in 'LR': BONE.update({f'clav{s}': {'chest': 1}, f'shoulder{s}': {'chest': .55, f'upperArm{s}': .45}, f'upperArm{s}': {f'upperArm{s}': 1}, f'forearm{s}': {f'forearm{s}': 1}, f'hand{s}': {f'hand{s}': 1},
                            f'thigh{s}': {f'thigh{s}': 1}, f'shin{s}': {f'shin{s}': 1}, f'foot{s}': {f'foot{s}': 1}})


class Rider:
    pass


def spine_curve(a, b, bulge, n=40):
    """From a to b, arched back (up and behind the straight line) by `bulge` metres at its middle. → n points, and their distances along it."""
    a, b = np.asarray(a, float), np.asarray(b, float); d = b - a; up = unit(np.cross(X, d)); up = up if up[2] > 0 else -up; c = (a + b) / 2 + up * bulge * 2 - unit(d) * 0.02
    t = np.linspace(0, 1, n)[:, None]; P = (1 - t) ** 2 * a + 2 * t * (1 - t) * c + t * t * b; L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); return P, L


def moves_for(B, J, HC, LB, NB, HEADC, head_k, head_pitch, lengths, bulge=.035, head_shift=(0, 0)):
    """The move of every part from the standing body to the rider on the bike."""
    j = B.j; M = {}; V3 = lambda v: np.array([v[0], v[1], v[2]], float)
    HC, LB, NB, HEADC = V3(HC), V3(LB), V3(NB), V3(HEADC)
    # the spine: its joints laid along an arch from the hips to the neck's base, each bone aimed at the next
    rest = [j[k] for k in ('hipC', 's1', 's2', 's3', 's4', 'neck')]; rl = np.concatenate([[0], np.cumsum([np.linalg.norm(rest[i + 1] - rest[i]) for i in range(5)])])
    start = HC + np.array([0, -.012, .035])      # (MakeHuman's lowest spine joint stands a little over and behind the line between the hips)
    C, L = spine_curve(start, NB, bulge); to = [np.array([np.interp(x / rl[-1] * L[-1], L, C[:, i]) for i in range(3)]) for x in rl]
    for i, p in enumerate(('sp5', 'sp4', 'sp3', 'sp2', 'sp1')): M[p] = aim(rest[i], rest[i + 1], X, to[i], to[i + 1], X, wide=1.0)
    # the pelvis: turned less far forward than the loins (he sits on it), its hip joints on the rig's
    hips_r = (j['hipL'] + j['hipR']) / 2; tilt = unit(unit(to[1] - to[0]) * .55 + np.array([0, 0, 1.]) * .45); Mp = aim(rest[0], rest[1], X, to[0], to[0] + tilt, X, wide=1.0, long=1.0)
    M['pelvis'] = pinned(Mp, hips_r, (V3(J['HIPL']) + V3(J['HIPR'])) / 2); M['sp5'] = blend(M['pelvis'], M['sp5'], .6)
    # the legs: hip to knee to ankle as the rig has them, the knee's hinge across the bike
    for s in 'LR':
        hip, knee, ank = V3(J['HIP' + s]), V3(J['KNEE' + s]), V3(J['ANKLE' + s]); e = 1 if s == 'R' else -1
        M['thigh' + s] = aim(j['hip' + s], j['knee' + s], X, hip, knee, X, wide=lengths.get('thighWide', 1.0))
        M['shin' + s] = aim(j['knee' + s], j['ankle' + s], X, knee, ank, X, wide=1.0)
        M['foot' + s] = pinned(M['shin' + s], j['ankle' + s], ank)
        # the arms: shoulder to elbow to wrist; the elbow's hinge is the normal of the arm's own plane, before and after
        sh, el, wr = V3(J['SH' + s]), V3(J['ELB' + s]), V3(J['WR' + s]); n0 = np.cross(j['elb' + s] - j['sh' + s], j['wr' + s] - j['elb' + s]); n1 = np.cross(el - sh, wr - el)
        # (MakeHuman's arm is nearly straight: its plane is the one its slight bend makes, with the palm down; on the hoods the elbow points out and down)
        M['upperArm' + s] = aim(j['sh' + s], j['elb' + s], n0, sh, el, n1)
        M['forearm' + s] = aim(j['elb' + s], j['wr' + s], n0, el, wr, n1)
        M['hand' + s] = pinned(M['forearm' + s], j['wr' + s], wr)
        chest = M['sp1']; M['clav' + s] = pinned(chest, j['sh' + s], at(chest, j['sh' + s]) * .5 + sh * .5)
        M['shoulder' + s] = pinned(blend(chest, M['upperArm' + s], .5), j['sh' + s], sh)
    # the head: upright over the neck's end, pitched to look up the road, as large as the rig's; its middle at the rig's head
    mid_r = (j['skull'] + j['top']) / 2 + np.array([0, .018, .0]); up = np.array([0, np.sin(head_pitch), np.cos(head_pitch)])
    Mh = aim(j['skull'], j['top'], X, HEADC, HEADC + up, X, wide=head_k, long=head_k); M['head'] = pinned(Mh, mid_r, HEADC + np.array([0, np.cos(head_pitch), -np.sin(head_pitch)]) * head_shift[0] + up * head_shift[1])      # (head_shift: forward and up in the head's own frame, to sit it in the helmet)
    for p, t in (('neck1', .25), ('neck2', .5), ('neck3', .8)): M[p] = blend(M['sp1'], M['head'], t)
    a, b = at(M['sp1'], j['neck']), at(M['head'], j['skull'])
    for p, k, t in (('neck1', 'neck', 0.), ('neck2', 'n2', .4), ('neck3', 'n3', .75)): M[p] = pinned(M[p], j[k], a + (b - a) * t)
    return M


def rider_body(J, HC, LB, NB, HEADC, head_k=1.0, head_pitch=.30, shape=None, thigh=.445, shin=.435, face=None, head_shift=(0, 0)):
    B = Body(shape or MAN, face); j = B.j
    B.scale((thigh + shin) / (np.linalg.norm(j['hipR'] - j['kneeR']) + np.linalg.norm(j['kneeR'] - j['ankleR'])))
    R = Rider(); R.body = B; R.args = (J, HC, LB, NB, HEADC, head_k, head_pitch, {}, .035, head_shift); R.moves = moves_for(B, *R.args); P = B.posed(R.moves)
    # where two parts share a corner the skin has folded: eased there, most at the hips, the shoulders and the neck
    w = B.w; top = w.max(1); crease = np.clip((1 - top) * 2.2, 0, 1); idx = {p: i for i, p in enumerate(PARTS)}
    hipz = sum(w[:, idx[p]] for p in ('thighL', 'thighR')) * (w[:, idx['pelvis']] + w[:, idx['sp5']]); sho = sum(w[:, idx[p]] for p in ('shoulderL', 'shoulderR', 'clavL', 'clavR'))
    # (and the chest under a tight jersey: what MakeHuman's breast bones hold is pressed flatter, on either body)
    R.crease = np.clip(crease + 3 * hipz + .6 * sho, 0, 1); R.v = B.relax(P, R.crease, turns=10, keep=.5); R.press = np.clip(B.mark['breast'] * 1.6, 0, 1); R.v = B.relax(R.v, R.press, turns=26, keep=.55)
    # pieces: by the part a quad mostly belongs to
    own = w[B.quads].sum(1).argmax(1); name = np.array(PARTS)[own]; R.faces = {}
    R.faces['head'] = B.quads[name == 'head']
    for s in 'LR': R.faces['leg' + s] = B.quads[(name == 'thigh' + s) | (name == 'shin' + s)]
    R.faces['trunk'] = B.quads[~np.isin(name, ['head', 'thighL', 'thighR', 'shinL', 'shinR', 'footL', 'footR', 'handL', 'handR'])]
    R.faces['eyes'] = B.eyes; R.mark = B.mark; R.rest = B.v      # (the eyeballs; how much of a corner is the jaw's, the lips'; the corners standing, before the pose)
    R.faces['feet'] = B.quads[np.isin(name, ['footL', 'footR'])]; R.faces['hands'] = B.quads[np.isin(name, ['handL', 'handR'])]
    # the app's bones
    names = sorted({b for d in BONE.values() for b in d}); Wb = np.zeros((len(B.v), len(names)))
    for p, d in BONE.items():
        for b, x in d.items(): Wb[:, names.index(b)] += w[:, idx[p]] * x
    R.bone_names = names; R.bone_w = Wb
    def again(shape, face=None, narrow=1.0):
        """The corners of another body (a shape, one of the three faces, its shoulders × narrow) in the same pose, corner for corner."""
        B2 = Body(shape, face); B2.scale((thigh + shin) / (np.linalg.norm(B2.j['hipR'] - B2.j['kneeR']) + np.linalg.norm(B2.j['kneeR'] - B2.j['ankleR'])))
        J2 = dict(J)
        for sd in 'LR': J2['SH' + sd] = np.array(J['SH' + sd], float) * np.array([narrow, 1, 1])
        return B2.relax(B2.relax(B2.posed(moves_for(B2, J2, *R.args[1:])), R.crease, turns=10, keep=.5), R.press, turns=26, keep=.55)
    R.again = again
    return R
