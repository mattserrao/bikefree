// The Canary Islands' own palm for the engine: a stout trunk set with the scars of old fronds, a ball of cut stubs under the crown, a dense head of long arching plumes. [timanfaya treatment, 25 Dec 2026]
// New names only: trees: { palmizio0: 'palmacanaria', palmizio1: 'palmajoven' } in a route's ENGINE_ROUTES entry (Teide, Masca, Santorini, Marrakech, any warm town). Joined by the lines at the foot of more-trees.js.
import * as THREE from '../../vendor/three.js';
import { stem } from './gum-trees.js';
const v3 = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), UP = v3(0, 1, 0);

/** name → [form, height, reach, leaves' colour (linear)], as in species.js */
export const CANARY_KINDS = { palmacanaria: ['canarypalm', 12.5, 4.1, [.058, .112, .030]], palmajoven: ['canarypalm', 7.8, 3.9, [.066, .124, .034]] };
export const CANARY_BARK = { canarypalm: ['#8a7762', '#5f4e3e'] };
export const CANARY_CROWNS = { canarypalm: { bare: .70 } };
export const CANARY_FORMS = {
  canarypalm(g, { H, R, r, detail }) {
    const near = detail === 0, y1 = H - R * .72, w = .34 + H * .008, lean = (r() - .5) * .5, at = (y) => v3(lean * (y / H) ** 2, y, 0);
    stem(g, [-.4, .25, y1 * .3, y1 * .62, y1 * .9, y1 + .25].map(at), [1.5, 1.18, 1.0, .98, 1.12, 1.3].map((k) => w * k), near ? 11 : 6, H, { flare: .2, sag: .7, light: 1 });
    // the ball of old stubs
    const m = near ? 26 : detail === 1 ? 10 : 14; for (let k = 0; k < m; k++) { const a = k * 2.39996, t = k / m, y = y1 - .55 + t * 1.15, q = w * (1.55 - .5 * Math.abs(t - .4)), o = v3(Math.cos(a), .35, Math.sin(a)).normalize(), s = v3(-Math.sin(a), 0, Math.cos(a)), c = at(y).add(v3(o.x * w * .8, 0, o.z * w * .8)), e = at(y).add(v3(o.x * q * 1.25, .22, o.z * q * 1.25)); const p = [[c, -1], [c, 1], [e, 1], [e, -1]].map(([b, d]) => g.v(b.clone().addScaledVector(s, d * w * .26), o, 3.5 / 4, .75, [.9, .3, .2, 0])); g.q(p[0], p[1], p[2], p[3]); }
    const top = at(y1 + .45), n = [54, 24, 34][detail]; for (let k = 0; k < n; k++) {
      const a = k * 2.39996 + r() * .3, age = k / n, el = 1.38 - age * 1.95, d = v3(Math.cos(a) * Math.cos(el), Math.sin(el), Math.sin(a) * Math.cos(el)), L = R * (1.02 + .2 * r()) * (1 - .14 * age), seg = detail === 1 ? 3 : 5, wd = L * .135, s = v3(-Math.sin(a), 0, Math.cos(a)); let prev = null;
      for (let i = 0; i <= seg; i++) { const t = i / seg, c = top.clone().addScaledVector(d, L * t).addScaledVector(UP, -(.50 + age * .16) * L * t * t), ln = v3(d.x * t, 1 - .5 * t, d.z * t).normalize(), e = .02, row = [-1, 0, 1].map((b) => g.v(c.clone().addScaledVector(s, b * wd * (1 - .25 * t)).addScaledVector(UP, -Math.abs(b) * wd * .55), v3().copy(ln).addScaledVector(s, b * .5).normalize(), (3 + e + (1 - 2 * e) * t) / 4, (1 + e + (1 - 2 * e) * (b + 1) / 2) / 2, [.45 + .5 * t, r(), .55 + .45 * t, 0])); if (prev) { g.q(prev[0], row[0], row[1], prev[1]); g.q(prev[1], row[1], row[2], prev[2]); } prev = row; }
    }
  },
};
