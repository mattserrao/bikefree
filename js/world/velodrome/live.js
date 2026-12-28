// The great screens live (the broadcast picture only): cameras beside the track follow whoever rides, a new one takes over as he passes; the lap's figures lie over the picture as on
// television; and when the last lap ends the finish is shown again, slowly. [velodrome broadcast, 28 Dec 2026]
//
//   CUTS                       the cameras: { m (track metre), d (right of the line), h, from (metres before it that it takes over) }     pure
//   cutFor(s)                  which camera sees track metre s     pure
//   new Live(world)            .map (what the screens show, and the boards mirror) · tick(n) once a frame, after the picture · dispose()
import * as THREE from '../../../vendor/three.js';
import { trackAt, surfaceAt, bankAt, LAP_M, FINISH_S, TRACK } from '../../velodrome/track.js';
import { MIRROR, SELF } from './boards.js';

const W = TRACK.width / 2;
/** Low by the barrier, from the infield as a rule; in the bends' middle high up; one under the tunnel's ceiling. */
export const CUTS = [[70, 1, 1.5], [150, 1, 2.6], [245, 1, 1.4], [330, 1, 2.0], [430, -1, 1.7], [520, 1, 2.4], [620, 1, 1.5], [715, 1, 2.8], [800, 1, 1.4], [905, -1, 1.7], [992, 0, 3.6]].map(([m, side, h], i, L) => {
  const turn = bankAt(m).turn || 1, d = side ? side * turn * (W + .75) : 2.9; return { m, d, h, from: ((m - L[(i + L.length - 1) % L.length][0] + LAP_M) % LAP_M) - 7 }; });
export function cutFor(s) { let best = 0, k0 = 1e9; for (let i = 0; i < CUTS.length; i++) { const k = ((CUTS[i].m + 7 - s) % LAP_M + LAP_M) % LAP_M; if (k < k0) { k0 = k; best = i; } } return best; }

const SIZE = [896, 448], KEPT = 48, SLOW = .40;
export class Live {
  constructor(world) {
    this.w = world; this.cam = new THREE.PerspectiveCamera(20, 2, .5, 420); this.look = new THREE.Vector3(); this.cut = -1; this.n = 0; this.back = null;
    const o = { type: THREE.HalfFloatType, samples: 4, generateMipmaps: false, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter };
    this.shot = new THREE.WebGLRenderTarget(...SIZE, o); this.out = new THREE.WebGLRenderTarget(...SIZE, { type: THREE.UnsignedByteType, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter, depthBuffer: false }); this.map = this.out.texture;
    this.tape = null; this.head = 0; this.full = 0; this.play = -1; this.age = 0; this.rec = 0;
    this.scene = new THREE.Scene(); this.flat = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1); this.quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2)); this.quad.frustumCulled = false; this.scene.add(this.quad);
    const V = 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy, 0., 1.); }', mk = (f, u) => new THREE.ShaderMaterial({ vertexShader: V, fragmentShader: f, uniforms: u, depthTest: false, depthWrite: false });
    this.tone = mk('varying vec2 vUv; uniform sampler2D uT; void main(){ vec3 c = texture2D(uT, vUv).rgb * 1.10; c = c * (1. + c * .16) / (1. + c * .92); float l = dot(c, vec3(.21, .72, .07)); c = mix(vec3(l), c, 1.14); vec2 v = vUv - .5; gl_FragColor = vec4(clamp(c * (1. - dot(v, v) * .3), 0., 1.), 1.); }', { uT: { value: this.shot.texture } });
    this.again = mk('precision highp sampler2DArray; varying vec2 vUv; uniform sampler2DArray uTape; uniform float uA, uB, uK; void main(){ gl_FragColor = vec4(mix(texture(uTape, vec3(vUv, uA)).rgb, texture(uTape, vec3(vUv, uB)).rgb, uK), 1.); }', { uTape: { value: null }, uA: { value: 0 }, uB: { value: 0 }, uK: { value: 0 } });
  }
  _flat(mat, target, layer = 0) { this.quad.material = mat; const r = this.w.renderer; r.setRenderTarget(target, layer); r.render(this.scene, this.flat); }
  /** The camera on his place (s: track metre). */
  _aim(s, p, dt) {
    const i = cutFor(s), C = CUTS[i], t = trackAt(C.m), q = surfaceAt(C.m, Math.max(-W, Math.min(W, C.d)), this._q ||= {}), k = C.d - Math.max(-W, Math.min(W, C.d)), c = this.cam; c.position.set(q.x - t.hz * k, q.y + C.h, q.z + t.hx * k);
    const want = (this._t ||= new THREE.Vector3()).set(p.x, p.y + 1.0, p.z); if (i !== this.cut) { this.cut = i; this.look.copy(want); } else this.look.lerp(want, Math.min(1, dt * 9)); const far = c.position.distanceTo(this.look); c.fov = Math.max(5.5, Math.min(46, 2 * Math.atan(1.75 / far) * 57.3)); c.updateProjectionMatrix(); c.lookAt(this.look); c.updateMatrixWorld();
  }
  get replay() { return this.play >= 0; }
  /** last: the last lap is on (the tape runs near the line); s: where he is. */
  tick(dt, s, last) {
    const r = this.w.renderer, w = this.w; this.n++; this.age += dt; if (this.n % (this.still ? 9 : 4)) return; const step = this.age; this.age = 0;
    const was = r.getRenderTarget(), sh = r.shadowMap.autoUpdate, info = r.info.autoReset; r.shadowMap.autoUpdate = false; r.info.autoReset = false;
    if (this.play >= 0) { this.play += step * SLOW * 15; const N = this.full, a = Math.floor(this.play); if (a >= N - 1 + 14) { this.play = -1; this.full = 0; } else { const at = (k) => (this.head - N + Math.min(N - 1, k) + KEPT * 2) % KEPT, u = this.again.uniforms; u.uTape.value = this.tape.texture; u.uA.value = at(a); u.uB.value = at(a + 1); u.uK.value = this.play - a; this._flat(this.again, this.out); } }
    else {
      this._aim(s, w.rider.group.position, step); const on = MIRROR.uPrevOn.value, tm = r.toneMapping; const me = SELF.uSelfOn.value; MIRROR.uPrevOn.value = SELF.uSelfOn.value = 0; r.toneMapping = THREE.NoToneMapping; r.setRenderTarget(this.shot); r.clear(); r.render(w.scene, this.cam); MIRROR.uPrevOn.value = on; SELF.uSelfOn.value = me; r.toneMapping = tm; this._flat(this.tone, this.out);
      const u = ((s - FINISH_S) % LAP_M + LAP_M * 1.5) % LAP_M - LAP_M / 2; if ((last || this.rec) && u > -46 && u < 16) { if (!this.tape) { this.tape = new THREE.WebGLArrayRenderTarget(SIZE[0] / 2, SIZE[1] / 2, KEPT, { type: THREE.UnsignedByteType, depthBuffer: false }); this.tape.texture.minFilter = this.tape.texture.magFilter = THREE.LinearFilter; } if (!this.rec) this.full = 0; this.rec = 1; this._flat(this.tone, this.tape, this.head); this.head = (this.head + 1) % KEPT; this.full = Math.min(KEPT, this.full + 1); }
      else if (this.rec) { this.rec = 0; if (this.full > 20 && u >= 16) this.play = 0; }
    }
    r.shadowMap.autoUpdate = sh; r.info.autoReset = info; r.setRenderTarget(was);
  }
  dispose() { for (const t of [this.shot, this.out, this.tape]) t?.dispose(); this.tone.dispose(); this.again.dispose(); this.quad.geometry.dispose(); }
}
