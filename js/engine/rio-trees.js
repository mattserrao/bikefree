// Rio's trees for the engine: the royal palms of the Botanical Garden, sea almonds in flat layers on the beach, and the wet Atlantic forest of the Tijuca hills, with the purple quaresmeira in flower. [rio treatment, 24 Dec 2026]
// New names only: a route has them by naming them in its ENGINE_ROUTES entry, trees: { palma0: 'palmaimperial' }. Forms are rain-trees.js', paramo-trees.js' and more-trees.js' own, but for the royal palm.
// Joined to the engine by the lines at the foot of more-trees.js. Look at them: node tools/showcase/rshoot.mjs rio --line "t.jpg::palmaimperial,matagrande,embauba::{}"
import * as THREE from '../../vendor/three.js';
import { stem } from './gum-trees.js';
const v3 = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), UP = v3(0, 1, 0);

/** name → [form, height, reach, leaves' colour (linear), 'bloom'?], as in species.js */
export const RIO_KINDS = {
  palmaimperial: ['royalpalm', 27, 5.0, [.052, .118, .026]],      // Roystonea: a pillar, a green shaft, a mop of plumes
  amendoeira: ['layered', 8.6, 4.7, [.075, .150, .030]],          // the sea almond's flat storeys
  matagrande: ['shade', 21, 8.4, [.034, .086, .022]],             // the forest's roof
  copamata: ['round', 16, 6.0, [.048, .112, .026]],
  embauba: ['cecropia', 15, 5.0, [.20, .27, .17]],                // pale among the dark crowns, seen from far off
  samambaiacu: ['softfern', 6.2, 3.7, [.085, .190, .040]],        // the tree fern
  submata: ['thicket', 4.4, 2.8, [.046, .104, .024]],             // what stands under them
  quaresmeira: ['round', 9.5, 4.4, [.235, .070, .330], 'bloom'],
  bambumata: ['guadual', 14, 5.6, [.110, .180, .045]],
};
export const RIO_BARK = { royalpalm: ['#c9c4b6', '#a19b8c'] };
export const RIO_CROWNS = { royalpalm: { bare: .80 } };

/** form → (g: the growing mesh, o: { H, R, r (random), detail 0 near · 1 middle · 2 for the card }) */
export const RIO_FORMS = {
  royalpalm(g, { H, R, r, detail }) {
    const near = detail === 0, y1 = H * .78, y2 = H * .86, w = H * .0135, lean = (r() - .5) * .10; const at = (y) => v3(lean * (y / H) ** 2 * H * .1, y, 0);
    stem(g, [-.4, H * .02, H * .12, H * .34, H * .60, y1].map(at), [1.42, 1.25, .98, 1.10, .92, .74].map((k) => w * k), near ? 12 : 7, H, { flare: .25, sag: .75, light: 1 });
    // the green shaft the plumes grow from: narrow upright leaves closed round it
    const m = near ? 9 : 5; for (let k = 0; k < m; k++) { const a = (k / m) * 6.283, o = v3(Math.cos(a), 0, Math.sin(a)), s = v3(-o.z, 0, o.x); let q = null; for (const [y, d, b] of [[y1 - .1, w * .92, 1.1], [(y1 + y2) / 2, w * .80, 1.05], [y2 + H * .015, w * .34, .7]]) { const c = at(y).addScaledVector(o, d), n = o.clone().addScaledVector(UP, .15).normalize(), nq = [-1, 1].map((e) => g.v(c.clone().addScaledVector(s, e * w * b * 6.283 / m * .55), n, (3.4 + e * .1) / 4, .75, [.95, .35, .15, 0])); if (q) g.q(q[0], nq[0], nq[1], q[1]); q = nq; } }
    const top = at(y2 - H * .005), n = [24, 17, 21][detail]; for (let k = 0; k < n; k++) {
      const a = k * 2.39996 + r() * .3, age = k / n, el = 1.30 - age * 1.62, d = v3(Math.cos(a) * Math.cos(el), Math.sin(el), Math.sin(a) * Math.cos(el)), L = R * (.92 + .22 * r()), seg = detail === 1 ? 2 : 4, wd = L * .20, s = v3(-Math.sin(a), 0, Math.cos(a)); let prev = null;
      for (let i = 0; i <= seg; i++) { const t = i / seg, c = top.clone().addScaledVector(d, L * t).addScaledVector(UP, -(.42 + age * .22) * L * t * t), ln = v3(d.x * t, 1 - .5 * t, d.z * t).normalize(), e = .02, row = [-1, 0, 1].map((b) => g.v(c.clone().addScaledVector(s, b * wd).addScaledVector(UP, -Math.abs(b) * wd * .30), v3().copy(ln).addScaledVector(s, b * .45).normalize(), (3 + e + (1 - 2 * e) * t) / 4, (1 + e + (1 - 2 * e) * (b + 1) / 2) / 2, [.5 + .5 * t, r(), .6 + .4 * t, 0])); if (prev) { g.q(prev[0], row[0], row[1], prev[1]); g.q(prev[1], row[1], row[2], prev[2]); } prev = row; }
    }
  },
};
