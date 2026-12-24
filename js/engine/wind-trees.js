// Trees of a coast where the wind never stops: low, their trunks bent over, their crowns combed out downwind, all leaning the same way. (23 Dec 2026, the Atlantic Road)
// New names only: a route has them by naming them in its ENGINE_ROUTES entry, trees: { bjork0: 'vindbjork' }. They lean to the east-north-east, the way swell-bursts.js lets its spray drift.
// Joined to the engine at the foot of more-trees.js; trees.js turns every one the same way (WINDWARD). Look at them: node tools/showcase/rshoot.mjs atlantic --line "t.jpg::vindbjork,vindfuru::{}"
import * as THREE from '../../vendor/three.js';

const v3 = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), UP = v3(0, 1, 0), clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), GOLD = 2.39996;
/** which way they lean: metres east, south */
export const LEE = [.86, -.51];
/** forms that are planted all turned the same way, but for a little */
export const WINDWARD = /^wind/;

/** name → [form, height, reach, leaves' colour (linear)], as in species.js */
export const WIND_KINDS = {
  vindbjork: ['windbirch', 5.4, 3.3, [.086, .130, .036]],      // downy birch and rowan, several stems from one foot
  vindfuru: ['windpine', 6.6, 3.7, [.040, .066, .030]],        // a pine flagged by the salt: flat dark plates, all on the lee side
};
export const WIND_BARK = { windbirch: ['#b9b3a6', '#4f473d'], windpine: ['#83604a', '#4b3a30'] };
export const WIND_CROWNS = { windbirch: { bare: .26 }, windpine: { bare: .34 } };

/** A trunk that rises, then gives way: i of n points        */
const bent = (H, lean, r, n = 9, foot = v3(), spin = 0) => { const wx = (r() - .5) * .07 * H, wz = (r() - .5) * .07 * H, c = Math.cos(spin), s = Math.sin(spin), lx = LEE[0] * c - LEE[1] * s, lz = LEE[0] * s + LEE[1] * c; return Array.from({ length: n + 1 }, (_, i) => { const t = i / n, q = lean * H * (.10 * t + .90 * t ** 1.9), w = Math.sin(t * 6.2) * t; return v3(foot.x + lx * q + wx * w, H * (t - .16 * lean * t * t) - (i ? 0 : .6), foot.z + lz * q + wz * w); }); };
const on = (L, t) => { const f = clamp(t) * (L.length - 1), i = Math.min(L.length - 2, Math.floor(f)); return L[i].clone().lerp(L[i + 1], f - i); };
/** A cushion of leaves at c, longer downwind than across. */
function cushion(g, c, br, long, flat, n, size, spray, mid, reach, H, r) {
  for (let k = 0; k < n; k++) { const y = 1 - 1.75 * ((k + r()) / n), q = Math.sqrt(Math.max(0, 1 - y * y)), a = k * GOLD + r(), o = v3(Math.cos(a) * q, y, Math.sin(a) * q), s = .55 + .55 * r(), along = (o.x * LEE[0] + o.z * LEE[1]) * (long - 1), p = c.clone().add(v3((o.x + LEE[0] * along) * br * s, o.y * br * s * flat, (o.z + LEE[1] * along) * br * s));
    const out = p.clone().sub(mid), rel = clamp(out.length() / reach), ln = o.clone().multiplyScalar(.55).addScaledVector(out.normalize(), .4).addScaledVector(UP, .36).normalize(), ao = clamp((.36 + .48 * (y * .5 + .5)) * (.55 + .52 * rel) + .10, .14, 1);
    g.card(p, o.clone().add(v3(r() - .5 + LEE[0] * .3, (r() - .5) * .8, r() - .5 + LEE[1] * .3)).normalize(), size * (.75 + .5 * r()), r() * 6.283, spray, ln, ao, r(), H); }
}
export const WIND_FORMS = {
  windbirch(g, { H, R, r, detail, SPRAY }) {
    const near = detail === 0, stems = [3, 2, 3][detail], mid = v3(LEE[0] * R * .5, H * .62, LEE[1] * R * .5), per = [54, 15, 26][detail], z = R * [.155, .30, .215][detail];
    for (let s = 0; s < stems; s++) {
      const h = H * [1, .82, .70][s], a = s * 2.1 + r(), L = bent(h, .50 + .14 * r() + s * .07, r, 9, v3(Math.cos(a) * .16 * s, 0, Math.sin(a) * .16 * s), (r() - .5) * .8 * (s ? 1 : .3)), w = H * [.026, .020, .017][s];
      g.tube(L, L.map((_, i) => w * (1 - .84 * (i / 9) ** 1.05)), near ? 9 : 4, .6, near ? 1.1 : .6, H); const n = [8, 6, 5][s];
      for (let k = 0; k < n; k++) { const t = .36 + .64 * (k + .6) / n, p = on(L, t), b = k * GOLD + r(), out = R * .34 * (1.05 - .5 * t) * (k % 3 ? 1 : .5), e = v3(p.x + Math.cos(b) * out * .8 + LEE[0] * out * .9, p.y + out * (.25 + .3 * r()), p.z + Math.sin(b) * out * .8 + LEE[1] * out * .9); if (near) g.tube([on(L, t - .1), p.clone().lerp(e, .5), e], [w * .4, w * .28, w * .1], 4, .5, 0, H); cushion(g, e, R * (.25 + .10 * r()), 1.45, .62, per, z, SPRAY.small, mid, R * 1.15, H, r); }
    }
  },
  windpine(g, { H, R, r, detail, SPRAY }) {
    const near = detail === 0, L = bent(H, .46 + .12 * r(), r, 10), w = H * .031, mid = v3(LEE[0] * R * .6, H * .66, LEE[1] * R * .6), per = [58, 17, 28][detail], z = R * [.165, .31, .22][detail];
    g.tube(L, L.map((_, i) => w * (1 - .80 * (i / 10) ** 1.15)), near ? 10 : 5, .55, near ? 1.15 : .7, H);
    for (let k = 0; k < 9; k++) { const t = .42 + .56 * (k + .4) / 9, p = on(L, t), side = (k % 2 ? 1 : -1) * (.30 + .75 * r()), c = Math.cos(side), s = Math.sin(side), d = v3(LEE[0] * c - LEE[1] * s, .12, LEE[0] * s + LEE[1] * c), out = R * (.92 - .55 * (t - .42)) * (.62 + .4 * r()), e = p.clone().addScaledVector(d, out); g.tube([on(L, t - .03), p.clone().addScaledVector(d, out * .5).addScaledVector(UP, -.03 * H), e], [w * .42, w * .30, w * .1], near ? 5 : 3, .5, 0, H);
      cushion(g, e, R * (.26 + .08 * r()), 1.5, .36, per, z, SPRAY.tuft, mid, R * 1.2, H, r); if (k % 2 === 0) cushion(g, p.clone().addScaledVector(d, out * .48).addScaledVector(UP, .04 * H), R * .20, 1.5, .36, Math.round(per * .5), z, SPRAY.tuft, mid, R * 1.2, H, r); }
    cushion(g, on(L, 1), R * .27, 1.6, .42, per, z, SPRAY.tuft, mid, R * 1.2, H, r);
  },
};
