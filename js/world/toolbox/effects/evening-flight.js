// A stream of small wings over the ride at the end of the day: fruit bats leaving their trees, swallows coming home. It follows one path across the sky, each a little on its own way. [sydney treatment, 23 Dec 2026]
//
//   scene "eveningFlight": { "fromM", "toM": the stretch of the ride it is out for, "path": [[lat, lon, m above the sea], …], "count": 160, "wingM": 1.1 (across the wings), "mps": 9, "spreadM": [22, 9] (to the side, up and down), "beat": 5 (a second), "color": "#1c1a20" }
//   const F = new EveningFlight(parent, cfg, { toLocal, low })      F.tick(dt, s) · F.dispose()
// One draw while it is out, none else: where each is and how its wings stand is worked out in the shader.
import * as THREE from '../../../../vendor/three.js';
import { randomSequence } from '../core/random.js';

const N = 16;
/** the path as N points equally far apart along a smooth curve        pure */
export function evenPath(P) { return new THREE.CatmullRomCurve3(P.map(([x, y, z]) => new THREE.Vector3(x, y, z)), false, 'centripetal').getSpacedPoints(N - 1); }

export class EveningFlight {
  constructor(parent, cfg, { toLocal, low = false } = {}) {
    this.cfg = cfg; this.t = 0; const n = Math.round((cfg.count || 160) * (low ? .5 : 1)), r = randomSequence(41), W = evenPath(cfg.path.map(([la, lo, y]) => { const p = toLocal(la, lo); return [p.x, y, p.z]; })), g = new THREE.InstancedBufferGeometry(), [sx, sy] = cfg.spreadM || [22, 9];
    // nose at −z: a short body, each wing two pieces so that it bends as it beats (x: how far out, of half the span)
    const V = [[0, -.22], [.16, 0], [0, .26], [-.16, 0], [.10, -.12], [.56, -.20], [.50, .12], [.10, .14], [1, .02], [-.10, -.12], [-.56, -.20], [-.50, .12], [-.10, .14], [-1, .02]], I = [0, 1, 2, 0, 2, 3, 4, 5, 6, 4, 6, 7, 5, 8, 6, 9, 11, 10, 9, 12, 11, 10, 11, 13];
    g.setAttribute('position', new THREE.Float32BufferAttribute(V.flatMap(([x, z]) => [x, 0, z]), 3)); g.setIndex(I); const A = new Float32Array(n * 4), B = new Float32Array(n * 2), bell = () => (r() + r() + r()) / 1.5 - 1; for (let i = 0; i < n; i++) { A.set([r(), bell() * sx, bell() * sy, r()], i * 4); B.set([.8 + .45 * r(), .85 + .3 * r()], i * 2); }
    g.setAttribute('aA', new THREE.InstancedBufferAttribute(A, 4)); g.setAttribute('aB', new THREE.InstancedBufferAttribute(B, 2)); g.instanceCount = n; let L = 0; for (let i = 1; i < N; i++) L += W[i].distanceTo(W[i - 1]);
    this.u = { uT: { value: 0 }, uP: { value: W }, uL: { value: L }, uV: { value: cfg.mps || 9 }, uW: { value: (cfg.wingM || 1.1) / 2 }, uBeat: { value: cfg.beat || 5 }, uC: { value: new THREE.Color(cfg.color || '#1c1a20') }, uOn: { value: 0 } };
    this.mat = new THREE.ShaderMaterial({ uniforms: this.u, side: THREE.DoubleSide, vertexShader: `#include <common>
      #include <logdepthbuf_pars_vertex>
      uniform vec3 uP[${N}]; uniform float uT, uL, uV, uW, uBeat, uOn; attribute vec4 aA; attribute vec2 aB;
      void main() { float s = fract(aA.x + uT * uV * aB.y / uL), f = s * ${N - 1}., k; int i = int(min(f, ${N - 2}.)); k = f - float(i); vec3 a = uP[i], b = uP[i + 1], w = normalize(b - a), q = normalize(cross(w, vec3(0., 1., 0.)));
        float t = uT + aA.w * 40., dart = sin(t * .7 + aA.w * 9.) * 3. + sin(t * 1.9) * .9, up = sin(t * .9 + aA.w * 5.) * 1.6; vec3 c = mix(a, b, k) + q * (aA.y + dart) + vec3(0., aA.z + up, 0.);
        vec3 h = normalize(w + q * cos(t * .7 + aA.w * 9.) * .22), e = normalize(cross(h, vec3(0., 1., 0.))); float beat = sin(t * uBeat * 6.2832 * aB.y), out1 = abs(position.x); vec3 p = c + (e * position.x * (1. - .25 * abs(beat) * out1) - h * position.z + vec3(0., 1., 0.) * (beat * .55 * out1 * out1 + .08)) * uW * aB.x * uOn * smoothstep(0., .04, s) * smoothstep(1., .94, s);
        gl_Position = projectionMatrix * viewMatrix * vec4(p, 1.);
        #include <logdepthbuf_vertex>
      }`, fragmentShader: `#include <common>
      #include <logdepthbuf_pars_fragment>
      uniform vec3 uC; void main() {
        #include <logdepthbuf_fragment>
        gl_FragColor = vec4(uC, 1.);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
      }` });
    this.mesh = new THREE.Mesh(g, this.mat); this.mesh.name = 'Evening flight'; this.mesh.frustumCulled = false; this.mesh.castShadow = false; this.mesh.userData.bake = false; this.mesh.visible = false; parent.add(this.mesh);
  }
  /** s: the rider's metre. They come and go over two seconds. */
  tick(dt, s) { const on = s >= this.cfg.fromM && s < this.cfg.toM, u = this.u.uOn; if (!on && u.value <= 0) { this.mesh.visible = false; return; } this.mesh.visible = true; this.t += Math.min(.1, dt || 0); this.u.uT.value = this.t; u.value = Math.max(0, Math.min(1, u.value + (on ? .5 : -.5) * (dt || .016))); }
  dispose() { this.mesh.geometry.dispose(); this.mat.dispose(); this.mesh.removeFromParent(); }
}
