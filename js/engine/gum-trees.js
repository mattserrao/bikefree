// Australia's mountain trees for the engine: pale ash as straight as masts, ghost ash after a fire, candlebark, twisted snow gums and a soft tree fern
// with its skirt of old fronds (23 Dec 2026, Falls Creek). New names only: a route has them by naming them in its ENGINE_ROUTES entry, trees: { alpineash0: 'paleash' }.
// Joined to the engine by the lines at the foot of more-trees.js. Look at them: node tools/showcase/rshoot.mjs falls --line "t.jpg::paleash,snowgumold::{}"
import * as THREE from '../../vendor/three.js';

const v3 = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), UP = v3(0, 1, 0), clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), GOLD = 2.39996;

/** name → [form, height, reach, leaves' colour (linear)], as in species.js */
export const GUM_KINDS = {
  paleash: ['ash', 46, 5.6, [.098, .132, .066]],            // a grown alpine or mountain ash
  poleash: ['ash', 31, 3.3, [.108, .148, .072]],            // a young one, thin, in the crowd
  ghostash: ['ghost', 36, 3.6, [.08, .10, .05]],            // killed by a fire years ago: silver, bare, still standing
  candlebark: ['candle', 25, 7.0, [.108, .144, .080]],      // the open gum of the valley paddocks
  snowgumold: ['snowgum', 7.6, 5.0, [.108, .140, .088]],    // low, many-stemmed, bent by snow and wind
  snowgumtall: ['snowgum', 11.5, 5.4, [.100, .134, .080]],  // where the forest thins out below the top
  softfern: ['softfern', 4.0, 3.5, [.105, .215, .048]],     // under 4.5 m as planted, so the planting rule leaves every one
};
export const GUM_BARK = { ash: ['#efe8d8', '#c3b7a2'], ghost: ['#d6d2c8', '#9d978c'], candle: ['#ece3d2', '#bda992'], snowgum: ['#e9e2d2', '#a8a08c'], softfern: ['#5a4030', '#2e2119'] };
/** only what the cards' shade needs to know of a crown: the share of the height that is bare */
export const GUM_CROWNS = { ash: { bare: .56 }, candle: { bare: .34 }, snowgum: { bare: .34 }, softfern: { bare: .6 }, ghost: { bare: .9 } };

/** A stem with a flared, fluted foot. sockM: how high the rough, dark old bark reaches before the smooth pale bark begins. */
export function stem(g, pts, rad, S, H, { sockM = 0, flare = 0, sag = .5, light = 1 } = {}) {
  let q = null; const X = v3(), Y = v3(), n = pts.length - 1, side = v3(1, 0, 0);
  for (let i = 0; i <= n; i++) {
    const d = v3().subVectors(pts[Math.min(i + 1, n)], pts[Math.max(i - 1, 0)]).normalize(), nq = []; X.copy(side).addScaledVector(d, -side.dot(d)).normalize(); side.copy(X); Y.crossVectors(d, X);
    const y = pts[i].y, foot = flare * Math.exp(-Math.max(0, y) / (rad[0] * 2.1));
    for (let j = 0; j <= S; j++) {
      const a = (j / S) * 6.283, o = v3().addScaledVector(X, Math.cos(a)).addScaledVector(Y, Math.sin(a)), k = rad[i] * (1 + foot * (.62 + .38 * Math.cos(a * 5 + 1) + .14 * Math.cos(a * 9)));
      const ragged = sockM * (1 + .22 * Math.sin(a * 3 + 1) + .12 * Math.sin(a * 7)), up = sockM ? clamp((y - ragged * .62) / (ragged * .55)) : 1;   // 0 rough bark, 1 smooth
      nq.push(g.v(pts[i].clone().addScaledVector(o, k), o.clone().addScaledVector(UP, foot * .3).normalize(), (j / S) * (sockM ? 1 + (1 - up) : 1), up < 1 ? .12 + up * 1.4 : y, [(sag + (light - sag) * up), .5, clamp(y / H) ** 1.6, -1]));
    }
    if (q) for (let j = 0; j < S; j++) g.q(q[j], q[j + 1], nq[j + 1], nq[j]); q = nq;
  }
}
/** Leaves round the end of a twig at c, loose and see-through: a few fine sprays inside, long gum leaves hanging outside. */
function tuftOf(g, c, br, flat, n, size, SPRAY, mid, reach, H, r) {
  const a0 = r() * 6.283; for (let k = 0; k < n; k++) {
    const y = 1 - 1.75 * ((k + r()) / n), q = Math.sqrt(Math.max(0, 1 - y * y)), a = k * GOLD + a0, s = .35 + .85 * r(), o = v3(Math.cos(a) * q, y, Math.sin(a) * q), p = c.clone().add(v3(o.x * br * s, o.y * br * s * flat - (r() < .3 ? br * .35 * r() : 0), o.z * br * s)), hang = k % 5 > 1;
    const out = p.clone().sub(mid), rel = clamp(out.length() / reach), ln = o.clone().multiplyScalar(.6).addScaledVector(out.normalize(), .45).addScaledVector(UP, .34).normalize(), ao = clamp((.40 + .44 * (y * .5 + .5)) * (.6 + .5 * rel) + .10, .16, 1);
    g.card(p, o.clone().setY(hang ? o.y * .25 : o.y).add(v3(r() - .5, (r() - .5) * .5, r() - .5)).normalize(), size * (hang ? 1.18 : .86) * (.7 + .6 * r()), hang ? (r() - .5) * 1.1 : r() * 6.283, hang ? SPRAY.long : SPRAY.fine, ln, ao, r(), H);
  }
}
/** A crown's foliage at the end of a limb: small tufts of uneven size, none in line with another. */
export function cushion(g, c, br, flat, n, size, SPRAY, mid, reach, H, r, tufts = 4) { for (let k = 0; k < tufts; k++) { const a = k * GOLD + r() * 6.283, d = k ? br * (.55 + .5 * r()) : 0, q = c.clone().add(v3(Math.cos(a) * d, (r() - .35) * br * flat, Math.sin(a) * d)); tuftOf(g, q, br * (.42 + .34 * r()), flat, Math.max(3, Math.round(n / tufts)), size, SPRAY, mid, reach, H, r); } }
/** A bent limb from p to e, thinner at its end. */
export const limb = (g, p, e, w, S, H, lift = .12) => { const L = p.distanceTo(e), a = p.clone().lerp(e, .38).addScaledVector(UP, -L * lift), b = p.clone().lerp(e, .72).addScaledVector(UP, -L * lift * .5); stem(g, [p, a, b, e], [w, w * .78, w * .52, w * .22], S, H, { sag: .8, light: .9 }); return b; };

/** Straight gums: a long clean bole, limbs rising steeply near the top, leaves in separate airy cushions at their ends. */
function gum(g, { H, R, r, detail, along, trunkLine, SPRAY }, { bare, limbs, per, sock, bend, girth, flat, rise, size, ribbons = 0 }) {
  const near = detail === 0, line = trunkLine(H * .95, bend, r, 12), tr = H * girth; line[0].y = -1.8; line.splice(1, 0, line[0].clone().lerp(line[1], .45), line[0].clone().lerp(line[1], .7));
  stem(g, line, line.map((p) => tr * (1 - .88 * clamp(p.y / H) ** 1.15)), near ? 14 : detail === 1 ? 6 : 9, H, { sockM: H * sock, flare: near ? .85 : .6, sag: .62 });
  const mid = along(line, .5 + bare * .45), n = limbs, m = Math.round(per * [1, .30, .55][detail]), z = size * R * [1, 1.75, 1.35][detail];
  for (let k = 0; k < n; k++) {
    const u = (k + .5) / n, t = bare + (1 - bare) * u * .93, a = k * GOLD + r() * .7, out = R * (.42 + .62 * Math.sin(Math.PI * clamp(.16 + .70 * u))) * (.78 + .36 * r()), p = along(line, t * .97), e = v3(p.x + Math.cos(a) * out, Math.min(H * .985, p.y + out * rise * (.8 + .5 * r())), p.z + Math.sin(a) * out), w = tr * (.30 - .16 * u);
    const b = detail === 1 && k % 2 ? e : limb(g, p, e, w, near ? 5 : 3, H), br = R * (.24 + .16 * r()) * (1.06 - .25 * u); cushion(g, e, br, flat, m, z, SPRAY, mid, R * 1.2, H, r);
    if (b !== e) { const s = e.clone().add(v3(Math.cos(a + 1.5) * br * 1.5, -br * .5 * r(), Math.sin(a + 1.5) * br * 1.5)); if (near) limb(g, b, s, w * .5, 4, H, .05); cushion(g, s, br * .72, flat, Math.round(m * .5), z * .9, SPRAY, mid, R * 1.2, H, r); }
  }
  cushion(g, line.at(-1).clone().addScaledVector(UP, H * .01), R * .34, .8, m, z, SPRAY, mid, R * 1.2, H, r);
  // long strips of last year's bark, hanging from the forks and caught round the bole
  if (near) for (let k = 0; k < ribbons; k++) { const t = bare * (.55 + .5 * r()), p = along(line, t), a = r() * 6.283, w = tr * (1 - .8 * t), L = H * (.05 + .07 * r()), o = v3(Math.cos(a), 0, Math.sin(a)), s = v3(-o.z, 0, o.x); let q = null; for (let i = 0; i <= 4; i++) { const u = i / 4, c = p.clone().addScaledVector(o, w * (1.12 + .5 * u * u)).addScaledVector(UP, -L * u).addScaledVector(s, Math.sin(u * 4 + a) * .10), hw = .07 * (1 - .6 * u), nq = [-1, 1].map((b) => g.v(c.clone().addScaledVector(s, b * hw), o, .5, 1, [.75, -1, clamp(c.y / H) ** 1.6 + u * .2, 1])); if (q) g.q(q[0], q[1], nq[1], nq[0]); q = nq; } }
}

/** form → (g: the growing mesh, o: { H, R, r (random), detail 0 near · 1 middle · 2 for the card, along, trunkLine, SPRAY }) */
export const GUM_FORMS = {
  ash: (g, o) => gum(g, o, { bare: .56, limbs: 16, per: 32, sock: .15, bend: .008, girth: .0138, flat: .62, rise: .95, size: .150, ribbons: 5 }),
  candle: (g, o) => gum(g, o, { bare: .30, limbs: 18, per: 40, sock: .05, bend: .05, girth: .021, flat: .66, rise: .62, size: .125, ribbons: 2 }),
  ghost(g, { H, R, r, detail, along, trunkLine }) {
    const near = detail === 0, line = trunkLine(H * .97, .012, r, 10), tr = H * .0125, wide = detail ? 1.5 : 1; line[0].y = -1.5;
    stem(g, line, line.map((p) => tr * (1 - .90 * clamp(p.y / H))), near ? 14 : 7, H, { flare: near ? .7 : .4 });
    const n = near ? 15 : 10; for (let k = 0; k < n; k++) { const t = .46 + .50 * (k + r() * .6) / n, a = k * GOLD + r() * .5, L = R * (.40 + .75 * r()) * (1.25 - .6 * t), p = along(line, t), e = p.clone().add(v3(Math.cos(a) * L, L * (.7 + .6 * r()), Math.sin(a) * L)), w = tr * .24 * (1.2 - t) * wide, b = limb(g, p, e, w, near ? 5 : 3, H); if (r() < .6) limb(g, b, b.clone().add(v3(Math.cos(a + 1) * L * .42, L * .38, Math.sin(a + 1) * L * .42)), w * .6, 3, H, .04); }
  },
  snowgum(g, { H, R, r, detail, SPRAY }) {
    const near = detail === 0, stems = H > 9 ? 3 : 5, a0 = r() * 6.283, w0 = H * (H > 9 ? .030 : .036), mid = v3(0, H * .55, 0), lean = r() * 6.283, m = [26, 9, 18][detail], z = R * [.135, .245, .19][detail];
    for (let s = 0; s < stems; s++) {
      const a = a0 + (s / stems) * 6.283 + (r() - .5) * .6, out = R * (.46 + .26 * r()), top = H * (.66 + .26 * r()), kink = (r() - .5) * 1.3, w = w0 * (1 - .13 * s), P = [];
      for (let i = 0; i <= 7; i++) { const t = i / 7, d = out * t ** 1.05, b = a + kink * Math.sin(t * 3.4), wob = .05 * H * Math.sin(t * 7 + s * 2) * t; P.push(v3(Math.cos(a) * w0 * .8 * (1 - t) + Math.cos(b) * d + wob + Math.cos(lean) * R * .20 * t * t, i ? top * t ** .92 : -.9, Math.sin(a) * w0 * .8 * (1 - t) + Math.sin(b) * d - wob * .7 + Math.sin(lean) * R * .20 * t * t)); }
      stem(g, P, P.map((_, i) => w * (1 - .74 * (i / 7))), near ? 10 : 5, H, { flare: .7, sag: .7 });
      const n = detail === 1 ? 4 : 6; for (let k = 0; k < n; k++) { const i = Math.min(6, 4 + Math.floor((k / n) * 3)), p = P[i], b = a + (k - (n - 1) / 2) * .78 + (r() - .5) * .4, L = R * (.30 + .30 * r()), e = v3(p.x + Math.cos(b) * L, Math.min(H * .95, p.y + L * (.34 + .42 * r())), p.z + Math.sin(b) * L); limb(g, p, e, w * .30, near ? 5 : 3, H, .10); cushion(g, e, R * (.17 + .10 * r()), .56, m, z, SPRAY, mid, R * 1.1, H, r); }
      cushion(g, P[7].clone().addScaledVector(UP, H * .03), R * .22, .58, Math.round(m * 1.2), z, SPRAY, mid, R * 1.1, H, r);
    }
  },
  softfern(g, { H, R, r, detail, trunkLine, SPRAY }) {
    const near = detail === 0, line = trunkLine(H * .62, .05, r, 6), top = line[6], tr = .20; line[0].y = -.4; stem(g, line, line.map((_, i) => tr * (1.12 - .12 * i / 6) * (1 + (i % 2) * .06)), near ? 10 : 6, H, { flare: .35, sag: .5, light: .62 });
    const frond = (a, el, L, w, drop, ao, tone, w1) => { const seg = near ? 5 : detail === 1 ? 3 : 4, s = v3(-Math.sin(a), 0, Math.cos(a)), o = v3(Math.cos(a), 0, Math.sin(a)), cx = SPRAY.frond % 4, cy = SPRAY.frond >> 2, e = .012; let q = null;
      for (let i = 0; i <= seg; i++) { const t = i / seg, c = top.clone().addScaledVector(o, .10 + L * t * Math.cos(el) * (1 - .10 * t)).addScaledVector(UP, L * (Math.sin(el) * t - drop * t * t)), ln = v3(o.x * .4, .9, o.z * .4).normalize(), nq = [-1, 0, 1].map((b) => g.v(c.clone().addScaledVector(s, b * w).addScaledVector(UP, -Math.abs(b) * w * .30), ln.clone().addScaledVector(s, b * .45).normalize(), (cx + e + (1 - 2 * e) * t) / 4, (cy + e + (1 - 2 * e) * (b + 1) / 2) / 2, [ao * (.5 + .5 * t), tone, clamp(c.y / H) ** 1.6 * (.4 + t), w1])); if (q) for (const b of [0, 1]) g.q(q[b], q[b + 1], nq[b + 1], nq[b]); q = nq; } };
    const n = [34, 16, 26][detail]; for (let k = 0; k < n; k++) { const age = k / n; frond(k * GOLD + r() * .3, 1.18 - age * .95, R * (.84 + .26 * r()) * (.74 + .34 * age), R * (.17 + .05 * age), .34 + .30 * age, .98 - .28 * age, r(), 0); }
    const old = [9, 4, 7][detail]; for (let k = 0; k < old; k++) frond(k * GOLD + .7, -.72 - .4 * r(), R * (.26 + .12 * r()), R * .075, .45, .8, -1, 0);   // (last year's, brown, hanging round the trunk)
  },
};
