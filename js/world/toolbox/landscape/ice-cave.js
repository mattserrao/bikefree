// The road through the end of a glacier: a vault of blue ice, melted into hollows, dark in its middle and bright at both mouths, a shaft where daylight falls in, a ragged arch of ice round each mouth. [jokulsarlon treatment, 25 Dec 2026]
//
//   scene "iceCaves": [{ "fromM", "toM": its mouths, "halfM": half its width at the road, 7.4, "highM": its height, 8.4, "seed": 1, "shafts": [metre, …] where a hole in its roof lets light down, "archM": how thick the arch of ice round a mouth is, 9, "collarM": how far that ice goes on beyond the arch as a broken wall, 0, "ash": bands of ash in its walls, .5 }]
//   const C = new IceCaves(parent, list, { frameAt, uTime, low, engine })      C.tick(dt, camera) · C.dispose()
// It stands on the ground beside the road (nothing of it is nearer than halfM − 1 m) and needs the ice over it from somewhere else (landscape/ice-tongues.js "openM"). Two draws, one more for the shafts.
import * as THREE from '../../../../vendor/three.js';
import { iceMaterial, glowFor } from '../materials/ice.js';
import { metreNoise as N } from './ice-tongues.js';

const ss = (a, b, x) => { const t = Math.max(0, Math.min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
/** The vault's plain shape: t from 0 (right foot) over the crown (.5) to 1 (left foot) → [metres right, metres up]        pure */
export function vaultAt(t, half, high) { const a = Math.PI * t, c = Math.cos(a), s = Math.sin(a); return [half * Math.sign(c) * Math.abs(c) ** .82, high * s ** .72 - .7 * (1 - s) ** 6]; }
/** hollows as running water and air melt them: 0 at their rims, 1 in their middles; u along, w round the vault, metres        pure */
export function scallop(u, w, seed = 1, size = 3.1) {
  const x = u / (size * 1.35), y = w / size, i = Math.floor(x), j = Math.floor(y); let d1 = 9, d2 = 9; for (let a = -1; a < 2; a++) for (let b = -1; b < 2; b++) { const p = i + a + .5 + .42 * N((i + a) * 3.7, (j + b) * 5.3, 1, seed), q = j + b + .5 + .42 * N((i + a) * 5.1, (j + b) * 2.9, 1, seed + 1), d = Math.hypot(p - x, q - y); if (d < d1) { d2 = d1; d1 = d; } else if (d < d2) d2 = d; } return Math.max(0, Math.min(1, (d2 - d1) * 1.25));
}

export class IceCaves {
  constructor(parent, list, { frameAt, uTime, low = false, engine = true }) {
    this.group = new THREE.Group(); this.group.name = 'Blue ice vaults'; parent.add(this.group); this.mat = iceMaterial({ kind: 'cave', gain: engine ? 1 : 1.2, glow: glowFor(engine), uTime }); this.out = iceMaterial({ kind: 'berg', gain: engine ? .62 : 1.0, glow: glowFor(engine), uTime }); this.beam = null; this.engine = engine; this.uTime = uTime || { value: 0 };
    for (const q of list) this._cave(q, frameAt, low);
  }
  _cave(q, frameAt, low) {
    const half = q.halfM ?? 7.4, high = q.highM ?? 8.4, seed = q.seed ?? 1, du = low ? 2.4 : 1.1, nt = low ? 26 : 56, A = q.fromM, B = q.toM, len = B - A, shafts = q.shafts || [], ash = q.ash ?? .5;
    // the vault
    const nu = Math.ceil(len / du), pos = [], ice = [], ix = [], put = (s, r, h) => { const f = frameAt(s); return [f.x - f.fz * r, f.y + h, f.z + f.fx * r]; };
    for (let i = 0; i <= nu; i++) { const s = A + len * i / nu, e = Math.min(s - A, B - s), wide = 1 + .16 * N(s, 0, 31, seed + 3) + .22 * ss(16, 0, e), tall = 1 + .20 * N(s, 0, 23, seed + 4) + .16 * ss(14, 0, e);
      for (let k = 0; k <= nt; k++) { const t = k / nt; let [r, h] = vaultAt(t, half * wide, high * tall); const w = t * Math.PI * (half + high) / 2, cup = scallop(s, w, seed), big = N(s, w, 7.5, seed + 5), l = Math.hypot(r, h * .9) || 1, over = ss(.10, .30, t) * ss(.90, .70, t), push = (.75 * cup - .30 + .55 * big) * (.45 + .55 * over); r += r / l * push; h += Math.max(0, h) / l * push;
        let sh = 0; for (const m of shafts) { const d = Math.hypot(s - m, r); if (h > 3) { const x = ss(3.4 + .8 * N(s, r, 3, 8), 1.7, d); h += 10 * x; sh = Math.max(sh, ss(17, 1.5, Math.hypot(s - m, r * .8, (high - h) * .5))); } }
        const inward = half - 1.05; if (h < 3.2 && Math.abs(r) < inward) r = Math.sign(r || 1) * inward; pos.push(...put(s, r, h - .15));
        const day = Math.max(Math.exp(-e / 17) * (.62 + .38 * ss(0, 7, e)), sh * .95), roof = ss(.25, .8, h / high); ice.push(Math.max(.04, .92 - .85 * day - .22 * cup + .10 * big), ash, Math.min(1.7, (.16 + 1.25 * day + .30 * roof * (.4 + .6 * cup)) * (.72 + .5 * cup)), 0); } }
    for (let i = 0; i < nu; i++) for (let k = 0; k < nt; k++) { const a = i * (nt + 1) + k, b = a + 1, c = a + nt + 1, d = c + 1; ix.push(a, b, c, b, d, c); }
    this._mesh('Blue ice vault', pos, ice, ix, this.mat);
    // the arch round each mouth: from the vault's edge out over broken ice, back into the glacier
    const T = q.archM ?? 9, C = q.collarM || 0, ring0 = low ? 5 : 9, ring = ring0 + (C ? (low ? 3 : 6) : 0), na = low ? 30 : 64, P = [], I = [], X = []; for (const [m, dir] of [[A, -1], [B, 1]]) { const b0 = P.length / 3; for (let j = 0; j <= ring; j++) for (let k = 0; k <= na; k++) { const t = k / na, a1 = j / ring0, a = Math.min(1, a1), past = j > ring0 ? (j - ring0) / (ring - ring0) : 0, wide = 1.22 + .16 * N(m, 0, 31, seed + 3), tall = 1.16 + .20 * N(m, 0, 23, seed + 4), [r0, h0] = vaultAt(t, half * wide, high * tall), l = Math.hypot(r0, h0) || 1, out = a * T * (1 + .55 * N(t * 40, m, 6.1, seed + 9)) + past * C * (1 + .30 * N(t * 46, m, 3.1, seed + 13)), round = Math.sin(Math.min(1, a * 1.5) * Math.PI / 2);
      const bump = .9 * N(t * 60 + a * 9, m + a * 20, 4.3, seed + 11) + .5 * N(t * 90, a * 33 + m, 2.1, seed + 12), fwd = dir * (2.2 * Math.sin(Math.PI * Math.min(1, a * 1.25)) - 13 * Math.max(0, a - .45) + bump * (a > .02 ? 1 : 0) + (past ? 3.4 * N(t * 64, past * 3, 3.3, seed + 14) + 1.6 * N(t * 130, past * 2, 2.2, seed + 15) - 2 * past : 0)); const lift = past ? a * T * .92 + past * C * .30 + 1.6 * N(t * 52, 7, 3.7, seed + 16) * past : out * .92; let r = r0 + r0 / l * (out + bump * .5 * round), h = h0 + Math.max(0, h0) / l * (lift + bump * .5) - (h0 < .4 ? 1.2 : 0); const inward = half - .7; if (h < 3.4 && Math.abs(r) < inward) r = Math.sign(r || 1) * inward; P.push(...put(m + fwd, r, h - .1)); I.push(Math.max(.05, .55 - .5 * a + past * (.22 + .5 * N(t * 60, past * 3, 3.3, seed + 14)) + .2 * N(t * 30, a * 9, 3, seed)), .35, .55 * (1 - a) + .12, .3); }
      for (let j = 0; j < ring; j++) for (let k = 0; k < na; k++) { const a = b0 + j * (na + 1) + k, b = a + 1, c = a + na + 1, d = c + 1; if (dir < 0) X.push(a, c, b, b, c, d); else X.push(a, b, c, b, d, c); } }
    this._mesh('Ice arch', P, I, X, this.out);
    if (shafts.length) this._shafts(shafts, high, frameAt);
  }
  _mesh(name, pos, ice, ix, mat) { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('aIce', new THREE.Float32BufferAttribute(ice, 4)); g.setIndex(ix); g.computeVertexNormals(); g.computeBoundingSphere(); const m = new THREE.Mesh(g, mat); m.name = name; m.castShadow = m.receiveShadow = true; m.userData.bake = false; this.group.add(m); return m; }
  /** The light that falls through a hole in the roof: a leaning cone of bright dust, and drops in it. */
  _shafts(at, high, frameAt) {
    const pos = [], uv = [], ix = [], n = 28; for (const s of at) { const f = frameAt(s), b = pos.length / 3; for (let j = 0; j < 2; j++) for (let i = 0; i <= n; i++) { const a = i / n * Math.PI * 2, r = j ? 3.6 : 1.7; pos.push(f.x + Math.cos(a) * r + (j ? 1.6 : 0) * f.fx, f.y + (j ? .05 : high + 3), f.z + Math.sin(a) * r + (j ? 1.6 : 0) * f.fz); uv.push(i / n * 8, j); } for (let i = 0; i < n; i++) { const p = b + i, q = p + n + 1; ix.push(p, q, p + 1, p + 1, q, q + 1); } }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(ix); g.computeVertexNormals(); g.computeBoundingSphere();
    this.beamMat = new THREE.ShaderMaterial({ uniforms: { uT: this.uTime, uK: { value: this.engine ? .62 : .30 } }, transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending, vertexShader: 'varying vec2 vU; varying vec3 vN, vV; void main(){ vU = uv; vec4 q = modelViewMatrix * vec4(position, 1.); vN = normalize(normalMatrix * normal); vV = -q.xyz; gl_Position = projectionMatrix * q; }',
      fragmentShader: 'varying vec2 vU; varying vec3 vN, vV; uniform float uT, uK; void main(){ float edge = pow(abs(dot(normalize(vN), normalize(vV))), 1.6), s = .75 + .25 * sin(vU.x * 2.7 + uT * .11) * sin(vU.x * 1.13 - uT * .07); float a = edge * s * smoothstep(1.02, .55, vU.y) * smoothstep(0., .06, vU.y); gl_FragColor = vec4(vec3(.62, .86, 1.) * a * uK, a); }' });
    const m = new THREE.Mesh(g, this.beamMat); m.name = 'Ice light shaft'; m.userData.noShadow = true; m.userData.bake = false; m.renderOrder = 6; this.group.add(m);
  }
  tick(dt, camera) { const c = camera?.position; if (c) for (const m of this.group.children) { const s = m.geometry.boundingSphere; m.visible = Math.hypot(s.center.x - c.x, s.center.z - c.z) < s.radius + (m.material === this.out ? 2600 : 500); } }
  dispose() { for (const m of this.group.children) m.geometry.dispose(); for (const m of [this.mat, this.out, this.beamMat]) m?.dispose(); this.group.removeFromParent(); }
}
