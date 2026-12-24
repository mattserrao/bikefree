// A braided river (braid-plan.js) laid over the ground as a sheet, for the worlds whose ground can't draw it itself (phones; the engine has js/engine/braid.js and leaves this one out). [denali treatment, 24 Dec 2026]
//   const B = new BraidSheet(parent, plan, { heightAt, colors })      B.dispose()
import * as THREE from '../../../../vendor/three.js';

const STEP = 5;      // (cells of the plan to one square of the sheet)
export class BraidSheet {
  constructor(parent, plan, { heightAt, colors = {}, liftM = .45 }) {
    const { data, w, h, cell, boxes, uv } = plan, px = new Uint8Array(w * h * 4), c = (x) => { const q = new THREE.Color(x).convertLinearToSRGB(); return [q.r * 255, q.g * 255, q.b * 255]; }, G = c(colors.gravel || '#a7a39b'), S = c(colors.silt || '#8a857c'), W = c(colors.water || '#7f959a'), D = c(colors.deep || '#4f6b74');
    for (let i = 0; i < w * h; i++) { const g = data[i * 4], d = (data[i * 4 + 1] - 128) / 255 * 24, k = data[i * 4 + 2] / 255, wet = Math.max(0, Math.min(1, d + .5)), deep = Math.max(0, Math.min(1, d / 8)), damp = 1 - .3 * Math.max(0, Math.min(1, (d + 5) / 5)); for (let j = 0; j < 3; j++) { const s = (S[j] + (G[j] - S[j]) * k) * damp; px[i * 4 + j] = s + (W[j] + (D[j] - W[j]) * deep - s) * wet; } px[i * 4 + 3] = Math.max(0, Math.min(255, (g - 118) * 14)); }
    const t = this.texture = new THREE.DataTexture(px, w, h, THREE.RGBAFormat); t.colorSpace = THREE.SRGBColorSpace; t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.needsUpdate = true;
    this.material = new THREE.MeshStandardMaterial({ map: t, roughness: .75, metalness: 0, transparent: true, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -4 }); this.group = new THREE.Group(); this.group.name = 'Ground braids'; parent.add(this.group);
    boxes.forEach(([x0, z0, bw, bh], b) => { const nx = Math.round(bw / cell), nz = Math.round(bh / cell), ox = Math.round(uv[b][0] * w), oy = Math.round(uv[b][1] * h), P = [], U = [], I = [], id = new Map(), at = (i, j) => { const k = j * 4096 + i; if (id.has(k)) return id.get(k); const x = x0 + i * cell, z = z0 + j * cell; P.push(x, heightAt(x, z) + liftM, z); U.push((ox + i) / w, (oy + j) / h); id.set(k, P.length / 3 - 1); return P.length / 3 - 1; };
      for (let j = 0; j < nz; j += STEP) for (let i = 0; i < nx; i += STEP) { let on = false; for (const [a, d] of [[0, 0], [4, 0], [0, 4], [4, 4], [2, 2]]) { const u = Math.min(nx - 1, i + a), v = Math.min(nz - 1, j + d); if (data[((oy + v) * w + ox + u) * 4] > 112) on = true; } if (!on) continue; const A = at(i, j), B = at(Math.min(nx, i + STEP), j), C = at(i, Math.min(nz, j + STEP)), E = at(Math.min(nx, i + STEP), Math.min(nz, j + STEP)); I.push(A, C, B, B, C, E); }
      const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2)); g.setIndex(I); g.computeVertexNormals(); const m = new THREE.Mesh(g, this.material); m.name = 'Ground braids'; m.receiveShadow = true; m.renderOrder = 1; this.group.add(m); });
  }
  dispose() { for (const m of this.group.children) m.geometry.dispose(); this.material.dispose(); this.texture.dispose(); this.group.removeFromParent(); }
}
