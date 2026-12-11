// [perf pass, 8 Dec 2026] Far versions of merged landmark geometry, made in the browser (meshoptimizer's simplifier,
// vendor/meshopt_simplifier.module.js) once the landmarks are built: Long Valley's landmarks are made in code at load,
// not shipped as model files, so their simpler versions are made where they are.
//
// Each cell mesh gets levels simplified to an error in metres (how far any surface may move), and a cell shows the
// coarsest level whose error stays under ~0.6 of a pixel at the cell's nearest point: the change can't be seen, only
// fewer triangles are drawn. The levels share the cell's vertex buffers (only a new index each), so they cost little memory.
//
//   const lods = new GeoLods(); lods.add(mesh) … ; lods.update(camera) once every few frames; lods.dispose()
import * as THREE from '../../../../vendor/three.js';
import { MeshoptSimplifier } from '../../../../vendor/meshopt_simplifier.module.js';
import { leanOf } from '../materials/lean-lit.js';
import { releaseAfterUpload } from './release.js';

/** The levels: the error (m) each may move a surface. */
export const LOD_ERRORS = [.2, .8, 3];
/** Radians a pixel spans, taken small (a 1.2 rad view over ~1500 px: a tall Retina window): the switch distances err near. */
export const PX_RAD = .0008;
/** A level shows where its error is under this share of a pixel. */
export const PX_SHARE = .6;
/** The distance (m) from which a level's error is under PX_SHARE of a pixel. */
export const lodDistance = (err) => err / (PX_RAD * PX_SHARE);
/** [10 Dec, memory pass] Past FAR_M a cell draws a compact copy of its level (only the vertices that level uses) and its
 *  full geometry's GPU buffers are let go; back within NEAR_M the full detail is uploaded again from the (packed) arrays
 *  kept here. Long Valley: ~180 MB of the landmark cells' GPU memory at Kerbrume lies past 3 km. */
export const FAR_M = 4000, NEAR_M = 3500;
/** Below this many triangles a cell isn't simplified (the saving wouldn't pay for its draw's bookkeeping). */
const MIN_TRIS = 2000;

const _b = new THREE.Vector3();

export class GeoLods {
  constructor() { this.cells = []; this.queue = []; this.stats = { cells: 0, tris: 0, lod: [0, 0, 0] }; this._busy = false; }
  /** A mesh to give levels to (indexed; positions Float32, itemSize 3). The levels are made shortly after, a few a frame. */
  add(mesh) {
    const g = mesh.geometry;
    if (!g?.index || g.index.count / 3 < MIN_TRIS || g.attributes.position.itemSize !== 3) return;
    if (!g.boundingBox) g.computeBoundingBox();
    const c = { mesh, box: g.boundingBox.clone(), levels: [g], at: 0, base: mesh.material };
    this.cells.push(c); this.queue.push(c);
    this._pump();
  }
  /** The simplifier is WebAssembly: ready shortly after load. The cells are made one a task, so a load never hitches long. */
  _pump() {
    if (this._busy || !this.queue.length) return;
    this._busy = true;
    MeshoptSimplifier.ready.then(() => {
      const step = () => {
        const c = this.queue.shift();
        if (c) { try { this._make(c); } catch (err) { console.warn(`landmark lods: ${err.message}`); } }
        if (this.queue.length) setTimeout(step, 0); else this._busy = false;
      };
      step();
    }, () => { this._busy = false; this.queue.length = 0; });
  }
  _make(c) {
    const g = c.levels[0], pos = g.attributes.position.array;
    const pos32 = pos instanceof Float32Array ? pos : new Float32Array(pos);
    let idx = g.index.array instanceof Uint32Array ? g.index.array : new Uint32Array(g.index.array), prev = idx.length;
    for (const err of LOD_ERRORS) {
      // (Prune: whole pieces smaller than the error go — a fence post, a sill, a bolt head; Long Valley's landmarks are
      //  thousands of small separate boxes with hard edges, which the plain simplifier can't merge across)
      MeshoptSimplifier.useExperimentalFeatures = true;
      const [out] = MeshoptSimplifier.simplify(idx, pos32, 3, 0, err, ['ErrorAbsolute', 'Prune']);
      if (out.length > prev * .8 || out.length < 3) continue;   // (under 20 % fewer: not worth a level of its own — the next, coarser error is tried)
      const lg = new THREE.BufferGeometry();
      for (const [k, a] of Object.entries(g.attributes)) lg.setAttribute(k, a);   // (shared: one upload)
      lg.setIndex(new THREE.BufferAttribute(pos.length / 3 > 65535 ? out : new Uint16Array(out), 1));
      lg.boundingBox = g.boundingBox; lg.boundingSphere = g.boundingSphere;
      lg.userData.lodErr = err;
      c.levels.push(lg); idx = out; prev = out.length;
    }
    // the levels drawn past NEAR_M get a compact copy, made when the cell first goes far (_compactFor)
    c.compact = c.levels.map((lg, i) => (i && (i + 1 < c.levels.length ? lodDistance(c.levels[i + 1].userData.lodErr) : Infinity) > NEAR_M ? 'todo' : null));
    this.stats.cells++; this.stats.tris += g.index.count / 3 - idx.length / 3;
  }
  /** Each cell's level for this camera: the coarsest one whose error is under PX_SHARE of a pixel at its nearest point. */
  update(camera, renderer = null) {
    const p = camera.getWorldPosition(_b);
    const lod = [0, 0, 0, 0];
    let made = 0;   // (one compact copy made an update at most: a cell waiting stays whole a few frames longer)
    for (const c of this.cells) {
      const d = c.box.distanceToPoint(p);
      let k = 0;
      for (let i = c.levels.length - 1; i > 0; i--) if (d >= lodDistance(c.levels[i].userData.lodErr)) { k = i; break; }
      // (far: the compact copy, the full geometry's buffers let go on the GPU; a margin so a cell doesn't flip at the line)
      let far = c.compact?.[k] ? (c.far ? d >= NEAR_M : d >= FAR_M) : false;
      if (far && c.compact[k] === 'todo') { if (made++) far = false; else c.compact[k] = this._compactFor(c, k, renderer); }
      if (far && !c.compact[k]) far = false;
      if (far !== !!c.far) {
        c.far = far;
        if (far) { for (const lg of c.levels) lg.dispose(); this.stats.far = (this.stats.far || 0) + 1; }
        else this.stats.far = (this.stats.far || 1) - 1;
        c.at = -1;
      }
      if (k !== c.at) {
        c.at = k; c.mesh.geometry = far ? c.compact[k] : c.levels[k];
        // ([shader plan P4] opt-in (BF_LEAN): a far level lit the lighter way. Off: measured 0.1 ms on the M4, under the 1 ms bar)
        c.mesh.material = k > 0 && globalThis.BF_LEAN ? leanOf(c.base) : c.base;
      }
      lod[k]++;
    }
    this.stats.lod = lod;
  }
  /** A level's compact copy, uploaded at once (a 1 × 1 draw off screen) so its arrays go now where the app releases
   *  geometry — a far cell out of view would otherwise keep them until it's first drawn. */
  _compactFor(c, k, renderer) {
    let cg = null;
    try { cg = compactGeometry(c.levels[0], c.levels[k]); } catch (err) { console.warn(`landmark lods: ${err.message}`); }
    if (cg && renderer) {
      // (a plain material: three uploads every attribute of a drawn geometry whatever its material — the cell's own would
      //  compile a lightless variant of its heavy program here)
      const P = this._up ||= { scene: new THREE.Scene(), cam: new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1), rt: new THREE.WebGLRenderTarget(1, 1, { depthBuffer: false }), mat: new THREE.MeshBasicMaterial() };
      const m = new THREE.Mesh(cg, P.mat); m.frustumCulled = false; m.position.set(0, 0, -1e7); P.scene.add(m);
      // (everything the draw could move put back as it was: another job — the bake — may be part-way through its own
      //  target with its own viewport and scissor; setRenderTarget(prev) alone resets them to the target's whole)
      const prev = renderer.getRenderTarget(), auto = renderer.autoClear, vp = renderer.getViewport(P.vp ||= new THREE.Vector4()).clone(),
        sc = renderer.getScissor(P.sc ||= new THREE.Vector4()).clone(), sct = renderer.getScissorTest(), ar = renderer.info.autoReset;
      // (and the shadow pass kept out of it: render() runs it, and a pending shadow update — needsUpdate — would be spent
      //  on this lightless scene: the sun's map not redrawn that frame, blocky specks where it was stale; Pic, 10 Dec)
      const SM = renderer.shadowMap, smA = SM.autoUpdate, smN = SM.needsUpdate;
      renderer.info.autoReset = false; SM.autoUpdate = false; SM.needsUpdate = false;
      try { renderer.setRenderTarget(P.rt); renderer.render(P.scene, P.cam); } catch { /* (uploaded at its first draw instead) */ }
      finally { renderer.setRenderTarget(prev); renderer.setViewport(vp); renderer.setScissor(sc); renderer.setScissorTest(sct); renderer.autoClear = auto; renderer.info.autoReset = ar; SM.autoUpdate = smA; SM.needsUpdate = smN; P.scene.remove(m); }
    }
    return cg;
  }
  /** The levels' own index buffers (the base geometry is its owner's to dispose). */
  dispose() {
    for (const c of this.cells) {
      if (c.mesh.geometry !== c.levels[0]) { c.mesh.geometry = c.levels[0]; c.mesh.material = c.base; }
      for (const cg of c.compact || []) if (cg && cg !== 'todo') cg.dispose();
      // (three frees a disposed geometry's attributes: the shared ones are the base's, so only the level's index goes)
      for (const lg of c.levels.slice(1)) { lg.attributes = {}; lg.dispose(); }
    }
    this.cells = []; this.queue = [];
    if (this._up) { this._up.rt.dispose(); this._up.mat.dispose(); this._up = null; }
  }
}

/**
 * A level's own small geometry: the vertices its index uses, copied out of the base's attributes (their types kept:
 * packed normals and colours stay packed), re-indexed. It stays on the GPU for the cell's life, so its arrays go once
 * uploaded where the app releases geometry (core/release.js: the app; not the QC tools, whose probes read positions back).
 */
export function compactGeometry(g, lg) {
  const idx = lg.index.array, n = g.attributes.position.count, map = new Int32Array(n).fill(-1), order = [];
  for (let k = 0; k < idx.length; k++) { const v = idx[k]; if (map[v] < 0) { map[v] = order.length; order.push(v); } }
  const cg = new THREE.BufferGeometry(), m = order.length;
  for (const [name, a] of Object.entries(g.attributes)) {
    if (a.isInterleavedBufferAttribute) return null;
    const s = a.itemSize, src = a.array, dst = new src.constructor(m * s);
    for (let i = 0; i < m; i++) { const o = order[i] * s; for (let j = 0; j < s; j++) dst[i * s + j] = src[o + j]; }
    cg.setAttribute(name, new THREE.BufferAttribute(dst, s, a.normalized));
  }
  const ix = m > 65535 ? new Uint32Array(idx.length) : new Uint16Array(idx.length);
  for (let k = 0; k < idx.length; k++) ix[k] = map[idx[k]];
  cg.setIndex(new THREE.BufferAttribute(ix, 1));
  cg.boundingBox = g.boundingBox; cg.boundingSphere = g.boundingSphere;
  cg.userData.lodErr = lg.userData.lodErr; cg.userData.compact = true;
  return releaseAfterUpload(cg);
}

