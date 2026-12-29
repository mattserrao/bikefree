// A railway beside the road and a steam train on it that keeps the rider company: it stands at its halt until he comes, draws alongside, holds his pace, and turns away where its line does. [silverton treatment, 23 Dec 2026]
//
//   scene "linesideTrain": { "fromM", "toM": the road's metres its line runs beside, "side", "lat": m from the road's middle, "inM" / "inLat", "outM" / "outLat": how it comes in and leaves,
//     "setOutM": the rider's metre when it starts, "standM": where its nose stands until then, "leaveM": from here on it draws away, "leadM": how far ahead of him its nose is, "maxMps",
//     "cars": [[asset of the scene's kits, its length m], …] engine first, noses −z; "chimney": [x, y, z] in the engine, "rods": [asset, throw m, wheel radius m], "gaugeM", "smoke" (false: none, a tram), "bed", "sleeper", "rail": colours, "slope": the grown-over foot of its bank (the bed's own, darker), "line": [[metre of the ride, the road's metre it is measured from, m right of it there], …] a line of its own instead of "lat" [buttevalley treatment],
//     "path": [[lat, lon, height], …] about 6 m apart: a line of its own over the country instead of one that keeps beside the road; "keep": [[the rider's metre, metre along that line], …] where its nose belongs; "bridge": [from, to] metres along it that a model carries (no bank under them) }      [nuwaraeliya treatment, 26 Dec 2026]
//     [sleepy hollow, third round] "glowK": how bright its lit windows are (1), "shine": m of light its windows lay on the water or the ground beside it, on the rider's side
//   const T = new LinesideTrain(parent, cfg, { frameAt, heightAt, kits, index, dist, low, toLocal })      T.tick(dt, camera) · T.laid (what the engine keeps its land under) · T.dispose()
// Silent. It never comes on the road: the line keeps its distance, and the train goes no faster than maxMps. About ten draws while it is near, none from two kilometres off.
import * as THREE from '../../../../vendor/three.js';
import { anchor } from '../core/shader-patch.js';

const ease = (k) => { const t = Math.max(0, Math.min(1, k)); return t * t * (3 - 2 * t); };
/** how far from the road the line lies at metre m        pure */
export const latAt = (c, m) => { const i = 1 - ease((m - c.fromM) / (c.inM || 1)), o = ease((m - (c.toM - (c.outM || 0))) / (c.outM || 1)); return c.lat + ((c.inLat ?? c.lat) - c.lat) * i + ((c.outLat ?? c.lat) - c.lat) * o; };
/** [buttevalley treatment] a line of its own over the plain, cut across a corner of the road: cfg.line [[metre of the ride it belongs to, the road's metre it is measured from, m right of the road there], …] → a point every 6 m of the ride, its bends eased        pure */
export function ownLine(cfg, frameAt) {
  const K = cfg.line.map(([m, s, r]) => { const f = frameAt(s); return { m, x: f.x - f.fz * r, z: f.z + f.fx * r }; }), P = []; let k = 0;
  for (let m = cfg.fromM; m <= cfg.toM; m += 6) { while (k < K.length - 2 && m > K[k + 1].m) k++; const a = K[k], b = K[k + 1], t = Math.max(0, Math.min(1, (m - a.m) / (b.m - a.m))); P.push({ x: a.x + (b.x - a.x) * t, z: a.z + (b.z - a.z) * t }); }
  for (let pass = 0; pass < 3; pass++) { const Q = P.map((p) => ({ ...p })), w = 14; P.forEach((p, i) => { const n = Math.min(w, i, P.length - 1 - i); if (!n) return; let x = 0, z = 0; for (let j = -n; j <= n; j++) { x += Q[i + j].x; z += Q[i + j].z; } p.x = x / (2 * n + 1); p.z = z / (2 * n + 1); }); }
  return P;
}
/** its speed a moment later: it hurries or dawdles towards its place beside a rider at pace vr, err metres behind (+) or ahead of that place        pure */
export function nextSpeed(v, vr, err, dt, { max = 17, leaving = false } = {}) { const want = leaving ? Math.max(9, vr + 3.5) : Math.max(0, vr + Math.max(-6, Math.min(7, err * .14))), a = .75 * dt; return Math.max(0, Math.min(max, v + Math.max(-a * 1.3, Math.min(a, want - v)))); }

export class LinesideTrain {
  constructor(parent, cfg, { frameAt, heightAt, kits, index = null, dist = null, low = false, toLocal = null }) {
    this.cfg = cfg; this.kits = kits; this.index = index; this.dist = dist; this.low = low; this.v = 0; this.vr = 7; this.n = 0; this.group = new THREE.Group(); this.group.name = 'Lineside train'; parent.add(this.group); const sg = cfg.side === 'left' ? -1 : 1;
    // the line: every 6 m, its height the land's own, evened out
    const R = this.R = [], own = cfg.line && ownLine(cfg, frameAt); if (cfg.path) for (const [la, lo, y] of cfg.path) { const o = toLocal(la, lo); R.push({ x: o.x, z: o.z, h: y, y }); } else for (let m = cfg.fromM; m <= cfg.toM; m += 6) { const f = frameAt(m), l = sg * latAt(cfg, m), q = own?.[R.length], x = q ? q.x : f.x - f.fz * l, z = q ? q.z : f.z + f.fx * l; R.push({ m, x, z, h: heightAt(x, z) }); }
    const wide = 9; if (!cfg.path) R.forEach((p, i) => { let s = 0, w = 0; for (let k = -wide; k <= wide; k++) { const q = R[i + k]; if (q) { const a = 1 - Math.abs(k) / (wide + 1); s += q.h * a; w += a; } } p.y = s / w + .5; });
    this.S = [0]; for (let i = 1; i < R.length; i++) this.S.push(this.S[i - 1] + Math.hypot(R[i].x - R[i - 1].x, R[i].z - R[i - 1].z)); this.L = this.S.at(-1); this.long = cfg.cars.reduce((o, q) => o + q[1], 0);
    R.forEach((p, i) => { const a = R[Math.max(0, i - 1)], b = R[Math.min(R.length - 1, i + 1)], l = Math.hypot(b.x - a.x, b.z - a.z); p.fx = (b.x - a.x) / l; p.fz = (b.z - a.z) / l; });
    this._bed(heightAt); this._cars(); if (cfg.smoke !== false) this._smoke();      /* ([snaefell treatment] smoke: false: a tram) */ this.p = this.stand = this.along(cfg.standM ?? cfg.setOutM + 190); this.state = 'stands'; this._put();
  }
  /** metres of line up to the road's metre m */
  along(m) { const K = this.cfg.keep; if (K) { let i = 1; while (i < K.length - 1 && m > K[i][0]) i++; const [a, s] = K[i - 1], [b, e] = K[i]; return Math.max(0, Math.min(this.L - .5, s + (e - s) * Math.max(0, (m - a) / (b - a)))); } const R = this.R, k = Math.max(0, Math.min(R.length - 1.001, (m - R[0].m) / 6)), i = Math.floor(k); return this.S[i] + (this.S[i + 1] - this.S[i]) * (k - i); }
  at(s, o) { const S = this.S, R = this.R; let a = 0, b = S.length - 1; const q = Math.max(0, Math.min(this.L - .01, s)); while (b - a > 1) { const c = (a + b) >> 1; if (S[c] <= q) a = c; else b = c; } const t = (q - S[a]) / (S[b] - S[a]), A = R[a], B = R[b]; return o.set(A.x + (B.x - A.x) * t, A.y + (B.y - A.y) * t, A.z + (B.z - A.z) * t); }
  _bed(heightAt) {
    const c = this.cfg, P = [], C = [], I = [], g = (c.gaugeM || 1.2) / 2, bed = new THREE.Color(c.bed || '#8f6b50'), dark = bed.clone().multiplyScalar(.74), rail = new THREE.Color(c.rail || '#8d7a6c'), R = this.R;
    const strip = (at, col) => { const n = at(R[0]).length, o = P.length / 3; R.forEach((p, i) => { at(p, i).forEach(([l, y], k) => { P.push(p.x - p.fz * l, y, p.z + p.fx * l); const q = typeof col === 'function' ? col(k, i) : col; C.push(q.r, q.g, q.b); }); if (i) for (let k = 0; k + 1 < n; k++) { const a = o + (i - 1) * n + k, b = o + i * n + k; I.push(a, a + 1, b, b, a + 1, b + 1); } }); };
    const over = (p) => c.bridge && this.S[R.indexOf(p)] > c.bridge[0] && this.S[R.indexOf(p)] < c.bridge[1], foot = (p, l) => over(p) ? p.y - .35 : Math.min(p.y - .5, heightAt(p.x - p.fz * l, p.z + p.fx * l) - .25), side = c.slope ? new THREE.Color(c.slope) : dark, brow = c.slope ? bed.clone().lerp(side, .7) : bed, tone = [side, brow, bed.clone().multiplyScalar(1.07), brow, side];
    const w1 = c.slope ? 1.3 : 1.55, w2 = c.slope ? 2.0 : 3.1; strip((p) => [[-w2, foot(p, -w2)], [-w1, p.y - .02], [0, p.y + .02], [w1, p.y - .02], [w2, foot(p, w2)]], (k) => tone[k]); const faces = I.length;
    for (const x of [-g, g]) strip((p) => [[x - .05, p.y + .06], [x - .04, p.y + .22], [x + .04, p.y + .22], [x + .05, p.y + .06]], rail);
    const geo = (P, C, I) => { const q = new THREE.BufferGeometry(); q.setAttribute('position', P); if (C) q.setAttribute('color', C); q.setIndex(I); q.computeVertexNormals(); return q; }, pos = new THREE.Float32BufferAttribute(P, 3);
    this.mat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .92, metalness: 0 }); this.line = new THREE.Mesh(geo(pos, new THREE.Float32BufferAttribute(C, 3), I), this.mat); this.line.name = c.slope ? 'Lineside railway_cesped' : 'Lineside railway'; this.line.receiveShadow = true; this.group.add(this.line);
    const top = I.slice(0, faces); this.laid = [{ geometry: { attributes: { position: pos }, index: { array: top } } }];
    if (this.low) return; const box = new THREE.BoxGeometry(2.05, .12, .24), n = 300; this.ties = new THREE.InstancedMesh(box, new THREE.MeshStandardMaterial({ color: c.sleeper || '#5b4536', roughness: .95 }), n); this.ties.name = 'Lineside sleepers'; this.ties.frustumCulled = false; this.ties.receiveShadow = true; this.ties.count = 0; this.group.add(this.ties);
  }
  /** the sleepers near the rider */
  _lay(s) {
    if (!this.ties || Math.abs(s - (this._laid ?? -1e9)) < 36) return; this._laid = s; const m = new THREE.Matrix4(), p = new THREE.Vector3(), q = new THREE.Vector3(), T = this.ties; let k = 0;
    for (let a = Math.ceil((s - 60) / .72) * .72; k < T.instanceMatrix.count && a < s + 160; a += .72) { if (a < 0 || a > this.L - 1) continue; this.at(a, p); this.at(a + .5, q); q.sub(p).setY(0).normalize(); m.makeRotationY(Math.atan2(q.x, q.z)).setPosition(p.x, p.y + .06, p.z); T.setMatrixAt(k++, m); }
    T.count = k; T.instanceMatrix.needsUpdate = true;
  }
  _cars() {
    const mat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .62, metalness: .08 }), glow = new THREE.MeshBasicMaterial({ vertexColors: true, color: new THREE.Color().setScalar(this.cfg.glowK || 1) }), by = new Map(); this.mats = [mat, glow]; this.sets = [];
    let d = 0; for (const [asset, len] of this.cfg.cars) { const c = { asset, len, back: d + len / 2 }; d += len; (by.get(asset) || by.set(asset, []).get(asset)).push(c); }
    const add = (g, m, cars, name, shadow) => { if (!g) return null; const im = new THREE.InstancedMesh(g, m, cars.length); im.name = name; im.frustumCulled = false; im.castShadow = shadow; im.receiveShadow = shadow; this.group.add(im); return im; };
    for (const [asset, cars] of by) { const near = this.kits?.get(asset), far = this.kits?.get(`${asset}-lod1`) || near; if (!near) { console.warn(`linesideTrain: no model ${asset}`); continue; } const im = add(this.low ? far : near, mat, cars, `Train ${asset}`, true); this.sets.push({ cars, ims: [im, add(this.kits.get(`${asset}-glow`), glow, cars, `Train ${asset} glow`, false)].filter(Boolean), im, near: this.low ? far : near, far }); }
    if (this.cfg.shine && !this.low) { const w = this.cfg.shine, sg = this.cfg.side === 'left' ? 1 : -1, g = new THREE.BufferGeometry(), P = [], C = [], I = [], y = -(this.cfg.shineY ?? 2.8); for (const [i, x] of [2.6, 4.5, 9, w].entries()) for (const z of [-.5, -.42, .42, .5]) { P.push(sg * x, y, z); const k = Math.abs(z) > .45 ? 0 : [.0, 1, .42, 0][i]; C.push(1.0 * k, .50 * k, .16 * k); } for (let i = 0; i < 3; i++) for (let k = 0; k < 3; k++) { const a = i * 4 + k; I.push(a, a + 1, a + 4, a + 4, a + 1, a + 5); } g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(C, 3)); g.setIndex(I); const m = new THREE.MeshBasicMaterial({ vertexColors: true, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide }), cars = this.sets.flatMap((s) => s.cars).filter((c) => c.back > c.len); this.shine = add(g, m, cars, 'Train shine', false); this.shine.renderOrder = 4; this.shine.userData.cars = cars; this.mats.push(m); }      // (one draw: a patch of light beside every carriage)
    const rods = this.cfg.rods && this.kits?.get(this.cfg.rods[0]); if (rods) this.rods = add(rods, mat, [0], 'Train rods', false);
  }
  _smoke() {
    const n = this.low ? 26 : 64, S = 32, px = new Uint8Array(S * S * 4); for (let j = 0; j < S; j++) for (let i = 0; i < S; i++) { const x = (i + .5) / S * 2 - 1, y = (j + .5) / S * 2 - 1, r = Math.hypot(x, y), b = .12 * Math.sin(x * 7 + 1) * Math.sin(y * 6), a = ease((1 - r - b) / .75); px.set([255, 255, 255, 255 * a], (j * S + i) * 4); }
    const map = new THREE.DataTexture(px, S, S); map.minFilter = map.magFilter = THREE.LinearFilter; map.needsUpdate = true; const g = new THREE.PlaneGeometry(1, 1); this.fade = new THREE.InstancedBufferAttribute(new Float32Array(n), 1); g.setAttribute('aFade', this.fade); const c = new THREE.Color(this.cfg.smoke || '#f0e4d6');
    const mat = this.smokeMat = new THREE.MeshStandardMaterial({ map, color: c, emissive: c, emissiveMap: map, emissiveIntensity: .30, roughness: 1, transparent: true, depthWrite: false }); mat.onBeforeCompile = (sh) => { sh.vertexShader = sh.vertexShader.replace(anchor('#include <common>'), '#include <common>\nattribute float aFade; varying float vFade;').replace(anchor('#include <begin_vertex>'), '#include <begin_vertex>\nvFade = aFade;'); sh.fragmentShader = sh.fragmentShader.replace(anchor('#include <common>'), '#include <common>\nvarying float vFade;').replace(anchor('#include <alphatest_fragment>'), 'diffuseColor.a *= vFade;\n#include <alphatest_fragment>'); }; mat.customProgramCacheKey = () => 'lineside-smoke-1';
    this.puffs = Array.from({ length: n }, () => ({ t: 99, life: 1, x: 0, y: 0, z: 0, vx: 0, vy: 0, vz: 0, r: 0 })); this.smoke = new THREE.InstancedMesh(g, mat, n); this.smoke.name = 'Train smoke'; this.smoke.frustumCulled = false; this.smoke.renderOrder = 5; this.group.add(this.smoke); this.next = 0; this.due = 0;
  }
  _put() {
    const m = this._m ||= new THREE.Matrix4(), a = this._a ||= new THREE.Vector3(), b = this._b ||= new THREE.Vector3(), up = this._u ||= new THREE.Vector3(0, 1, 0);
    for (const s of this.sets) { s.cars.forEach((c, i) => { const w = c.len * .32, q = this.p - c.back; this.at(q + w, a); this.at(q - w, b); m.lookAt(b, a, up); m.setPosition((a.x + b.x) / 2, (a.y + b.y) / 2 + .1, (a.z + b.z) / 2); for (const im of s.ims) im.setMatrixAt(i, m); if (c.back < c.len) (this.engine ||= new THREE.Matrix4()).copy(m); });      // (its nose, −z, along the line; the first car is the engine)
      for (const im of s.ims) im.instanceMatrix.needsUpdate = true; }
    if (this.shine) { const Z = this._zs ||= new THREE.Matrix4(); this.shine.userData.cars.forEach((c, i) => { const w = c.len * .32, q = this.p - c.back; this.at(q + w, a); this.at(q - w, b); m.lookAt(b, a, up); m.setPosition((a.x + b.x) / 2, (a.y + b.y) / 2, (a.z + b.z) / 2); this.shine.setMatrixAt(i, m.multiply(Z.makeScale(1, 1, c.len))); }); this.shine.instanceMatrix.needsUpdate = true; }
    if (this.rods && this.engine) { const [, k, r] = this.cfg.rods, t = this.p / r; this._r ||= new THREE.Matrix4(); m.copy(this.engine).multiply(this._r.makeTranslation(0, k * Math.cos(t), -k * Math.sin(t))); this.rods.setMatrixAt(0, m); this.rods.instanceMatrix.needsUpdate = true; }
  }
  /** The rider's place on the road, and the train's own mind. dt: seconds. */
  drive(s, dt) {
    const c = this.cfg; if (Number.isFinite(s) && this._s != null && Math.abs(s - this._s) > 250) { this.state = 'stands'; this.p = this.stand; this.v = 0; this._s = null; }      // (a jump along the road: it takes its place anew)
    if (Number.isFinite(s) && dt > 0) { if (this._s != null) { const d = (s - this._s) / dt; if (Math.abs(d) < 40) this.vr += (Math.max(0, d) - this.vr) * Math.min(1, dt * .9); } this._s = s; } if (!Number.isFinite(s)) s = this._s ?? -1e9;
    if (this.state === 'stands') { if (s > c.leaveM) { this.p = this.L - 2; this.state = 'gone'; } else if (s > c.setOutM) { this.state = 'runs'; const t = this.along(s + c.leadM); if (t > this.p) this.p = t; this.v = t > this.stand ? this.vr : 0; } }
    else if (s < c.setOutM - 400) { this.state = 'stands'; this.p = this.stand; this.v = 0; }
    if (this.state === 'runs') { const leaving = s > c.leaveM, err = this.along(s + c.leadM) - this.p; if (!leaving && err > 300) this.p += err; this.v = nextSpeed(this.v, this.vr, err, dt, { max: c.maxMps || 17, leaving }); const left = this.L - 2 - this.p; if (left < 60) this.v = Math.min(this.v, Math.sqrt(Math.max(0, left) * 1.1)); this.p = Math.min(this.L - 2, this.p + this.v * dt); if (left < .5) this.state = 'gone'; }
  }
  tick(dt, camera) {
    const c = camera?.position || camera; if (!c) return; dt = Math.min(.1, dt || 0); this._w = (this._w || 0) + dt; if (!(this.n++ % 4)) { const hit = this.index?.nearest(c.x, c.z, 60); if (hit) { this.drive(this.dist[hit.i] + (hit.t || 0) * ((this.dist[hit.i + 1] ?? this.dist[hit.i]) - this.dist[hit.i]), this._w); } else this.drive(NaN, this._w); this._w = 0; } else if (this.state === 'runs') this.p = Math.min(this.L - 2, this.p + this.v * dt);
    const s = this._s ?? -1e9, near = s > this.cfg.fromM - 2000 && s < this.cfg.toM + 2000; this.group.visible = near; if (!near) return; this._lay(this.along(s)); const E = this.at(this.p, this._e ||= new THREE.Vector3()), far = E.distanceTo(c);
    for (const q of this.sets) { const g = far > 260 ? q.far : q.near; if (q.im.geometry !== g) q.im.geometry = g; } this._put(); this._puff(dt, c, far);
  }
  _puff(dt, c, far) {
    if (!this.smoke) return; const rate = this.state === 'runs' ? 5 + this.v * .55 : 2.2, S = this.smoke, m = this._m, q = this._q ||= new THREE.Quaternion(), P = this._p ||= new THREE.Vector3(), Z = this._z ||= new THREE.Vector3(), f = this._f ||= new THREE.Vector3(); this.due += dt * rate * (this.low ? .45 : 1); const at = this.cfg.chimney || [0, 4, -3];
    while (this.due > 1) { this.due -= 1; const o = this.puffs[this.next]; this.next = (this.next + 1) % this.puffs.length; P.set(...at).applyMatrix4(this.engine); f.set(0, 0, -1).transformDirection(this.engine).multiplyScalar(this.v * .45); const k = this.next * 2.399; Object.assign(o, { t: 0, life: 6 + 2 * Math.sin(k), x: P.x, y: P.y, z: P.z, vx: f.x + .35 * Math.sin(k), vy: 2.3 + .4 * Math.cos(k), vz: f.z + .35 * Math.cos(k * 1.7), r: k }); }
    let n = 0; for (const o of this.puffs) { o.t += dt; if (o.t > o.life) continue; const a = Math.exp(-o.t * .7), t = (1 - a) / .7; P.set(o.x + o.vx * t + .5 * o.t, o.y + o.vy * t + .30 * o.t, o.z + o.vz * t + .25 * o.t); const k = o.t / o.life; (this._l ||= new THREE.Matrix4()).lookAt(c, P, THREE.Object3D.DEFAULT_UP); q.setFromRotationMatrix(this._l); this._t ||= new THREE.Quaternion(); q.multiply(this._t.setFromAxisAngle(Z.set(0, 0, 1), o.r)); const w = .9 + 5.6 * Math.sqrt(k) + 1.4 * k; m.compose(P, q, f.set(w, w, w)); S.setMatrixAt(n, m); this.fade.setX(n, Math.min(1, o.t * 5) * (1 - k) ** 1.4 * .72 * Math.min(1, 900 / Math.max(1, far))); n++; }
    S.count = n; S.instanceMatrix.needsUpdate = true; this.fade.needsUpdate = true;
  }
  dispose() { this.shine?.geometry.dispose(); this.group.traverse((o) => { if (o.isInstancedMesh) o.dispose(); }); this.line.geometry.dispose(); this.mat.dispose(); this.ties?.geometry.dispose(); this.ties?.material.dispose(); for (const m of this.mats) m.dispose(); this.smoke?.geometry.dispose(); this.smokeMat?.map.dispose(); this.smokeMat?.dispose(); this.group.removeFromParent(); }
}
