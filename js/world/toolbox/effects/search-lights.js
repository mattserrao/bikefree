// Searchlights that swing slowly through the night sky, all in one draw. [lasvegas second round, 28 Dec 2026]
//
//   scene "searchLights": { "power": 1, "items": [{ "lat", "lon", "y" (over the sea), "color", "azDeg" (the bearing it leans to), "tiltDeg": 24 (from upright), "swingDeg": 14, "seconds": 22 (there and back), "highM": 520, "wideDeg": 1.5, "onM": the ride's metre, over all laps, from which it burns }] }
//   const L = new SearchLights(parent, cfg, { toLocal, ride, dusk })      L.tick(dt) · L.dispose()      (seen once the evening is dark)
import * as THREE from '../../../../vendor/three.js';

/** which way a beam points at time t: [x east, y up, z south]        pure */
export function beamAt({ azDeg = 0, tiltDeg = 24, swingDeg = 14, seconds = 22 }, t, ph = 0) { const k = Math.PI / 180, w = t / seconds * 2 * Math.PI + ph, a = (azDeg + swingDeg * 1.6 * Math.sin(w * .61)) * k, b = (tiltDeg + swingDeg * Math.sin(w)) * k; return [Math.sin(b) * Math.sin(a), Math.cos(b), -Math.sin(b) * Math.cos(a)]; }

export class SearchLights {
  constructor(parent, cfg, { toLocal, ride = () => null, dusk = null } = {}) {
    this.cfg = cfg; this.ride = ride; this.far = 0; this.t = 0; this.items = cfg.items || []; const n = this.items.length, P = [], D = [], E = [], C = [], I = [], STEP = 5; this.n = STEP + 1;
    this.items.forEach((q, i) => { const p = q.x != null ? q : toLocal(q.lat, q.lon), h = parseInt((q.color || '#fff2dc').slice(1), 16), o = P.length / 3; for (let j = 0; j <= STEP; j++) for (const s of [-1, 1]) { P.push(p.x, q.y, p.z); D.push(0, 1, 0); E.push(s, (j / STEP) ** 1.6, q.highM ?? 520, Math.tan((q.wideDeg ?? 1.5) * Math.PI / 360)); C.push((h >> 16) / 255, ((h >> 8) & 255) / 255, (h & 255) / 255, q.onM ?? 0); } for (let j = 0; j < STEP; j++) { const a = o + j * 2; I.push(a, a + 1, a + 3, a, a + 3, a + 2); } });
    const g = this.g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('aDir', new THREE.Float32BufferAttribute(D, 3).setUsage(THREE.DynamicDrawUsage)); g.setAttribute('aE', new THREE.Float32BufferAttribute(E, 4)); g.setAttribute('aCol', new THREE.Float32BufferAttribute(C, 4)); g.setIndex(I);
    this.u = { uAt: { value: 0 }, uPow: { value: cfg.power ?? 1 }, uDusk: dusk || { value: 1 } };
    this.material = new THREE.ShaderMaterial({ uniforms: this.u, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide,
      vertexShader: `#include <common>
        #include <logdepthbuf_pars_vertex>
        attribute vec3 aDir; attribute vec4 aE, aCol; uniform float uAt; varying vec2 vE; varying vec3 vC; varying float vOn;
        void main() { vec3 q = (modelMatrix * vec4(position, 1.)).xyz + aDir * aE.y * aE.z, to = normalize(cameraPosition - q), a = cross(aDir, to); a = normalize(a + vec3(1e-5)); q += a * aE.x * (.7 + aE.y * aE.z * aE.w); vE = vec2(aE.x, aE.y); vC = aCol.rgb * aCol.rgb; vOn = smoothstep(0., 60., uAt - aCol.w); gl_Position = projectionMatrix * viewMatrix * vec4(q, 1.);
          #include <logdepthbuf_vertex>
        }`,
      fragmentShader: `#include <common>
        #include <logdepthbuf_pars_fragment>
        uniform float uPow, uDusk; varying vec2 vE; varying vec3 vC; varying float vOn;
        void main() {
          #include <logdepthbuf_fragment>
          float a = 1. - abs(vE.x); a *= a * (1.6 - .6 * a); float l = pow(1. - vE.y, 1.7); gl_FragColor = vec4(vC * a * l * .34 * uPow * vOn * smoothstep(.35, .95, uDusk), 1.);
          #include <tonemapping_fragment>
          #include <colorspace_fragment>
        }` });
    this.mesh = new THREE.Mesh(g, this.material); this.mesh.name = 'Search lights'; this.mesh.frustumCulled = false; this.mesh.renderOrder = 6; this.mesh.castShadow = false; this.mesh.userData.bake = false; if (n) parent.add(this.mesh);
  }
  tick(dt) {
    this.t += Math.min(.1, dt || 0); const s = this.ride(); if (s != null) { if (s > this.far || s < this.far - 400) this.far = s; this.u.uAt.value = this.far + 300; } const show = this.u.uDusk.value > .35; this.mesh.visible = show; if (!show) return;
    const D = this.g.attributes.aDir; this.items.forEach((q, i) => { const d = beamAt(q, this.t, i * 1.9); for (let j = 0; j < this.n * 2; j++) D.setXYZ(i * this.n * 2 + j, d[0], d[1], d[2]); }); D.needsUpdate = true;
  }
  dispose() { this.mesh.removeFromParent(); this.g.dispose(); this.material.dispose(); }
}
