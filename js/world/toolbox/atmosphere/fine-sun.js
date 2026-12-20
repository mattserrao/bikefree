// A fine picture of the sun's shadows round the rider: balconies, shutters, wires and roof edges fall on the walls and the road as they really would. [finish pilot, 19 Dec 2026]
// (the light trial on Siena: the baked map's 2.5 m cells draw every eave's shadow as a saw blade; owner's target picture: long, crisp shadows over the road)
//
//   "lighting": { "fine": { "spanM": 170, "aheadM": 45, "zones": [[21200, 21895]] } }
//
// The static scenery seen once from the sun into a 2048 map (High: 3072) over spanM metres; drawn again only when the rider has gone a fifth of it, so it costs nothing a frame but its reads.
// [scenery, 20 Dec 2026] Drawn in nine parts, one a frame, into a second map, then the two change places: drawn whole it was one long frame every 34 m (and one for every tree that streamed in: now 2.5 s apart at least).
// baked-light.js reads it in place of its own sun inside the box and fades back to it at the edge. Not on Light.
import * as THREE from '../../../../vendor/three.js';

const LAYER = 29, PARTS = 3;
export const FINE_GLSL = /* glsl */`
  uniform highp sampler2D bfFineMap; uniform mat4 bfFineM; uniform vec4 bfFineK;   // k: on, 1 / px, the depth's bias, px
  float bfFineAt(ivec2 p, float z) { return step(z, texelFetch(bfFineMap, clamp(p, ivec2(0), ivec2(int(bfFineK.w) - 1)), 0).r); }
  // → (how much this place belongs to the map, sun 0–1)
  vec2 bfFine(vec3 w, vec3 n) {
    if (bfFineK.x < .01) return vec2(0., 1.);
    vec3 q = (bfFineM * vec4(w + n * .09, 1.)).xyz; vec2 e = abs(q.xy - .5) * 2.; float k = (1. - smoothstep(.86, .98, max(e.x, e.y))) * bfFineK.x;
    if (k <= 0.) return vec2(0., 1.);
    vec2 u = q.xy * bfFineK.w - .5, f = fract(u); ivec2 b = ivec2(floor(u)); float z = q.z - bfFineK.z, s = 0.;
    for (int j = -1; j <= 2; j++) for (int i = -1; i <= 2; i++) {
      float wx = i == -1 ? 1. - f.x : i == 2 ? f.x : 1., wy = j == -1 ? 1. - f.y : j == 2 ? f.y : 1.;
      s += wx * wy * bfFineAt(b + ivec2(i, j), z);
    }
    return vec2(k, s / 9.);
  }
`;

export class FineSun {
  constructor(world, opts, quality) {
    this.world = world; this.o = { spanM: 170, aheadM: 45, backM: 420, frontM: 260, ...(opts || {}) }; this.px = quality === 'high' ? 3072 : 2048;
    const empty = new THREE.DataTexture(new Float32Array([1]), 1, 1, THREE.RedFormat, THREE.FloatType); empty.needsUpdate = true; this.empty = empty;
    this.uniforms = { bfFineMap: { value: empty }, bfFineM: { value: new THREE.Matrix4() }, bfFineK: { value: new THREE.Vector4(0, 1 / this.px, .05, this.px) } };
    this.cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 1, 10); this.mat = new THREE.ShaderMaterial({ side: THREE.DoubleSide, uniforms: { uRange: { value: new THREE.Vector2() } },
      vertexShader: `#include <common>\n#include <batching_pars_vertex>\nvarying float vD; uniform vec2 uRange; void main() {\n#include <batching_vertex>\n#include <begin_vertex>\n#include <project_vertex>\n vD = (-mvPosition.z - uRange.x) / (uRange.y - uRange.x); }`,
      fragmentShader: 'varying float vD; void main() { gl_FragColor = vec4(vD, 0., 0., 1.); }' });
    this.at = null; this.sig = null; this.count = 0;
  }
  /** is the rider where it is wanted? */
  _wanted(p) {
    const Z = this.o.zones; if (!Z) return true; const ix = this.world.index, r = this.world.route, hit = ix?.nearest?.(p.x, p.z, 80); if (!hit) return false;
    const s = r.dist[hit.i]; return Z.some(([a, b]) => s > a - 60 && s < b + 60);
  }
  /** each frame: draw the map again when the rider has moved on, or the scenery near him has changed */
  tick(occluders, sunDir, sig, on) {
    const K = this.uniforms.bfFineK.value, c = this.world.camera; if (!on || !occluders?.length) { K.x = 0; return; }
    const f = this._f ||= new THREE.Vector3(); c.getWorldDirection(f); f.y = 0; f.normalize(); const x = c.position.x + f.x * this.o.aheadM, z = c.position.z + f.z * this.o.aheadM, y = c.position.y;
    if (this._job) { const j = this._job; this._part(occluders, j); if (++j.k < PARTS * PARTS) return; this._job = null; this._swap(j); return; }
    const t = performance.now(), gone = this.at ? Math.hypot(x - this.at.x, z - this.at.z) : 1e9, sunMoved = !this._sun || this._sun.distanceToSquared(sunDir) >= 1e-8;
    if (gone < this.o.spanM * .2 && !sunMoved && (this.sig === sig || t - this._t < 2500)) return;
    if (!this._wanted(c.position)) { K.x = 0; this.at = null; return; }
    const j = this._plan(sunDir, x, y, z); this.at = { x, z }; this.sig = sig; this._t = t; (this._sun ||= new THREE.Vector3()).copy(sunDir);
    if (K.x && gone < this.o.spanM * .6) { this._job = j; return; }      // (a map to read meanwhile: this one a part a frame)
    for (; j.k < PARTS * PARTS; j.k++) this._part(occluders, j); this._swap(j); K.x = 1;
  }
  /** Where the next map looks from. */
  _plan(sunDir, x, y, z) {
    const cam = this.cam, h = this.o.spanM / 2, far = this.o.backM + this.o.frontM;
    const make = () => new THREE.WebGLRenderTarget(this.px, this.px, { format: THREE.RedFormat, type: THREE.FloatType, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter, depthBuffer: true, generateMipmaps: false }); this.next ||= make();
    Object.assign(cam, { left: -h, right: h, top: h, bottom: -h, near: 1, far }); cam.clearViewOffset(); cam.up.set(0, 1, 0); cam.position.set(x, y, z).addScaledVector(sunDir, this.o.backM); cam.lookAt(x, y, z); cam.updateProjectionMatrix(); cam.updateMatrixWorld(); cam.layers.set(LAYER);
    // steady edges: the middle kept on the map's own grid
    { const t = this.o.spanM / this.px, p = cam.position, r = cam.matrixWorld.elements, u = p.x * r[0] + p.y * r[1] + p.z * r[2], v = p.x * r[4] + p.y * r[5] + p.z * r[6], du = Math.round(u / t) * t - u, dv = Math.round(v / t) * t - v; p.x += r[0] * du + r[4] * dv; p.y += r[1] * du + r[5] * dv; p.z += r[2] * du + r[6] * dv; cam.updateMatrixWorld(); }
    this.mat.uniforms.uRange.value.set(1, far);
    // world → (u, v, depth 0–1): straight from the camera's frame, whatever way round the depth buffer runs
    const S = new THREE.Matrix4().set(1 / (2 * h), 0, 0, .5, 0, 1 / (2 * h), 0, .5, 0, 0, -1 / (far - 1), -1 / (far - 1), 0, 0, 0, 1);
    return { k: 0, far, M: new THREE.Matrix4().multiplyMatrices(S, cam.matrixWorldInverse) };
  }
  /** One part of it: what stands outside the part is culled before it is drawn. */
  _part(occluders, j) {
    const R = this.world.renderer, scene = this.world.scene, cam = this.cam, n = this.px / PARTS, i = j.k % PARTS, r = Math.floor(j.k / PARTS), T = this.next;
    const prev = { target: R.getRenderTarget(), override: scene.overrideMaterial, sm: R.shadowMap.enabled, fog: scene.fog, bg: scene.background, cc: R.getClearColor(new THREE.Color()), ca: R.getClearAlpha(), ac: R.autoClear, mw: scene.matrixWorldAutoUpdate };
    for (const o of occluders) o.layers.enable(LAYER); scene.overrideMaterial = this.mat; scene.fog = null; scene.background = null; R.shadowMap.enabled = false; R.autoClear = false; scene.matrixWorldAutoUpdate = false;
    cam.setViewOffset(this.px, this.px, i * n, this.px - (r + 1) * n, n, n); T.viewport.set(i * n, r * n, n, n); T.scissor.set(i * n, r * n, n, n); T.scissorTest = true;
    R.setClearColor(0xffffff, 1); R.setRenderTarget(T); R.clear(true, true, false); R.render(scene, cam);
    R.setRenderTarget(prev.target); R.setClearColor(prev.cc, prev.ca); for (const o of occluders) o.layers.disable(LAYER); scene.overrideMaterial = prev.override; scene.fog = prev.fog; scene.background = prev.bg; R.shadowMap.enabled = prev.sm; R.autoClear = prev.ac; scene.matrixWorldAutoUpdate = prev.mw;
  }
  _swap(j) { [this.rt, this.next] = [this.next, this.rt]; const U = this.uniforms; U.bfFineM.value.copy(j.M); U.bfFineMap.value = this.rt.texture; U.bfFineK.value.z = .07 / j.far; this.count++; }
  dispose() { this.rt?.dispose(); this.next?.dispose(); this.mat.dispose(); this.empty.dispose(); }
}
