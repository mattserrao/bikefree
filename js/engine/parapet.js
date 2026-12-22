// A roadside parapet, one length of it (unit box: x across, y up, z along): a coursed stone wall under a proud, bevelled coping.
import * as THREE from '../../vendor/three.js';

let geo = null;
export function parapetGeometry() {
  if (geo) return geo; const P = [[-.42, 0], [-.42, .8], [-.56, .8], [-.56, .95], [-.49, 1], [.49, 1], [.56, .95], [.56, .8], [.42, .8], [.42, 0]], p = [], n = [], u = [], x = [];
  const quad = (a, b, c, d, m) => { const o = p.length / 3; for (const q of [a, b, c, d]) { p.push(...q); n.push(...m); u.push(q[2], q[1]); } x.push(o, o + 1, o + 2, o, o + 2, o + 3); };
  for (let i = 0; i < P.length - 1; i++) { const [a, b] = P[i], [c, d] = P[i + 1], l = Math.hypot(c - a, d - b), m = [-(d - b) / l, (c - a) / l, 0]; quad([a, b, 0], [a, b, 1], [c, d, 1], [c, d, 0], m); }
  for (const z of [0, 1]) for (const [w, y0, y1] of [[.42, 0, .8], [.56, .8, .95], [.49, .95, 1]]) { const q = [[-w, y0, z], [w, y0, z], [w, y1, z], [-w, y1, z]]; if (!z) q.reverse(); quad(...q, [0, 0, z ? 1 : -1]); }
  geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); geo.setAttribute('normal', new THREE.Float32BufferAttribute(n, 3)); geo.setAttribute('uv', new THREE.Float32BufferAttribute(u, 2)); geo.setIndex(x); return geo;
}
