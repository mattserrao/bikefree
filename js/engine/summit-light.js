// First light on high ground while the road still lies in the shade: a red glow that touches the summits, comes down the rock and is gone when the sun itself is up. A scene asks:
// "summitLight": { azDeg (the compass way the light comes from), upDeg (how high, 6), color ('#ff6a3c'), softM (how soft its lower edge is), assets (RegExp source: the placed models that take it, besides the ground), rock (RegExp source: rocks of the scene's sculptedRock that take it too [aoraki treatment]),
// keys: [[metre, height of its lower edge above the sea, strength], …] }. once: a lap's second round and all after it stay as the last key says, as rideLight does [meteora treatment]. Added to each material's own light, so nothing is drawn twice; the engine only. ground: false [monaco 3]: the land stays out of it, for floodlights on a cliff. laps: true: its keys count on over all laps, in any weather. [chalten treatment, 24 Dec 2026]
import * as THREE from '../../vendor/three.js';

/** Where the edge lies and how strong it is at s metres: between the keys, eased        pure */
export function summitAt(keys, s) { if (s <= keys[0][0]) return keys[0].slice(1); for (let i = 1; i < keys.length; i++) if (s < keys[i][0]) { const [a, h, k] = keys[i - 1], [b, h2, k2] = keys[i], t = (s - a) / Math.max(1, b - a), e = t * t * (3 - 2 * t); return [h + (h2 - h) * e, k + (k2 - k) * e]; } return keys.at(-1).slice(1); }
export class SummitLight {
  constructor(q) {
    const a = (q.azDeg ?? 80) * Math.PI / 180, e = (q.upDeg ?? 6) * Math.PI / 180; this.q = q; this.wants = new RegExp(`${q.ground === false ? '' : '^Engine ground$|'}^Placed (${q.assets || 'none'})( |$)${q.rock ? `|^Sculpted (${q.rock})$` : ''}`);
    this.u = { uSummit: { value: new THREE.Vector3(9e3, q.softM ?? 160, 0) }, uSummitDir: { value: new THREE.Vector3(Math.sin(a) * Math.cos(e), Math.sin(e), -Math.cos(a) * Math.cos(e)) }, uSummitCol: { value: new THREE.Color(q.color || '#ff6a3c') } }; this.seen = new WeakSet(); this.next = 0;
  }
  dress(m) {
    if (this.seen.has(m)) return; this.seen.add(m); const had = m.onBeforeCompile, key = m.customProgramCacheKey?.bind(m);
    m.onBeforeCompile = (sh, r) => { had?.call(m, sh, r); Object.assign(sh.uniforms, this.u); sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nuniform vec3 uSummit, uSummitDir, uSummitCol;').replace('#include <opaque_fragment>', `if (uSummit.z > .001) { float sK = smoothstep(uSummit.x - uSummit.y, uSummit.x + uSummit.y, vW.y), sN = max(dot(inverseTransformDirection(normal, viewMatrix), uSummitDir), 0.); outgoingLight += material.diffuseColor * uSummitCol * (uSummit.z * sK * (.10 + .90 * sN)); }\n#include <opaque_fragment>`); };
    m.customProgramCacheKey = () => `${key?.() || ''}:summit`; m.needsUpdate = true;
  }
  tick(s, scene, again = false) {
    if (--this.next < 0) { this.next = 20; scene.traverse((o) => { if (o.isMesh && this.wants.test(o.name)) for (const m of Array.isArray(o.material) ? o.material : [o.material]) if (m.userData.eng || o.name[0] === 'E') this.dress(m); }); }
    const [h, k] = again && this.q.once ? this.q.keys.at(-1).slice(1) : summitAt(this.q.keys, s); this.u.uSummit.value.x = h; this.u.uSummit.value.z = k;
  }
}
