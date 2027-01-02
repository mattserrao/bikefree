"""Look test: a road helmet with open vents (shell, a dark liner inside, straps) and sports glasses, built round a head. Head's own axes: x left, y up, z ahead, origin at its centre."""
import numpy as np
from lib import *

def grid(fn, nu, nv, closed=True):
    U = np.linspace(0, 1, nu + 1)[: nu if closed else nu + 1]; Vv = np.linspace(0, 1, nv + 1); uu, vv = np.meshgrid(U, Vv, indexing='ij'); p = fn(uu.ravel(), vv.ravel()); n = len(U); f = []
    for i in range(nu):
        for j in range(nv): a, b = i * (nv + 1) + j, ((i + 1) % n) * (nv + 1) + j; f += [[a, b, a + 1], [a + 1, b, b + 1]]
    return p, np.array(f), np.stack([uu.ravel(), vv.ravel()], 1)

def helmet(head, gap=.007, thick=.019):
    """head: the head's corners (hair included). → {shell, liner, straps}: (v, f, colour zone)"""
    top, half, back, front = head[:, 1].max(), np.percentile(np.abs(head[head[:, 1] > .03][:, 0]), 98), -np.percentile(head[head[:, 1] > .02][:, 2], 1), np.percentile(head[head[:, 1] > .055][:, 2], 99)
    rx, ry, zf, zb = half + gap + thick * .92, top + gap + thick * .80, front + gap + thick * 1.15, back + gap + thick * 2.0
    def outer(a, t, k=1.):      # a: round (0 ahead), t: 0 crown … 1 rim
        al = a * 2 * np.pi; c, s = np.cos(al), np.sin(al); low = .008 + np.where(c > 0, .026 * np.abs(c) ** 1.5, -.040 * np.abs(c) ** 1.3) - .004 * np.abs(s) ** 4       # the rim: up over the brow, down at the nape
        ph = t * np.pi / 2; sn, cs = np.sin(ph) ** .88, np.cos(ph) ** .92; z = np.where(c > 0, zf, zb) * np.sign(c) * np.abs(c) ** .94 * sn; x = rx * np.sign(s) * np.abs(s) ** .94 * sn; y = low + (ry - low) * cs
        r = np.clip(-z / zb, 0, 1); y += .006 * S(.15, .9, r) * (1 - cs) * (r < 1) + .012 * S(.55, 1, r) * (1 - cs); y -= .010 * S(.35, .95, r) * cs; x *= 1 - .16 * S(.45, 1., r)      # (longer than round: it falls away to a lifted, narrower tail)
        return np.stack([x * k, y * k + (1 - k) * .02, z * k], 1)
    v, f, q = grid(lambda a, t: outer(a, t * .985 + .015), 112, 40); n = normals(v, f); f = f if (n * v).sum() > 0 else f[:, ::-1]; n = normals(v, f)
    # the vents: three rows of long slots each side of a spine, tapered, and a pair at the brow; a raised lip round each
    def vents(p):
        """Metres from the nearest slot's edge (below 0: inside). The slots run front to back like lines of longitude, closer at both ends."""
        fi = np.degrees(np.arctan2(np.abs(p[:, 0]) / rx, np.maximum(p[:, 1], .0) / ry)); z = p[:, 2]; zn = np.where(z > 0, z / zf, z / zb); L = []
        for c, w, z0, z1 in ((13, 6.8, -.02, .90), (13, 6.8, -.88, -.16), (38, 7.4, -.10, .84), (37, 7, -.90, -.26), (63, 6.5, -.06, .68), (62, 6.5, -.82, -.20)):
            m, h = (z0 + z1) / 2, (z1 - z0) / 2; t = (zn - m) / h; r = np.sqrt(np.clip(1 - zn ** 2, .05, 1)); wd = np.radians(w) * rx * r; d = np.radians(np.abs(fi - c)) * rx * r; e = np.maximum(np.abs(t) - .55, 0) / .45; L.append(np.hypot(d / wd, e) * wd - wd)
        return np.min(L, 0)
    v, f, q = grid(lambda a, t: outer(a, t * .985 + .015), 168, 58); n = normals(v, f); f = f if (n * v).sum() > 0 else f[:, ::-1]; n = normals(v, f)
    d = vents(v); fi = np.degrees(np.arctan2(np.abs(v[:, 0]) / rx, np.maximum(v[:, 1], 0) / ry)); rib = sum(np.exp(-((fi - c) / 4.) ** 2) for c in (0, 25.5, 50)) * S(.96, .80, np.abs(np.where(v[:, 2] > 0, v[:, 2] / zf, v[:, 2] / zb))); v = v + n * (.0012 * np.exp(-((d - .003) / .004) ** 2) + .0034 * rib)[:, None]; M = dict(v=v, f=f, c_uv=q[f]); M = cut(M, vents(v)); M['v'] = rim(M, 12); M = hem(M, lambda p: np.ones(len(p), bool), depth=.015)
    lv, lf, lq = grid(lambda a, t: outer(a, t * .985 + .015), 48, 16); ln = normals(lv, lf); lf = lf if (ln * lv).sum() > 0 else lf[:, ::-1]; liner = lv - normals(lv, lf) * .0150
    x = np.abs(M['v'][:, 0]) / rx
    # straps: from the rim at the temple and behind the ear to a buckle under the ear, and on under the chin
    straps = []
    def band(pts, w=.0055):
        pts = np.array(pts); t = np.linspace(0, 1, 15); from scipy.interpolate import CubicSpline; c = CubicSpline(np.linspace(0, 1, len(pts)), pts)(t); tg = unit(np.gradient(c, axis=0)); out = unit(c * np.array([1, .15, 0])); sd = unit(np.cross(tg, out)); g = []
        for o, s in ((.0014, -1), (.0014, 1), (-.0004, 1), (-.0004, -1)): g.append(c + sd * w * s + out * o)
        vv = np.stack(g, 1).reshape(-1, 3); ff = []
        for i in range(len(t) - 1):
            for j in range(4): a, b2 = i * 4 + j, i * 4 + (j + 1) % 4; ff += [[a, a + 4, b2], [b2, a + 4, b2 + 4]]
        return vv, np.array(ff)
    return dict(shell=M, liner=dict(v=liner, f=lf, c_uv=lq[lf]), rx=rx, ry=ry, zf=zf, zb=zb, band=band)

def glasses(eye, half, nose):
    """One wrapped lens with a frame along its top, and arms back to the ears. eye: between the eyes, at the front of the face; half: the head's half width at the temples."""
    def lens(u, t):      # u −1 … 1 across, t 0 top … 1 foot
        x = u * (half + .004); z = eye[2] + .017 - .060 * np.abs(u) ** 2.3; h = .0235 * (nose or 1) * (1 - .42 * np.abs(u) ** 3.5); notch = .0135 * np.exp(-(u / .15) ** 2); y = eye[1] + .0200 * (nose or 1) - .004 * np.abs(u) ** 2 - t * (h * 1.62 - notch); return np.stack([x, y, z - .004 * (t - .4) ** 2 * 4 - .003 * t], 1)
    p, f, q = grid(lambda a, t: lens(a * 2 - 1, t), 40, 8, False); L = dict(v=p, f=f[:, ::-1] if normals(p, f)[len(p) // 2][2] < 0 else f); parts = [('lens', L)]
    def tube(c, rx, ry, seg=8):
        c = np.array(c); tg = unit(np.gradient(c, axis=0)); up = np.array([0, 1., 0]); sd = unit(np.cross(tg, up)); u2 = np.cross(sd, tg); a = np.linspace(0, 2 * np.pi, seg, endpoint=False); v = (c[:, None] + sd[:, None] * (np.cos(a) * rx)[None, :, None] + u2[:, None] * (np.sin(a) * ry)[None, :, None]).reshape(-1, 3); ff = []
        for i in range(len(c) - 1):
            for j in range(seg): A, B = i * seg + j, i * seg + (j + 1) % seg; ff += [[A, B, A + seg], [B, B + seg, A + seg]]
        ff = np.array(ff); n = normals(v, ff); return dict(v=v, f=ff if ((v - np.repeat(c, seg, 0)) * n).sum() > 0 else ff[:, ::-1])
    u = np.linspace(-1, 1, 41); parts.append(('frame', tube(lens(u, np.zeros(41)) + [0, .001, .0005], .0022, .0030)))
    for s in (-1, 1): a = lens(np.array([s * 1.]), np.array([.12]))[0]; t = np.linspace(0, 1, 12)[:, None]; e = np.array([s * (half + .004), eye[1] + .004, eye[2] - .125]); parts.append(('frame', tube(a + (e - a) * t + np.array([0, -.016, 0]) * S(.75, 1, t), .0018, .0034)))
    return parts
