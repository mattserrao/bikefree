// Paper kites on long strings over a hillside: lozenges of two colours with a tail of bows, leaning and sidling on the wind, each held by somebody on the ground. [km18 treatment, 24 Dec 2026]
// All of them in two draws (paper, strings), moved in the shader, so they cost nothing between frames.
//
//   "kites": [{ "atM", "side": "left" | "right", "lat" (m from the road's middle, where the string is held), "upM" (30), "awayM"? (how far the wind carries it, 18), "toDeg"? (which way the wind blows, against the road's own way; 60), "sizeM"? (1.5), "paints"?: ["#…", "#…"] }]
import * as THREE from '../../../../vendor/three.js';
import { anchor } from '../core/shader-patch.js';

const PAINTS = [['#e2453a', '#f6c53a'], ['#2f6fc4', '#f4f0e2'], ['#2f9a58', '#f6c53a'], ['#e07a2c', '#7a3fa0'], ['#f6c53a', '#2f6fc4'], ['#e88bab', '#1f8a8c']];
const SWAY = /* glsl */`vec3 sway(float ph, float k) { float t = uT * .55 + ph * 6.3; return vec3(sin(t) * 2.2 + sin(t * 2.7 + ph) * .7, sin(t * 1.31 + 2.) * 1.1, cos(t * .83) * 1.6) * k * k; }`;

/** One kite's triangles about its own middle, as [x, y, z, colour 0 | 1 | 2 (bow)]        pure */
export function kiteShape(size = 1.5) {
  const h = size, w = size * .72, o = [], t = (...p) => { for (const q of p) o.push(q); }; const T = [0, h * .42, 0], B = [0, -h * .58, 0], L = [-w * .5, h * .12, .06], R = [w * .5, h * .12, .06], C = [0, h * .12, -.10];
  t([...T, 0], [...C, 0], [...L, 0], [...T, 1], [...R, 1], [...C, 1], [...L, 1], [...C, 1], [...B, 1], [...C, 0], [...R, 0], [...B, 0]);
  for (let i = 0; i < 6; i++) { const y = -h * (.72 + i * .27), x = Math.sin(i * 1.1) * .16 * size, b = .15 * size; t([x, y, 0, i % 2], [x - b, y + b * .5, 0, i % 2], [x - b, y - b * .5, 0, i % 2], [x, y, 0, i % 2], [x + b, y - b * .5, 0, i % 2], [x + b, y + b * .5, 0, i % 2]); }
  return o;
}

export class Kites {
  constructor(parent, list, { frameAt, heightAt, uTime = null }) {
    this.group = new THREE.Group(); this.group.name = 'Kites'; parent.add(this.group); this.own = uTime ? null : { value: 0 }; const uT = uTime || this.own, V = [], N = [], C = [], A = [], S = [], SA = [], c = new THREE.Color(); this.at = [];
    list.forEach((q, i) => {
      const f = frameAt(q.atM), sd = q.side === 'left' ? -1 : 1, x = f.x - f.fz * sd * q.lat, z = f.z + f.fx * sd * q.lat, y = heightAt(x, z) + 1.25, up = q.upM ?? 30, out = q.awayM ?? 18, a = Math.atan2(f.fz, f.fx) + (q.toDeg ?? 60) * Math.PI / 180, dx = Math.cos(a), dz = Math.sin(a), K = [x + dx * out, y + up, z + dz * out], ph = (i * .618) % 1, P = q.paints || PAINTS[i % PAINTS.length]; this.at.push(K);
      // its face looks back down the string, leaning on the wind
      const rx = -dz, rz = dx, lean = .5, cl = Math.cos(lean), sl = Math.sin(lean); for (const [u, v, w, k] of kiteShape(q.sizeM ?? 1.5)) { const vy = v * cl - w * sl, vd = v * sl + w * cl; V.push(K[0] + rx * u + dx * vd, K[1] + vy, K[2] + rz * u + dz * vd); N.push(-dx * .5, .6, -dz * .5); c.set(P[k ? 1 : 0]); C.push(c.r, c.g, c.b); A.push(ph, 1); }
      for (let j = 0; j < 14; j++) for (const e of [j, j + 1]) { const k = e / 14; S.push(x + dx * out * k, y + up * k - Math.sin(k * Math.PI) * up * .10, z + dz * out * k); SA.push(ph, k); }
    });
    const sway = (m) => { m.onBeforeCompile = (s) => { s.uniforms.uT = uT; s.vertexShader = s.vertexShader.replace(anchor('#include <common>'), `#include <common>\nuniform float uT; attribute vec2 aK;\n${SWAY}`).replace(anchor('#include <begin_vertex>'), '#include <begin_vertex>\ntransformed += sway(aK.x, aK.y);'); }; m.customProgramCacheKey = () => 'kites'; return m; };
    const mesh = (P, K, extra, mat, Kind, name) => { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('aK', new THREE.Float32BufferAttribute(K, 2)); for (const [n, a] of Object.entries(extra)) g.setAttribute(n, new THREE.Float32BufferAttribute(a, 3)); g.computeBoundingSphere(); g.boundingSphere.radius += 5; const o = new Kind(g, mat); o.name = name; o.userData.engS = 1; this.group.add(o); return o; };
    this.parts = [mesh(V, A, { normal: N, color: C }, sway(new THREE.MeshBasicMaterial({ vertexColors: true, side: THREE.DoubleSide })), THREE.Mesh, 'Kites'), mesh(S, SA, {}, sway(new THREE.LineBasicMaterial({ color: '#e9e6dc', transparent: true, opacity: .55 })), THREE.LineSegments, 'Kite strings')];
  }
  tick(dt) { if (this.own) this.own.value += dt; }
  dispose() { for (const o of this.parts) { o.geometry.dispose(); o.material.dispose(); } this.group.removeFromParent(); }
}
