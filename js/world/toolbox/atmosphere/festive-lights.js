// Strings of lights: thousands of small bulbs with a soft glow, a draw call a cell. [pittsburgh, 21 Dec 2026] (owner: "Whole route - Christmas magic")
//
//   const F = new FestiveLights(parent, strings, { low })      strings: [{ pts: [[x, y, z], …], every: 0.4, colors: ['#ffc56e', …], size: 0.09, sag: 0, twinkle: 0–1 }]     or { at: [x, y, z], size, colors } one lamp
//   F.tick(dt, camera) · F.dispose()
//
// Every bulb is a point that never gets smaller than a pixel and a half, only fainter, so a hillside's lights are still there from across the river. Bulbs are drawn over the
// scene's light with no light of their own on it: the snow's glow under them is the street light's (city/street-light.js).
import * as THREE from '../../../../vendor/three.js';
import { releaseAfterUpload } from '../core/release.js';

export const SCHEMES = { warm: ['#ffc06a'], multi: ['#ff3a2a', '#35e05a', '#4a7dff', '#ffb52e', '#ff5ab4'], redgreen: ['#ff3426', '#2fd85a'], ice: ['#9fd0ff', '#eaf4ff'], gold: ['#ffcf5a', '#ffe6a8'], candy: ['#ff3426', '#fff2e6'], tricolor: ['#2fd85a', '#fff2e6', '#ff3426'], bluegold: ['#4a86ff', '#ffc640'], blue: ['#5a96ff'] };
const CELL = 340, h01 = (a) => { const s = Math.sin(a * 12.9898 + 4.1) * 43758.5453; return s - Math.floor(s); };

/** The bulbs of a list of strings: { n, p, c, a } a: size, phase, twinkle */
export function bulbsOf(strings, thin = 1) {
  const P = [], C = [], A = [], col = new THREE.Color();
  const bulb = (x, y, z, hex, size, tw) => { col.set(hex); P.push(x, y, z); C.push(col.r, col.g, col.b); A.push(size, h01(P.length * .37 + x), tw); };
  for (const s of strings) {
    const cols = s.colors || SCHEMES[s.scheme] || SCHEMES.warm, size = s.size || .085, tw = s.twinkle ?? .25; if (s.at) { bulb(...s.at, cols[0], size, tw); continue; }
    const ev = (s.every || .42) * thin; let k = Math.floor(h01(s.pts[0][0] + s.pts[0][2]) * 5), left = 0;
    for (let i = 0; i + 1 < s.pts.length; i++) {
      const [ax, ay, az] = s.pts[i], [bx, by, bz] = s.pts[i + 1], L = Math.hypot(bx - ax, by - ay, bz - az); if (L < .01) continue;
      let d = left; for (; d < L; d += ev) { const t = d / L; bulb(ax + (bx - ax) * t, ay + (by - ay) * t - (s.sag ? 4 * s.sag * t * (1 - t) : 0), az + (bz - az) * t, cols[k++ % cols.length], size, tw); } left = d - L;
    }
  }
  return { n: P.length / 3, p: P, c: C, a: A };
}

export class FestiveLights {
  constructor(parent, strings, { low = false, k = 1 } = {}) {
    this.group = new THREE.Group(); this.group.name = 'Festive lights'; parent.add(this.group); this.t = 0; this.cells = [];
    this.uniforms = { uT: { value: 0 }, uPx: { value: 900 }, uK: { value: k }, uSz: { value: 4.2 } };
    this.material = new THREE.ShaderMaterial({ uniforms: this.uniforms, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
      vertexShader: `#include <common>
        #include <logdepthbuf_pars_vertex>
        attribute vec3 aC; attribute vec4 aB; uniform float uT; uniform float uPx; uniform float uK; uniform float uSz; varying vec3 vC; varying float vA;
        void main() { vec3 aA = vec3(aB.x * 1.9615, aB.yz); vec4 mv = modelViewMatrix * vec4(position, 1.); gl_Position = projectionMatrix * mv;
          #include <logdepthbuf_vertex>
          float d = max(.3, -mv.z), px = aA.x * uSz * uPx / d, s = clamp(px, 2.2, 46.); gl_PointSize = s;
          float tw = 1. - aA.z * (.5 + .5 * sin(uT * (1.2 + 2.6 * aA.y) + aA.y * 40.)); float thin = min(1., px / 2.2);
          vA = uK * tw * mix(.2, 1., thin) * smoothstep(aA.x > .149 ? 4600. : 760., aA.x > .149 ? 3000. : 520., d); vC = aC; }`,
      fragmentShader: `#include <common>
        #include <logdepthbuf_pars_fragment>
        varying vec3 vC; varying float vA;
        void main() {
          #include <logdepthbuf_fragment>
          float r = length(gl_PointCoord - .5) * 2.; if (r > 1.) discard; float core = smoothstep(.34, .12, r), halo = pow(1. - r, 2.6) * .55;
          gl_FragColor = vec4((mix(vC, vec3(1., .95, .86), core * .32) * core * 1.35 + vC * halo * .85) * vA, 1.);
          #include <tonemapping_fragment>
          #include <colorspace_fragment>
        }` });
    const by = new Map(); for (const s of strings) { const q = s.at || s.pts[0], big = (s.size || .085) >= .15, C = big ? 1300 : CELL, key = `${big ? 'far ' : ''}${Math.floor(q[0] / C)},${Math.floor(q[2] / C)}`; (by.get(key) || by.set(key, []).get(key)).push(s); }
    this.count = 0;
    for (const [key, list] of by) {
      const B = bulbsOf(list, low ? 2 : 1); if (!B.n) continue; this.count += B.n; const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(B.p, 3));
      const c = new Uint8Array(B.n * 3); for (let i = 0; i < c.length; i++) c[i] = Math.round(255 * Math.min(1, B.c[i])); g.setAttribute('aC', new THREE.BufferAttribute(c, 3, true)); const a = new Uint8Array(B.n * 4); for (let i = 0; i < B.n; i++) { a[i * 4] = Math.min(255, Math.round(B.a[i * 3] * 130)); a[i * 4 + 1] = Math.round(B.a[i * 3 + 1] * 255); a[i * 4 + 2] = Math.round(Math.min(1, B.a[i * 3 + 2]) * 255); } g.setAttribute('aB', new THREE.BufferAttribute(a, 4, true)); g.computeBoundingSphere(); releaseAfterUpload(g);
      const m = new THREE.Points(g, this.material); m.name = `Festive lights ${key}`; m.userData.bake = false; m.castShadow = m.receiveShadow = false; m.renderOrder = 7; m.userData.reach = key[0] === 'f' ? 4600 : 760; this.group.add(m); this.cells.push(m);
    }
  }
  tick(dt, camera, height = 900) {
    this.t += Math.min(.1, dt || 0); this.uniforms.uT.value = this.t % 1000; if (camera?.fov) this.uniforms.uPx.value = height / (2 * Math.tan(camera.fov * Math.PI / 360));
    const p = camera?.position; if (p) for (const m of this.cells) { const s = m.geometry.boundingSphere; m.visible = Math.hypot(s.center.x - p.x, s.center.z - p.z) - s.radius < m.userData.reach; }
  }
  dispose() { for (const m of this.cells) m.geometry.dispose(); this.material.dispose(); this.group.removeFromParent(); }
}
