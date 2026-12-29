// The rider on the great screen: a small picture of the riders, taken from in front of them, for a screen beside the road (toolbox/city/living-screens.js). Only the riders and the city's neon are in it, and it is taken every third frame. [lasvegas second round, 28 Dec 2026]
//   const L = new LiveScreen(world)      L.frame(camera) before the picture · L.dispose()
import * as THREE from '../../vendor/three.js';

const KEEP = /^rider|^Race rider|Show lights/, W = 512, H = 288;
export class LiveScreen {
  constructor(world) { this.w = world; this.n = 0; this.cam = new THREE.PerspectiveCamera(30, W / H, .3, 900); this.off = []; this.back = new THREE.Color('#1a1030'); this.was = new THREE.Color(); this.target = null; }
  _hide(o) { if (KEEP.test(o.name || '')) return true; if (o.isLight) return true; let any = false; const out = []; for (const c of o.children) { if (!c.visible) continue; if (this._hide(c)) any = true; else out.push(c); } if (any) for (const c of out) { c.visible = false; this.off.push(c); } return any; }
  frame(c) {
    const T = this.w.terrain.livingScreens; if (!T) return; if (!T.wantsLive(c)) { T.live = null; return; } if (this.n++ % 3 && this.target) { T.live = this.target.texture; return; }
    const W0 = this.w, r = W0.renderer, S = W0.scene; if (W0.sun2?.castShadow && r.shadowMap.enabled && !W0.sun2.shadow.map) return;
    this.target ||= new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType, samples: 2, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter });
    const s = W0.s || 0, end = W0.route.dist.at(-1), m = (x) => (W0.route.closed ? ((x % end) + end) % end : Math.min(end, x)), p = W0._prevRider || W0.at(m(s), 0), q0 = W0.at(m(s), 0), q1 = W0.at(m(s + 4), 0), l = Math.hypot(q1.x - q0.x, q1.z - q0.z) || 1, fx = (q1.x - q0.x) / l, fz = (q1.z - q0.z) / l, k = this.cam; k.position.set(p.x + fx * 4.6 - fz * 1.5, p.y + 1.15, p.z + fz * 4.6 + fx * 1.5); k.lookAt(p.x, p.y + 1.02, p.z); if (r.capabilities.reversedDepthBuffer && !k.reversedDepth) { k._reversedDepth = true; } k.updateProjectionMatrix(); k.updateMatrixWorld();
    const bg = S.background, rt = r.getRenderTarget(), tone = r.toneMapping, sh = r.shadowMap.autoUpdate, al = r.getClearAlpha(); r.getClearColor(this.was); this.off.length = 0; S.background = null; for (const o of S.children) if (o.visible && !this._hide(o)) { o.visible = false; this.off.push(o); }
    r.toneMapping = THREE.NoToneMapping; r.shadowMap.autoUpdate = false; r.setClearColor(this.back, 1); r.setRenderTarget(this.target); r.clear(); r.render(S, k); r.setRenderTarget(rt); r.toneMapping = tone; r.shadowMap.autoUpdate = sh; for (const o of this.off) o.visible = true; S.background = bg; r.setClearColor(this.was, al); T.live = this.target.texture;
  }
  dispose() { this.target?.dispose(); }
}
