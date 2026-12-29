// Soft warm light on the ground under lanterns, where a road has no city lamps: a round pool for each, laid on the ground as it is drawn, that comes up as the rider nears. [giants treatment, 25 Dec 2026]
//   scene "lampPools": { "points": [[lat, lon, radius m, how strong 0–1], …], "fromM": no light before this metre of the ride, "color": "#ff9d45", "k": 1 }
//   const P = new LampPools(parent, cfg, { toLocal, heightAt, metre, land, low })      P.tick(dt, camera) · P.dispose()
// One draw for all of them; seen only from fromM − 200 on.
import * as THREE from '../../../../vendor/three.js';

const SIDES = 20, RINGS = [0, .22, .48, .74, 1];
export class LampPools {
  constructor(parent, cfg, { toLocal, heightAt, metre, land = () => null, road = () => null, low = false }) {
    this.c = cfg; this.o = { metre, land, road }; const P = [], U = [], I = [], n = 1 + SIDES * (RINGS.length - 1); this.at = []; this.n = n;
    for (const [la, lo, r, k = 1] of cfg.points || []) { const q = toLocal(la, lo), o = P.length / 3; this.at.push({ x: q.x, z: q.z, o }); for (let i = 0; i < RINGS.length; i++) for (let j = 0; j < (i ? SIDES : 1); j++) { const a = j / SIDES * 6.283, e = RINGS[i] * r, x = q.x + Math.cos(a) * e, z = q.z + Math.sin(a) * e; P.push(x, heightAt(x, z) + .10, z); U.push(RINGS[i], k); } for (let i = 1; i < RINGS.length; i++) for (let j = 0; j < SIDES; j++) { const b = o + 1 + (i - 1) * SIDES, e = b + j, f = b + (j + 1) % SIDES; if (i === 1) I.push(o, f, e); else I.push(e - SIDES, f, e, e - SIDES, f - SIDES, f); } }
    const g = this.g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('aU', new THREE.Float32BufferAttribute(U, 2)); g.setIndex(I); this.u = { uC: { value: new THREE.Color(cfg.color || '#ff9d45') }, uK: { value: (cfg.k ?? 1) * (low ? .8 : 1) } };
    const m = new THREE.ShaderMaterial({ uniforms: this.u, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, forceSinglePass: true,
      vertexShader: '#include <common>\n#include <logdepthbuf_pars_vertex>\nattribute vec2 aU; varying vec2 vU; varying float vD; void main(){ vec4 v = viewMatrix * vec4(position, 1.); v.xyz *= 1. - min(.4, 1.5 / max(1., length(v.xyz)));      /* a metre nearer in depth, the same place in the picture: no edge of the road cuts it */ gl_Position = projectionMatrix * v; vU = aU; vD = -v.z;\n#include <logdepthbuf_vertex>\n}',
      fragmentShader: '#include <common>\n#include <logdepthbuf_pars_fragment>\nuniform vec3 uC; uniform float uK; varying vec2 vU; varying float vD; void main(){\n#include <logdepthbuf_fragment>\nfloat a = 1. - vU.x; a = a * a * (1. + .8 * a) * vU.y * uK * (1. - smoothstep(90., 170., vD)) * mix(.30, 1., smoothstep(3., 16., vD)); gl_FragColor = vec4(uC * a * .34, 1.);\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}' });
    this.m = new THREE.Mesh(g, m); this.m.name = 'Lamp light on the ground'; this.m.frustumCulled = false; this.m.visible = false; this.m.renderOrder = 4; this.m.castShadow = this.m.receiveShadow = false; this.m.raycast = () => {}; parent.add(this.m); this.i = 0;
  }
  tick(_dt, camera) {
    const c = camera?.position || camera; if (!c) return; const s = this.o.metre(c), on = s != null && s > (this.c.fromM ?? 0) - 200; this.m.visible = on; if (!on) return;
    const L = this.o.land(), p = this.g.attributes.position; if (!L?.linAt) return;
    for (let k = 0; k < 6; k++) { const q = this.at[this.i++ % this.at.length]; if (!q || q.down || (q.x - c.x) ** 2 + (q.z - c.z) ** 2 > 14400 || !L.has?.(q.x, q.z)) continue; for (let i = q.o; i < q.o + this.n; i++) { const X = p.getX(i), Z = p.getZ(i), l = L.linAt(X, Z), d = this.o.road(X, Z), y = d == null ? l : l == null || Math.abs(l - d) < 1.2 ? Math.max(d, l ?? d) : l; if (y != null) p.setY(i, y + (this.c.upM ?? .07)); } p.needsUpdate = true; q.down = true; }
  }
  dispose() { this.g.dispose(); this.m.material.dispose(); this.m.removeFromParent(); }
}
