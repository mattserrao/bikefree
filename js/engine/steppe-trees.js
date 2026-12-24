// Trees of a steppe where the west wind never stops (Patagonia): the lenga as a flag, all its boughs streaming one way in flat plates; the ñirre as a low wedge shorn by the wind;
// a ranch's poplars bowed in their row, a lenga the old fires left standing silver. New names only, as in wind-trees.js (trees.js turns every form that begins with "wind" the same way): a route has them by
// naming them in its ENGINE_ROUTES entry, trees: { bandera0: 'vientolenga' }. Joined to the engine at the foot of more-trees.js. [paine treatment, 24 Dec 2026]
// Look at them: node tools/showcase/rshoot.mjs paine --line "t.jpg::vientolenga,vientonire,vientoalamo,vientoseco::{}"
import * as THREE from '../../vendor/three.js';

const v3 = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), UP = v3(0, 1, 0), LEE = [.73, .68], clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), GOLD = 2.39996;
/** metres downwind (to the south-east: the wind is a north-wester), metres across, metres up */
const lee = (a, s, y = 0) => v3(LEE[0] * a - LEE[1] * s, y, LEE[1] * a + LEE[0] * s);

/** name → [form, height, reach, leaves' colour (linear)], as in species.js */
export const STEPPE_KINDS = { vientolenga: ['windlenga', 7.4, 4.6, [.066, .082, .032]], vientonire: ['windnire', 2.9, 2.6, [.078, .088, .036]], vientoalamo: ['windalamo', 13, 1.9, [.070, .092, .032]], vientoseco: ['windseco', 7.6, 3.6, [.10, .10, .08]] };
export const STEPPE_BARK = { windlenga: ['#a29a8d', '#5f574d'], windnire: ['#8d8478', '#564e45'], windalamo: ['#9a9284', '#5d564b'], windseco: ['#c9c3b8', '#8f887d'] };
export const STEPPE_CROWNS = { windlenga: { bare: .40 }, windnire: { bare: .10 }, windalamo: { bare: .12 }, windseco: { bare: .9 } };

const on = (L, t) => { const f = clamp(t) * (L.length - 1), i = Math.min(L.length - 2, Math.floor(f)); return L[i].clone().lerp(L[i + 1], f - i); };
/** A flat plate of leaves round c, long downwind, its underside in shade. */
function plate(g, c, long, wide, thick, n, size, spray, H, r) {
  for (let k = 0; k < n; k++) { const q = Math.sqrt((k + .5) / n), a = k * GOLD + r() * .4, u = Math.cos(a) * q, w = Math.sin(a) * q, top = r(), p = c.clone().add(lee(u * long + long * .18 * q, w * wide * (1 - .35 * Math.max(0, u)), (top - .5) * thick * (1.15 - q * .7) + .05 * long * u));
    g.card(p, v3((r() - .5) * .9, 1, (r() - .5) * .9).normalize(), size * (.75 + .5 * r()), r() * 6.283, spray, lee(u * .45, w * .45, .85).normalize(), clamp(.34 + .5 * top + .16 * q, .16, 1), r(), H, 1.25); }
}
export const STEPPE_FORMS = {
  windlenga(g, { H, R, r, detail, SPRAY }) {
    const near = detail === 0, lean = .60 + .18 * r(), per = [92, 22, 40][detail], z = R * [.115, .24, .17][detail], w = H * .036;
    const L = Array.from({ length: 11 }, (_, i) => { const t = i / 10, q = H * lean * (.22 * t + .78 * t ** 1.7); return lee(q + Math.sin(t * 7 + 1) * .035 * H * t, Math.sin(t * 5) * .04 * H, H * .86 * (t - .10 * t * t) - (i ? 0 : .5)); });
    g.tube(L, L.map((_, i) => w * (1 - .78 * (i / 10) ** 1.1)), near ? 10 : 5, .6, near ? 1.3 : .8, H);
    const N = 7; for (let k = 0; k < N; k++) { const t = .46 + .54 * k / (N - 1), p = on(L, t), side = (k % 2 ? 1 : -1) * R * (.10 + .20 * r()) * (k === N - 1 ? .2 : 1), out = R * (.92 - .62 * (t - .46) / .54) * (.85 + .3 * r()), e = p.clone().add(lee(out * .62, side, out * (.05 + .10 * r()))), m = p.clone().lerp(e, .5).addScaledVector(UP, -.02 * H);
      g.tube([on(L, t - .04), m, e], [w * .42, w * .28, w * .08], near ? 5 : 3, .5, 0, H); plate(g, e, out * .60, R * (.30 - .10 * (t - .46)), H * .075, per, z, SPRAY.small, H, r); }
    if (near) for (let k = 0; k < 4; k++) { const p = on(L, .30 + .13 * k), a = lee(-.4 - .4 * r(), (r() - .5) * 1.6, .25 + .3 * r()).multiplyScalar(H * .09); g.tube([p, p.clone().add(a.clone().multiplyScalar(.6)), p.clone().add(a)], [w * .3, w * .18, w * .04], 4, .5, 0, H); }      // (dead stubs to windward)
  },
  windnire(g, { H, R, r, detail, SPRAY }) {
    const near = detail === 0, n = [340, 70, 130][detail], z = R * [.115, .25, .185][detail];
    for (let k = 0; k < (near ? 6 : 3); k++) { const s = (k / 5 - .5) * R * .8, a = lee(-R * .30 + r() * .3, s * .3, -.3), m = lee(R * .02, s * .7, H * .36), e = lee(R * (.35 + .3 * r()), s, H * (.55 + .2 * r())); g.tube([a, m, e], [H * .030, H * .022, H * .008], near ? 5 : 3, .5, .4, H); }
    for (let k = 0; k < n; k++) { const u = -1 + 2 * ((k + r()) / n), top = H * (.20 + .80 * clamp((u + 1) / 1.45) ** .75) * (u > .55 ? 1 - .75 * ((u - .55) / .45) ** 2 : 1), w = R * .72 * Math.sqrt(Math.max(.05, 1 - u * u)), s = (2 * r() - 1), edge = Math.sqrt(1 - s * s), y = top * edge * (.80 + .22 * r()) * (.94 + .10 * Math.sin(u * 9 + s * 4)); if (y < .12) continue;
      g.card(lee(u * R, s * w, y), lee(-.5 + r() * .5, s, .8).normalize(), z * (.75 + .5 * r()), r() * 6.283, SPRAY.small, lee(-.35, s * .7, .8).normalize(), clamp(.30 + .62 * (y / H) + .15 * r(), .18, 1), r(), H); }
  },
  windalamo(g, { H, R, r, detail, SPRAY }) {
    const near = detail === 0, bow = H * (.15 + .08 * r()), L = Array.from({ length: 11 }, (_, i) => { const t = i / 10; return lee(bow * t ** 2.1, Math.sin(t * 4) * .012 * H, H * .97 * t - (i ? 0 : .5)); }), n = [560, 120, 230][detail], w = H * .015;
    g.tube(L, L.map((_, i) => w * (1 - .88 * (i / 10))), near ? 8 : 5, .5, .6, H);
    for (let k = 0; k < n; k++) { const t = .12 + .88 * (k + r()) / n, p = on(L, t), a = k * GOLD + r() * .7, lump = .80 + .30 * Math.sin(t * 21 + Math.cos(a) * 1.6), rad = R * Math.min(1, (t - .08) * 5) * (1 - t ** 2.6) ** .7 * lump * (.66 + .42 * r()), o = lee(Math.cos(a) * (Math.cos(a) > 0 ? 1.35 : .62), Math.sin(a) * .9, .3); g.card(p.clone().addScaledVector(o, rad), o.clone().add(v3((r() - .5) * .9, r() * .4, (r() - .5) * .9)).normalize(), (R * .25 + H * .007) * (detail === 1 ? 1.7 : 1.05), 1.57 + (r() - .5) * .9, SPRAY.small, o.clone().normalize(), clamp(.34 + .45 * r() + .22 * t, .2, 1), r(), H, 1.3); }
  },
  windseco(g, { H, r, detail }) {
    const near = detail === 0, lean = .38 + .22 * r(), w = H * .036, L = Array.from({ length: 10 }, (_, i) => { const t = i / 9; return lee(H * lean * (.25 * t + .75 * t ** 1.6) + Math.sin(t * 8 + r()) * .03 * H * t, Math.sin(t * 5.5) * .05 * H, H * .92 * t - (i ? 0 : .5)); });
    g.tube(L, L.map((_, i) => w * (1 - .80 * (i / 9))), near ? 9 : 5, .8, near ? 1.4 : .8, H);
    const n = [11, 5, 8][detail]; for (let k = 0; k < n; k++) { const t = .30 + .66 * k / n, p = on(L, t), l = H * (.40 - .28 * t) * (.7 + .6 * r()), d = lee(.75, (k % 2 ? 1 : -1) * (.3 + .7 * r()), .35 + .3 * r()).normalize(), m = p.clone().addScaledVector(d, l * .5).addScaledVector(UP, -.04 * l), e = p.clone().addScaledVector(d, l).addScaledVector(UP, .12 * l), q = w * (.46 - .28 * t); g.tube([p, m, e], [q, q * .65, q * .15], near ? 5 : 3, .8, 0, H);
      if (near) { const f = e.clone().lerp(m, .5), h = f.clone().addScaledVector(lee(.6, (k % 2 ? -1 : 1) * .5, .6), l * .34); g.tube([f, f.clone().lerp(h, .55), h], [q * .45, q * .3, q * .06], 3, .8, 0, H); } }
  },
};
