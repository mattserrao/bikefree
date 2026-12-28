// A wet street that truly mirrors: fronts, lit windows, painted boards, people and riders upside down in the asphalt. [monaco polish, 28 Dec 2026]
//
//   scene "cityBlocks": { "mirror": { …, "view": { "k": 1 (how strongly), "keep": a pattern of names (what it shows), "size": 1 (its picture's width, of the level's own), "soft": true (thin lines of light smear out, no dots) [lasvegas] } } }      with "road": { "one": 1 } and rain, damp or a "wet" in the light's keys (ride-light.js)
//   const M = new RoadMirror(world, cfg)      M.frame(camera) before the picture · M.dispose()      leanAt(a, b) → the road's own plane between two places        pure
//
// The scene drawn once more from under the road (toolbox/core/mirror-view.js), in the plane the road has just ahead of the rider, so it holds on a hill too. Only what is named is drawn: no sky, no ground, no road, which are what costs time in a picture.
// The shader that lays it in the road, soft on rough asphalt and clear in puddles, is in toolbox/city/street-light.js. Drawn only while the road is wet; not on Light.
import * as THREE from '../../vendor/three.js';
import { MirrorView } from '../world/toolbox/core/mirror-view.js';

const FAR = 240, WIDTH = { low: 0, balanced: 560, high: 960 }, KEEP = 'City houses|Movers|Street people|^rider|^Race rider|Fireworks';
/** the plane of a road that runs from a to b ({ x, y, z }), level across        pure */
export function leanAt(a, b) { const x = b.x - a.x, y = b.y - a.y, z = b.z - a.z, l = Math.hypot(x, z) || 1, h = Math.hypot(l, y); return { x: a.x, y: a.y, z: a.z, nx: -x / l * y / h, ny: l / h, nz: -z / l * y / h }; }
export class RoadMirror {
  constructor(world, cfg) { this.w = world; this.cfg = cfg === true ? {} : cfg; this.view = new MirrorView(); this.view.soft = !!this.cfg.soft; this.keep = new RegExp(this.cfg.keep || KEEP); this.width = Math.round((WIDTH[world.qualityKey] ?? 560) * (this.cfg.size || 1)); this.off = []; this.far = []; this.places = new WeakMap(); this.clear = new THREE.Color(0, 0, 0); }
  /** Of a batch, what stands far off is left out: it is a hair's breadth in the road, and half the corners. (places read once) */
  _near(o) {
    const L = o._instanceInfo, p = this.last; if (!L || !p) return; let P = this.places.get(o); if (!P || P.length !== L.length) { const M = new THREE.Matrix4(), s = new THREE.Sphere(); this.places.set(o, P = L.map((q, i) => { if (!q.active || !o.getBoundingSphereAt(q.geometryIndex, s)) return null; o.getMatrixAt(i, M); s.applyMatrix4(M).applyMatrix4(o.matrixWorld); return [s.center.x, s.center.z, s.radius]; })); }
    P.forEach((q, i) => { if (q && L[i].active && L[i].visible && Math.hypot(q[0] - p.x, q[1] - p.z) - q[2] > FAR) { o.setVisibleAt(i, false); this.far.push(o, i); } });
  }
  _hide(o) { if (this.keep.test(o.name || '')) { o.traverse((c) => { if (c.isBatchedMesh && c.visible) this._near(c); }); return true; } if (o.isLight) return true; let any = false; const out = []; for (const c of o.children) { if (!c.visible) continue; if (this._hide(c)) any = true; else out.push(c); } if (any) for (const c of out) { c.visible = false; this.off.push(c); } return any; }
  frame(c, wet) {
    const W = this.w, u = W.terrain.streetLight?.u; if (!u?.uRmT) return; u.uRmK.value = 0; if (!this.width || !(wet > .12)) return; if (W.sun2?.castShadow && W.renderer.shadowMap.enabled && !W.sun2.shadow.map) return;      // (no shadow map yet, or let go: what stands in the street cannot be drawn before the next picture has made it)
    const s = W.s || 0, end = W.route.dist.at(-1), at = (m) => { const q = W.at(W.route.closed ? ((m % end) + end) % end : Math.min(end, m), 0); return { x: q.x, y: q.y, z: q.z }; }, lean = leanAt(at(s + 3), at(s + 30)), S = W.scene, r = W.renderer, was = r.getClearAlpha(), col = r.getClearColor(this._c ||= new THREE.Color()); this.off.length = 0; const q0 = c.getWorldPosition(this._q ||= new THREE.Vector3()), still = this.last && this.last.distanceTo(q0) < 1.2 && this.view.texture, K = (this.cfg.k ?? 1) * Math.min(1, (wet - .12) / .4); if (still && (this.n = (this.n || 0) + 1) % 2) { u.uRmK.value = K; return; } (this.last ||= new THREE.Vector3()).copy(q0);      // (its picture is taken every second frame: it lies fast on the road in between)
    const p = c.getWorldPosition(this._p ||= new THREE.Vector3()); if ((p.x - lean.x) * lean.nx + (p.y - lean.y) * lean.ny + (p.z - lean.z) * lean.nz < .3) return;
    if (r.capabilities.reversedDepthBuffer && !c.reversedDepth) { c._reversedDepth = true; c.updateProjectionMatrix(); }
    const ok = this.view.draw(r, S, c, -1e4, this.width, { lean, before: () => { this._bg = S.background; S.background = null; for (const o of S.children) if (o.visible && !this._hide(o)) { o.visible = false; this.off.push(o); } r.setClearColor(this.clear, 0); }, after: () => { for (const o of this.off) o.visible = true; for (let i = 0; i < this.far.length; i += 2) this.far[i].setVisibleAt(this.far[i + 1], true); this.far.length = 0; S.background = this._bg; r.setClearColor(col, was); } });
    if (ok) { u.uRmT.value = this.view.texture; u.uRmM.value.copy(this.view.matrix); u.uRmK.value = K; }
  }
  dispose() { this.view.dispose(); }
}
