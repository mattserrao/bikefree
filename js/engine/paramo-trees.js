// The high Andes' own trees for the engine: frailejones in their skirts of dead leaves, cloud-forest oaks hung with moss, silver-leaved yarumos, wide shade trees over the coffee
// and a tall tree fern (23 Dec 2026, Alto de Letras). New names only: a route has them by naming them in its ENGINE_ROUTES entry, trees: { frailejon0: 'frailejonalto' }.
// Joined to the engine by the line at the foot of more-trees.js. Look at them: node tools/showcase/rshoot.mjs letras --line "t.jpg::frailejonalto,robleniebla::{}"
import * as THREE from '../../vendor/three.js';
import { stem, limb, cushion } from './gum-trees.js';

const v3 = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), UP = v3(0, 1, 0), clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), GOLD = 2.39996;

/** name → [form, height, reach, leaves' colour (linear)], as in species.js */
export const PARAMO_KINDS = {
  frailejonalto: ['espeletia', 3.9, 1.42, [.50, .56, .43]],    // an old one, twice a rider's height
  frailejonmedio: ['espeletia', 2.4, 1.28, [.53, .58, .46]],
  frailejonbajo: ['espeletia', 1.15, 1.12, [.56, .60, .49]],    // a young rosette, its trunk still to come
  robleniebla: ['bearded', 19, 7.2, [.036, .076, .026]],       // the cloud forest's oak, mossy to its last twig
  encenillobarbas: ['bearded', 11.5, 5.2, [.062, .092, .034]], // the small-leaved tree of its upper edge
  yarumoblanco: ['cecropia', 17, 5.4, [.44, .50, .42]],        // silver from far off, the sign of these slopes
  guamosombra: ['shade', 12.5, 7.4, [.060, .128, .030]],       // spread over the coffee, light falling through
  helechoalto: ['softfern', 7.2, 3.9, [.080, .175, .040]],
};
export const PARAMO_BARK = { espeletia: ['#d0ba94', '#8f7857'], bearded: ['#a3ae86', '#5d6547'], cecropia: ['#d2ccbd', '#a19a89'], shade: ['#a39a8a', '#6a5f52'] };
/** only what the cards' shade needs to know of a crown: the share of the height that is bare */
export const PARAMO_CROWNS = { espeletia: { bare: .66 }, bearded: { bare: .30 }, cecropia: { bare: .58 }, shade: { bare: .40 } };

/** Which way the triangle a, b, c looks against n: bark is lit by the side it is drawn from, so a dead leaf must be wound the right way. */
function face(g, a, b, c, n) { const P = (i) => v3(g.p[i * 3], g.p[i * 3 + 1], g.p[i * 3 + 2]), A = P(a); return v3().crossVectors(P(b).sub(A), P(c).sub(A)).dot(n); }
/** A narrow leaf from p along d, bent down by sag; w: its half-widths at [foot, middle, tip]. leaf: 1 a green one, −1 one of the dead (it takes the bark's colour). */
function blade(g, p, d, L, w, sag, ao, tone, leaf, H, cup = .35) {
  const s = v3().crossVectors(d, UP); if (s.lengthSq() < 1e-6) s.set(1, 0, 0); s.normalize(); let q = null;
  for (const [i, t] of [0, .55, 1].entries()) {
    const c = p.clone().addScaledVector(d, L * t).addScaledVector(UP, -sag * L * t * t), n = v3().crossVectors(s, d).normalize(); if (n.y < 0) n.negate(); n.addScaledVector(UP, .35);
    const a = [ao[0] + (ao[1] - ao[0]) * t, tone, leaf > 0 ? .10 * t : 0, leaf], nq = [-1, 1].map((b) => g.v(c.clone().addScaledVector(s, b * w[i]), n.clone().addScaledVector(s, b * cup).normalize(), .5 + b * .5, 1.4 + p.y + t, a));
    if (q) (leaf < 0 && face(g, q[0], nq[0], nq[1], n) < 0 ? g.q(q[1], nq[1], nq[0], q[0]) : g.q(q[0], nq[0], nq[1], q[1])); q = nq;
  }
}
/** A strip of moss hanging from p, ragged at its end. */
function beard(g, p, L, w, turn, H) {
  const s = v3(Math.cos(turn), 0, Math.sin(turn)), n = v3(-s.z, .35, s.x).normalize(), y = (t) => 1.3 + p.y + t, a = [1, .5, .25, -1], P = [[-1, 0], [1, 0], [.62, .55], [-.5, .6], [.05, 1]].map(([b, t]) => g.v(p.clone().addScaledVector(s, b * w).addScaledVector(UP, -L * t), n, .5 + b * .5, y(t), a));
  if (face(g, P[0], P[1], P[2], n) < 0) { g.q(P[3], P[2], P[1], P[0]); g.i.push(P[4], P[2], P[3]); } else { g.q(P[0], P[1], P[2], P[3]); g.i.push(P[3], P[2], P[4]); }
}

/** form → (g: the growing mesh, o: { H, R, r (random), detail 0 near · 1 middle · 2 for the card, along, trunkLine, SPRAY }) */
export const PARAMO_FORMS = {
  espeletia(g, { H, R, r, detail }) {
    const near = detail === 0, low = H < 1.6, top = low ? H * .22 : H - R * .66, lean = r() * 6.283, off = low ? 0 : H * .045, at = (y) => v3(Math.cos(lean) * off * (y / top) ** 2, y, Math.sin(lean) * off * (y / top) ** 2), S = near ? 10 : 6;
    const T = [-.35, top * .35, top * .7, top].map(at), rad = low ? [.10, .10, .10, .09] : [.19, .165, .165, .15]; stem(g, T, rad, S, H, { sag: .7, light: .85 });
    // the skirt: years of dead leaves, folded down over the trunk; the lowest have fallen
    if (!low) { const rows = [Math.round(top / .20), Math.round(top / .42), Math.round(top / .34)][detail], per = [11, 5, 7][detail]; for (let i = 0; i < rows; i++) { const y = top * (.13 + .87 * (i + .5) / rows), full = .62 + .38 * clamp((y / top - .1) * 1.8); for (let k = 0; k < per; k++) { const a = (k / per) * 6.283 + i * .9 + r() * .3, o = v3(Math.cos(a), 0, Math.sin(a)), p = at(Math.min(top, y + .05)).addScaledVector(o, .12), d = v3(o.x * .42, -.90, o.z * .42).normalize(), L = (.40 + .16 * r()) * full * (near ? 1 : 1.35), w = near ? .058 : .115; blade(g, p, d, L, [w * .7, w, w * .25], -.05, [.70, 1], 0, -1, H, .6); } } }
    // the head: a wide dome of long woolly leaves, upright in its heart, level at its rim, the oldest just hanging
    const c = at(top), n = [104, 34, 54][detail], k0 = [1, 1.75, 1.5][detail]; for (let k = 0; k < n; k++) { const u = (k + .5) / n, a = k * GOLD + r() * .15, el = 1.42 - 1.72 * u ** .85, o = v3(Math.cos(a) * Math.cos(el), Math.sin(el), Math.sin(a) * Math.cos(el)), L = R * (.62 + .36 * Math.sin(Math.min(1, u * 1.5) * 1.57)) * (.88 + .22 * r()), w = R * .088 * k0; blade(g, c.clone().addScaledVector(o, .05).addScaledVector(UP, .10 * (1 - u)), o, L, [w * .55, w, w * .12], .08 + .26 * u, [.42 + .25 * (1 - u), 1 - .22 * u], clamp(.05 + .5 * (1 - u) ** 2 + .25 * (r() - .5), 0, 1), 1, H); }
    // its flowers, on stalks that lean out from under the head
    if (!low && detail !== 1) { const m = near ? 5 : 3; for (let k = 0; k < m; k++) { const a = k * GOLD * 1.3 + r(), o = v3(Math.cos(a), 0, Math.sin(a)), p = c.clone().addScaledVector(o, R * .30), q = c.clone().addScaledVector(o, R * .62).addScaledVector(UP, R * (.42 + .22 * r())); stem(g, [p, p.clone().lerp(q, .6).addScaledVector(UP, .05), q], [.018, .016, .014], 4, H, { sag: .9, light: 1 }); for (let j = 0; j < 5; j++) { const b = j * 1.257 + a; blade(g, q, v3(Math.cos(b) * .8, .55, Math.sin(b) * .8).normalize(), .15, [.03, .055, .03], .1, [.8, 1], .95, 1, H); } } }
  },
  bearded(g, { H, R, r, detail, SPRAY }) {
    const near = detail === 0, w0 = H * .022, a0 = r() * 6.283, fork = H * (.24 + .08 * r()), base = v3(Math.cos(a0) * H * .03, fork, Math.sin(a0) * H * .03), mid = v3(0, H * .58, 0), n = 5, per = [17, 7, 14][detail], z = R * [.155, .265, .195][detail], hang = [];
    stem(g, [v3(0, -1.2, 0), v3(0, H * .03, 0), v3(base.x * .3, fork * .5, base.z * .9), base], [w0 * 1.15, w0 * 1.08, w0 * .94, w0 * .96], near ? 12 : 6, H, { flare: 1.0, sag: .62 });
    for (let s = 0; s < n; s++) {
      const a = a0 + (s / n) * 6.283 + (r() - .5) * .5, out = R * (s ? .56 + .26 * r() : .16), h = H * (s ? .70 + .16 * r() : .93), kink = (r() - .5) * 1.1, w = w0 * (s ? .52 : .60), P = []; for (let i = 0; i <= 6; i++) { const t = i / 6, d = out * t ** .85, b = a + kink * Math.sin(t * 3.1); P.push(v3(base.x * (1 - t) + Math.cos(b) * d + .035 * H * Math.sin(t * 6 + s) * t, fork + (h - fork) * t ** 1.1, base.z * (1 - t) + Math.sin(b) * d + .035 * H * Math.cos(t * 5 + s) * t)); }
      stem(g, P, P.map((_, i) => w * (1 - .78 * i / 6)), near ? 8 : 4, H, { sag: .72, light: .9 }); for (const i of [2, 3, 4, 5]) hang.push(P[i]);
      const m = detail === 1 ? 4 : 6; for (let k = 0; k < m; k++) { const p = P[Math.min(6, 2 + Math.floor((k / m) * 5))], b = a + k * 2.1 + r() * .6, L = R * (.28 + .26 * r()), e = v3(p.x + Math.cos(b) * L, Math.min(H * .96, p.y + L * (.12 + .5 * r())), p.z + Math.sin(b) * L); limb(g, p, e, w * .30, near ? 5 : 3, H, .10); hang.push(e.clone().lerp(p, .35)); hang.push(e); cushion(g, e, R * (.18 + .10 * r()), .60, per, z, SPRAY, mid, R * 1.15, H, r); }
      cushion(g, P[6].clone().addScaledVector(UP, H * .01), R * .24, .6, Math.round(per * 1.2), z, SPRAY, mid, R * 1.15, H, r);
    }
    // the moss: long grey-green beards off every bough
    const m = [3, 1, 2][detail], k0 = [1, 2.2, 1.6][detail]; for (const p of hang) for (let k = 0; k < m; k++) { const a = r() * 6.283; beard(g, p.clone().add(v3((r() - .5) * R * .20, -.02 * H * r(), (r() - .5) * R * .20)), H * (.05 + .095 * r()), H * .0088 * k0 * (.7 + .6 * r()), a, H); }
  },
  cecropia(g, { H, R, r, detail, trunkLine, along }) {
    const near = detail === 0, line = trunkLine(H * .90, .035, r, 9), tr = H * .0125, tips = [line.at(-1).clone()], n = 6; line[0].y = -1.2; stem(g, line, line.map((p) => tr * (1.1 - .6 * clamp(p.y / H))), near ? 10 : 5, H, { flare: .5, sag: .7 });
    for (let k = 0; k < n; k++) { const t = .60 + .32 * k / n, a = k * GOLD + r() * .4, p = along(line, t), L = R * (.80 - .35 * k / n) * (.85 + .3 * r()), e = v3(p.x + Math.cos(a) * L, p.y + L * .78, p.z + Math.sin(a) * L), m = v3(p.x + Math.cos(a) * L * .72, p.y + L * .20, p.z + Math.sin(a) * L * .72); stem(g, [p, m, e], [tr * .42, tr * .38, tr * .30], near ? 6 : 3, H, { sag: .8 }); tips.push(e); if (near || detail === 2) tips.push(m.clone().lerp(e, .45).add(v3(Math.cos(a + 1.4) * L * .35, L * .22, Math.sin(a + 1.4) * L * .35))); }
    // each tip an umbrella of great lobed leaves
    const L0 = [8, 6, 7][detail], lobes = [7, 4, 5][detail]; for (const c of tips) for (let k = 0; k < L0; k++) { const a = k * GOLD + r() * .5, up = .55 - .12 * k, o = v3(Math.cos(a) * Math.cos(up), Math.sin(up), Math.sin(a) * Math.cos(up)), h = c.clone().addScaledVector(o, R * (.13 + .07 * r())), z = R * (.17 + .05 * r()) * (detail === 1 ? 1.3 : 1.1), tone = clamp(.30 * r() + (r() < .16 ? .6 : 0)), face = o.clone().multiplyScalar(.45).addScaledVector(UP, .8).normalize(), x = v3().crossVectors(face, UP).normalize(), y = v3().crossVectors(x, face).normalize(); for (let j = 0; j < lobes; j++) { const b = (j / lobes) * 6.283 + a, d = x.clone().multiplyScalar(Math.cos(b)).addScaledVector(y, Math.sin(b)).addScaledVector(UP, -.10).normalize(), w = z * (detail === 1 ? .40 : .27); blade(g, h, d, z, [w * .35, w, w * .30], .22, [.60 + .25 * clamp(face.y), 1], tone, 1, H, .25); } }
  },
  shade(g, { H, R, r, detail, SPRAY }) {
    const near = detail === 0, w0 = H * .021, fork = H * .30, mid = v3(0, H * .62, 0), n = 6, a0 = r() * 6.283, per = [20, 7, 13][detail], z = R * [.115, .215, .165][detail]; stem(g, [v3(0, -1, 0), v3(.02 * H, fork * .5, 0), v3(.01 * H, fork, .02 * H)], [w0 * 1.1, w0, w0 * .95], near ? 10 : 5, H, { flare: .7, sag: .65 });
    for (let s = 0; s < n; s++) { const a = a0 + (s / n) * 6.283 + (r() - .5) * .4, out = R * (.62 + .28 * r()), h = H * (.80 + .12 * r()), P = [0, .3, .6, 1].map((t) => v3(.01 * H + Math.cos(a + t * .3) * out * t, fork + (h - fork) * t ** .72, .02 * H + Math.sin(a + t * .3) * out * t)), w = w0 * .50; stem(g, P, [w, w * .75, w * .5, w * .2], near ? 7 : 4, H, { sag: .75, light: .95 });
      const m = detail === 1 ? 4 : 7; for (let k = 0; k < m; k++) { const t = .45 + .55 * (k + .5) / m, i = Math.min(2, Math.floor(t * 3)), p = P[i].clone().lerp(P[i + 1], t * 3 - i), b = a + (k % 2 ? 1 : -1) * (.6 + .7 * r()), L = R * (.20 + .24 * r()), e = v3(p.x + Math.cos(b) * L, Math.min(H * .97, p.y + L * (.25 + .3 * r())), p.z + Math.sin(b) * L); limb(g, p, e, w * .28, near ? 4 : 3, H, .06); cushion(g, e, R * (.17 + .07 * r()), .42, per, z, SPRAY, mid, R * 1.1, H, r, 5); } cushion(g, P[3], R * .2, .42, per, z, SPRAY, mid, R * 1.1, H, r, 5); }
  },
};
