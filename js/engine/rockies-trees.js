// The trees of the Canadian Rockies in late September, by name only (as north-trees.js): larches in full gold, slim spruce and fir of the high valleys, lodgepole pine on a bare pole, aspen turned, and what a fire leaves. [icefields treatment, 26 Dec 2026]
// A route has them by naming them in its ENGINE_ROUTES entry, trees: { larch0: 'goldlarch' }. Look at them: node tools/showcase/rshoot.mjs icefields --line "t.jpg::goldlarch,engelmann,slimfir,polepine,fallaspen,charredspar,charredtree::{}"
import * as THREE from '../../vendor/three.js';
const v3 = (x, y, z) => new THREE.Vector3(x, y, z);
/** name → [form, height, reach, leaves' colour (linear)], as in species.js */
export const ROCKIES_KINDS = {
  goldlarch: ['spire', 14.5, 3.1, [.66, .385, .035]], goldlarchlow: ['spire', 9, 2.4, [.70, .43, .05]], engelmann: ['spire', 19, 2.5, [.042, .074, .042]], slimfir: ['spire', 13.5, 1.75, [.050, .092, .056]],
  polepine: ['spire', 17, 1.55, [.062, .098, .036]], fallaspen: ['birch', 11.5, 2.3, [.62, .42, .045]], younglarch: ['spire', 3.6, 1.15, [.60, .36, .040]], youngfir: ['spire', 2.7, .85, [.050, .092, .050]], charredspar: ['charpole', 14.5, .9, [.1, .1, .1]], charredtree: ['charpole', 10, 1.5, [.1, .1, .1]],
};
export const ROCKIES_BARK = { goldlarch: ['#7a5f4c', '#45352b'], goldlarchlow: ['#7a5f4c', '#45352b'], charredspar: ['#3a3431', '#12100f'], charredtree: ['#4a433f', '#171412'] };
/** A conifer after the fire: a thin black pole that leans a little, stubs of its boughs, its top snapped off on some. */
export const ROCKIES_FORMS = {
  charpole(g, { H, r, detail }) {
    const n = 6, S = [8, 5, 4][detail], a = r() * 6.283, lean = .02 + .05 * r(), snapped = r() < .35 ? .62 + .2 * r() : 1, R = H * .0125 + .045, at = (t) => v3(Math.cos(a) * lean * H * t * t + .05 * Math.sin(t * 9 + a), H * t, Math.sin(a) * lean * H * t * t + .05 * Math.cos(t * 7 + a)), P = [], W = [];
    for (let i = 0; i <= n; i++) { const t = snapped * i / n; P.push(at(t)); W.push(R * (1 - .82 * t)); } g.tube(P, W, S, .55, .5, H); const m = [26, 9, 5][detail];
    for (let k = 0; k < m; k++) { const t = .22 + (snapped - .24) * (k + r()) / m, b = r() * 6.283, L = H * (.035 + .085 * r()) * (1.15 - t), p = at(t), q = p.clone().add(v3(Math.cos(b) * L, -L * (.05 + .35 * r()), Math.sin(b) * L)); g.tube([p, p.clone().lerp(q, .55).add(v3(0, L * .08, 0)), q], [R * .30, R * .2, .008], 3, .5, 0, H); }
  },
};
