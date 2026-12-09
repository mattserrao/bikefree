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

/** The levels: the error (m) each may move a surface. */
export const LOD_ERRORS = [.2, .8, 3];
/** Radians a pixel spans, taken small (a 1.2 rad view over ~1500 px: a tall Retina window): the switch distances err near. */
export const PX_RAD = .0008;
/** A level shows where its error is under this share of a pixel. */
export const PX_SHARE = .6;
/** The distance (m) from which a level's error is under PX_SHARE of a pixel. */
export const lodDistance = (err) => err / (PX_RAD * PX_SHARE);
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
    this.stats.cells++; this.stats.tris += g.index.count / 3 - idx.length / 3;
  }
  /** Each cell's level for this camera: the coarsest one whose error is under PX_SHARE of a pixel at its nearest point. */
  update(camera) {
    const p = camera.getWorldPosition(_b);
    const lod = [0, 0, 0, 0];
    for (const c of this.cells) {
      const d = c.box.distanceToPoint(p);
      let k = 0;
      for (let i = c.levels.length - 1; i > 0; i--) if (d >= lodDistance(c.levels[i].userData.lodErr)) { k = i; break; }
      if (k !== c.at) {
        c.at = k; c.mesh.geometry = c.levels[k];
        // ([shader plan P4] opt-in (BF_LEAN): a far level lit the lighter way. Off: measured 0.1 ms on the M4, under the 1 ms bar)
        c.mesh.material = k > 0 && globalThis.BF_LEAN ? leanOf(c.base) : c.base;
      }
      lod[k]++;
    }
    this.stats.lod = lod;
  }
  /** The levels' own index buffers (the base geometry is its owner's to dispose). */
  dispose() {
    for (const c of this.cells) {
      if (c.mesh.geometry !== c.levels[0]) { c.mesh.geometry = c.levels[0]; c.mesh.material = c.base; }
      // (three frees a disposed geometry's attributes: the shared ones are the base's, so only the level's index goes)
      for (const lg of c.levels.slice(1)) { lg.attributes = {}; lg.dispose(); }
    }
    this.cells = []; this.queue = [];
  }
}
