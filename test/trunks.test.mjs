// Trunks v2 (vegetation/trunks.js; owner, 20 Dec 2026: better trunks and limbs, region by region, in the toolbox and
// not on the active routes). With the switch off every kit must be the kit it was: the fixture holds the digest of every
// tree kind's geometry as it stood before trunks v2 (regenerate it only for an intended change to the trees:
// UPDATE_TRUNK_DIGEST=1 node --test test/trunks.test.mjs). With it on: the new bark kinds and character trees appear,
// trunks run into the ground, and the cost stays held (mid tier unchanged, near tier within its margin).
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { readFileSync, writeFileSync } from 'node:fs';
import { makeUpstateTrees } from '../js/world/toolbox/vegetation/upstate-trees.js';
import { makeEndlessTrees } from '../js/world/toolbox/vegetation/endless-trees.js';
import { withTrunks, trunksV2, stemGeometry, trunkGeometry, limbPiece } from '../js/world/toolbox/vegetation/trunks.js';
import { TRUNK_GROWN, TRUNK_CONIFERS } from '../js/world/toolbox/vegetation/trunk-species.js';
import * as THREE from '../vendor/three.js';

const FIX = new URL('./fixtures/trunks-off-digest.json', import.meta.url);
const ALL = { desert: true, andes: true, italia: true, japan: true, aotearoa: true, norge: true, kaap: true, southern: true, maghreb: true, cordillera: true, austral: true, centralpark: true, park: true, oldGrowth: true, bushes: true };
const geos = (t) => (t?.isBufferGeometry ? [t] : [t?.wood, t?.leaves]).filter(Boolean);
const tris = (g) => (g.index ? g.index.count : g.attributes.position.count) / 3;
function digest(kit) {
  const h = createHash('sha1');
  for (const [n, s] of Object.entries(kit.species).sort()) { h.update(n); for (const v of s.variants) for (const t of v) for (const g of geos(t)) for (const k of ['position', 'color', 'aTree']) { const a = g.attributes[k]; if (a) h.update(Buffer.from(a.array.buffer, a.array.byteOffset, a.array.byteLength)); } }
  return h.digest('hex');
}
const kits = (o = {}) => ({ upstate: makeUpstateTrees({ ...ALL, ...o }), fine: makeUpstateTrees({ ...ALL, fine: true, ...o }), endless: makeEndlessTrees({ ...o }) });

const PACKS = ['alps', 'andes', 'aotearoa', 'austral', 'cordillera', 'france', 'italia', 'japan', 'kaap', 'maghreb', 'norge', 'northeast', 'northern-rockies', 'parkland', 'southern'];
async function packDigest() {
  const h = createHash('sha1'), walk = (v, d = 0) => { if (!v || d > 4) return; if (v.isBufferGeometry) { for (const k of ['position', 'color', 'aTree']) { const a = v.attributes[k]; if (a) h.update(Buffer.from(a.array.buffer, a.array.byteOffset, a.array.byteLength)); } return; } if (Array.isArray(v)) v.forEach((x) => walk(x, d + 1)); else if (typeof v === 'object' && !v.isMaterial && !v.isTexture) for (const k of Object.keys(v)) walk(v[k], d + 1); };
  for (const f of PACKS) { const m = await import(`../js/world/toolbox/packs/${f}.js`); const fn = Object.entries(m).find(([k]) => /^make.*Pack$/.test(k))[1]; h.update(f); walk(fn({ smooth: true })); }
  return h.digest('hex');
}

test('switch off: every tree kit and regional pack is byte-for-byte what it was before trunks v2', async () => {
  const now = Object.fromEntries(Object.entries(kits()).map(([k, kit]) => [k, digest(kit)]));
  now.packs = await packDigest();
  if (process.env.UPDATE_TRUNK_DIGEST) writeFileSync(FIX, JSON.stringify(now, null, 2) + '\n');
  assert.deepEqual(now, JSON.parse(readFileSync(FIX, 'utf8')));
  // and the off helpers are the old primitives
  const c = trunkGeometry(.1, .3, 5, 6); assert.equal(c.type, 'CylinderGeometry');
  assert.equal(limbPiece(new THREE.Vector3(0, -.2, 0), new THREE.Vector3(0, 4, 0), .3, .2, 6, { style: 'palm' }).geometry.type, 'CylinderGeometry');
});

test('the switch is scoped to its build and restores what was', () => {
  assert.equal(trunksV2(), false);
  withTrunks('v2', () => { assert.equal(trunksV2(), true); withTrunks('off', () => assert.equal(trunksV2(), false)); assert.equal(trunksV2(), true); });
  assert.equal(trunksV2(), false);
  assert.throws(() => withTrunks('v2', () => { throw new Error('x'); }));
  assert.equal(trunksV2(), false);
});

test('the character trees exist only when asked for, and always on v2 trunks', () => {
  const names = [...Object.keys(TRUNK_GROWN), ...Object.keys(TRUNK_CONIFERS)];
  const off = makeUpstateTrees({});
  for (const n of names) assert.ok(!off.species[n], `${n} not built by default`);
  const named = makeUpstateTrees({ only: new Set(names) });
  for (const n of names) {
    assert.ok(named.species[n], `${n} built when named`);
    const w = named.species[n].variants[0][0].wood, k = w.attributes.aTree, ys = w.attributes.position;
    let minY = Infinity; for (let i = 0; i < ys.count; i++) minY = Math.min(minY, ys.getY(i));
    assert.ok(minY < -.2, `${n}: its trunk runs into the ground (${minY.toFixed(2)})`);
    assert.ok(k, `${n}: surface kinds`);
  }
  const on = makeUpstateTrees({ trunks: 'v2' });
  for (const n of names) assert.ok(on.species[n], `${n} built with the switch on`);
});

test('switch on: new bark kinds, sunk trunks, and the cost held', () => {
  const off = makeEndlessTrees({}), on = makeEndlessTrees({ trunks: 'v2' }), offU = makeUpstateTrees(ALL), onU = makeUpstateTrees({ ...ALL, trunks: 'v2' });
  const kinds = new Set();
  for (const kit of [on, onU]) for (const s of Object.values(kit.species)) for (const g of geos(s.variants[0][0])) { const a = g.attributes.aTree; if (a) for (let i = 0; i < a.count; i += 30) kinds.add(Math.round(a.getX(i))); }
  for (const k of [9, 10, 11, 12]) assert.ok(kinds.has(k), `bark kind ${k} in use`);
  let n0 = [0, 0], n1 = [0, 0];
  for (const [A, B] of [[off, on], [offU, onU]]) for (const [name, s] of Object.entries(A.species)) {
    const t = B.species[name]; if (!t) continue;
    const a0 = s.variants.reduce((x, v) => x + geos(v[0]).reduce((y, g) => y + tris(g), 0), 0), b0 = t.variants.reduce((x, v) => x + geos(v[0]).reduce((y, g) => y + tris(g), 0), 0);
    const a1 = s.variants.reduce((x, v) => x + geos(v[1]).reduce((y, g) => y + tris(g), 0), 0), b1 = t.variants.reduce((x, v) => x + geos(v[1]).reduce((y, g) => y + tris(g), 0), 0);
    assert.ok(b1 <= a1 * 1.12 + 24, `${name}: mid tier held (${a1} → ${b1})`);
    assert.ok(b0 <= a0 * 1.6 + 60, `${name}: near tier within its margin (${a0} → ${b0})`);
    n0[0] += a0; n0[1] += b0; n1[0] += a1; n1[1] += b1;
  }
  assert.ok(n1[1] / n1[0] < 1.01, `mid tier overall ${(n1[1] / n1[0]).toFixed(3)}`);
  assert.ok(n0[1] / n0[0] < 1.08, `near tier overall ${(n0[1] / n0[0]).toFixed(3)}`);
  // a grounded stem: sunk, flared at the foot, round where something continues it
  const g = withTrunks('v2', () => stemGeometry(new THREE.Vector3(), new THREE.Vector3(0, 6, 0), .4, .25, 10, { style: 'oak', overlap: true }));
  const P = g.attributes.position; let minY = 0, rFoot = 0, rTop = [];
  for (let i = 0; i < P.count; i++) { const y = P.getY(i), r = Math.hypot(P.getX(i), P.getZ(i)); minY = Math.min(minY, y); if (Math.abs(y) < .01) rFoot = Math.max(rFoot, r); if (Math.abs(y - 6) < .01) rTop.push(r); }
  assert.ok(minY < -.3 && rFoot > .55, `sunk ${minY.toFixed(2)}, flared ${rFoot.toFixed(2)}`);
  assert.ok(rTop.length && rTop.every((r) => Math.abs(r - .25) < .01), 'round at the top');
});
