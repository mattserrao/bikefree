// A kit's model as plain coloured triangles, whichever of the two formats it is in (tools/people/old_sheet.html).
import * as THREE from '../../vendor/three.js';
const files = new Map(), bytes = (t, T) => { const s = atob(t), b = new Uint8Array(s.length); for (let i = 0; i < b.length; i++) b[i] = s.charCodeAt(i); return new T(b.buffer); };
export async function loadKit(file, name) {
  if (!files.has(file)) { files.clear(); files.set(file, await (await fetch(`../../${file}`)).json()); } const d = files.get(file), a = d.assets[name], g = new THREE.BufferGeometry(); let P, C, I;
  if (Array.isArray(a)) { const L = a[0], n = L.n; P = new Float32Array(n * 3); if (L.q) { const q = bytes(L.q, Int16Array); for (let k = 0; k < 3; k++) { let v = 0; for (let i = 0; i < n; i++) { v += q[k * n + i]; P[i * 3 + k] = v / L.s; } } } else { const q = bytes(L.p, Int16Array); for (let i = 0; i < n * 3; i++) P[i] = q[(i / 3 | 0) * 4 + i % 3] / L.s; }
    const c = bytes(L.c, Uint8Array); C = new Float32Array(n * 3); for (let i = 0; i < n * 3; i++) C[i] = c[(i / 3 | 0) * 4 + i % 3]; if (L.j) { I = bytes(L.j, Uint16Array); for (let i = 1; i < I.length; i++) I[i] += I[i - 1]; } else I = bytes(L.i, Uint16Array); g.setIndex(new THREE.BufferAttribute(I, 1)); }
  else { P = Float32Array.from(bytes(a.position, Int16Array), (v) => v / (d.positionScale || 50)); C = Float32Array.from(bytes(a.color, Uint8Array)); }
  const col = new THREE.Color(); for (let i = 0; i < C.length; i += 3) { col.setRGB(C[i] / 255, C[i + 1] / 255, C[i + 2] / 255, THREE.SRGBColorSpace); C[i] = col.r; C[i + 1] = col.g; C[i + 2] = col.b; }
  g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('color', new THREE.BufferAttribute(C, 3)); g.computeVertexNormals(); return g;
}
