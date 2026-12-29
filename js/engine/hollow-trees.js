// Trees of a late October with their leaves down: a gnarled oak whose limbs bend and bend again, a tall elm that opens like a vase, a pale thin one that a moon can catch, and an oak that keeps a few rusty leaves.
// By name only: a route has them by naming them in its ENGINE_ROUTES entry, trees: { aoak0: 'bareoak' }. Joined to the engine at the foot of more-trees.js. Look at them: node tools/showcase/rshoot.mjs sleepyhollow --line "t.jpg::bareoak,bareelm,barepale,rustoak::{}" [sleepy hollow, 28 Dec 2026]
import * as THREE from '../../vendor/three.js';
const v3 = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), UP = v3(0, 1, 0), clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), GOLD = 2.39996;
/** name → [form, height, reach, leaves' colour (linear)], as in species.js */
export const HOLLOW_KINDS = { bareoak: ['gnarled', 15, 7.2, [.10, .08, .06]], bareelm: ['vase', 21, 7.4, [.10, .08, .06]], barepale: ['paleslim', 14, 3.4, [.16, .14, .12]], rustoak: ['gnarledleaf', 13, 6.0, [.115, .058, .024]] };
export const HOLLOW_BARK = { gnarled: ['#6d6257', '#2f2925'], gnarledleaf: ['#6a5e52', '#2f2925'], vase: ['#736a60', '#38322c'], paleslim: ['#a39c90', '#544e46'] };
export const HOLLOW_CROWNS = { gnarled: { bare: .9 }, gnarledleaf: { bare: .4 }, vase: { bare: .9 }, paleslim: { bare: .9 } };
/** One limb and all that grows from it. bend: how sharply it turns at each knee; lift: how far it seeks the light again. Every branch starts inside the one it grows from, so none hangs loose. */
function limb(g, p, d, L, w, lv, o) {
  const { r, H, most, thin, bend, lift, leaf } = o, n = lv === 0 ? 4 : lv === 1 ? 3 : 2, P = [p.clone()], q = p.clone(), dir = d.clone().normalize();
  for (let i = 0; i < n; i++) { dir.add(v3((r() - .5) * bend, (r() - .5) * bend * .7 + lift * (i / n + .25), (r() - .5) * bend)).normalize(); q.addScaledVector(dir, L / n); P.push(q.clone()); }
  g.tube(P, P.map((_, i) => Math.max(thin * .55, w * (1 - .72 * i / n))), lv === 0 ? 6 : lv === 1 ? 4 : 3, .8, 0, H); if (lv >= most) { leaf?.(q, dir, L); return; }
  const c = o.few ? (lv === 0 ? 3 : 2) : lv === 0 ? 5 : lv === 1 ? 3 : 2; for (let k = 0; k < c; k++) { const t = .30 + .70 * (k + .8) / c, f = Math.min(n - .001, t * n), i = Math.floor(f), at = P[i].clone().lerp(P[i + 1], f - i), a = k * GOLD + r() * 6.283, s = v3(Math.cos(a), .28 + .5 * r(), Math.sin(a)), nd = P[i + 1].clone().sub(P[i]).normalize().multiplyScalar(.75).addScaledVector(s, .8); limb(g, at, nd, L * (.46 + .20 * r()), Math.max(thin, w * (1 - .72 * t) * .62), lv + 1, o); }
}
const trunk = (g, H, tr, line, near) => { line[0].y = -.9; g.tube(line, line.map((_, i) => tr * (1 - .62 * i / (line.length - 1))), near ? 11 : 6, .62, near ? 1.5 : .8, H); };
const base = (H, r, detail, near) => ({ r, H, most: 2, few: detail === 1, thin: H * [.0011, .0022, .0023][detail] * (near ? 1 : 1) });
export const HOLLOW_FORMS = {
  gnarled(g, { H, R, r, detail, SPRAY }, leaf = null) {
    const near = detail === 0, a0 = r() * 6.283, lean = (r() - .5) * .22, top = H * .42, line = Array.from({ length: 6 }, (_, i) => { const t = i / 5; return v3(Math.cos(a0) * lean * top * t + Math.sin(t * 4 + a0) * .03 * H * t, top * t, Math.sin(a0) * lean * top * t + Math.cos(t * 5) * .02 * H * t); }), tr = H * .034; trunk(g, H, tr, line, near);
    const o = { ...base(H, r, detail, near), bend: 1.05, lift: .42, leaf }, N = detail === 1 ? 6 : 8; for (let k = 0; k < N; k++) { const t = .46 + .54 * (k + .5) / N, f = t * 5, i = Math.min(4, Math.floor(f)), a = a0 + k * GOLD + r() * .5; limb(g, line[i].clone().lerp(line[i + 1], f - i), v3(Math.cos(a), .25 + .9 * t * t + (k === N - 1 ? 1.4 : 0), Math.sin(a)), R * (1.02 - .16 * t) * (.85 + .3 * r()), tr * (.56 - .16 * t), 0, o); }
  },
  gnarledleaf(g, o) { const { R, r, detail, SPRAY, H } = o, n = [3, 2, 3][detail], z = R * [.042, .075, .060][detail]; HOLLOW_FORMS.gnarled(g, o, (q, d, L) => { for (let k = 0; k < n; k++) { const s = v3(r() - .5, (r() - .7) * .7, r() - .5).multiplyScalar(L * .7); g.card(q.clone().add(s), v3(r() - .5, .4 * r(), r() - .5).normalize(), z * (.7 + .6 * r()), r() * 6.283, SPRAY.small, UP.clone().addScaledVector(s, .4 / L).normalize(), .55 + .35 * r(), r(), H); } }); },
  vase(g, { H, R, r, detail }) {
    const near = detail === 0, a0 = r() * 6.283, top = H * .34, line = Array.from({ length: 5 }, (_, i) => { const t = i / 4; return v3(Math.sin(t * 3 + a0) * .012 * H, top * t, Math.cos(t * 3 + a0) * .012 * H); }), tr = H * .023; trunk(g, H, tr, line, near); const o = { ...base(H, r, detail, near), bend: .48, lift: .10 }, N = detail === 1 ? 5 : 7;
    for (let k = 0; k < N; k++) { const a = a0 + k * GOLD, s = .28 + .5 * ((k * .618) % 1); limb(g, line[3].clone().lerp(line[4], k / N), v3(Math.cos(a) * s, 1, Math.sin(a) * s), H * .62 * (.82 + .22 * r()), tr * .5, 0, o); }
  },
  paleslim(g, { H, R, r, detail, trunkLine }) {
    const near = detail === 0, line = trunkLine(H * .96, .05, r, 8), tr = H * .011; line[0].y = -.7; g.tube(line, line.map((_, i) => tr * (1 - .88 * i / 8)), near ? 8 : 5, .75, near ? .6 : .3, H); const o = { ...base(H, r, detail, near), most: 1, bend: .5, lift: .34 }, N = detail === 1 ? 7 : 12;
    for (let k = 0; k < N; k++) { const t = .32 + .62 * (k + .5 * r()) / N, f = t * 8, i = Math.min(7, Math.floor(f)), a = k * GOLD + r(); limb(g, line[i].clone().lerp(line[i + 1], f - i), v3(Math.cos(a), .75 + .5 * r(), Math.sin(a)), R * (1.15 - .75 * t), Math.max(o.thin, tr * .42 * (1.1 - t)), 1, o); }
  },
};
