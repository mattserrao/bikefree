// Lamplight on the riders: warm light from a row of lamps beside or above them (a banked wall with lanterns on its crest, lamps on wires over the road), so that they do not stay blue in a golden light. [monza, second round, 28 Dec 2026]
//   const G = new RiderLamp()      G.on(model.group) for each rider (once is enough) · G.set(k, x, y, z, dt): how strong, and the way to the lamps in the world
// One uniform for all; nothing in the shader of a route that has no such lamps.
import * as THREE from '../../vendor/three.js';
import { anchor } from './toolbox/core/shader-patch.js';

export class RiderLamp {
  constructor() { this.u = { uRdLamp: { value: new THREE.Vector4(0, 1, 0, 0) } }; this.done = new WeakSet(); }
  on(group) {
    if (!group || this.done.has(group) || !group.children?.length) return; this.done.add(group); group.traverse((o) => { if (!o.isMesh) return; for (const m of Array.isArray(o.material) ? o.material : [o.material]) this._patch(m); });
  }
  _patch(m) {
    if (!m || m.transparent || this.done.has(m) || !(m.isMeshStandardMaterial || m.isMeshLambertMaterial)) return; this.done.add(m); const prev = m.onBeforeCompile, key = m.customProgramCacheKey;
    m.onBeforeCompile = (s, r) => { prev?.call(m, s, r); Object.assign(s.uniforms, this.u); s.fragmentShader = s.fragmentShader.replace(anchor('#include <common>'), '#include <common>\nuniform vec4 uRdLamp;').replace(anchor('#include <emissivemap_fragment>'), '#include <emissivemap_fragment>\nif (uRdLamp.w > .003) { float rl = dot(normalize(normal), normalize((viewMatrix * vec4(uRdLamp.xyz, 0.)).xyz)); totalEmissiveRadiance += diffuseColor.rgb * vec3(1., .62, .27) * uRdLamp.w * (.10 + .90 * smoothstep(-.35, 1., rl)); }'); };
    m.customProgramCacheKey = () => `${key ? key.call(m) : ''}|rdlamp`; m.needsUpdate = true;
  }
  set(k, x, y, z, dt) { const v = this.u.uRdLamp.value, e = Math.min(1, (dt || 0) * 4 || 1); v.w += (k - v.w) * e; if (k > .003) { v.x += (x - v.x) * e; v.y += (y - v.y) * e; v.z += (z - v.z) * e; } }
}
