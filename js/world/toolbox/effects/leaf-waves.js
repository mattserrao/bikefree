// A gust that sweeps fallen leaves over the road: they lift from one bank, stream across the rider's way in waves and settle on the other. [central park treatment, 24 Dec 2026]
//
//   scene "leafWaves": [{ "fromM", "toM", "count": 1500, "colors": ['#d98a2b', …], "mps": the wind across the road, 6.5 (minus: from the right) }]
//   const G = new LeafWaves(parent, list, { frameAt, heightAt, index, dist })      G.tick(dt, camera, light) · G.dispose()
// Leaves live in a box that goes with the rider and wraps at its edges, so each keeps its place in the world. One draw, only in its stretch (eased over 50 m); off on Light. Silent.
import * as THREE from '../../../../vendor/three.js';
import { randomSequence } from '../core/random.js';

export class LeafWaves {
  constructor(parent, list, { frameAt, index = null, dist = null }) {
    this.list = list; this.frameAt = frameAt; this.index = index; this.dist = dist; this.n = 0; this.s = NaN; const c = list[0] || {}, N = Math.round(Math.max(...list.map((q) => q.count || 1500), 1)), rand = randomSequence(2417), g = new THREE.InstancedBufferGeometry(), seed = new Float32Array(N * 4), tint = new Float32Array(N * 3), cols = (c.colors || ['#d98a2b', '#c4562a', '#e2b440']).map((h) => new THREE.Color(h));
    g.setIndex([0, 1, 2, 0, 2, 3, 0, 3, 4, 0, 4, 5]); g.setAttribute('position', new THREE.Float32BufferAttribute([-.5, 0, 0, -.18, -.34, .10, .24, -.26, .06, .5, 0, -.04, .24, .26, .06, -.18, .34, .10], 3)); g.instanceCount = N;
    for (let i = 0; i < N; i++) { seed.set([rand(), rand(), rand(), (i + .5) / N], i * 4); const k = cols[i % cols.length], v = .75 + rand() * .5; tint.set([k.r * v, k.g * v, k.b * v], i * 3); } g.setAttribute('aSeed', new THREE.InstancedBufferAttribute(seed, 4)); g.setAttribute('aTint', new THREE.InstancedBufferAttribute(tint, 3));
    this.uniforms = { uT: { value: 0 }, uK: { value: 0 }, uAt: { value: new THREE.Vector3() }, uX: { value: new THREE.Vector2(1, 0) }, uW: { value: 6.5 }, uLight: { value: new THREE.Color(1, 1, 1) } };
    this.material = new THREE.ShaderMaterial({ uniforms: this.uniforms, side: THREE.DoubleSide, transparent: false,
      // along the wind a box of 52 m, along the road 64 m; the leaves' height follows the wave they ride: low and fast on the asphalt, tumbling up where a wave breaks
      vertexShader: `attribute vec4 aSeed; attribute vec3 aTint; uniform float uT, uK, uW; uniform vec3 uAt; uniform vec2 uX; varying vec3 vC; varying float vUp;
        void main() {
          float fast = .62 + .76 * aSeed.y, a = aSeed.x * 6.283; vec2 B = vec2(52., 64.), o = vec2(dot(uAt.xz, uX), dot(uAt.xz, vec2(-uX.y, uX.x)));
          vec2 q = vec2(aSeed.x * B.x + uT * uW * fast, aSeed.z * B.y + sin(uT * .8 + a) * 1.4 + uT * .9); q = mod(q - o + B * .5, B) - B * .5;
          float wave = .5 + .5 * sin(uT * 1.15 - q.x * .16 + (q.y + o.y) * .11), lift = pow(wave, 3.) * (.35 + 3.6 * aSeed.y * aSeed.y) + .05 + .22 * abs(sin(uT * (3. + 3. * aSeed.z) + a));
          float edge = smoothstep(26., 19., abs(q.x)) * smoothstep(32., 24., abs(q.y)), on = step(aSeed.w, uK) * step(.02, edge);
          float u = uT * (5. + aSeed.z * 6.) * (.4 + wave) + a, v = uT * 1.7 + a * 3.; vec3 l = position * (.10 + .07 * aSeed.z) * edge; l = vec3(l.x, l.y * cos(u) - l.z * sin(u), l.y * sin(u) + l.z * cos(u)); l = vec3(l.x * cos(v) + l.z * sin(v), l.y, -l.x * sin(v) + l.z * cos(v));
          vec3 c = vec3(uAt.x + uX.x * q.x - uX.y * q.y, uAt.y + lift * edge, uAt.z + uX.y * q.x + uX.x * q.y); vec4 mv = viewMatrix * vec4(c + l, 1.); float near = -(viewMatrix * vec4(c, 1.)).z; vUp = .62 + .38 * abs(cos(u)); vC = aTint; gl_Position = on > .5 && near > 2.2 ? projectionMatrix * mv : vec4(2., 2., 2., 1.);
        }`,
      fragmentShader: 'varying vec3 vC; varying float vUp; uniform vec3 uLight; void main() { gl_FragColor = vec4(vC * uLight * vUp, 1.);\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}' });
    this.mesh = new THREE.Mesh(g, this.material); this.mesh.name = 'Leaf gust, moving'; this.mesh.frustumCulled = false; this.mesh.visible = false; parent.add(this.mesh);
  }
  tick(dt, camera) {
    const c = camera?.position || camera; if (!c) return; if (!(this.n++ % 4)) { const h = this.index?.nearest(c.x, c.z, 60); if (h) this.s = this.dist[h.i]; }
    const U = this.uniforms, G = this.list.find((q) => this.s > q.fromM - 60 && this.s < q.toM + 60), k = G ? Math.max(0, Math.min(1, (this.s - G.fromM + 50) / 50, (G.toM + 50 - this.s) / 50)) : 0; this.mesh.visible = k > 0; if (!k) return; U.uT.value += Math.min(.1, dt || 0);
    const f = this.frameAt(this.s + 9), e = 1 - Math.exp(-(dt || 0) * 1.5), sg = (G.mps || 6.5) < 0 ? -1 : 1, x = -f.fz * sg, z = f.fx * sg, X = U.uX.value; if (!this._on) { X.set(x, z); U.uAt.value.y = f.y; } else { X.x += (x - X.x) * e; X.y += (z - X.y) * e; X.normalize(); U.uAt.value.y += (f.y - U.uAt.value.y) * Math.min(1, e * 4); } this._on = true;
    U.uAt.value.x = f.x; U.uAt.value.z = f.z; U.uW.value = Math.abs(G.mps || 6.5); U.uK.value = k * k * (3 - 2 * k) * (G.count || 1500) / this.mesh.geometry.instanceCount;
  }
  /** The engine's sun and sky on the leaves. */
  light(sun, sky) { this.uniforms.uLight.value.copy(sun).multiplyScalar(.17).add(sky); }
  dispose() { this.mesh.geometry.dispose(); this.material.dispose(); this.mesh.removeFromParent(); }
}
