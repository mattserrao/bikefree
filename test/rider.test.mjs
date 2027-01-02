// Rider posture: stand on hard climbs, tuck on descents, seated otherwise (js/world/rider.js POSTURE_RULES).
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { stepPosture, postureState, POSTURE_RULES } from '../js/world/rider.js';

const ride = (st, effort, speed, seconds, dt = 0.1) => {
  for (let t = 0; t < seconds; t += dt) stepPosture(st, effort, speed, dt);
  return st.posture;
};
const FTP = 250;

test('seated on the flat and when the climb is easy', () => {
  const st = postureState();
  assert.equal(ride(st, { grade: 1, power: 200, ftp: FTP }, 9, 5), 'seated');
  assert.equal(ride(st, { grade: 8, power: 180, ftp: FTP }, 4, 5), 'seated');   // steep but only 72 % FTP
});

test('stands on a hard steep climb, then sits again when it eases', () => {
  const st = postureState();
  assert.equal(ride(st, { grade: 8, power: 240, ftp: FTP }, 4, 3), 'standing');
  assert.equal(ride(st, { grade: 6, power: 200, ftp: FTP }, 4, 3), 'standing');   // hysteresis: still 6 %, 80 % FTP
  assert.equal(ride(st, { grade: 4, power: 200, ftp: FTP }, 5, 3), 'seated');
});

test('stands in bouts on a long climb', () => {
  const st = postureState();
  const hard = { grade: 10, power: 260, ftp: FTP };
  ride(st, hard, 3.5, 2);
  assert.equal(st.posture, 'standing');
  ride(st, hard, 3.5, POSTURE_RULES.stand.maxS);
  assert.equal(st.posture, 'seated');
  assert.equal(ride(st, hard, 3.5, POSTURE_RULES.stand.restS + 1), 'standing');
});

test('tucks on a descent when coasting or soft-pedalling, not when pushing', () => {
  const st = postureState();
  assert.equal(ride(st, { grade: -6, power: 0, ftp: FTP, cadence: 0 }, 14, 3), 'tuck');
  assert.equal(ride(st, { grade: -3, power: 60, ftp: FTP, cadence: 70 }, 12, 3), 'tuck');   // hysteresis
  assert.equal(ride(st, { grade: -6, power: 220, ftp: FTP, cadence: 95 }, 15, 3), 'seated');
  const slow = postureState();
  assert.equal(ride(slow, { grade: -6, power: 0, ftp: FTP, cadence: 0 }, 3, 3), 'seated');   // too slow to bother
});

test('no flicker: a posture holds for the dwell time', () => {
  const st = postureState();
  ride(st, { grade: 8, power: 260, ftp: FTP }, 4, 3);
  stepPosture(st, { grade: 0, power: 150, ftp: FTP }, 6, 0.1);
  assert.equal(st.posture, 'seated');
  stepPosture(st, { grade: 8, power: 260, ftp: FTP }, 4, 0.1);
  assert.equal(st.posture, 'seated', 'must not stand up again straight away');
});

test('stopped or no effort data: seated; a forced posture wins', () => {
  const st = postureState();
  assert.equal(ride(st, { grade: 10, power: 300, ftp: FTP }, 0, 3), 'seated');
  assert.equal(ride(st, null, 8, 3), 'seated');
  st.forced = 'tuck';
  assert.equal(ride(st, null, 0, 0.2), 'tuck');
});

test('model: one skinned mesh, ~60k triangles, every vertex fully weighted to known bones', () => {
  const m = JSON.parse(readFileSync(new URL('../models/rider.json', import.meta.url)));
  assert.equal(m.format, 'bikefree-model-2');
  assert.ok(m.mesh.tris > 50000 && m.mesh.tris < 70000, `${m.mesh.tris} triangles`);
  const skin = Buffer.from(m.mesh.skin, 'base64'), w = Buffer.from(m.mesh.weights, 'base64');
  assert.equal(skin.length, m.mesh.verts * 4);
  for (let v = 0; v < m.mesh.verts; v++) {
    let sum = 0;
    for (let k = 0; k < 4; k++) { sum += w[v * 4 + k]; assert.ok(skin[v * 4 + k] < m.rig.bones.length); }
    assert.equal(sum, 255, `vertex ${v} weights`);
  }
  for (const f of Object.values(m.atlas).filter((x) => typeof x === 'string')) {
    assert.ok(readFileSync(new URL(`../models/${f}`, import.meta.url)).length > 1000, f);
  }
});

test('[1.3.0] the bike\'s variants: a file each (models/bike), on the rider\'s bones, each part known, the TT cockpit\'s grips', async () => {
  const { BIKE_VARIANT_NAMES, PART_IDS } = await import('../js/world/rider.js');
  const m = JSON.parse(readFileSync(new URL('../models/rider.json', import.meta.url)));
  for (const p of ['Frame', 'fittings', 'cockpit', 'tape', 'wheelR', 'wallR', 'wheelF', 'wallF']) assert.ok(m.parts[p] > 0 && PART_IDS[p] != null, p);
  for (const name of BIKE_VARIANT_NAMES) {
    const v = JSON.parse(readFileSync(new URL(`../models/bike/${name}.json`, import.meta.url)));
    assert.equal(v.format, 'bikefree-bike-variant-1'); assert.equal(v.name, name);
    for (const p of Object.keys(v.parts)) assert.ok(PART_IDS[p] != null && v.replaces.includes(p), `${name}: ${p}`);
    assert.ok(v.mesh.tris > 3000 && v.mesh.tris < 20000, `${name}: ${v.mesh.tris}`);
    const skin = Buffer.from(v.mesh.skin, 'base64');
    for (let i = 0; i < skin.length; i++) assert.ok(skin[i] < m.rig.bones.length);
  }
  const tt = JSON.parse(readFileSync(new URL('../models/bike/frame-tt.json', import.meta.url)));
  assert.ok(tt.rig.tt && tt.rig.grip.R.length === 3 && tt.rig.horn.L.length === 3);
  assert.ok(tt.rig.grip.R[2] > m.rig.joints.GR[2], 'the extensions reach further forward than the hoods');
});

test('[1.26.1] the visor begins at the helmet shell\'s front rim: none of it over the shell, no gap under it', () => {
  const m = JSON.parse(readFileSync(new URL('../models/rider.json', import.meta.url))), M = m.mesh;
  const buf = (k) => { const b = Buffer.from(M[k], 'base64'); return b.buffer.slice(b.byteOffset, b.byteOffset + b.length); };
  const pos = new Int16Array(buf('pos')), shade = new Uint8Array(buf('shade')), idx = M.idx32 ? new Uint32Array(buf('idx')) : new Uint16Array(buf('idx'));
  const lens = [], shell = [];      // ([riders and fans, 1 Jan 2027] the visor is a part of its own: the glasses can come off)
  for (const part of ['helmet', 'visor']) { let t = 0; for (const [n, c] of Object.entries(m.parts)) { if (n === part) break; t += c; }
    for (let i = t * 3; i < (t + m.parts[part]) * 3; i++) {
      const v = idx[i], g = shade[v * 2 + 1] / 255, p = [0, 1, 2].map((a) => pos[v * 3 + a] / 4000);
      if (g >= .97) lens.push(p); else if (g > .7 && g < .8) shell.push(p);
    } }
  const mid = (l) => l.filter((p) => Math.abs(p[0]) < .02), front = mid(shell).filter((p) => p[2] > .5);
  const rim = Math.min(...front.map((p) => p[1])), top = Math.max(...mid(lens).map((p) => p[1]));
  assert.ok(lens.length > 500 && front.length > 5);
  assert.ok(top <= rim + .001, `the lens's top ${top} m, the shell's rim ${rim} m`);
  assert.ok(rim - top < .005, 'and right up to it');
  assert.ok(Math.max(...lens.map((p) => p[2])) <= Math.max(...shell.map((p) => p[2])) + .002, 'not standing off in front of the shell');
});

test('[1.26.1] the jersey\'s seams are cut lines: few short zigzags where the sleeve meets the body', () => {
  const m = JSON.parse(readFileSync(new URL('../models/rider.json', import.meta.url))), M = m.mesh;
  const buf = (k) => { const b = Buffer.from(M[k], 'base64'); return b.buffer.slice(b.byteOffset, b.byteOffset + b.length); };
  const pos = new Int16Array(buf('pos')), uv = new Uint16Array(buf('uv')), idx = M.idx32 ? new Uint32Array(buf('idx')) : new Uint16Array(buf('idx'));
  let t = 0;
  for (const [n, c] of Object.entries(m.parts)) { if (n === 'trunk') break; t += c; }
  // a triangle's panel by its place in the atlas: the torso's tile is the wide one; an edge between two panels is a seam
  const key = (v) => `${pos[v * 3]},${pos[v * 3 + 1]},${pos[v * 3 + 2]}`, edges = new Map();
  for (let f = t; f < t + m.parts.trunk; f++) {
    const v = [idx[f * 3], idx[f * 3 + 1], idx[f * 3 + 2]];
    for (let k = 0; k < 3; k++) {
      const a = v[k], b = v[(k + 1) % 3], ka = key(a), kb = key(b), e = ka < kb ? `${ka}|${kb}` : `${kb}|${ka}`;
      const u = ka < kb ? [a, b] : [b, a], at = u.map((x) => [uv[x * 2] / 65535, uv[x * 2 + 1] / 65535]);
      if (edges.has(e)) edges.get(e).push(at); else edges.set(e, [at]);
    }
  }
  const seam = new Map();   // a seam's points → their neighbours along it
  for (const [e, l] of edges) {
    if (l.length !== 2 || Math.hypot(l[0][0][0] - l[1][0][0], l[0][0][1] - l[1][0][1]) < .05) continue;
    const [a, b] = e.split('|'); for (const [x, y] of [[a, b], [b, a]]) { if (!seam.has(x)) seam.set(x, []); seam.get(x).push(y); }
  }
  let sharp = 0, n = 0;
  for (const [p, nb] of seam) {
    if (nb.length !== 2 || Number(p.split(',')[1]) < 1.12 * 4000) continue;   // (the collar and the armholes: at the elbow skin meets skin)
    const P = p.split(',').map(Number), [A, B] = nb.map((q) => q.split(',').map((x, i) => x - P[i]));
    const cos = (A[0] * B[0] + A[1] * B[1] + A[2] * B[2]) / (Math.hypot(...A) * Math.hypot(...B) || 1);
    n++; if (cos > -.5) sharp++;   // (a turn of over 60°)
  }
  assert.ok(n > 80, `${n} seam points`);
  assert.ok(sharp / n < .08, `${sharp} of ${n} seam points turn sharply`);
});

test('[1.26.1] the shoes are a pair: the same size, mirrored, the ankle the same way over each pedal', () => {
  const m = JSON.parse(readFileSync(new URL('../models/rider.json', import.meta.url))), M = m.mesh, J = m.rig.joints;
  const buf = (k) => { const b = Buffer.from(M[k], 'base64'); return b.buffer.slice(b.byteOffset, b.byteOffset + b.length); };
  const pos = new Int16Array(buf('pos')), idx = M.idx32 ? new Uint32Array(buf('idx')) : new Uint16Array(buf('idx'));
  const far = {};
  let t = 0;
  for (const [n, c] of Object.entries(m.parts)) {
    if (/^foot/.test(n)) {
      const a = J[`ANKLE${n.at(-1)}`]; let r = 0, w = 0;
      for (let i = t * 3; i < (t + c) * 3; i++) { const p = [0, 1, 2].map((k) => pos[idx[i] * 3 + k] / 4000 - a[k]); r = Math.max(r, Math.hypot(p[1], p[2])); w = Math.max(w, Math.abs(p[0])); }
      far[n] = [r, w, c];
    }
    t += c;
  }
  for (const k of [0, 1, 2]) assert.ok(Math.abs(far.footR[k] - far.footL[k]) < .002, `${far.footR} / ${far.footL}`);
  const d = ['R', 'L'].map((s) => Math.hypot(...J[`ANKLE${s}`].map((x, k) => x - J[`PEDAL${s}`][k])));
  assert.ok(Math.abs(d[0] - d[1]) < 1e-3);
});

// [riders and fans, 1 Jan 2027] the field's far riders: the rider's own model, light (js/world/rider-far.js)
test('the far riders: two light index lists over the model\'s own corners, numbered anew; a corner moved by its bones as the GPU moves it', async () => {
  const { farCorners, skinned, FAR_FRAMES } = await import('../js/world/rider-far.js');
  const far = JSON.parse(readFileSync(new URL('../models/rider-far.json', import.meta.url), 'utf8')), model = JSON.parse(readFileSync(new URL('../models/rider.json', import.meta.url), 'utf8'));
  assert.equal(far.format, 'bikefree-rider-far-1'); assert.equal(far.verts, model.mesh.verts, 'made from this rider.json: node tools/build_rider_lod.mjs');
  assert.ok(far.hiTris > 2600 && far.hiTris < 3300, `${far.hiTris}`); assert.ok(far.loTris > 800 && far.loTris < 1200, `${far.loTris}`); assert.ok(FAR_FRAMES >= 12);
  const C = farCorners(far); assert.equal(C.hi.length, far.hiTris * 3); assert.equal(C.lo.length, far.loTris * 3); assert.ok(C.used.length < 4096 && C.used.every((v) => v < far.verts)); assert.equal(new Set(C.used).size, C.used.length);
  assert.ok(C.hi.every((v) => v < C.used.length) && C.lo.every((v) => v < C.used.length));
  // one corner, half on a bone that stays and half on one moved 2 m up: it goes 1 m up, its normal unchanged
  const I = [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1], up = [...I]; up[13] = 2; const P = new Float32Array(4), N = new Float32Array(4);
  skinned(new Float32Array([.5, 1, 0]), new Float32Array([0, 0, 1]), new Uint16Array([0, 1, 0, 0]), new Float32Array([.5, .5, 0, 0]), new Float32Array([...I, ...up]), new Uint32Array([0]), P, N, 0);
  assert.deepEqual([...P].map((v) => +v.toFixed(5)), [.5, 2, 0, 1]); assert.deepEqual([...N].map((v) => +v.toFixed(5)), [0, 0, 1, 0]);
});
