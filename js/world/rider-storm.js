// The parts of a kit that are more than paint: wings on the helmet, sparks off the tyres, and the thunderbolt a rider throws (the emote "thunder": the bolt flies ahead, the sky answers once). [olympus treatment, 26 Dec 2026]
//   const Z = new StormKit({ group, head, headPivot, helmetBox, wheels: [front hub z, rear hub z], radius })      Z.wear({ wings, sparks }) · Z.tick(dt, speed, wrist, emote's time or null, camera distance asked by the draw) · Z.dispose()
//   Loaded by rider.js the first time a kit or an emote asks. Looks only: nothing here makes a rider faster. One soft flash of the sky a throw, none for whoever has asked for less motion.
import * as THREE from '../../vendor/three.js';
import { branches, pulse } from './toolbox/effects/sky-bolt.js';

/** The thunderbolt's times (s): drawn back until HOLD, thrown at THROW, strikes at STRIKE, AHEAD metres in front */
export const THROW = { hold: .75, at: 1.55, strike: 1.80, aheadM: 46, highM: 170 };
const N = 44;

/** One wing in the rider's own frame, root at 0: feathers in three rows swept back, up and out; s −1 right, 1 left → { pos, nor, col, idx }        pure */
export function wing(s) {
  const pos = [], nor = [], col = [], idx = [], G = [.90, .62, .16], W = [.95, .93, .88], S = [.80, .78, .74];
  const row = (n, L0, L1, a0, a1, w, out, tone, tip) => { for (let i = 0; i < n; i++) {
    const t = n > 1 ? i / (n - 1) : 0, L = L0 + (L1 - L0) * t, a = a0 + (a1 - a0) * t, d = [0, Math.sin(a), -Math.cos(a)], u = [0, Math.cos(a), Math.sin(a)], r = [s * (.004 + out), .006 + .016 * t, .024 - .020 * t], K = [[0, .5], [.4, 1], [.78, .9], [.95, .5], [1, .06]], b = pos.length / 3;
    for (const [k, q] of K) for (const e of [-1, 0, 1]) { const y = d[1] * L * k + u[1] * e * w * q / 2, z = d[2] * L * k + u[2] * e * w * q / 2, C = .74, X = .67; pos.push(r[0] + s * (-z * X + (e ? 0 : .0035)), r[1] + y, r[2] + z * C); nor.push(s * .9, .25 * e, .25); col.push(...(k > .7 ? tip : tone)); }
    for (let k = 0; k < K.length - 1; k++) for (let e = 0; e < 2; e++) { const p = b + k * 3 + e; idx.push(p, p + 3, p + 1, p + 1, p + 3, p + 4); }
  } };
  row(7, .270, .150, .34, 1.34, .042, 0, W, G); row(6, .170, .100, .30, 1.28, .037, .006, S, W); row(5, .095, .060, .26, 1.22, .032, .011, G, G);
  return { pos, nor, col, idx };
}

/** The bolt to hold, along z: two long blades that cross at the hand [x, z]        pure */
export const HELD = [[[.035, .72], [-.072, -.03], [.012, .10]], [[-.035, -.72], [.072, .03], [-.012, -.10]]];

const glow = (frag, uniforms, vert) => new THREE.ShaderMaterial({ uniforms, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, fog: false, vertexShader: vert, fragmentShader: frag });

/** A knitted hat pulled over a helmet: ribs up its sides, a rolled brim, a bobble. w, h, l: half the helmet's width, its height, half its length; y 0 is its brim → { pos, col, idx }        pure */
export function woolly(w, h, l, seg = 40, rows = 10) {
  const pos = [], col = [], idx = [], ring = (y, k, c, rib) => { for (let i = 0; i <= seg; i++) { const a = i / seg * 6.28318, r = k * (1 + (rib ? .028 * Math.cos(a * 20) : .012 * Math.cos(a * 40))); pos.push(Math.sin(a) * w * r, y, Math.cos(a) * l * r); const v = c * (rib ? .86 + .14 * Math.cos(a * 20) : 1); col.push(v, v, v); } };
  const P = [[-.010, 1.10, .82], [.0, 1.20, .92], [.030, 1.21, 1], [.052, 1.17, .92], [.056, 1.09, .74]]; for (const [y, k, c] of P) ring(y, k, c, false); for (let j = 0; j <= rows; j++) { const t = j / rows, k = Math.cos(t * 1.5) ** .62; ring(.056 + (h - .02) * Math.sin(t * 1.5708), 1.10 * k + .004, .84 + .16 * t, true); }
  const n = P.length + rows + 1, S = seg + 1; for (let j = 0; j < n - 1; j++) for (let i = 0; i < seg; i++) { const a = j * S + i; idx.push(a, a + 1, a + S, a + S, a + 1, a + S + 1); }
  const b = pos.length / 3, R = .036, y0 = .056 + h + .012; for (let j = 0; j <= 8; j++) for (let i = 0; i <= 12; i++) { const u = j / 8 * Math.PI, a = i / 12 * 6.28318, r = R * (1 + .10 * Math.sin(i * 2.3 + j * 4.1)); pos.push(Math.sin(u) * Math.sin(a) * r, y0 + Math.cos(u) * r, Math.sin(u) * Math.cos(a) * r); const c = .9 + .16 * Math.sin(i * 3.1 + j * 2.7); col.push(c, c, c); } for (let j = 0; j < 8; j++) for (let i = 0; i < 12; i++) { const a = b + j * 13 + i; idx.push(a, a + 13, a + 1, a + 1, a + 13, a + 14); }
  return { pos, col, idx };
}

/** A sweatshirt's hood, down: a soft bag folded on the shoulders behind the neck, a thick collar round the neck, two cords. In the rest pose's own metres (three.js axes, z forward) → { pos, col, idx }        pure */
export function hoodDown() {
  const pos = [], col = [], idx = [], Z = [.04, .07, .10, .13, .16, .22, .25, .28, .31, .34, .40], Y = [1.323, 1.338, 1.349, 1.361, 1.371, 1.372, 1.373, 1.381, 1.391, 1.402, 1.402];
  const back = (z) => { let i = 0; while (i < Z.length - 2 && z > Z[i + 1]) i++; const t = Math.min(1, Math.max(0, (z - Z[i]) / (Z[i + 1] - Z[i]))); return Y[i] + (Y[i + 1] - Y[i]) * t; };
  const grid = (n, m, f) => { const b = pos.length / 3; for (let i = 0; i <= n; i++) for (let j = 0; j <= m; j++) { const [x, y, z, c] = f(i / n, j / m); pos.push(x, y, z); col.push(c, c, c); } for (let i = 0; i < n; i++) for (let j = 0; j < m; j++) { const a = b + i * (m + 1) + j; idx.push(a, a + m + 1, a + 1, a + 1, a + m + 1, a + m + 2); } };
  grid(16, 36, (r, q) => {      // the bag: rises to a fat rolled lip, sinks inside it; longer and softly pointed down the back
    const a = q * 6.28318, c = Math.cos(a), s = Math.sin(a), long = c > 0 ? .165 - .02 * Math.abs(s) : .06, x = s * .128 * r * (1 + .03 * Math.sin(a * 5)), z = .272 - c * long * r;
    const lip = r < .60 ? .026 + .040 * Math.sin(r / .60 * 1.5708) ** 2 : .066 * Math.sqrt(Math.max(0, 1 - ((r - .60) / .40) ** 2)), fold = .005 * Math.sin(a * 7 + r * 5) * r;
    return [x, back(z) + .004 + lip + fold - .8 * x * x, z, r < .52 ? .30 + .9 * r : .94 + .06 * Math.sin(a * 7 + r * 5)]; });
  const tube = (n, m, at, rad) => grid(n, m, (t, q) => { const [p, u, v, c] = at(t), a = q * 6.28318, k = Math.cos(a) * rad(t), l = Math.sin(a) * rad(t); return [p[0] + u[0] * k + v[0] * l, p[1] + u[1] * k + v[1] * l, p[2] + u[2] * k + v[2] * l, c]; });
  const ax = [0, .5, .866], up = [0, .866, -.5];      // (the neck's own way, and across it)
  tube(36, 10, (t) => { const a = t * 6.28318, s = Math.sin(a), c = Math.cos(a), o = [s, up[1] * c, up[2] * c]; return [[o[0] * .074, 1.352 + o[1] * .070, .338 + o[2] * .070], o, ax, .95 + .05 * Math.sin(a * 9)]; }, (t) => .020 + .006 * Math.cos(t * 6.28318));
  for (const s of [-1, 1]) tube(6, 6, (t) => [[s * (.030 + .006 * t), 1.292 - (.10 + .02 * s) * t, .392 - .02 * t], [1, 0, 0], [0, 0, 1], 1.25], (t) => (t > .8 ? .0048 : .0032));
  return { pos, col, idx };
}

export class StormKit {
  constructor({ group, head, headPivot, helmetBox, hubs, radius, chest = null, chestPivot = null }) { this.chest = chest; this.chestAt = chestPivot; this.group = group; this.head = head; this.at = headPivot; this.box = helmetBox; this.hubs = hubs; this.radius = radius; this.own = []; this.t = 0; this.phase = null; this.still = globalThis.matchMedia?.('(prefers-reduced-motion: reduce)')?.matches; }
  _add(parent, o) { o.userData.bake = false; parent.add(o); this.own.push(o); return o; }
  wear({ wings = false, sparks = false, hat = null, hood = null } = {}) {
    if (hood && !this.hood && this.chest) {      // [philadelphia] a hood that lies on the shoulders, not up
      const f = hoodDown(), g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(f.pos, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(f.col, 3)); g.setIndex(f.idx); g.computeVertexNormals();
      this.hood = this._add(this.chest, new THREE.Mesh(g, new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .95, side: THREE.DoubleSide }))); this.hood.name = 'Hood, down'; this.hood.position.set(-this.chestAt[0], -this.chestAt[1], -this.chestAt[2]); this.hood.castShadow = true;
    }
    if (this.hood) { this.hood.visible = !!hood; if (hood) this.hood.material.color.set(hood).multiplyScalar(1.28); }
    if (hat && !this.hat) {      // [philadelphia] a woolly hat over the helmet
      const B = this.box, w = (B.max[0] - B.min[0]) / 2, l = (B.max[2] - B.min[2]) / 2, h = B.max[1] - B.min[1], f = woolly(w * .70, h * .66, l * .62), g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(f.pos, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(f.col, 3)); g.setIndex(f.idx); g.computeVertexNormals();
      this.hat = this._add(this.head, new THREE.Mesh(g, new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .95, side: THREE.DoubleSide }))); this.hat.name = 'Woolly hat'; this.hat.position.set(-this.at[0], B.min[1] + h * .30 - this.at[1], (B.min[2] + B.max[2]) / 2 + l * .04 - this.at[2]); this.hat.rotation.x = -.10; this.hat.castShadow = true;
    }
    if (this.hat) { this.hat.visible = !!hat; if (hat) this.hat.material.color.set(hat); }
    if (wings && !this.wings) {
      const B = this.box, w = (B.max[0] - B.min[0]) / 2, y = B.min[1] + (B.max[1] - B.min[1]) * .52, z = B.min[2] + (B.max[2] - B.min[2]) * .46; this.wings = this._add(this.head, new THREE.Group()); this.wings.name = 'Helmet wings'; this.wings.position.set(-this.at[0], y - this.at[1], z - this.at[2]);
      const mat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .42, metalness: .15, side: THREE.DoubleSide, emissive: '#8a7448', emissiveIntensity: .45 });
      const L = [-1, 1].map((s) => { const f = wing(s); return { ...f, pos: f.pos.map((v, i) => (i % 3 ? v : v + s * w * .86)) }; }), n = L[0].pos.length / 3, g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([...L[0].pos, ...L[1].pos], 3)); g.setAttribute('color', new THREE.Float32BufferAttribute([...L[0].col, ...L[1].col], 3)); g.setIndex([...L[0].idx, ...L[1].idx.map((i) => i + n)]); g.computeVertexNormals(); const m = new THREE.Mesh(g, mat); m.name = 'Helmet wing pair'; m.castShadow = true; m.userData.keepShading = true; this.wings.add(m);
    }
    if (this.wings) this.wings.visible = !!wings;
    if (sparks && !this.sparks) {
      const g = new THREE.BufferGeometry(); this.p = new Float32Array(N * 3); this.v = new Float32Array(N * 3); this.life = new Float32Array(N).fill(-1); g.setAttribute('position', new THREE.BufferAttribute(this.p, 3)); g.setAttribute('life', new THREE.BufferAttribute(this.life, 1));
      this.sparks = this._add(this.group, new THREE.Points(g, glow('varying float k; void main(){ float d = length(gl_PointCoord - .5) * 2.; if (d > 1. || k <= 0.) discard; gl_FragColor = vec4(mix(vec3(1., .62, .16), vec3(.86, .94, 1.), k * k) * (1. - d) * (.6 + 1.2 * k), 1.); }', {}, 'attribute float life; varying float k; void main(){ k = clamp(life / .45, 0., 1.); vec4 m = modelViewMatrix * vec4(position, 1.); gl_PointSize = clamp(26. * (.35 + .65 * k) / -m.z, 0., 14.); gl_Position = life > 0. ? projectionMatrix * m : vec4(0., 0., 2., 1.); }'))); this.sparks.name = 'Tyre sparks'; this.sparks.frustumCulled = false; this.sparks.renderOrder = 6;
    }
    if (this.sparks) this.sparks.visible = !!sparks;
  }
  _bolt() {
    const pos = [], bary = []; for (const T of HELD) T.forEach(([x, z], i) => { pos.push(x, 0, z); bary.push(+(i === 0), +(i === 1), +(i === 2)); });
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('bary', new THREE.Float32BufferAttribute(bary, 3)); this.H = { value: 0 }; const mat = glow('varying vec3 v; uniform float uK; void main(){ if (uK < .02) discard; float e = min(v.y, v.z) / max(1. - v.x, .001); gl_FragColor = vec4(mix(vec3(1., .52, .03), vec3(1., .80, .26), smoothstep(.10, .40, e)) * (.9 + 1.5 * uK), 1.); }', { uK: this.H }, 'attribute vec3 bary; varying vec3 v; void main(){ v = bary; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }'); mat.blending = THREE.NoBlending; mat.transparent = false; mat.depthWrite = true; this.held = this._add(this.group, new THREE.Group()); this.held.name = 'Thunderbolt'; for (const r of [0, Math.PI / 2]) { const m = new THREE.Mesh(g, mat); m.rotation.z = r; m.frustumCulled = false; m.renderOrder = 7; this.held.add(m); }
    // the answer from the sky: sky-bolt.js's branches, drawn as strips that keep a width in the picture
    const P = [], T = [], S = [], I = []; let q = 5; const rand = () => (q = (q * 16807) % 2147483647) / 2147483647; for (const [L, k] of branches(THROW.highM, 26, rand)) for (let i = 0; i < L.length; i++) { const p = L[i], b = L[Math.max(0, i - 1)], n = i < L.length - 1 ? L[i + 1] : p.map((c, j) => c * 2 - b[j]), w = (.30 + .55 * k) * (k < 1 ? 1 - .8 * i / L.length : 1), j = P.length / 3; P.push(...p, ...p); T.push(...n, ...n); S.push(w, k, -w, k); if (i) I.push(j - 2, j - 1, j, j - 1, j + 1, j); }
    const s = new THREE.BufferGeometry(); s.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); s.setAttribute('to', new THREE.Float32BufferAttribute(T, 3)); s.setAttribute('sd', new THREE.Float32BufferAttribute(S, 2)); s.setIndex(I); this.K = { value: 0 };
    this.sky = this._add(this.group, new THREE.Mesh(s, glow('varying float a, b; uniform float uK; void main(){ float d = min(1., abs(a)); gl_FragColor = vec4((mix(vec3(.72, .84, 1.), vec3(1.), smoothstep(.17, .07, d)) * (smoothstep(.17, .07, d) * 2.2 + pow(1. - d, 2.6) * .34)) * b * uK, 1.); }', { uK: this.K }, 'attribute vec3 to; attribute vec2 sd; varying float a, b; void main(){ vec4 p = modelViewMatrix * vec4(position, 1.), n = modelViewMatrix * vec4(to, 1.); vec2 d = normalize(n.xy - p.xy + 1e-5); p.xy += vec2(-d.y, d.x) * sd.x * 3.; a = sign(sd.x); b = sd.y; gl_Position = projectionMatrix * p; }'))); this.sky.name = 'Thunderbolt from the sky'; this.sky.frustumCulled = false; this.sky.renderOrder = 8; this.sky.visible = false;
    this.F = { value: 0 }; this.near = 0; this.sheet = this._add(this.group, new THREE.Mesh(new THREE.BufferGeometry().setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 3, -1, 0, -1, 3, 0]), 3)), glow('varying vec2 v; uniform float uF; void main(){ gl_FragColor = vec4(vec3(.62, .74, 1.) * uF * (.5 + .5 * smoothstep(-.6, .9, v.y)), 1.); }', { uF: this.F }, 'varying vec2 v; void main(){ v = position.xy; gl_Position = vec4(position.xy, 0., 1.); }'))); this.sheet.material.depthTest = false; this.sheet.name = 'Thunderbolt flash'; this.sheet.frustumCulled = false; this.sheet.renderOrder = 999; this.sheet.visible = false;
    this.held.children[0].onBeforeRender = this.sky.onBeforeRender = (r, sc, cam) => { this.near = cam.position.distanceTo(this.group.position) < 15 ? 1 : 0; };      // (the sky flashes only for whoever rides with him in the picture's middle, not for a stranger's salute down the road)
  }
  tick(dt, speed, wrist = null, e = null) {
    this.t += dt;
    if (this.sparks?.visible) {
      const go = speed > 2.2; let n = go ? Math.min(3, dt * (10 + speed * 5)) : 0;
      for (let i = 0; i < N; i++) {
        if (this.life[i] > 0) { this.life[i] -= dt; for (let a = 0; a < 3; a++) this.p[i * 3 + a] += this.v[i * 3 + a] * dt; this.v[i * 3 + 1] -= 9.8 * dt; if (this.p[i * 3 + 1] < .012) { this.p[i * 3 + 1] = .012; this.v[i * 3 + 1] *= -.35; } }
        else if (n > 0 && Math.random() < n) { n -= 1; const h = this.hubs[Math.random() < .72 ? 1 : 0], q = Math.random(); this.p.set([(Math.random() - .5) * .025, .02 + q * .05, h - .06 - q * .10], i * 3); this.v.set([(Math.random() - .5) * 1.5, .7 + Math.random() * 1.6, -(1.0 + speed * (.18 + .30 * Math.random()))], i * 3); this.life[i] = .20 + .30 * Math.random(); }
      }
      this.sparks.geometry.attributes.position.needsUpdate = this.sparks.geometry.attributes.life.needsUpdate = true;
    }
    if (e != null && e < 3 && !this.held) this._bolt(); if (!this.held) return;
    if (e != null && e < THROW.at + .2 && this.phase !== 'thrown') this.phase = 'hand'; if (e != null && e >= THROW.at && this.phase === 'hand') { this.phase = 'thrown'; this.fly = 0; this.from = wrist?.clone() || new THREE.Vector3(0, 1.4, .3); } if (e == null && this.phase === 'hand') this.phase = null;
    const T = THROW.strike - THROW.at;
    if (this.phase === 'hand' && wrist) { const k = Math.min(1, e / THROW.hold), w = 1 + .12 * Math.sin(this.t * 31); this.held.visible = k > .25; this.held.position.copy(wrist).add(_a.set(0, .06, 0)); this.held.rotation.set(-.62, .12, .4); this.held.scale.setScalar(.45 + .85 * k); this.H.value = Math.max(0, k * 1.35 - .35) * w; this.sky.visible = this.sheet.visible = false; }
    else if (this.phase === 'thrown') {
      this.fly += dt; const f = this.fly / T; this.held.visible = f < 1; if (f < 1) { this.held.position.lerpVectors(this.from, _a.set(0, 9, THROW.aheadM), f * f * .4 + f * .6); this.held.rotation.set(-.2, 0, this.t * 9); this.held.scale.setScalar(1.1 + 2.2 * f); this.H.value = 1.2; }
      const p = pulse(this.fly - T); this.sky.visible = p.bolt > .01; this.sky.position.set(0, .2, THROW.aheadM); this.K.value = p.bolt; const F = this.still ? 0 : p.flash * this.near * .17; this.sheet.visible = F > .003; this.F.value = F; if (this.fly > T + 1.5) { this.phase = null; this.sky.visible = this.sheet.visible = this.held.visible = false; }
    } else this.held.visible = false;
  }
  dispose() { for (const o of this.own) { o.traverse((q) => { q.geometry?.dispose(); q.material?.dispose?.(); }); o.removeFromParent(); } this.own = []; }
}
const _a = new THREE.Vector3();
