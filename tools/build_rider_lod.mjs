#!/usr/bin/env node
// [mobile quality, 21 Dec 2026] The rider model's light version, for the race field on phones and on Light: a second index
// list over the model's own corners (models/rider.json), so it costs no extra vertex memory and wears every kit. Each part
// (trunk, helmet, wheel …) is reduced on its own, to its own share. Writes models/rider-lod.json.
//   npm install --no-save meshoptimizer && node tools/build_rider_lod.mjs
import { readFileSync, writeFileSync } from 'node:fs';
import { MeshoptSimplifier as S } from 'meshoptimizer';
const url = (f) => new URL(`../models/${f}`, import.meta.url);
const d = JSON.parse(readFileSync(url('rider.json'))), m = d.mesh;
const buf = (s) => { const b = Buffer.from(s, 'base64'); return b.buffer.slice(b.byteOffset, b.byteOffset + b.length); };
const pos = Float32Array.from(new Int16Array(buf(m.pos)), (v) => v / 4000), nrm = Float32Array.from(new Int8Array(buf(m.nrm)), (v) => v / 127);
const uv = Float32Array.from(new Uint16Array(buf(m.uv)), (v) => v / 65535), idx = Uint32Array.from(m.idx32 ? new Uint32Array(buf(m.idx)) : new Uint16Array(buf(m.idx)));
const n = pos.length / 3, attr = new Float32Array(n * 5);
for (let i = 0; i < n; i++) { attr.set(nrm.subarray(i * 3, i * 3 + 3), i * 5); attr.set(uv.subarray(i * 2, i * 2 + 2), i * 5 + 3); }
// the share of its triangles each part keeps: what the chase camera sees of a rider ahead (back, legs, helmet) the most
const KEEP = { trunk: .2, legR: .3, legL: .3, helmet: .24, head: .18, wheelR: .22, wheelF: .22, wallR: .3, wallF: .3, crank: .16, Frame: .22, fittings: .16, cockpit: .22, tape: .2, handR: .24, handL: .24, footR: .22, footL: .22 };
await S.ready;
const out = [], parts = {}; let t = 0;
for (const [name, tris] of Object.entries(d.parts)) {
  const part = idx.slice(t * 3, (t + tris) * 3); t += tris;
  const want = Math.round(tris * (KEEP[name] ?? .25)) * 3;
  const [r, err] = S.simplifyWithAttributes(part, pos, 3, attr, 5, [.35, .35, .35, .6, .6], null, want, .08, ['Permissive', 'Prune']);
  parts[name] = r.length / 3; for (const v of r) out.push(v);
  console.log(name.padEnd(9), String(tris).padStart(6), '→', String(r.length / 3).padStart(5), `(error ${(err * 100).toFixed(2)} %)`);
}
if (n > 65535) throw new Error('needs a 32-bit index');
writeFileSync(url('rider-lod.json'), JSON.stringify({ format: 'bikefree-rider-lod-1', verts: n, tris: out.length / 3, parts, idx: Buffer.from(new Uint16Array(out).buffer).toString('base64') }));
console.log(`total ${m.tris} → ${out.length / 3} triangles`);
