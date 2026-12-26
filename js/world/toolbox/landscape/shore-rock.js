// The wall of an eaten volcano by the sea: beds of rust, ochre and ash-grey tuff that wind and spray have hollowed out, one unbroken wall beside a road; and black lava standing in the surf, stacks and an arch. [timanfaya treatment, 25 Dec 2026]
//
//   scene "shoreRock": { "walls": [{ "fromM", "toM", "side": "right", "footM": where its foot stands, 9.5, "leanM": how far it leans back at the top, 13, "maxM": 60, "seed", "colors": ["#a34c2a", "#c98a4a", "#7a4636", "#b9a07a", "#5c3a34"] }],
//     "stacks": [{ "atM", "right": metres right of the road (− left), "y": height of its foot, −2, "highM", "wideM", "turn": degrees, "arch": true for a gate of rock wideM across, "seed" }] }
//   const S = new ShoreRock(parent, cfg, { frameAt, heightAt, low })      S.tick(dt, camera) · S.dispose()
// A wall is as high as the land 30 m from the road; raise that beforehand (example: tools/timanfaya/land.py). One draw a wall, one for all stacks.
import * as THREE from '../../../../vendor/three.js';
import { metreNoise as N } from './ice-tongues.js';

const ss = (a, b, x) => { const t = Math.max(0, Math.min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t); }, H1 = (i, s = 1) => { const v = Math.sin(i * 127.1 + s * 311.7) * 43758.5453; return v - Math.floor(v); };
/** the bed a height lies in: its number, 0–1 up in it; beds of .7 to 2.6 m, rising and falling along the wall        pure */
export function bedAt(h, s, seed = 1) { let y = h + 2.2 * N(s, 0, 70, seed) + .05 * s * .4, i = 0; y += 40; while (y > 0 && i < 120) { const t = .7 + 1.9 * H1(i, seed) ** 1.6; if (y < t) return [i, y / t]; y -= t; i++; } return [i, 0]; }

export class ShoreRock {
  constructor(parent, cfg, { frameAt, heightAt, low = false, engine = true }) {
    this.group = new THREE.Group(); this.group.name = 'Shore rock'; parent.add(this.group); const v = engine ? 1 : 1.25; this.mat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .95, side: THREE.DoubleSide }); this.black = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .8, side: THREE.DoubleSide });
    for (const w of cfg.walls || []) this._wall(w, frameAt, heightAt, low, v); if (cfg.stacks?.length) this._stacks(cfg.stacks, frameAt, low, v);
  }
  _wall(w, frameAt, heightAt, low, v) {
    const sd = w.side === 'left' ? -1 : 1, seed = w.seed ?? 1, foot = w.footM ?? 9.5, lean = w.leanM ?? 13, C = (w.colors || ['#a34c2a', '#c98a4a', '#7a4636', '#b9a07a', '#5c3a34']).map((c) => new THREE.Color(c)), ds = low ? 3.4 : 1.5, nu = Math.ceil((w.toM - w.fromM) / ds), nv = low ? 26 : 62, pos = [], col = [], ix = [], c = new THREE.Color();
    for (let i = 0; i <= nu; i++) { const s = w.fromM + ((w.toM - w.fromM) * i) / nu, f = frameAt(s), at = (r) => [f.x - f.fz * r * sd, f.z + f.fx * r * sd], [tx, tz] = at(foot + lean + 9), end = Math.min(1, (s - w.fromM) / 45, (w.toM - s) / 45), top = Math.min(w.maxM ?? 70, Math.max(.3, heightAt(tx, tz) - f.y)) * ss(0, 1, end) + .3, butt = 2.6 * N(s, 0, 38, seed + 3) + 1.3 * N(s, 0, 15, seed + 4) + (1 - end) * 5;
      for (let k = 0; k <= nv; k++) { const t = k / nv, over = Math.max(0, t - .93) / .07, h = top * Math.min(1, t / .93), [b, u] = bedAt(h, s, seed), hard = H1(b, seed + 5), out = (hard - .5) * 3.0 + .30 * N(s, b * 9, 4.2, seed + 6) + (u > .82 ? .45 : 0), pit = Math.max(0, N(s * .8, h * 1.7, 5.4, seed + 7) - .18) * 2.6 * ss(0, 3, h) * ss(top, top - 5, h), gully = Math.max(0, N(s, h * .25, 12, seed + 8) - .30) * 3.4;
        const r = Math.max(foot - .8, foot + butt * .55 * ss(0, 6, h) + lean * (h / Math.max(8, top)) ** 1.25 * Math.min(1, top / 26) - out * .62 + pit + gully * ss(0, 5, h)) + over * 13, [x, z] = at(r), y = over > 0 ? Math.max(f.y + top + .4 * N(s, 5, 7, seed) - over * .6, heightAt(x, z) + .05 - over * .5) : f.y - .9 + h; pos.push(x, y, z); c.copy(C[Math.floor(H1(b, seed + 9) * C.length)]).lerp(C[(b * 3 + 1) % C.length], .22 + .20 * N(s, h, 17, seed + 10)).multiplyScalar(v * .50 * (.80 + .30 * N(s, h * 2, 6, seed + 11) - .20 * Math.min(1, pit) - .12 * (u > .88 ? 1 : 0) + .10 * hard)); col.push(c.r, c.g, c.b); } }
    for (let i = 0; i < nu; i++) for (let k = 0; k < nv; k++) { const a = i * (nv + 1) + k, b = a + 1, d = a + nv + 1, e = d + 1; if (sd > 0) ix.push(a, d, b, b, d, e); else ix.push(a, b, d, b, e, d); }
    this._mesh('Tuff beds', pos, col, ix, this.mat);
  }
  _stacks(list, frameAt, low, v) {
    const pos = [], col = [], ix = [], na = low ? 12 : 26, tone = (n, up) => { const t = (.020 + .020 * n + .006 * up) * v; col.push(t * 1.05, t, t * 1.02); }, grid = (rows, base) => { for (let j = 0; j < rows; j++) for (let i = 0; i < na; i++) { const a = base + j * (na + 1) + i, b = a + 1, c = a + na + 1, d = c + 1; ix.push(a, c, b, b, c, d); } };
    list.forEach((q, n) => { const f = frameAt(q.atM), X = f.x - f.fz * q.right, Z = f.z + f.fx * q.right, seed = q.seed ?? n + 3, H = q.highM ?? 12, W = (q.wideM ?? 9) / 2, y0 = q.y ?? -2, yaw = ((q.turn ?? 0) * Math.PI) / 180 + Math.atan2(f.fx, f.fz), ca = Math.cos(yaw), sa = Math.sin(yaw), put = (x, y, z) => pos.push(X + x * ca + z * sa, y0 + y, Z - x * sa + z * ca), base = pos.length / 3;
      if (q.arch) { const M = low ? 18 : 40; for (let j = 0; j <= M; j++) { const t = j / M, a = Math.PI * t, cx = -Math.cos(a) * W * (1 + .10 * Math.sin(a * 2)), cy = Math.sin(a) ** .72 * (H - W * .22), thick = W * (.34 + .26 * Math.abs(Math.cos(a)) ** 1.5) * (1 + .22 * N(t * 40, 0, 9, seed)), nx = -Math.cos(a), ny = Math.sin(a) + .15; for (let i = 0; i <= na; i++) { const b = (i / na) * Math.PI * 2, rr = thick * (1 + .24 * N(Math.cos(b) * 6 + t * 40, Math.sin(b) * 6, 4.2, seed + 1) + .13 * N(Math.cos(b) * 9 + t * 60, Math.sin(b) * 9 + 5, 2.1, seed + 2)), l = Math.hypot(nx, ny); put(cx + (nx / l) * Math.cos(b) * rr, cy + (ny / l) * Math.cos(b) * rr * .8, Math.sin(b) * rr * 1.15); tone(.5 + .5 * N(b * 9, t * 60, 5, seed), Math.cos(b)); } } grid(M, base); }
      else { const M = low ? 9 : 20; for (let j = 0; j <= M; j++) { const t = j / M, h = H * t, r0 = W * (1.12 - .45 * t + .16 * N(t * 20, 0, 5, seed + 3)) * (1 - ss(.72, 1, t) ** 2 * .96); for (let i = 0; i <= na; i++) { const b = (i / na) * Math.PI * 2, r = r0 * (1 + .30 * N(Math.cos(b) * 7, Math.sin(b) * 7 + t * 9, 4.3, seed + 4) + .14 * N(Math.cos(b) * 9 + h, Math.sin(b) * 9, 2.0, seed + 5)); put(Math.cos(b) * r + t * W * .25, h * (1 + .06 * N(b * 3, 1, 2, seed)), Math.sin(b) * r * .85); tone(.5 + .5 * N(b * 9, h * 2, 5, seed + 6), t); } } grid(M, base); } });
    this._mesh('Lava rock stacks', pos, col, ix, this.black);
  }
  _mesh(name, pos, col, ix, mat) { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3)); g.setIndex(ix); g.computeVertexNormals(); g.computeBoundingSphere(); const m = new THREE.Mesh(g, mat); m.name = name; m.castShadow = m.receiveShadow = true; m.userData.bake = false; this.group.add(m); return m; }
  tick(dt, camera) { const e = camera?.position || camera; if (e) for (const m of this.group.children) { const s = m.geometry.boundingSphere; m.visible = Math.hypot(s.center.x - e.x, s.center.z - e.z) < s.radius + 3200; } }
  dispose() { for (const m of this.group.children) m.geometry.dispose(); this.mat.dispose(); this.black.dispose(); this.group.removeFromParent(); }
}
