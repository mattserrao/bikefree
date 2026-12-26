// A lake so still that it mirrors all that stands beyond it: the scene drawn once more from under the water (toolbox/core/mirror-view.js), only along the stretch of road that looks over it. A scene asks:
// "stillLake": { lat, lon (a point of the lake), fromM, toM (where it is worth its price), easeM (60), ripple (1), strong (.9: how much of the water is mirror), whole (true: a great lake drawn in several pieces, all of them), spans ([[from, to], …]: several stretches in place of fromM, toM), hide (names of groups left out of the mirror: what stands on the near side) }. Everywhere else, and in rain, the lake keeps its own water. The engine only. [trecime treatment, 24 Dec 2026]
// "stillLake": [{ … }, { … }]: several, each along its own stretch, one mirror for all (StillLakes). [kyoto treatment, 25 Dec 2026]
import * as THREE from '../../vendor/three.js';
import { MirrorView } from '../world/toolbox/core/mirror-view.js';

const WIDE = { low: 420, medium: 640, balanced: 640, high: 960, ultra: 1280 }, HEAVY = /^(Kit herd|Under|Engine (low|tall|scrub|grass|flower|stone))/i;
/** How strong the mirror is at s metres: 0 outside its stretch        pure */
export const stillAt = (q, s) => { if (q.spans) return Math.max(...q.spans.map(([a, b]) => stillAt({ fromM: a, toM: b, easeM: q.easeM }, s))); const e = q.easeM ?? 60, k = Math.max(0, Math.min(1, (s - q.fromM) / e, (q.toM - s) / e)); return k * k * (3 - 2 * k); };
export class StillLake {
  constructor(q, at) { this.q = q; this.at = at; this.mirror = new MirrorView(); this.u = { uStillT: { value: null }, uStillM: { value: this.mirror.matrix }, uStill: { value: 0 }, uStillR: { value: q.ripple ?? 1 } }; }
  /** The lake that holds the point, its water taught to use the picture. */
  find(lakes) {
    const v = new THREE.Vector3(); let best = null, d = 1e9; for (const m of lakes || []) if (m.name === 'Lake') { m.updateWorldMatrix(true, false); const P = m.geometry.attributes.position; for (let i = 0; i < P.count; i += 3) { v.fromBufferAttribute(P, i).applyMatrix4(m.matrixWorld); const e = Math.hypot(v.x - this.at.x, v.z - this.at.z); if (e < d) { d = e; best = m; this.level = v.y; } } }      // (one mesh may hold several lakes, each at its own height)
    if (!best) return null; const part = this._teach(best); if (part && this.q.whole) for (const m of lakes) if (m !== best && m.name === 'Lake' && m.material.uniforms) { const P = m.geometry.attributes.position; v.fromBufferAttribute(P, 0).applyMatrix4(m.matrixWorld); if (Math.abs(v.y - this.level) < .6) (this.more ||= []).push(this._teach(m)); }      // (whole: a great lake comes in several pieces: every one at this height)
    return part;
  }
  _teach(best) {
    if (best.material.uniforms.uStillT === this.u.uStillT) return best;      // (a mesh that holds two of the scene's still lakes learns it once)
    const own = best.material.clone(); for (const [k, v] of Object.entries(best.material.uniforms)) own.uniforms[k] = v;      // (the clock and the sun go on being shared)
    Object.assign(own.uniforms, this.u); const line = 'refl = mix(refl, ssr.rgb, ssr.a);'; if (!own.fragmentShader.includes(line)) { console.warn('still lake: the water has changed'); return null; }
    own.fragmentShader = own.fragmentShader.replace('uniform float bfMirror;', 'uniform float bfMirror; uniform sampler2D uStillT; uniform mat4 uStillM; uniform float uStill, uStillR;').replace(line, `${line}
        if (uStill > .001) { vec4 q = uStillM * vec4(vBfLake, 1.); vec2 at = q.xy / q.w + g * vec2(.5, 1.4) * uStillR / (1. + dist * .02); refl = mix(refl, texture2D(uStillT, clamp(at, .002, .998)).rgb, uStill); ssr.a = mix(ssr.a, 1., uStill); }`).replace('* bfMirror;', '* mix(bfMirror, 1.12, uStill);');
    best.material = own; return best;
  }
  frame(w, c) {
    this.lake ??= this.find(w.terrain.lakeMeshes); if (!this.lake) return; const k = w.lookKey2 === 'rain' ? 0 : stillAt(this.q, w.s || 0); this.u.uStill.value = 0; if (k <= .001 || c.position.y <= this.level + .3) return;
    const hid = []; const ok = this.mirror.draw(w.renderer, w.scene, c, this.level, WIDE[w.qualityKey] || 640, { before: () => { for (const m of w.terrain.lakeMeshes) if (m.visible) { hid.push(m); m.visible = false; } if (w.under?.group.visible) { hid.push(w.under.group); w.under.group.visible = false; } w.scene.traverse((o) => { if (o.visible && (HEAVY.test(o.name) || this.q.hide?.some((n) => o.name.startsWith(n)))) { hid.push(o); o.visible = false; } }); }, after: () => { for (const o of hid) o.visible = true; } });
    if (ok && (this.n = (this.n || 0) + 1) > 12) {      // (the first pictures after loading hold only the sky, until the graphics card knows every material this way up)
      this.u.uStillT.value = this.mirror.texture; this.u.uStill.value = k * (this.q.strong ?? .9); }
  }
  dispose() { this.mirror.dispose(); this.lake?.material.dispose(); for (const m of this.more || []) m?.material.dispose(); }
}
/** Several still lakes on one ride, never two at once: they share one picture and its shader.   at(q) → the lake's place in the scene */
export class StillLakes {
  constructor(list, at) { this.list = list.map((q) => new StillLake(q, at(q))); const [a, ...more] = this.list; for (const b of more) { b.mirror.dispose(); b.mirror = a.mirror; b.u = a.u; } }
  frame(w, c) {
    for (const L of this.list) L.lake ??= L.find(w.terrain.lakeMeshes); const on = this.list.find((L) => stillAt(L.q, w.s || 0) > .001), u = this.list[0].u; if (!on) { u.uStill.value = 0; return; }
    u.uStillR.value = on.q.ripple ?? 1; on.frame(w, c);
  }
  dispose() { for (const L of this.list) L.dispose(); }
}
