// Still water between houses mirrors them: palaces upside down in a canal, a lamp's light drawn out to the rider, sails on a lagoon. The sea (ocean.js) mirrors only the sky. [venice, 24 Dec 2026]
//
//   routes.js  sea: { calm: .07, mirror: { keep: 'Street kit|Movers' (what it shows, by name), k: .9 (how clear), ripple: .5 (how far the small waves pull it about), size: 1 (its picture's width, of the level's own), spans: [[1440, 2900]] ([monaco] only where the ride sees the water, m of the lap, fading over 40 m: elsewhere the second picture is not drawn), every: 2 ([monaco polish] its picture taken every so many frames), farM: 420, small: .04 (what stands farther off, or looks smaller than that, radius over distance, is left out of it), deep: true ([monaco 3] …also when the name stands on the group that holds the batch, as "City houses" does: without it farM and small cut nothing there) } }
//   const M = new SeaMirror(world, cfg)      M.frame(camera) before the picture · mirrored(shader): the sea's shader with it in      M.dispose()
//
// The scene drawn once more from under the water (toolbox/core/mirror-view.js), but only what is named: the sky, the land, the road and the people stay out, so it costs a handful of draws. Its picture is clear where nothing stands, and there
// the sea keeps the sky it worked out itself. Not on Light, where the water keeps the sky alone.
import * as THREE from '../../vendor/three.js';
import { MirrorView, FarCut } from '../world/toolbox/core/mirror-view.js';

const WIDTH = { low: 0, balanced: 640, high: 1100 };
export class SeaMirror {
  constructor(world, cfg) { this.w = world; this.cfg = cfg; this.view = new MirrorView(); this.keep = new RegExp(cfg.keep || 'Street kit|Movers'); this.width = Math.round((WIDTH[world.qualityKey] ?? 640) * (cfg.size || 1)); this.u = { uMirT: { value: null }, uMirM: { value: this.view.matrix }, uMirK: { value: new THREE.Vector2(0, cfg.ripple ?? .5) } }; this.off = []; this.cut = cfg.farM ? new FarCut(cfg.farM, cfg.small || 0) : null; this.n = 0; this.took = false; this.clear = new THREE.Color(0, 0, 0); }
  /** what is out of the picture: everything beside the named things and what holds them */
  _hide(o) { let any = this.keep.test(o.name || '') && !/dark under/.test(o.name); if (any) { if (this.cut && this.cfg.deep) o.traverseVisible((c) => { if (c.isBatchedMesh) this.cut.hide(c, this.eye); }); else if (this.cut && o.isBatchedMesh && o.visible) this.cut.hide(o, this.eye); for (const c of o.children) if (/dark under/.test(c.name) && c.visible) { c.visible = false; this.off.push(c); } return true; } if (o.isLight) return true; const out = []; for (const c of o.children) { if (!c.visible) continue; if (this._hide(c)) any = true; else out.push(c); } if (any) for (const c of out) { c.visible = false; this.off.push(c); } return any; }
  frame(c) {
    const W = this.w, S = W.scene; this.u.uMirK.value.x = 0; this.took = false; const s = W.s ?? 0, edge = this.cfg.spans ? Math.max(0, ...this.cfg.spans.map(([a, b]) => Math.min(1, (s - a) / 40 + 1, (b - s) / 40 + 1))) : 1; if (!this.width || edge <= 0 || !W.ocean?.mesh.visible) return; const p = c.getWorldPosition(this._p ||= new THREE.Vector3()), still = this.eye && this.eye.distanceTo(p) < 1.2; if (still && this.u.uMirT.value && ++this.n < (this.cfg.every || 1)) { this.u.uMirK.value.x = (this.cfg.k ?? .9) * edge; return; } this.n = 0; (this.eye ||= new THREE.Vector3()).copy(p); this.off.length = 0; const r = W.renderer, was = r.getClearAlpha(), col = r.getClearColor(this._c ||= new THREE.Color());
    if (r.capabilities.reversedDepthBuffer && !c.reversedDepth) { c._reversedDepth = true; c.updateProjectionMatrix(); }      // (a camera's very first frame: three marks it only as it draws)
    const ok = this.view.draw(r, S, c, .05, this.width, { before: () => { const own = S.background; this._bg = own; S.background = null; for (const o of S.children) if (o.visible && !this._hide(o)) { o.visible = false; this.off.push(o); } r.setClearColor(this.clear, 0); }, after: () => { for (const o of this.off) o.visible = true; this.cut?.show(); S.background = this._bg; r.setClearColor(col, was); } });
    if (ok) { this.took = true; this.u.uMirT.value = this.view.texture; this.u.uMirK.value.x = (this.cfg.k ?? .9) * edge; }
  }
  dispose() { this.view.dispose(); }
}
/** The sea's fragment shader with the mirror's picture laid into what it reflects: pulled about by its small waves, longer towards the eye, a little soft.        pure */
export function mirrored(g) {
  const at = /vec3 refl = skyFull\(r, [^;]*;/; if (!at.test(g)) throw new Error('sea-mirror: the sea no longer says what it reflects');
  return g.replace('uniform vec3 uWaterC, uShoal, uBed;', 'uniform vec3 uWaterC, uShoal, uBed; uniform sampler2D uMirT; uniform mat4 uMirM; uniform vec2 uMirK;').replace(at, (q) => `${q} if (uMirK.x > 0.) { vec4 mq = uMirM * vec4(vW.x, uSea, vW.z, 1.); vec2 mu = mq.xy / mq.w; float ny = uMirK.y * smoothstep(0., 30., R) * .5 + uMirK.y * .5; vec2 w = vec2(dot(n.xz, normalize(vec2(V.z, -V.x))), dot(n.xz, normalize(V.xz))) * vec2(.10, .34) * ny; vec4 mc = vec4(0.); for (int i = 0; i < 4; i++) { float f = float(i) - 1.5; mc += texture2D(uMirT, clamp(mu + w * (1. + .35 * f) + vec2(0., f * .0035), .002, .998)); } mc *= .25; refl = mix(refl, mc.rgb / max(mc.a, .01), clamp(mc.a, 0., 1.) * uMirK.x); }`);
}
