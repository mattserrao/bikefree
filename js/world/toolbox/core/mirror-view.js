// A still sheet of water that mirrors whatever stands on it: the scene drawn a second time from under the surface (Lengyel's oblique near plane, as three's Reflector does it). [uyuni treatment, 24 Dec 2026]
//
//   const M = new MirrorView()      M.draw(renderer, scene, camera, level, widthPx, { before, after }) → its picture: M.texture, and M.matrix from a world point to its place in it (x / w, y / w)
//
// The caller hides the water itself (before) and shows it again (after). The shadows are those of the last frame.
import * as THREE from '../../../../vendor/three.js';

const V = () => new THREE.Vector3();
/** The camera's own place and turn mirrored in the level (cam: a PerspectiveCamera to write to), its near plane laid along the water.        pure but for cam */
export function mirrored(cam, c, level, keep = {}, lean = null) {
  const n = keep.n ||= V().set(0, 1, 0), look = keep.look ||= V(), tgt = keep.tgt ||= V(), rot = keep.rot ||= new THREE.Matrix4(), plane = keep.plane ||= new THREE.Plane(), clip = keep.clip ||= new THREE.Vector4(), q = keep.q ||= new THREE.Vector4(), at = keep.at ||= V();
  c.updateMatrixWorld(); rot.extractRotation(c.matrixWorld); at.setFromMatrixPosition(c.matrixWorld);
  cam.position.set(at.x, 2 * level - at.y, at.z); look.set(0, 0, -1).applyMatrix4(rot).add(at); tgt.set(look.x, 2 * level - look.y, look.z);
  cam.layers.mask = c.layers.mask; cam.up.set(0, 1, 0).applyMatrix4(rot).reflect(n); if (lean) { tgt.copy(mirroredIn(cam, c, lean, keep.lean ||= {})); } cam.lookAt(tgt); cam.far = c.far; cam.near = c.near; cam.fov = c.fov; cam.aspect = c.aspect; cam.updateMatrixWorld(); cam.projectionMatrix.copy(c.projectionMatrix);
  plane.setFromNormalAndCoplanarPoint(lean ? keep.lean.n : n, lean ? tgt.copy(keep.lean.o).addScaledVector(keep.lean.n, -.02) : tgt.set(0, level - .02, 0)).applyMatrix4(cam.matrixWorldInverse); clip.set(plane.normal.x, plane.normal.y, plane.normal.z, plane.constant); const e = cam.projectionMatrix.elements;
  if (c.reversedDepth) {      // (near 1, far 0: the near condition is z <= w, so z = w - k (C . v), k just small enough that nothing in the view has a negative z; three keeps its hands off a camera already marked as reversed)
    cam._reversedDepth = true; let m = 1e-6; for (const a of [-1, 1]) for (const b of [-1, 1]) m = Math.max(m, clip.x * (a + e[8]) / e[0] + clip.y * (b + e[9]) / e[5] - clip.z);
    const k = .999 / m; e[2] = -k * clip.x; e[6] = -k * clip.y; e[10] = -1 - k * clip.z; e[14] = -k * clip.w;
  } else { q.set((Math.sign(clip.x) + e[8]) / e[0], (Math.sign(clip.y) + e[9]) / e[5], -1, (1 + e[10]) / e[14]); clip.multiplyScalar(2 / clip.dot(q)); e[2] = clip.x; e[6] = clip.y; e[10] = clip.z + 1; e[14] = clip.w; }
  cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert(); return cam;
}

/** The same for a plane that leans (a wet road on a hill): plane { x, y, z, nx, ny, nz }, a point of it and its normal.        pure but for cam */
export function mirroredIn(cam, c, P, keep = {}) {
  const n = keep.n ||= V(), at = keep.at ||= V(), look = keep.look ||= V(), rot = keep.rot ||= new THREE.Matrix4(), o = keep.o ||= V(); n.set(P.nx, P.ny, P.nz).normalize(); o.set(P.x, P.y, P.z); c.updateMatrixWorld(); rot.extractRotation(c.matrixWorld); at.setFromMatrixPosition(c.matrixWorld);
  const flip = (v) => v.addScaledVector(n, -2 * (v.dot(n) - o.dot(n))); look.set(0, 0, -1).applyMatrix4(rot).add(at); const up = (keep.up ||= V()).set(0, 1, 0).applyMatrix4(rot).reflect(n); flip(look); cam.position.copy(flip(at)); cam.up.copy(up); return look;
}

/** What a mirror's picture can do without, of a batch (THREE.BatchedMesh): things farther than farM, and things that look smaller than small (radius over distance). hide(batch, eye) before the picture, show() after it. (places are read once: what a batch holds stands still) */
export class FarCut {
  constructor(farM = 240, small = 0) { this.farM = farM; this.small = small; this.places = new WeakMap(); this.off = []; }
  hide(o, p) {
    const L = o._instanceInfo; if (!L) return; let P = this.places.get(o);
    if (!P || P.length !== L.length) { const M = new THREE.Matrix4(), s = new THREE.Sphere(); this.places.set(o, P = L.map((q, i) => { if (!q.active || !o.getBoundingSphereAt(q.geometryIndex, s)) return null; o.getMatrixAt(i, M); s.applyMatrix4(M).applyMatrix4(o.matrixWorld); return [s.center.x, s.center.z, s.radius]; })); }
    P.forEach((q, i) => { if (!q || !L[i].active || !L[i].visible) return; const d = Math.hypot(q[0] - p.x, q[1] - p.z); if (d - q[2] > this.farM || q[2] < d * this.small) { o.setVisibleAt(i, false); this.off.push(o, i); } });
  }
  show() { for (let i = 0; i < this.off.length; i += 2) this.off[i].setVisibleAt(this.off[i + 1], true); this.off.length = 0; }
}

export class MirrorView {
  constructor() { this.cam = new THREE.PerspectiveCamera(); this.matrix = new THREE.Matrix4(); this.keep = {}; this.target = null; }
  // ([lasvegas] soft: true, set before the first draw: its picture has smaller copies, for a rough road that shows thin bright lines as a smear and not as dots)
  get texture() { return this.target?.texture || null; }
  draw(r, scene, c, level, width, { before = null, after = null, lean = null } = {}) {
    if (c.getWorldPosition(this.keep.p ||= V()).y <= level + .05) return false; const s = r.getDrawingBufferSize(this.keep.s ||= new THREE.Vector2()), W = Math.max(64, Math.min(width, s.x)), H = Math.max(36, Math.round(W * s.y / Math.max(1, s.x)));
    if (!this.target || this.target.width !== W || this.target.height !== H) { this.target?.dispose(); this.target = new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType, samples: this.samples ?? (this.soft ? 4 : 0), ...(this.soft ? { generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter } : {}) }); }
    const cam = mirrored(this.cam, c, level, this.keep, lean); this.matrix.set(.5, 0, 0, .5, 0, .5, 0, .5, 0, 0, .5, .5, 0, 0, 0, 1).multiply(cam.projectionMatrix).multiply(cam.matrixWorldInverse);
    const was = r.getRenderTarget(), tone = r.toneMapping, sh = r.shadowMap.autoUpdate; before?.(); r.toneMapping = THREE.NoToneMapping; r.shadowMap.autoUpdate = false; r.setRenderTarget(this.target); r.clear(); r.render(scene, cam);
    this.info = { calls: r.info.render.calls, tris: r.info.render.triangles }; r.setRenderTarget(was); r.toneMapping = tone; r.shadowMap.autoUpdate = sh; after?.(); return true;
  }
  dispose() { this.target?.dispose(); this.target = null; }
}
