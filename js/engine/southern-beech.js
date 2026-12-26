// Mountain beech of the Southern Alps in summer: thin grey stems, small dark leaves in flat layers with sky between them (the form of lenga-trees.js, its cousin over the ocean, in green), and a young one for the wood's edge; the Lombardy poplars of the sheep stations, slim and dark green.
// By name only: a route has them by naming them in its ENGINE_ROUTES entry, trees: { tawhairiki0: 'southbeech' }. Joined to the engine at the foot of more-trees.js. [aoraki treatment, 26 Dec 2026]
import * as THREE from '../../vendor/three.js';
const v3 = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), UP = v3(0, 1, 0), clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), GOLD = 2.39996;
/** name → [form, height, reach, leaves' colour (linear)], as in species.js */
export const BEECH_KINDS = { southbeech: ['beechlayers', 13, 3.5, [.062, .092, .032]], southbeechyoung: ['beechlayers', 7, 2.3, [.078, .112, .036]],
  southpoplar: ['column', 21, 1.2, [.050, .082, .030]] };
/** One spray of small leaves on its bough: narrow, a little ragged, hanging at its tip. */
function spray(g, c, d, long, wide, thick, n, size, kind, H, r) {
  const s = v3(-d.z, 0, d.x), bow = r() * .3; for (let k = 0; k < n; k++) { const q = Math.sqrt((k + .5) / n), a = k * GOLD + r() * .6, u = Math.cos(a) * q, w = Math.sin(a) * q * (1 - .35 * Math.max(0, u)), top = r(), ragged = .70 + .55 * r(); const p = c.clone().addScaledVector(d, u * long * ragged).addScaledVector(s, w * wide * ragged); p.y += (top - .5) * thick * (1.3 - q * .7) - (.10 + bow) * long * q * q;
    g.card(p, v3((r() - .5) * 1.5, 1, (r() - .5) * 1.5).normalize(), size * (.70 + .6 * r()), r() * 6.283, kind, v3(d.x * u * .7 + s.x * w * .7, .66, d.z * u * .7 + s.z * w * .7).normalize(), clamp(.26 + .50 * top + .22 * q, .12, 1), r(), H, 1.2); }
}
export const BEECH_FORMS = {
  /** Small dark leaves in many thin layers, one over the other, with sky between them; the crown a tall egg, not an umbrella. */
  beechlayers(g, { H, R, r, detail, SPRAY }) {
    const near = detail === 0, w = H * .0165, push = .03 + .05 * r(), sway = (r() - .5) * .05, L = Array.from({ length: 11 }, (_, i) => { const t = i / 10; return v3(H * push * t ** 2 + Math.sin(t * 5 + r() * .4) * .010 * H, H * .95 * t - (i ? 0 : .5), H * sway * t + Math.sin(t * 7) * .008 * H); }), on = (t) => { const f = clamp(t) * 10, i = Math.min(9, Math.floor(f)); return L[i].clone().lerp(L[i + 1], f - i); };
    g.tube(L, L.map((_, i) => w * (1 - .82 * (i / 10) ** 1.1)), near ? 9 : 5, .5, near ? 1.35 : .8, H); const N = [40, 18, 22][detail], per = [52, 15, 30][detail], z = R * [.066, .21, .150][detail];
    for (let k = 0; k < N; k++) { const t = .20 + .78 * (k + .6 * r()) / N, q = clamp((t - .20) / .78), a = k * GOLD + r() * .9, d = v3(Math.cos(a), 0, Math.sin(a)), out = R * (.30 + .72 * Math.sin(Math.PI * (.16 + .74 * q)) ** 1.2) * (.62 + .52 * r()), p = on(t), e = p.clone().addScaledVector(d, out * .58); e.y += out * (.16 + .26 * q); const m = p.clone().lerp(e, .5); m.y -= .010 * H;
      if (near ? k % 2 : k % 3 === 0) g.tube([on(t - .03), m, e], [w * .40, w * .24, w * .06], near ? 5 : 3, .5, 0, H); spray(g, e, d, out * .58, out * .46, H * .062, per, z, SPRAY.small, H, r); }
    spray(g, on(1), v3(1, 0, 0), R * .30, R * .26, H * .08, per, z, SPRAY.small, H, r);
  },
};
export const BEECH_BARK = { beechlayers: ['#7d776c', '#474139'] };
export const BEECH_CROWNS = { beechlayers: { bare: .24 } };
