// The lenga of a sheltered Patagonian valley in the last week of April: tall and thin-stemmed, small leaves in flat layers with sky between them, a head the wind has pushed a little to one side; gold, amber and red.
// And what is left of it at the treeline: a flag, then a mat no higher than a knee (the forms of steppe-trees.js in autumn colours). New names only: a route has them by naming them in its ENGINE_ROUTES entry,
// trees: { lengaoro0: 'aysengold' }. Joined to the engine at the foot of more-trees.js. [castillo treatment, 24 Dec 2026]
// Look at them: node tools/showcase/rshoot.mjs castillo --line "t.jpg::aysengold,aysenamber,aysenred,aysenyoung,aysenlone,aysenflag,aysenmat::{}"
import * as THREE from '../../vendor/three.js';

const v3 = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), UP = v3(0, 1, 0), clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), GOLD = 2.39996;
/** name → [form, height, reach, leaves' colour (linear)], as in species.js */
export const LENGA_KINDS = {
  aysengold: ['lengalayers', 15.5, 3.5, [.47, .268, .034]], aysenamber: ['lengalayers', 13.5, 3.3, [.41, .170, .026]], aysenred: ['lengalayers', 12, 3.1, [.300, .062, .022]], aysenyoung: ['lengalayers', 7.5, 2.1, [.44, .225, .030]],
  aysenlone: ['windlenga', 9.2, 6.0, [.42, .185, .028]], aysenflag: ['windlenga', 5.2, 3.6, [.36, .125, .024]], aysenmat: ['windnire', 1.5, 1.62, [.235, .062, .022]], aysennire: ['windnire', 2.9, 2.5, [.33, .115, .024]],
};
export const LENGA_BARK = { lengalayers: ['#9d968a', '#5a534a'] };
export const LENGA_CROWNS = { lengalayers: { bare: .34 } };

const on = (L, t) => { const f = clamp(t) * (L.length - 1), i = Math.min(L.length - 2, Math.floor(f)); return L[i].clone().lerp(L[i + 1], f - i); };
/** One layer: a flat uneven plate of leaves on its bough, lit above, in shade below. */
function layer(g, c, d, long, wide, thick, n, size, spray, H, r) {
  const s = v3(-d.z, 0, d.x); for (let k = 0; k < n; k++) { const q = Math.sqrt((k + .5) / n), a = k * GOLD + r() * .5, u = Math.cos(a) * q, w = Math.sin(a) * q, top = r(), edge = .82 + .30 * Math.sin(a * 3 + c.y); const p = c.clone().addScaledVector(d, u * long * edge).addScaledVector(s, w * wide * edge); p.y += (top - .5) * thick * (1.2 - q * .8) - .10 * long * q * q;
    g.card(p, v3((r() - .5) * 1.1, 1, (r() - .5) * 1.1).normalize(), size * (.72 + .56 * r()), r() * 6.283, spray, v3(d.x * u * .6 + s.x * w * .6, .72, d.z * u * .6 + s.z * w * .6).normalize(), clamp(.34 + .46 * top + .20 * q, .16, 1), r(), H, 1.2); }
}
export const LENGA_FORMS = {
  lengalayers(g, { H, R, r, detail, SPRAY }) {
    const near = detail === 0, w = H * .0165, push = .05 + .06 * r(), sway = (r() - .5) * .05, L = Array.from({ length: 11 }, (_, i) => { const t = i / 10; return v3(H * push * t ** 2.4 + Math.sin(t * 5 + r() * .4) * .010 * H, H * .94 * t - (i ? 0 : .5), H * sway * t + Math.sin(t * 7) * .008 * H); });
    g.tube(L, L.map((_, i) => w * (1 - .80 * (i / 10) ** 1.15)), near ? 9 : 5, .5, near ? 1.25 : .7, H); const N = [27, 12, 17][detail], per = [58, 15, 30][detail], z = R * [.104, .29, .185][detail];
    for (let k = 0; k < N; k++) { const t = .27 + .71 * (k + .5 * r()) / N, a = k * GOLD + r() * .8, d = v3(Math.cos(a), 0, Math.sin(a)), q = clamp((t - .27) / .71), out = R * (.44 + .66 * Math.sin(Math.PI * (.20 + .66 * q))) * (.66 + .5 * r()) * (k % 4 === 3 ? .58 : 1), p = on(L, t), e = p.clone().addScaledVector(d, out * .62); e.y += out * (.10 + .24 * q);
      const m = p.clone().lerp(e, .5); m.y -= .012 * H; if (k % 2) g.tube([on(L, t - .03), m, e], [w * .44, w * .28, w * .07], near ? 5 : 3, .5, 0, H); layer(g, e, d, out * .60, out * .56, H * .050, per, z, SPRAY.small, H, r); }
    layer(g, on(L, 1), v3(1, 0, 0), R * .40, R * .32, H * .055, Math.round(per * .8), z, SPRAY.small, H, r);
    if (near) for (let k = 0; k < 4; k++) { const p = on(L, .17 + .05 * k), a = k * 2.1 + r(), d = v3(Math.cos(a), .25, Math.sin(a)).multiplyScalar(H * .055); g.tube([p, p.clone().addScaledVector(d, .6), p.clone().add(d).addScaledVector(UP, -.004 * H)], [w * .22, w * .14, w * .03], 4, .5, 0, H); }      // (dead twigs under the crown)
  },
};
