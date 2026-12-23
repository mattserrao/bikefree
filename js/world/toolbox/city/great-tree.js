// A city's great Christmas tree, and the moment it is lit. [pittsburgh showcase, second polish, 22 Dec 2026] (owner: "The great tree lights up")
//
//   scene "greatTrees": [{ atM, side, lat | xz: [lat, lon], h, r, up?, moment?: { wakeM, topM, holdM, seconds } }]
//   moment: dim until the rider comes to wakeM; then a wave of light runs from its foot to the star, there at the latest by topM; it stays lit past the line until holdM of the next lap, and is dim again when nobody sees it.
//   const G = new GreatTrees(parent, [{ x, y, z, h, r, moment }], { low, light })      G.tick(dt, camera, heightPx, s) · G.level (0–1, the first one's) · G.dispose()
//
// A tall fir: whorls of drooping boughs, each a fan of sprays with a cushion of snow on its back; warm lights deep inside, coloured ones at the tips, three rounds of golden garland, glass balls, a star of
// facets. Two draws each: the tree (its needles and snow carry the colour of the lights that hang by them) and its bulbs. The light it throws on the square is the street light's own (street-light.js fx).
import * as THREE from '../../../../vendor/three.js';
import { anchor } from '../core/shader-patch.js';
import { randomSequence } from '../core/random.js';
import { releaseAfterUpload } from '../core/release.js';

const TAU = Math.PI * 2, C = (h) => { const c = new THREE.Color(h); return [c.r, c.g, c.b]; }, mix = (a, b, t) => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t], unit = (a) => { const l = Math.hypot(...a) || 1; return [a[0] / l, a[1] / l, a[2] / l]; };
const COLOURS = ['#ff2e22', '#22d653', '#3a78ff', '#ffb01e', '#ff4fa8', '#ff2e22', '#ffc45a'].map(C), AMBER = C('#ffb45a'), DARK = C('#0d2417'), GREEN = C('#1f5230'), TIP = C('#3f7f4c'), SNOW = C('#eef3fb'), GOLD = C('#f0b83c');
/** the outline: how far out the boughs reach at t (0 the lowest, 1 the top) */
export const outline = (t) => .985 * (1 - t) ** .86 * (1 + .10 * Math.sin(t * 2.6)) + .015;
const smooth = (a, b, x) => { const t = Math.max(0, Math.min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t); };

/** One tree, its foot at the origin: { tree: geometry, bulbs: geometry }. k: how full (1 the great one, .4 a small or a far one). */
export function buildGreatTree(H, R, { k = 1, seed = 7, star = true, gifts = true } = {}) {
  const rand = randomSequence(seed), P = [], N = [], Cc = [], L = [], I = [], B = { p: [], c: [], a: [] }, y0 = H * .085, span = H * .895, hOf = (y) => Math.max(0, Math.min(1, (y - y0 * .4) / (H - y0 * .4)));
  const v = (p, n, c, l, lk = 1, gloss = 0) => { P.push(p[0], p[1], p[2]); N.push(n[0], n[1], n[2]); Cc.push(c[0], c[1], c[2], gloss); L.push(l[0] * lk, l[1] * lk, l[2] * lk); return P.length / 3 - 1; }, tri = (a, b, c) => I.push(a, b, c);
  const bulb = (x, y, z, c, size, tw = .25) => { B.p.push(x, y, z); B.c.push(c[0], c[1], c[2]); B.a.push(size, rand(), tw, hOf(y)); };
  const ball = (x, y, z, r, c, l, lk, gloss = 1, seg = 9, sy = 1) => { const m = Math.max(4, Math.round(seg * .6)); let prev = null; for (let j = 0; j <= m; j++) { const b = Math.PI * (j / m - .5), row = []; for (let i = 0; i <= seg; i++) { const a = i / seg * TAU, n = [Math.cos(b) * Math.cos(a), Math.sin(b), Math.cos(b) * Math.sin(a)]; row.push(v([x + n[0] * r, y + n[1] * r * sy, z + n[2] * r], n, c, l, lk, gloss)); } if (prev) for (let i = 0; i < seg; i++) { tri(prev[i], row[i], prev[i + 1]); tri(row[i], row[i + 1], prev[i + 1]); } prev = row; } };
  const cone = (prof, seg, col, l, lk, gloss = 0) => { let prev = null; for (const [r, y, c2] of prof) { const row = []; for (let i = 0; i <= seg; i++) { const a = i / seg * TAU; row.push(v([Math.cos(a) * r, y, Math.sin(a) * r], unit([Math.cos(a), .4, Math.sin(a)]), c2 || col, l, lk, gloss)); } if (prev) for (let i = 0; i < seg; i++) { tri(prev[i], row[i], prev[i + 1]); tri(row[i], row[i + 1], prev[i + 1]); } prev = row; } };
  // trunk, and the dark heart of it with the glow of the inner lights
  cone([[H * .021, 0], [H * .015, y0 * .5], [H * .013, H * .3]], 10, C('#4a372b'), AMBER, .25); cone([[R * .50, y0 + H * .012], [R * .54, y0 + H * .05], [R * .30, y0 + span * .45], [R * .09, y0 + span * .82], [.02, y0 + span * .95]], 18, DARK, AMBER, .55);
  // ---- the boughs: whorl over whorl, closer together towards the top
  const W = Math.round(12 + 15 * k), blade = (o, d, side, len, w, up, c0, c1, l0, l1, snow) => { const m = [0, 1, 2].map((i) => o[i] + d[i] * len * .45), t = [0, 1, 2].map((i) => o[i] + d[i] * len - (i === 1 ? len * .16 : 0)), a = v(o, up, c0, l0), b = v([m[0] + side[0] * w, m[1], m[2] + side[2] * w], up, mix(c0, c1, .6), l0), c = v([m[0] - side[0] * w, m[1], m[2] - side[2] * w], up, mix(c0, c1, .6), l0), e = v(t, up, mix(c1, SNOW, snow), l1); tri(a, b, c); tri(b, e, c); };
  for (let j = 0; j < W; j++) {
    const t = (j / W) ** .93, y = y0 + span * t * .97, Rr = R * outline(t), n = Math.max(6, Math.round((8 + 20 * k) * (1 - t * .6))), off = rand() * TAU, gap = span / W;
    for (let i = 0; i < n; i++) {
      const az = off + (i + (rand() - .5) * .35) / n * TAU, len = Rr * (.90 + .16 * rand()), f = [Math.cos(az), 0, Math.sin(az)], s = [-f[2], 0, f[0]], yy = y + (rand() - .5) * gap * .5, rise = .16 + .55 * t, drop = (.52 - .34 * t) * len * (.9 + .25 * rand()), at = (u) => [f[0] * len * u, yy + rise * len * u * .55 - drop * u * u, f[2] * len * u], hue = COLOURS[Math.floor(rand() * COLOURS.length)], wide = Math.min(len * .34, len * TAU / n * .72);
      const M = Math.round((5 + 4 * k) * (.6 + .4 * Math.min(1, len / R * 2))), up = (u) => unit([f[0] * (.45 + .3 * u), .82, f[2] * (.45 + .3 * u)]);
      for (let q = 0; q <= M; q++) { const u = .16 + .84 * q / M, o = at(u * .93), c0 = mix(DARK, GREEN, u), c1 = mix(GREEN, TIP, u * .8 + .2 * rand()), l0 = mix(AMBER.map((x) => x * .8), hue, u * u).map((x) => x * (.55 - .1 * u)), l1 = mix(AMBER, hue, .25 + .5 * u).map((x) => x * .55), a = .95 - .45 * u; for (const e of q === M ? [0] : [-1, 1]) { const d = q === M ? unit([f[0], -.35, f[2]]) : unit([f[0] * Math.cos(a) + s[0] * e * Math.sin(a), -.10 - .22 * u, f[2] * Math.cos(a) + s[2] * e * Math.sin(a)]), side = unit([-d[2], 0, d[0]]); blade(o, d, side, (q === M ? .16 * len : wide * (1.12 - .62 * u) * (.85 + .3 * rand())) + .12, (.085 + .03 * rand()) * wide + .05, up(u), c0, c1, l0, l1, .25 + .35 * rand()); } }
      // a cushion of snow along the back, thick in the middle, gone before the tip
      const S = 5, wS = wide * (.42 + .1 * rand()), hS = .045 * len + .09; let prev = null; for (let q = 0; q <= S; q++) { const u = .3 + .62 * q / S, w = wS * Math.sin(Math.PI * (.12 + .82 * q / S)) ** .7 * (.85 + .3 * rand()), c = at(u), lk = hue.map((x, z) => (x * .14 + AMBER[z] * .34 + .14) * (.16 + .42 * u * u)), row = [[-1, -.03], [-.62, .75], [0, 1], [.62, .75], [1, -.03]].map(([x, h]) => v([c[0] + s[0] * w * x, c[1] + .03 + hS * h * Math.sin(Math.PI * (.1 + .85 * q / S)), c[2] + s[2] * w * x], unit([f[0] * .25 + s[0] * x * .55, 1 - Math.abs(x) * .35, f[2] * .25 + s[2] * x * .55]), SNOW, lk)); if (prev) for (let z = 0; z < 4; z++) { tri(prev[z], row[z], prev[z + 1]); tri(row[z], row[z + 1], prev[z + 1]); } prev = row; }
      // lights: a coloured one at the tip, one or two along the edge, warm ones deep in
      const tip = at(1.0); bulb(tip[0], tip[1] - .06, tip[2], hue, .17, .3); if (k > .3) { for (const e of [-1, 1]) if (rand() < .5) { const u = .62 + .25 * rand(), c = at(u), w = wide * (.75 - .5 * (u - .5)) * e; bulb(c[0] + s[0] * w, c[1] - .1, c[2] + s[2] * w, COLOURS[Math.floor(rand() * COLOURS.length)], .15, .35); } for (let q = 0; q < 1 + 1.6 * k; q++) { const u = .22 + .42 * rand(), c = at(u); bulb(c[0] + s[0] * (rand() - .5) * wide * .7, c[1] - .04 - .12 * rand(), c[2] + s[2] * (rand() - .5) * wide * .7, AMBER, .085, .15); } }
      // glass balls under some of the tips
      if (k > .3 && rand() < .34 && t < .93) { const u = .86, c = at(u), r = (.16 + .14 * rand()) * (.75 + H / 90); ball(c[0], c[1] - r - .12, c[2], r, [C('#c8141f'), GOLD, C('#dfe6f0'), C('#1f56c8'), C('#c8141f')][Math.floor(rand() * 5)], AMBER, .22, 1, k > .8 ? 10 : 6); }
    }
  }
  // ---- garlands: golden ropes in swags, each with a string of small lights, a red bow where they are caught up
  for (let g = 0; g < (k > .6 ? 8 : 4); g++) { const G = k > .6 ? 8 : 4, t = .05 + .84 * (g / G) ** .95, m = Math.max(5, Math.round(13 * (1 - t) + 3)), Rr = R * outline(t) * .985, y = y0 + span * t * .97 - R * outline(t) * .22, a0 = g * .4, sag = Math.min(1.5, Rr * .2), pt = (a) => { const q = (a / TAU * m) % 1, s = 4 * q * (1 - q); return [Math.cos(a + a0) * Rr * (1 + .02 * s), y - sag * s, Math.sin(a + a0) * Rr * (1 + .02 * s)]; }, n = m * 9; let prev = null;
    for (let i = 0; i <= n; i++) { const a = i / n * TAU, p = pt(a), f = [Math.cos(a + a0), 0, Math.sin(a + a0)], r = .03 + H * .0028, row = [[1, 0], [0, 1], [-1, 0], [0, -1]].map(([x, h]) => v([p[0] + f[0] * x * r, p[1] + h * r, p[2] + f[2] * x * r], [f[0] * x, h, f[2] * x], GOLD, AMBER, .75, .9)); if (prev) for (let z = 0; z < 4; z++) { const w = (z + 1) % 4; tri(prev[z], row[z], prev[w]); tri(row[z], row[w], prev[w]); } prev = row; for (const e of [0, .5]) if (i < n) { const w = pt((i + e) / n * TAU); bulb(w[0] * 1.012, w[1] - .02, w[2] * 1.012, C('#fff0cc'), .08, .1); } }
    for (let i = 0; i < m; i++) { const p = pt(i / m * TAU + 1e-6), r = .04 + H * .0085; ball(p[0] * 1.01, p[1], p[2] * 1.01, r, C('#b8101c'), AMBER, .3, .6, 7, .8); } }
  // ---- the star: two crossed stars of facets, gilt, alight from within; rays of bulbs
  if (star) { const y = H * 1.0, r = H * .048, a5 = (i, q, z) => { const a = Math.PI / 2 + i * Math.PI / 5, w = i % 2 ? r * .42 : r; return q ? [Math.cos(a) * w, y + Math.sin(a) * w, z] : [z, y + Math.sin(a) * w, Math.cos(a) * w]; }; for (const q of [1, 0]) for (const e of [1, -1]) { const m = q ? [0, y, e * r * .26] : [e * r * .26, y, 0]; for (let i = 0; i < 10; i++) { const a = a5(i, q, 0), b = a5(i + 1, q, 0), n = unit([m[0] * 2 + (a[0] + b[0]) * .3, (a[1] + b[1]) / 2 - y, m[2] * 2 + (a[2] + b[2]) * .3]), c = C(i % 2 ? '#ffd970' : '#ffc23c'), u = (p) => v(p, n, c, C('#ffd070'), 6, .8); tri(u(m), u(a), u(b)); } } cone([[.05, H * .945], [H * .008, H * .955], [H * .004, y - r * .4]], 8, GOLD, AMBER, .8, .9);
    B.p.push(0, y, 0); B.c.push(1, .82, .5); B.a.push(r * 1.7, .3, .06, 1.02); for (let i = 0; i < 10; i++) { const p = a5(i, 1, 0); if (!(i % 2)) bulb(p[0], p[1], p[2], C('#fff2d0'), .3, .3), B.a[B.a.length - 1] = 1.02; } }
  // ---- presents about its foot, on a white dais
  if (gifts) { const D = R * .62; cone([[D + .5, .0], [D + .5, .42], [D + .3, .5], [.02, .52]], 40, SNOW, AMBER, .3); cone([[D + .54, .3], [D + .56, .38], [D + .54, .46]], 40, GOLD, AMBER, .9, .9); const col = ['#b3141f', '#17553a', '#e2ae3c', '#24509c', '#efe9dc', '#7a2a6a'].map(C), n = Math.round(20 + 18 * k);
    for (let i = 0; i < n; i++) { const a = i / n * TAU + rand() * .12, ring = i % 2, d = D * (ring ? .86 : .56) + (rand() - .5) * .3, w = (.55 + rand() * .75) * (ring ? 1 : 1.35), h = w * (.6 + rand() * .7), yaw = a + rand() * .8, c = col[i % 6], rb = col[(i + 2) % 6], ca = Math.cos(yaw), sa = Math.sin(yaw), T = (x, y, z) => [Math.cos(a) * d + x * ca + z * sa, .5 + y, Math.sin(a) * d - x * sa + z * ca], bx = (W2, Hh, D2, cc, g) => { const q = [[-1, -1], [1, -1], [1, 1], [-1, 1]], f4 = (p, nn) => { const k0 = p.map((z) => v(T(...z), nn, cc, AMBER, .42, g)); tri(k0[0], k0[1], k0[2]); tri(k0[0], k0[2], k0[3]); }; for (let e = 0; e < 4; e++) { const [x0, z0] = q[e], [x1, z1] = q[(e + 1) % 4], nx = (x0 + x1) / 2, nz = (z0 + z1) / 2; f4([[x1 * W2, 0, z1 * D2], [x0 * W2, 0, z0 * D2], [x0 * W2, Hh, z0 * D2], [x1 * W2, Hh, z1 * D2]], [nx * ca + nz * sa, 0, -nx * sa + nz * ca]); } f4([[-W2, Hh, -D2], [-W2, Hh, D2], [W2, Hh, D2], [W2, Hh, -D2]], [0, 1, 0]); };
      bx(w / 2, h, w / 2, c, .35); bx(w * .09, h + .015, w / 2 + .012, rb, .6); bx(w / 2 + .012, h + .012, w * .09, rb, .6); for (const e of [-1, 1]) { const q = T(e * w * .16, h + w * .1, 0); ball(q[0], q[1], q[2], w * .15, rb, AMBER, .42, .6, 6, .7); } } }
  const g = new THREE.BufferGeometry(), n = P.length / 3, nn = new Int8Array(n * 4), cc = new Uint8Array(n * 4), ll = new Uint8Array(n * 4); for (let i = 0; i < n; i++) { for (let e = 0; e < 3; e++) { nn[i * 4 + e] = Math.round(N[i * 3 + e] * 127); cc[i * 4 + e] = Math.round(Math.sqrt(Math.max(0, Math.min(1, Cc[i * 4 + e]))) * 255); ll[i * 4 + e] = Math.round(Math.sqrt(Math.min(1, L[i * 3 + e] / 6)) * 255); } cc[i * 4 + 3] = Math.round(Cc[i * 4 + 3] * 255); ll[i * 4 + 3] = Math.round(hOf(P[i * 3 + 1]) * 255); }
  g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.BufferAttribute(nn, 4, true)); g.setAttribute('aPaint', new THREE.BufferAttribute(cc, 4, true)); g.setAttribute('aLamp', new THREE.BufferAttribute(ll, 4, true)); g.setIndex(I); g.computeBoundingSphere();
  const b = new THREE.BufferGeometry(); b.setAttribute('position', new THREE.Float32BufferAttribute(B.p, 3)); b.setAttribute('aC', new THREE.Float32BufferAttribute(B.c, 3)); b.setAttribute('aB', new THREE.Float32BufferAttribute(B.a, 4)); b.computeBoundingSphere(); return { tree: g, bulbs: b, tris: I.length / 3, lights: B.p.length / 3 };
}

/** how brightly what hangs at height h (0–1) burns: x the wave's head, y the glow before it, z its strength as it passes */
const WAVE = 'uniform vec3 uWave; float lampOn(float h) { float on = smoothstep(uWave.x + .015, uWave.x - .07, h); return mix(uWave.y, 1., on) + uWave.z * exp(-pow((h - uWave.x + .02) / .045, 2.)); }';
export class GreatTrees {
  constructor(parent, list, { low = false, light = null } = {}) {
    this.group = new THREE.Group(); this.group.name = 'Great trees'; parent.add(this.group); this.light = light; this.t = 0; this.items = []; this.level = 1; this.uT = { value: 0 }; this.uPx = { value: 900 };
    for (const q of list) {
      const uWave = { value: new THREE.Vector3(q.moment ? -.1 : 1.3, q.moment ? .10 : 1, 0) }, G = buildGreatTree(q.h, q.r, { k: low ? .3 : q.k ?? (q.h > 26 ? 1 : .55), seed: q.seed ?? 7, gifts: q.gifts !== false });
      const m = new THREE.MeshStandardMaterial({ roughness: .86, metalness: 0, side: THREE.DoubleSide }); m.onBeforeCompile = (s) => {
        s.uniforms.uWave = uWave; s.vertexShader = s.vertexShader.replace(anchor('#include <common>'), '#include <common>\nattribute vec4 aPaint, aLamp; varying vec4 vPaint, vLamp;').replace(anchor('#include <begin_vertex>'), '#include <begin_vertex>\nvPaint = vec4(aPaint.rgb * aPaint.rgb, aPaint.a); vLamp = vec4(aLamp.rgb * aLamp.rgb * 6., aLamp.a);');
        s.fragmentShader = s.fragmentShader.replace(anchor('#include <common>'), `#include <common>\nvarying vec4 vPaint, vLamp; ${WAVE}`).replace(anchor('#include <color_fragment>'), 'diffuseColor.rgb = vPaint.rgb;').replace(anchor('#include <roughnessmap_fragment>'), '#include <roughnessmap_fragment>\nroughnessFactor = mix(.92, .22, vPaint.a);').replace(anchor('#include <normal_fragment_begin>'), '#include <normal_fragment_begin>\nnormal *= faceDirection; nonPerturbedNormal = normal;')
          .replace(anchor('#include <emissivemap_fragment>'), '#include <emissivemap_fragment>\ntotalEmissiveRadiance += vPaint.rgb * vLamp.rgb * lampOn(vLamp.a) * 1.15;'); }; m.customProgramCacheKey = () => 'great-tree-1';
      const tree = new THREE.Mesh(G.tree, m); tree.name = 'Great tree'; tree.castShadow = false; tree.receiveShadow = false; Object.assign(tree.userData, { bake: false, engS: 1 });
      const pm = new THREE.ShaderMaterial({ uniforms: { uWave, uT: this.uT, uPx: this.uPx }, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
        vertexShader: `#include <common>\n#include <logdepthbuf_pars_vertex>\nattribute vec3 aC; attribute vec4 aB; uniform float uT, uPx; varying vec3 vC; varying float vA; ${WAVE}
          void main() { vec4 mv = modelViewMatrix * vec4(position, 1.); gl_Position = projectionMatrix * mv;\n#include <logdepthbuf_vertex>\nfloat d = max(.3, -mv.z), on = lampOn(aB.w), big = step(1., aB.x), px = aB.x * mix(4.4, 7., big) * uPx / d * (.75 + .25 * min(on, 1.4)), s = clamp(px, 2.2, mix(54., 460., big)), tw = 1. - aB.z * (.5 + .5 * sin(uT * (1.2 + 2.6 * aB.y) + aB.y * 40.)); gl_PointSize = s; vC = aC; vA = tw * on * mix(.22, 1., min(1., px / 2.2)) * mix(1., .55, big); }`,
        fragmentShader: `#include <common>\n#include <logdepthbuf_pars_fragment>\nvarying vec3 vC; varying float vA;
          void main() {\n#include <logdepthbuf_fragment>\nfloat r = length(gl_PointCoord - .5) * 2.; if (r > 1.) discard; float core = smoothstep(.34, .10, r), halo = pow(1. - r, 2.6) * .6; gl_FragColor = vec4((mix(vC, vec3(1., .95, .86), core * .4) * core * 1.5 + vC * halo) * vA, 1.);\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}` });
      const bulbs = new THREE.Points(G.bulbs, pm); bulbs.name = 'Great tree lights'; bulbs.renderOrder = 7; bulbs.userData.bake = false; const o = new THREE.Group(); o.position.set(q.x, q.y, q.z); o.rotation.y = q.yaw || 0; o.add(tree, bulbs); this.group.add(o); releaseAfterUpload(G.bulbs); releaseAfterUpload(G.tree);
      this.items.push({ ...q, o, uWave, tree, bulbs, p: q.moment ? 0 : 1, on: null, reach: q.reach ?? (q.h > 26 ? 1500 : 380) });
    }
  }
  /** s: the rider's metre on the lap. */
  tick(dt, camera, height = 900, s = NaN) {
    const c = camera?.position; if (!c) return; dt = Math.min(.1, dt || 0); this.t += dt; this.uT.value = this.t % 1000; if (camera.fov) this.uPx.value = height / (2 * Math.tan(camera.fov * Math.PI / 360));
    for (const q of this.items) {
      const d = Math.hypot(q.x - c.x, q.z - c.z); q.o.visible = d < q.reach; const M = q.moment; if (!M) continue;
      if (Number.isFinite(s)) {
        const hold = s <= M.holdM, wake = s >= M.wakeM; if (q.on === null) { q.on = hold || wake; q.p = hold ? 1 : 0; }      // (a ride that starts on the square starts under a lit tree)
        if (wake) { q.on = true; q.p = Math.max(Math.min(1, q.p + dt / (M.seconds || 5.5)), smooth(M.wakeM, M.topM, s)); } else if (hold) { if (q.on) q.p = Math.min(1, q.p + dt / (M.seconds || 5.5)); } else if (q.on) { q.on = false; q.p = 0; }
      }
      const p = q.p, x = -.1 + 1.3 * p, w = q.uWave.value; w.set(x, .10, p > 0 && p < 1 ? .9 : 0); this.level = .12 + .88 * p; if (d < q.reach) this.light?.pool(q.x, q.z, q.h * 1.45, this.level);
    }
  }
  dispose() { for (const q of this.items) { q.tree.geometry.dispose(); q.tree.material.dispose(); q.bulbs.geometry.dispose(); q.bulbs.material.dispose(); } this.group.removeFromParent(); }
}
