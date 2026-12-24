// What a snowplough leaves: one running bank along both sides of a country road, higher here and lower there, open where a house, a bridge or a gallery stands. [lofoten treatment, 24 Dec 2026]
// Scene field: mountainRoad.ploughed: { fromM, toM, highM (.75: its crest over the road), latM (5.1: where it begins, m from the road's middle), wideM (2.5), dropK (.6: how much of its height it keeps where the ground falls away, so the view stays open), color ('#e6edf6'), skip: [[fromM, toM, side?]] }.
// Off unless a scene asks. One mesh each 250 m, drawn within 700 m; no shadow of its own (grass and banks cast none).
import * as THREE from '../../../../vendor/three.js';

const ez = (a, b, x) => { const t = Math.max(0, Math.min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
/** the crest's height (0–1) at metre s on side sd: two slow swells, and lumps        pure */
export const crest = (s, sd) => .66 + .17 * Math.sin(s * .071 + sd * 1.7) + .11 * Math.sin(s * .19 + sd * 4.1) + .06 * Math.sin(s * .83 + sd);
/** how open the bank is at metre s: 0 in a gap, 1 full; gaps: [[from, to, side or 0]]        pure */
export const openAt = (s, sd, gaps, ease = 7) => { let k = 1; for (const [a, b, q] of gaps) if (!q || q === sd) k = Math.min(k, 1 - ez(a - ease, a, s) * (1 - ez(b, b + ease, s))); return k; };
/** across: [share of the width, share of the height]; the cut face to the road is steep, the back runs out */
const PROFILE = [[0, -.12], [.05, .30], [.15, .74], [.30, 1], [.46, .92], [.68, .50], [1, -.30]];

/** road: { F(s), L, wallChunks }; near(s, sd): a house's front within reach there → { group list } */
export function snowBanks(road, cfg, end, gaps) {
  const o = { fromM: 0, toM: Infinity, highM: .75, latM: 5.1, wideM: 2.5, dropK: .6, color: '#e6edf6', ...cfg }, b = Math.min(o.toM, end), step = 1.25, L = road.L, base = new THREE.Color(o.color), meshes = [], mat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .88 }), K = PROFILE.length;
  for (let c = o.fromM; c < b; c += 250) {
    const P = [], C = [], I = [], to = Math.min(b, c + 250), n = Math.max(1, Math.round((to - c) / step));
    for (const sd of [-1, 1]) { let was = false; for (let i = 0; i <= n; i++) {
      const s = c + (to - c) * i / n, k = openAt(s, sd, gaps), p = road.F(s), out = (l) => [p.x - p.fz * l * sd, p.z + p.fx * l * sd], [fx, fz] = out(15), drop = 1 - (1 - o.dropK) * ez(1.2, 4, p.y - L.heightAt(fx, fz)), h = o.highM * crest(s, sd) * k * drop, w = o.wideM * (.86 + .16 * Math.sin(s * .113 + sd * 2)) * (.45 + .55 * k), l0 = o.latM + .12 * Math.sin(s * .31 + sd) + .07 * Math.sin(s * 1.3);
      const on = k > .04, q = P.length / 3; for (let j = 0; j < K; j++) { const [u, v] = PROFILE[j], [x, z] = out(l0 + w * u), lump = v > .2 ? .10 * Math.sin(s * 1.9 + j * 2.3) * Math.sin(s * .57 + j) + .07 * Math.sin(s * 3.7 - j * 1.9 + sd) * Math.sin(s * 1.13 + j * 2.1) : 0; P.push(x, p.y - .10 - (j ? .34 * (1 - k) : .60) - .26 * u + (h + .12) * (v + lump) - (on ? 0 : .5), z); const g = .90 + .10 * v + .03 * Math.sin(s * .9 + j), grit = j < 3 ? .10 * (1 - j / 3) * (.5 + .5 * Math.sin(s * .47)) : 0; C.push(base.r * (g - grit), base.g * (g - grit), base.b * (g - grit * 1.1)); }
      if (i && (on || was)) for (let j = 0; j < K - 1; j++) { const a = q - K + j, e = q + j; if (sd > 0) I.push(a, a + 1, e, a + 1, e + 1, e); else I.push(a, e, a + 1, a + 1, e, e + 1); } was = on;
    } }
    if (!I.length) continue; const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(C, 3)); g.setIndex(I); g.computeVertexNormals(); g.computeBoundingSphere();
    const m = new THREE.Mesh(g, mat); m.name = 'Ploughed snow'; m.receiveShadow = true; m.userData.noShadow = true; m.userData.engS = 1; m.userData.reachM = 700; m.boundingSphere = g.boundingSphere; meshes.push(m);
  }
  return { meshes, material: mat, geometries: meshes.map((m) => m.geometry) };
}
