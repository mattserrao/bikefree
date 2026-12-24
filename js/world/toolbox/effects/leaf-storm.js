// A storm of leaves: a gust takes the wood's leaves across the road round the rider, some whirling past, some running along the ground, and those that came down before lie on the road's edges. [ghisallo treatment, 24 Dec 2026]
//
//   "leafStorm": { zones: [{ fromM, toM, k 0–1 }], carpet: [{ fromM, toM, perM }], colors: ['#c9922a', …], count, windDeg: the compass point it blows from, windMps }
//
//   const L = new LeafStorm(parent, cfg, { quality, frameAt, end })      frameAt(s, lateral) → { position, right } of the drawn road
//   L.tick(dt, camera, s) · L.uniforms.uLight (how bright leaves are in this light) · L.dispose()
//
// The leaves in the air: one draw, a box of them that goes with the rider and wraps at its edges, so each keeps its place in the world as he rides through. The wind comes in gusts (the way it has blown is added up here, not in the shader, so a gust never makes a leaf
// jump). The leaves on the ground: small meshes of 120 m each, drawn within reach. On Light a third of them fly and none lie.
import * as THREE from '../../../../vendor/three.js';
import { randomSequence } from '../core/random.js';

const BOX = [56, 13, 56], EASE = 70, CHUNK = 120, REACH = 150;
const LEAF = [[0, -.62], [.34, -.16], [.30, .22], [0, .62], [-.30, .22], [-.34, -.16]];      // a chestnut's leaf, short: point, belly, stalk

/** how hard it blows at s metres (0–1), eased at each zone's ends        pure */
export const strengthAt = (zones, s) => zones.reduce((m, z) => { const q = Math.max(0, Math.min(1, Math.min(s - z.fromM, z.toM - s) / EASE + .5)); return Math.max(m, (z.k ?? 1) * q * q * (3 - 2 * q)); }, 0);
/** the wind's strength at t seconds: a steady part and gusts of unequal length, .45 … 1.6        pure */
export const gust = (t) => .95 + .4 * Math.sin(t * .61) * Math.sin(t * .23 + 1.3) + .25 * Math.sin(t * 1.37 + .7);

const V = `attribute vec4 aSeed; attribute vec3 aTint; uniform float uT, uK, uLight; uniform vec3 uCam, uPlane; uniform vec2 uBlown; varying vec3 vC; varying float vA;
  void main() { vec3 B = vec3(${BOX.map((v) => v.toFixed(1)).join(',')}); float a = aSeed.x * 6.283, low = step(.72, fract(aSeed.w * 37.7)), w = 1.1 + aSeed.y * 1.6;
    vec3 p = aSeed.xyz * B; p.xz += uBlown * (.75 + .5 * aSeed.y) * mix(1., .62, low); p.y -= uT * (.5 + aSeed.z * .7);
    p += vec3(sin(uT * w + a) * .8, sin(uT * w * 1.7 + a * 3.) * .5, cos(uT * w * .8 + a * 2.) * .8); vec3 o = uCam + vec3(0., 2.2, 0.); p = mod(p - o + B * .5, B) - B * .5 + o;
    float g = uPlane.x + dot(uPlane.yz, p.xz - uCam.xz); p.y = mix(max(p.y, g + .12), g + .07 + .55 * pow(abs(sin(uT * w * 1.3 + a)), 3.) , low);
    float u = uT * (2.4 + aSeed.z * 3.4) + a, v = a * 3. + uT * 1.4, s = (.10 + aSeed.y * .07); vec3 q = vec3(position.x, position.z, position.y) * s;
    q = vec3(q.x, q.y * cos(u) - q.z * sin(u), q.y * sin(u) + q.z * cos(u)); q = vec3(q.x * cos(v) + q.z * sin(v), q.y, -q.x * sin(v) + q.z * cos(v));
    vec4 mv = viewMatrix * vec4(p + q, 1.); float near = -(viewMatrix * vec4(p, 1.)).z; vA = step(aSeed.w, uK) * smoothstep(${(BOX[0] / 2).toFixed(1)}, ${(BOX[0] / 2 - 6).toFixed(1)}, length(p.xz - o.xz)) * smoothstep(1.5, 2.6, near);
    vC = aTint * (.62 + .55 * abs(cos(u))) * uLight; gl_Position = vA > .01 ? projectionMatrix * mv : vec4(2., 2., 2., 1.); }`;
const F = `varying vec3 vC; varying float vA; void main() { gl_FragColor = vec4(vC, vA);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}`;

const leafShape = (flat) => { const P = [], I = [1, 2, 0, 2, 5, 0, 2, 3, 5, 3, 4, 5]; for (const [x, y] of LEAF) P.push(...(flat ? [x, .10 * Math.abs(x) + .05 * y * y, y] : [x, y, .22 * Math.abs(x)])); return { P, I }; };

export class LeafStorm {
  constructor(parent, cfg, { quality = 'balanced', frameAt = null, end = Infinity } = {}) {
    this.zones = cfg.zones || []; this.wind = cfg.windMps ?? 5.5; const w = ((cfg.windDeg ?? 240) + 180) * Math.PI / 180; this.way = [Math.sin(w), -Math.cos(w)]; this.t = 0; this.blown = [0, 0]; this.end = end; this.frameAt = frameAt;
    const low = quality === 'low', n = Math.round((cfg.count || 1300) * (low ? .33 : quality === 'balanced' ? 1 : 1.35)), rand = randomSequence(2417), cols = (cfg.colors || ['#c9922a', '#b5671f', '#8f4a1c', '#a8862f', '#6f5a26']).map((c) => new THREE.Color(c)), { P, I } = leafShape(false);
    const g = new THREE.InstancedBufferGeometry(); g.instanceCount = n; g.setIndex(I); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); const seed = new Float32Array(n * 4), tint = new Float32Array(n * 3);
    for (let i = 0; i < n; i++) { seed.set([rand(), rand(), rand(), (i + .5) / n], i * 4); const c = cols[Math.floor(rand() * cols.length)], b = .8 + rand() * .4; tint.set([c.r * b, c.g * b, c.b * b], i * 3); }
    g.setAttribute('aSeed', new THREE.InstancedBufferAttribute(seed, 4)); g.setAttribute('aTint', new THREE.InstancedBufferAttribute(tint, 3));
    this.uniforms = { uT: { value: 0 }, uK: { value: 0 }, uLight: { value: 1 }, uCam: { value: new THREE.Vector3() }, uPlane: { value: new THREE.Vector3(-1e4, 0, 0) }, uBlown: { value: new THREE.Vector2() } };
    this.material = new THREE.ShaderMaterial({ uniforms: this.uniforms, side: THREE.DoubleSide, transparent: true, depthWrite: false, vertexShader: V, fragmentShader: F });
    this.mesh = new THREE.Mesh(g, this.material); this.mesh.name = 'Storm of leaves'; this.mesh.frustumCulled = false; this.mesh.renderOrder = 6; this.mesh.visible = false; parent.add(this.mesh); this.lying = [];
    if (!low && frameAt) for (const z of cfg.carpet || []) for (let a = z.fromM; a < Math.min(z.toM, end); a += CHUNK) this._lay(parent, a, Math.min(a + CHUNK, z.toM, end), z.perM || 5, rand, cols);
  }

  /** The leaves that have come down, most of them blown together at the road's edges. */
  _lay(parent, a, b, perM, rand, cols) {
    const n = Math.round((b - a) * perM), { P, I } = leafShape(true), g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setIndex(I); g.computeVertexNormals();
    this.matL ||= new THREE.MeshStandardMaterial({ roughness: .9, side: THREE.DoubleSide }); const m = new THREE.InstancedMesh(g, this.matL, n), M = new THREE.Matrix4(), Q = new THREE.Quaternion(), E = new THREE.Euler(), S = new THREE.Vector3(), p = new THREE.Vector3(), c = new THREE.Color();
    for (let i = 0; i < n; i++) {
      const heap = Math.sin(i * .013 + a) * .5 + .5, s = a + rand() * (b - a), sd = rand() < .5 ? -1 : 1, lat = sd * (rand() < .8 ? 3.05 + (rand() + rand() - 1) * 1.1 * (.45 + heap) : rand() * 2.4), f = this.frameAt(s, lat); p.copy(f.position); p.y += (f.lift ?? .13) + .13 + rand() * .03;
      E.set((rand() - .5) * .5, rand() * 6.283, (rand() - .5) * .5); Q.setFromEuler(E); S.setScalar(.09 + rand() * .07); m.setMatrixAt(i, M.compose(p, Q, S)); m.setColorAt(i, c.copy(cols[Math.floor(rand() * cols.length)]).multiplyScalar(.85 + rand() * .5));
    }
    m.name = 'Fallen leaves on the street'; m.castShadow = false; m.receiveShadow = true; m.computeBoundingSphere(); m.visible = false; m.userData.span = [a, b]; parent.add(m); this.lying.push(m);
  }

  tick(dt, camera, s) {
    const p = camera?.position || camera; if (!p) return; const d = Math.min(.1, dt || 0), k = Number.isFinite(s) ? strengthAt(this.zones, s) : 0, U = this.uniforms, v = this.wind * gust(this.t) * (.35 + .65 * k); this.t += d; this.blown[0] += this.way[0] * v * d; this.blown[1] += this.way[1] * v * d;
    U.uT.value = this.t; U.uBlown.value.set(this.blown[0], this.blown[1]); U.uCam.value.copy(p); U.uK.value = k; this.mesh.visible = k > .005;
    if (k > .005 && this.frameAt) {      // the road's own plane here: what runs along the ground keeps to it
      const e = this.end - 1, A = this.frameAt(Math.max(0, Math.min(e, s - 6)), 0).position, ax = A.x, ay = A.y, az = A.z, C = this.frameAt(Math.max(0, Math.min(e, s + 14)), 0).position, dx = C.x - ax, dz = C.z - az, L2 = dx * dx + dz * dz || 1, q = (C.y - ay) / L2;
      U.uPlane.value.set(ay + .13 + ((p.x - ax) * dx + (p.z - az) * dz) * q, dx * q, dz * q);
    }
    for (const m of this.lying) { const [a, b] = m.userData.span; m.visible = Number.isFinite(s) && s > a - REACH && s < b + 25; }
  }

  dispose() { for (const m of [this.mesh, ...this.lying]) { m.removeFromParent(); m.geometry.dispose(); m.dispose?.(); } this.material.dispose(); this.matL?.dispose(); }
}
