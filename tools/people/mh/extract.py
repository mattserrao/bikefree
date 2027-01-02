"""Takes what the riders and fans need from MakeHuman's data into tools/people/mh/body.npz. [riders and fans, 1 Jan 2027]

    git clone --depth 1 --filter=blob:none --sparse https://github.com/makehumancommunity/makehuman && git -C makehuman sparse-checkout set makehuman/data/3dobjs makehuman/data/rigs makehuman/data/targets/macrodetails
    python3 tools/people/mh/extract.py <that folder>/makehuman/data

MakeHuman's base mesh, targets and rig are CC0 (its LICENSE.ASSETS.md: "explicitly released as CC0 in september 2020"). Kept: the base mesh's corners and the body's and the eyes'
quads, six people (man, woman; young, child, old: the mean of MakeHuman's three each) and eight builds (more or less muscle, more or less weight), the skeleton's joints (each the middle of some corners) and the skin weights, gathered into the 20 parts that
tools/people/mh_body.py moves. Units as MakeHuman's: decimetres, y up, z forward, +x the figure's left."""
import json, sys, os, numpy as np
MH = sys.argv[1]; HERE = os.path.dirname(os.path.abspath(__file__))
V, F, G, g = [], [], [], None
for l in open(f'{MH}/3dobjs/base.obj'):
    if l.startswith('v '): V.append([float(x) for x in l.split()[1:4]])
    elif l.startswith('g '): g = l.split()[1]
    elif l.startswith('f '): F.append([int(t.split('/')[0]) - 1 for t in l.split()[1:]]); G.append(g)
V = np.array(V, np.float32); out = {'v': V, 'body': np.array([f for f, g in zip(F, G) if g == 'body'], np.int32), 'eyes': np.array([f for f, g in zip(F, G) if g in ('helper-l-eye', 'helper-r-eye')], np.int32)}
def target(name):
    I, D = [], []
    for l in open(f'{MH}/targets/macrodetails/{name}.target'):
        if l.startswith('#') or not l.strip(): continue
        p = l.split(); I.append(int(p[0])); D.append([float(x) for x in p[1:4]])
    return np.array(I, np.int32), np.array(D, np.float32).reshape(-1, 3)
# who: MakeHuman keeps a sex and an age as three targets (african, asian, caucasian): their mean here, one each. (Its "universal … averagemuscle-averageweight" targets are empty.)
for s in ('male', 'female'):
    for a in ('young', 'child', 'old'):
        d = np.zeros_like(V)
        for e in ('african', 'asian', 'caucasian'): i, x = target(f'{e}-{s}-{a}'); d[i] += x / 3
        i = np.nonzero(np.abs(d).max(1) > 1e-5)[0].astype(np.int32); out[f't_{s}-{a}_i'] = i; out[f't_{s}-{a}_d'] = d[i].astype(np.float16)
    # faces: what each of MakeHuman's three young ones has that their mean has not (tools/people/mh_body.py keeps it to the head)
    for n, e in enumerate(('african', 'asian', 'caucasian')):
        d = np.zeros_like(V); i, x = target(f'{e}-{s}-young'); d[i] += x; d -= np.zeros_like(V) if False else 0
        m = np.zeros_like(V)
        for e2 in ('african', 'asian', 'caucasian'): i2, x2 = target(f'{e2}-{s}-young'); m[i2] += x2 / 3
        d -= m; out[f'f_{s}-{n + 1}'] = d.astype(np.float16)
    # build: more or less muscle, more or less weight, on the young ones
    for m in ('maxmuscle-averageweight', 'minmuscle-averageweight', 'averagemuscle-minweight', 'averagemuscle-maxweight'):
        i, x = target(f'universal-{s}-young-{m}'); k = m.replace('muscle', '').replace('weight', '').replace('average', 'avg'); out[f't_{s}-{k}_i'] = i; out[f't_{s}-{k}_d'] = x.astype(np.float16)
# [second round] the face made friendlier and clearer to read from a saddle away (owner's reference, 1 Jan 2027: large clear eyes, full lips, soft cheeks): MakeHuman's own
# detail targets (CC0 with the rest), kept as 't_x-<name>'. git -C makehuman sparse-checkout add makehuman/data/targets/{eyes,mouth,head,cheek,chin,nose,eyebrows,expression}
def detail(paths):
    d = np.zeros_like(V)
    for q in paths:
        for l in open(f'{MH}/targets/{q}.target'):
            if l.startswith('#') or not l.strip(): continue
            t = l.split(); d[int(t[0])] += [float(x) for x in t[1:4]]
    i = np.nonzero(np.abs(d).max(1) > 1e-5)[0].astype(np.int32); return i, d[i].astype(np.float16)
LR = lambda f: [f.format(s) for s in 'lr']
for name, paths in {'eye-big': LR('eyes/{}-eye-scale-incr'), 'eye-open': LR('eyes/{}-eye-height2-incr'), 'eye-nobag': LR('eyes/{}-eye-bag-decr'), 'lips-full': ['mouth/mouth-lowerlip-volume-incr', 'mouth/mouth-upperlip-volume-incr'], 'mouth-up': ['mouth/mouth-angles-up'],
                    'smile': ['expression/units/caucasian/mouth-corner-puller'], 'cheek-full': LR('cheek/{}-cheek-volume-incr'), 'young': ['head/head-age-decr'], 'oval': ['head/head-oval'], 'round': ['head/head-round'], 'jaw-soft': ['chin/chin-bones-decr'], 'brow-up': ['expression/units/caucasian/eyebrows-left-up', 'expression/units/caucasian/eyebrows-right-up']}.items():
    if all(os.path.exists(f'{MH}/targets/{q}.target') for q in paths): out[f't_x-{name}_i'], out[f't_x-{name}_d'] = detail(paths)
    else: print('missing', name, [q for q in paths if not os.path.exists(f'{MH}/targets/{q}.target')])
sk = json.load(open(f'{MH}/rigs/default.mhskel')); W = json.load(open(f'{MH}/rigs/default_weights.mhw'))['weights']; B = sk['bones']
# the joints we steer by: name → the corners whose middle it is
JOINTS = {'hipC': B['spine05']['head'], 's1': B['spine04']['head'], 's2': B['spine03']['head'], 's3': B['spine02']['head'], 's4': B['spine01']['head'], 'neck': B['neck01']['head'], 'n2': B['neck02']['head'], 'n3': B['neck03']['head'], 'skull': B['head']['head'], 'top': B['head']['tail']}
for s in 'LR': JOINTS.update({f'hip{s}': B[f'upperleg01.{s}']['head'], f'knee{s}': B[f'lowerleg01.{s}']['head'], f'ankle{s}': B[f'foot.{s}']['head'], f'toe{s}': B[f'foot.{s}']['tail'], f'clav{s}': B[f'clavicle.{s}']['head'], f'acro{s}': B[f'shoulder01.{s}']['head'], f'sh{s}': B[f'upperarm01.{s}']['head'], f'elb{s}': B[f'lowerarm01.{s}']['head'], f'wr{s}': B[f'wrist.{s}']['head'], f'palm{s}': B[f'wrist.{s}']['tail'], f'eye{s}': B[f'eye.{s}']['head']})
for k, j in JOINTS.items(): out[f'j_{k}'] = np.array(sk['joints'][j], np.int32)
# the parts: every bone of MakeHuman's belongs to one
PARTS = ['pelvis', 'sp5', 'sp4', 'sp3', 'sp2', 'sp1', 'neck1', 'neck2', 'neck3', 'head'] + [f'{p}{s}' for s in 'LR' for p in ('clav', 'shoulder', 'upperArm', 'forearm', 'hand', 'thigh', 'shin', 'foot')]
def part(b):
    s = b[-1] if b.endswith(('.L', '.R')) else ''; n = b[:-2] if s else b
    if n in ('root', 'pelvis'): return 'pelvis'
    if n.startswith('spine0'): return 'sp' + n[-1]
    if n.startswith('neck0'): return 'neck' + n[-1]
    if n == 'breast': return 'sp2'
    if n == 'clavicle': return 'clav' + s
    if n == 'shoulder01': return 'shoulder' + s
    if n.startswith('upperarm'): return 'upperArm' + s
    if n.startswith('lowerarm'): return 'forearm' + s
    if n == 'wrist' or n.startswith(('metacarpal', 'finger')): return 'hand' + s
    if n.startswith('upperleg'): return 'thigh' + s
    if n.startswith('lowerleg'): return 'shin' + s
    if n == 'foot' or n.startswith('toe'): return 'foot' + s
    return 'head'
M = np.zeros((len(V), len(PARTS)), np.float32)
for b, L in W.items():
    i = PARTS.index(part(b))
    for v, w in L: M[v, i] += w
M /= np.maximum(M.sum(1, keepdims=True), 1e-9); out['w'] = (M * 255).round().astype(np.uint8); out['parts'] = np.array(PARTS)
# marks: how much of each corner is the jaw's, the lips', the lids', the breasts'
for name, bones in (('jaw', ['jaw', 'special04', 'oris01', 'oris02', 'oris06', 'oris06.L', 'oris06.R', 'oris07.L', 'oris07.R']), ('lips', [b for b in W if b.startswith('oris')]), ('lids', [b for b in W if b.startswith('orbicularis')]), ('breast', ['breast.L', 'breast.R'])):
    m = np.zeros(len(V), np.float32)
    for b in bones:
        for v, w in W.get(b, []): m[v] += w
    out[f'm_{name}'] = np.clip(m, 0, 1).astype(np.float16)
np.savez_compressed(f'{HERE}/body.npz', **out); print(os.path.getsize(f'{HERE}/body.npz'), len(V), len(out['body']), len(out['eyes']), [k for k in out if k.startswith('t_')][:4])
