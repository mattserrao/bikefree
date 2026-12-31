// Lamps on dark water: under each light its own broken streak, running from below it towards whoever looks. [philadelphia, 31 Dec 2026]
//
//   scene "glints": { "points": [[lat, lon, "#ffd6a0", how long at the most m, 40, how wide m, 1.2], …] (where the light stands over the water), "waterM": 0, "k": brightness, 1, "reachM": 420 }
//   const W = new WaterGlints(parent, cfg, { toLocal })      W.tick(dt, camera) · W.dispose()
//   streak(L, h, most)      how far a streak runs from below its light, for an eye L m off and h m over the water        pure
// One draw for all, none when no light is near. Off unless a scene asks.
import * as THREE from '../../../../vendor/three.js';
export const streak = (L, h, most = 40) => Math.min(most, Math.max(0, L - Math.max(2, h * 1.5)) * .72);
export class WaterGlints {
  constructor(parent, cfg, { toLocal }) {
    const P = (cfg.points || []).map(([la, lo, c = '#ffd6a0', most = 40, w = 1.2]) => ({ ...toLocal(la, lo), c: new THREE.Color(c), most, w })); this.P = P; this.reach = cfg.reachM ?? 420; this.t = 0; const g = this.g = new THREE.InstancedBufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute([-1, 0, 0, 1, 0, 0, 1, 1, 0, -1, 1, 0], 3)); g.setIndex([0, 1, 2, 0, 2, 3]); const at = (n, f) => g.setAttribute(n, new THREE.InstancedBufferAttribute(new Float32Array(P.flatMap(f)), n === 'aAt' ? 4 : 4)); at('aAt', (p, i) => [p.x, p.z, p.most, p.w]); at('aCol', (p, i) => [p.c.r, p.c.g, p.c.b, (Math.abs(Math.sin(i * 91.7 + 1.3) * 437.5) % 1) * 31]); g.instanceCount = P.length;
    this.U = { uT: { value: 0 }, uY: { value: (cfg.waterM ?? 0) + .07 }, uK: { value: cfg.k ?? 1 }, uR: { value: this.reach } };
    this.mesh = new THREE.Mesh(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, uniforms: this.U, vertexShader: `#include <common>\n#include <logdepthbuf_pars_vertex>\nattribute vec4 aAt, aCol; uniform float uY, uR; varying vec2 vQ; varying vec4 vC; varying float vF, vN;
      void main(){ vec2 d = cameraPosition.xz - aAt.xy; float L = length(d), n = min(aAt.z, max(0., L - max(2., (cameraPosition.y - uY) * 1.5)) * .72); vec2 to = d / max(L, .01), r = vec2(to.y, -to.x); vec2 p = aAt.xy + r * position.x * aAt.w * (1. + position.y * .7) + to * position.y * n; vQ = position.xy; vC = aCol; vN = n; vF = 1. - smoothstep(uR * .7, uR, L); gl_Position = projectionMatrix * viewMatrix * vec4(p.x, uY, p.y, 1.);\n#include <logdepthbuf_vertex>\n}`,
      fragmentShader: `#include <common>\n#include <logdepthbuf_pars_fragment>\nuniform float uT, uK; varying vec2 vQ; varying vec4 vC; varying float vF, vN; float h2(vec2 p){ vec3 q = mod(vec3(p.xyx), 97.) * .1031; q += dot(q, q.yzx + 33.33); q -= floor(q); float r = (q.x + q.y) * q.z; return r - floor(r); }
      float n1(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(h2(i), h2(i + vec2(1., 0.)), f.x), mix(h2(i + vec2(0., 1.)), h2(i + vec2(1., 1.)), f.x), f.y); }
      void main(){\n#include <logdepthbuf_fragment>\nfloat m = vQ.y * vN, a = n1(vec2(vQ.x * 1.1 + vC.w, m * 1.7 - uT * .45)), b = n1(vec2(vQ.x * 2.3 - vC.w, m * 4.1 + uT * .6)), far = smoothstep(.12, .7, fwidth(m) * 1.7), w = 1. - smoothstep(.15, 1., abs(vQ.x + (a - .5) * 1.1 * (1. - far))), up = clamp(1. - vQ.y, 0., 1.), k = w * mix(smoothstep(.34, .72, a * .6 + b * .4 + .16 * up), .34, far) * sqrt(up) * up * smoothstep(0., .03, clamp(vQ.y, 0., 1.)) * clamp(vF, 0., 1.) * uK * mix(1., .55, far); if (k < .008) discard; gl_FragColor = vec4(min(vC.rgb * k * .85, vec3(.8)), 1.); }` }));
    this.mesh.name = 'Lamps on the water'; this.mesh.frustumCulled = false; this.mesh.renderOrder = 6; this.mesh.userData.replaced = false; parent.add(this.mesh);
  }
  tick(dt, camera) { const c = camera?.position; if (!c) return; this.t += Math.min(.1, dt || 0); this.U.uT.value = this.t % 600; const R = this.reach + 20; this.mesh.visible = this.P.some((p) => Math.abs(p.x - c.x) < R && Math.abs(p.z - c.z) < R); }
  dispose() { this.g.dispose(); this.mesh.material.dispose(); this.mesh.removeFromParent(); }
}
