// What grows on a British fellside in June: bracken in bright waist-high drifts, foxgloves standing out of it, white cotton grass in the wet valley floor. [hardknott treatment, 25 Dec 2026]
// under: { more: ['bracken', 'foxglove', 'cottongrass'] } in routes.js; its place's "fell": { bracken: how much of the open slope it holds (0–1, .5), topM: it stops at this height (430), hill: the least slope it likes (.10), wetM: [from, to] heights of the cotton grass's floor, rust: true: red and gold at the end of September; matt: true: dry fronds that do not flash white against a low sun (bealach) }
import * as THREE from '../../vendor/three.js';
import { Build, leaf, rng, ss } from './plants.js';

const v3 = (x, y, z) => new THREE.Vector3(x, y, z), UP = v3(0, 1, 0);
/** One stand of bracken: arching fronds, each a flat triangle of side leaves on a bare stem. */
function bracken(r, fronds, steps) {
  const B = new Build(); for (let k = 0; k < fronds; k++) { const a = k * 2.39996 + r() * .6, H = .62 + r() * .34, out = .10 + .22 * r(), f = v3(Math.cos(a), 0, Math.sin(a)), s = v3(-f.z, 0, f.x), c = r(), foot = f.clone().multiplyScalar(out * .6).setY(0), knee = f.clone().multiplyScalar(out + .06).setY(H * .62);
    leaf(B, foot, knee.clone().sub(foot).normalize(), s, knee.distanceTo(foot), .012, .25, c, UP); const L = .62 + r() * .3, at = (t) => knee.clone().addScaledVector(f, L * t).add(v3(0, H * .30 * t - .42 * t * t, 0));
    for (let i = 0; i < steps; i++) { const t = (i + .35) / steps, p = at(t), w = (.30 * Math.min(1, (t + .12) * 3.2) * (1 - t) ** .75 + .03) * (steps < 6 ? 1.1 : 1), d = at(t + .05).sub(p).normalize(); for (const b of [-1, 1]) leaf(B, p, s.clone().multiplyScalar(b).addScaledVector(d, .38).normalize(), d, w, (steps < 6 ? .11 : .048) * (1 - t * .5), .55 + .45 * t, c, UP.clone().addScaledVector(f, .25).normalize()); }
    leaf(B, at(.8), at(1).sub(at(.8)).normalize(), s, .16, .05, 1, c, UP); }
  return B; }
/** Three foxgloves: a spire of bells over a rosette. The bells are marked 1.2–1.45 in the first number, the leaves stay under 1. */
function foxglove(r) {
  const B = new Build(); for (let k = 0; k < 3; k++) { const a = k * 2.1 + r(), x = Math.cos(a) * .16, z = Math.sin(a) * .16, H = .95 + r() * .5, lean = v3((r() - .5) * .12, 1, (r() - .5) * .12).normalize(), foot = v3(x, 0, z), c = r();
    leaf(B, foot, lean, v3(1, 0, 0), H, .016, .5, c, UP); for (let i = 0; i < 7; i++) { const q = i * 2.4 + a, d = v3(Math.cos(q), .45, Math.sin(q)).normalize(); leaf(B, foot, d, v3(-d.z, 0, d.x).normalize(), .26, .055, .45, c, UP); }
    for (let i = 0; i < 26; i++) { const t = i / 26, q = i * 2.39996, d = v3(Math.cos(q), -.35, Math.sin(q)).normalize(), p = foot.clone().addScaledVector(lean, H * (.42 + .56 * t)); leaf(B, p, d, v3(-d.z, 0, d.x).normalize(), .085 * (1 - t * .62), .034 * (1 - t * .55), 1.7, r(), d.clone().lerp(UP, .3).normalize()); } }
  return B; }
function cotton(r) { const B = new Build(); for (let k = 0; k < 9; k++) { const a = k * 2.4, d = v3(Math.cos(a) * .3, 1, Math.sin(a) * .3).normalize(), H = .26 + r() * .16, f = v3(Math.cos(a) * .07, 0, Math.sin(a) * .07), c = r(); leaf(B, f, d, v3(-d.z, 0, d.x).normalize(), H, .007, .6, c, UP); for (let i = 0; i < 4; i++) { const q = i * 1.6, e = v3(Math.cos(q) * .7, .55 - i * .2, Math.sin(q) * .7).normalize(); leaf(B, f.clone().addScaledVector(d, H), e, v3(-e.z, 0, e.x).normalize(), .055, .024, 1.7, c, UP); } } return B; }

const FROND = 'float t = vI.y; alb = mix(vec3(.060, .135, .018), vec3(.150, .235, .040), clamp(t * .65 + vT.z * .5, 0., 1.)); alb *= .30 + .86 * smoothstep(.1, 1., vT.x); nW = normalize(mix(nW, vec3(0., 1., 0.), .35)); rough = .52; ao = .22 + .78 * smoothstep(.15, .9, vT.x); thru = alb * vec3(1.15, 1.25, .45) * vT.x * .8; bfGloss = .32;';
const MATT = FROND.replace('rough = .52', 'rough = .86').replace('bfGloss = .32', 'bfGloss = .04');
// [hardknott, second round, 28 Dec 2026] fell.rust: true: bracken at the end of September, fox-red with gold in it and here and there a frond still green
const RUST = `float t = vI.y; alb = mix(vec3(.150, .048, .012), vec3(.420, .185, .034), clamp(t * .55 + vT.z * .6, 0., 1.)); alb = mix(alb, vec3(.150, .165, .034), smoothstep(.80, .95, fract(vT.z * 7.3 + t * 3.1))); alb *= .30 + .86 * smoothstep(.1, 1., vT.x); nW = normalize(mix(nW, vec3(0., 1., 0.), .35)); rough = .84; ao = .22 + .78 * smoothstep(.15, .9, vT.x); thru = alb * vec3(1.2, .9, .4) * vT.x * .75; bfGloss = .05;`;
const BELL = 'if (vT.x > 1.5) { alb = mix(vec3(.42, .055, .24), vec3(.62, .20, .42), vT.z); thru = alb * .4; } else { alb = vec3(.085, .15, .040) * (.6 + .5 * vI.y); thru = alb * .5; } rough = .6; bfGloss = .2; ao = .6 + .4 * min(1., vT.x);';
const WOOL = 'if (vT.x > 1.5) { alb = vec3(.80, .79, .74); thru = alb * .35; nW = normalize(mix(nW, vec3(0., 1., 0.), .6)); } else { alb = vec3(.15, .17, .06); thru = alb * .5; } rough = .9; bfGloss = .05; ao = .8;';
const F = (x) => ({ bracken: .5, topM: 430, hill: .10, wetM: [215, 262], ...x.place.fell });
/** how far bracken holds a place: great drifts with ragged edges, on dry open slopes under the high grass */
const drift = (f, x) => (c) => ss(1 - f.bracken - .10, 1 - f.bracken + .06, c.nb[1] * .62 + c.nz[1] * .24 + x.nm[0] * .24 + .10 * ss(f.hill, f.hill + .25, c.sl) - .04) * ss(f.topM + 40, f.topM - 60, c.h) * ss(f.hill * .5, f.hill, c.sl + (c.nz[0] - .5) * .1) * (1 - c.crop) * (1 - c.wood * .6);
export const MORE_FELL = {
  bracken(x, r) { const f = F(x), on = drift(f, x), grow = (near, k) => (c) => { x.read(c); c.s = k * (.72 + .55 * c.r) * (.50 + .5 * ss(near, near + 7, c.road)); return on(c) * ss(near - .6, near + .8, c.road) * c.ok * (c.hard ? 0 : 1) * ss(1.45, 1.1, c.sl); };
    return [{ name: 'bracken1', title: 'Engine bracken near', build: bracken(rng(91), 6, 9), far: { build: bracken(rng(91), 5, 4), from: 11 }, count: 6000, span: 88, seed: 91, wind: .13, road: 4.6, where: grow(5.2, 1.05), surface: F(x).rust ? RUST : F(x).matt ? MATT : FROND },
      { name: 'bracken2', title: 'Engine bracken', build: bracken(rng(92), 4, 2), count: 14500, span: 330, seed: 92, wind: .08, road: 6, where: grow(6.4, 1.9), surface: F(x).rust ? RUST : F(x).matt ? MATT : FROND }]; },
  foxglove(x) { const f = F(x), on = drift(f, x); return [{ name: 'foxglove', title: 'Engine foxgloves', build: foxglove(rng(93)), count: 2600, span: 120, seed: 93, wind: .06, road: 4.6, where: (c) => { x.read(c); c.s = .75 + .55 * c.r; return ss(4.8, 6, c.road) * ss(46, 20, c.road) * c.ok * (c.hard ? 0 : 1) * ss(.50, .62, c.nz[2] * .6 + c.nb[2] * .4) * (.25 + .75 * on(c)) * (1 - c.crop) * ss(f.topM + 30, f.topM - 30, c.h); }, surface: BELL }]; },
  cottongrass(x) { const f = F(x); return [{ name: 'cotton', title: 'Engine cotton grass', build: cotton(rng(94)), count: 5200, span: 130, seed: 94, wind: .20, road: 5, where: (c) => { x.read(c); c.s = .9 + .7 * c.r; return ss(5.2, 7, c.road) * c.ok * (c.hard ? 0 : 1) * ss(f.wetM[0] - 4, f.wetM[0] + 4, c.h) * ss(f.wetM[1] + 8, f.wetM[1] - 4, c.h) * ss(.16, .07, c.sl) * ss(.50, .60, c.nb[2] * .55 + c.nz[3] * .45); }, surface: WOOL }]; },
};
