// Hot-air balloons adrift low over open country, plain gores in two or three colours, a basket with two people under each; toward evening the burners light them from inside. [uyuni treatment, 24 Dec 2026]
//
//   scene "balloons": { "homeOnly": true (an out-and-back: only on the way home), "riseM": [a, b] (metres of the road, counted as "atM": they lift off at a and are up at b), "glow": 0–1, "list": [{ "atM", "side", "latM", "upM", "r" (6.5), "paints": [two or three colours], "swayM" (14) }] }
//   const B = new Balloons(parent, cfg, { frameAt, heightAt, low })      B.tick(dt, rider) · B.dispose()
// One draw a balloon. frameAt(s): the road's place and heading; heightAt: the ground, or cfg.y where they hang over water or a salt flat.
import * as THREE from '../../../../vendor/three.js';
import { anchor } from '../core/shader-patch.js';

/** The envelope's outline from its mouth to its crown: [radius, height] as shares of r        pure */
export const outline = (k) => { return k < .42 ? [.16 + .80 * Math.sin((k / .42) * Math.PI * .5) ** 1.15, -1.42 + (k / .42) * 1.12] : [.96 * Math.max(0, Math.cos(((k - .42) / .58) * Math.PI * .5)) ** .82 + .0001, -.30 + 1.20 * Math.sin(((k - .42) / .58) * Math.PI * .5)]; };
const smooth = (t) => { const k = Math.max(0, Math.min(1, t)); return k * k * (3 - 2 * k); };
/** How far they are up, 0–1, for a rider at `out` m of the road riding in direction dir        pure */
export const risen = (cfg, out, dir) => { if (cfg.homeOnly && dir > 0) return 0; const R = cfg.riseM; return R ? smooth((out - R[0]) / ((R[1] - R[0]) || 1)) : 1; };

export function balloonGeometry(r, paints, low = false) {
  const P = [], N = [], C = [], K = [], I = [], cols = paints.map((h) => new THREE.Color(h)), S = low ? 16 : 32, H = low ? 9 : 18, q = r * .02, v = (x, y, z, n, c, k) => { P.push(x, y, z); N.push(...n); C.push(c.r, c.g, c.b); K.push(k); return P.length / 3 - 1; };
  for (let g = 0; g < S; g++) { const i0 = P.length / 3; for (let j = 0; j <= H; j++) { const [w, y] = outline(j / H), [w1, y1] = outline(Math.min(1, (j + .5) / H)), [w0, y0] = outline(Math.max(0, (j - .5) / H)), sl = Math.atan2(w0 - w1, y1 - y0); for (const e of [0, .5, 1]) { const a = (g + e) / S * Math.PI * 2, b = 1 + (e === .5 ? .018 : 0), c = (cols.length > 2 && j / H > .56 && j / H < .70) ? cols[2] : cols[(g >> (low ? 0 : 1)) % 2]; v(Math.cos(a) * w * r * b, y * r, Math.sin(a) * w * r * b, [Math.cos(a) * Math.cos(sl), Math.sin(sl), Math.sin(a) * Math.cos(sl)], c, Math.max(0, 1 - (j / H) * .85)); } }
    for (let j = 0; j < H; j++) for (let e = 0; e < 2; e++) { const a = i0 + j * 3 + e; I.push(a, a + 3, a + 1, a + 1, a + 3, a + 4); } }
  const box = (x, y, z, w, h, d, hex, k = 0) => { const c = new THREE.Color(hex); for (const [n, u, t] of [[[1, 0, 0], [0, 1, 0], [0, 0, 1]], [[-1, 0, 0], [0, 0, 1], [0, 1, 0]], [[0, 1, 0], [0, 0, 1], [1, 0, 0]], [[0, -1, 0], [1, 0, 0], [0, 0, 1]], [[0, 0, 1], [1, 0, 0], [0, 1, 0]], [[0, 0, -1], [0, 1, 0], [1, 0, 0]]]) { const o = P.length / 3; for (const [a, b] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) v(x + (n[0] + u[0] * a + t[0] * b) * w / 2, y + (n[1] + u[1] * a + t[1] * b) * h / 2, z + (n[2] + u[2] * a + t[2] * b) * d / 2, n, c, k); I.push(o, o + 1, o + 2, o, o + 2, o + 3); } };
  // the basket, its ropes, the burner, two people
  const by = -1.42 * r - 2.6; box(0, by, 0, 1.5, 1.1, 1.2, '#8a6238'); box(0, by + .58, 0, 1.62, .1, 1.32, '#5a3a22'); for (const x of [-1, 1]) for (const z of [-1, 1]) { const o = P.length / 3, c = new THREE.Color('#4a3b2c'), a = [x * .72, by + .6, z * .57], b = [x * r * .155, -1.42 * r, z * r * .10]; for (const [p, s] of [[a, -1], [a, 1], [b, 1], [b, -1]]) v(p[0] + s * q * .3, p[1], p[2] + s * q * .3, [0, 0, 1], c, 0); I.push(o, o + 1, o + 2, o, o + 2, o + 3, o, o + 2, o + 1, o, o + 3, o + 2); }
  box(0, by + 1.9, 0, .5, .22, .5, '#3a3f44'); box(-.3, by + .95, .1, .36, .75, .28, '#c8412f'); box(-.3, by + 1.44, .1, .2, .24, .2, '#8a5a40'); box(.34, by + .92, -.1, .36, .7, .28, '#2f5f8a'); box(.34, by + 1.38, -.1, .2, .24, .2, '#9a6a4c');
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(C, 3)); g.setAttribute('aLow', new THREE.Float32BufferAttribute(K, 1)); g.setIndex(I); return g;
}

export class Balloons {
  constructor(parent, cfg, { frameAt, heightAt, low = false }) {
    this.cfg = cfg; this.t = 0; this.group = new THREE.Group(); this.group.name = 'Balloons'; this.group.visible = false; this.group.userData.bake = false; parent.add(this.group);
    this.list = cfg.list.map((q, i) => {
      const r = q.r || 6.5, f = frameAt(q.atM), l = (q.side === 'left' ? -1 : 1) * q.latM, x = f.x - f.fz * l, z = f.z + f.fx * l, y = (cfg.y ?? heightAt(x, z)) + 1.42 * r + 3.2, glow = { value: 0 };
      const m = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .8, metalness: 0, side: THREE.DoubleSide, emissive: '#ffb066' }); m.onBeforeCompile = (s) => { s.uniforms.uFire = glow; s.vertexShader = s.vertexShader.replace(anchor('#include <common>'), '#include <common>\nattribute float aLow; varying float vLow;').replace(anchor('#include <begin_vertex>'), '#include <begin_vertex>\nvLow = aLow;'); s.fragmentShader = s.fragmentShader.replace(anchor('#include <common>'), '#include <common>\nvarying float vLow; uniform float uFire;').replace(anchor('#include <emissivemap_fragment>'), '#include <emissivemap_fragment>\ntotalEmissiveRadiance *= vColor.rgb * vLow * vLow * uFire;'); }; m.customProgramCacheKey = () => 'balloon';
      const mesh = new THREE.Mesh(balloonGeometry(r, q.paints || ['#d8432f', '#f4efe2'], low), m); mesh.name = 'Balloon'; mesh.castShadow = true; mesh.userData.bake = false; mesh.position.set(x, y, z); mesh.rotation.y = i * 1.3; this.group.add(mesh); return { q, x, y, z, fx: f.fx, fz: f.fz, mesh, glow, ph: i * 2.4 };
    });
  }
  tick(dt, rider) {
    this.t += Math.min(.1, dt || 0); if (rider) { const k = risen(this.cfg, rider.out, rider.dir); this.k = k; } const k = this.k || 0; this.group.visible = k > .001; if (!this.group.visible) return;
    for (const b of this.list) { const { q, ph } = b, s = (q.swayM ?? 14) * k, a = this.t * .035 + ph, e = Math.sin(a) * s, l = Math.sin(a * .73 + 1) * s * .6; b.mesh.position.set(b.x + b.fx * e - b.fz * l, b.y + (q.upM || 0) * k + Math.sin(this.t * .11 + ph) * Math.min(1.6, .3 + (q.upM || 0) * .05) * k, b.z + b.fz * e + b.fx * l); b.mesh.rotation.y = ph + this.t * .012;
      const w = (this.t * .16 + ph) % 1.9, fire = w < .5 ? smooth(w * 9) * (1 - smooth((w - .34) * 7)) : 0; b.glow.value = (this.cfg.glow ?? .5) * (.55 + 1.1 * fire * (.9 + .1 * Math.sin(this.t * 31 + ph))); }
  }
  dispose() { for (const { mesh } of this.list) { mesh.geometry.dispose(); mesh.material.dispose(); } this.group.removeFromParent(); }
}
