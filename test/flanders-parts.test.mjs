// [flanders treatment, 24 Dec 2026] the fields, the sunken lanes, the fans' smoke, and that no other route takes them unasked
import test from 'node:test'; import assert from 'node:assert/strict'; import { readFileSync, readdirSync } from 'node:fs'; import * as THREE from '../vendor/three.js';
import { bandsOf, parcelAt, readField, CROPS } from '../js/engine/land-fields.js'; import { sunkLanes } from '../js/world/toolbox/landscape/sunk-lane.js'; import { FanSmoke } from '../js/world/toolbox/effects/fan-smoke.js'; import { ENGINE_ROUTES } from '../js/engine/routes.js';
const scene = (id) => JSON.parse(readFileSync(new URL(`../routes/scenes/${id}.json`, import.meta.url))), plot = (i, j) => { const s = Math.sin(i * 12.9898 + j * 78.233) * 43758.5453; return s - Math.floor(s); };

test('fields: every crop turns up, the same every time, and an edge is never further than half a field', () => {
  assert.deepEqual(bandsOf([.5, .25, .25]), [.5, .75, 1]); const f = { turn: 31, long: 220, wide: 120 }, seen = new Set();
  for (let x = -1500; x < 1500; x += 37) for (let z = -1500; z < 1500; z += 41) { const q = parcelAt(x, z, f, plot); seen.add(CROPS[q.crop]); assert.ok(q.ed >= 0 && q.ed <= 60.01); assert.deepEqual(parcelAt(x, z, f, plot), q); } assert.equal(seen.size, CROPS.length);
});
test('fields: nothing sown in a wood, a village, on a steep slope or at the road\'s edge', () => {
  const at = (o) => readField({ x: 10, z: 10, built: 0, wood: 0, sl: 0, road: 40, wet: 0, turf: 1, wild: 1, crop: 0, ...o }, {}, () => .5), base = at({}); assert.ok(base.fe > .99); for (const o of [{ built: 1 }, { wood: .5 }, { sl: .6 }, { road: 4 }, { hard: 1 }]) assert.equal(at(o).fk, 0);
});
test('sunken lanes: banks beside the road, the road itself and the land beyond left alone, no step where they begin', () => {
  assert.equal(sunkLanes([]), null); const L = sunkLanes([{ fromM: 100, toM: 400, leftM: 4, rightM: 0, startM: 4.6, slope: .8, wave: 0 }]); assert.equal(L(250, -1, 3, 50, 50), 50); assert.ok(L(250, -1, 11, 50, 50) > 53); assert.equal(L(250, 1, 11, 50, 50), 50); assert.equal(L(250, -1, 60, 50, 50), 50); assert.equal(L(90, -1, 11, 50, 50), 50); assert.ok(L(104, -1, 11, 50, 50) < 50.4); assert.equal(L(250, -1, 11, 50, 90), 90);
});
test('fans\' smoke: one draw, only near it, none on Light', () => {
  const at = { frameAt: (s) => ({ x: s, y: 0, z: 0, fx: 1, fz: 0 }), heightAt: () => 5 }, P = new THREE.Group(), F = new FanSmoke(P, [{ atM: 100, right: 7, color: '#f0c419' }], at); F.tick(.1, { position: new THREE.Vector3(0, 0, 0) }); assert.equal(F.mesh.visible, true); F.tick(.1, { position: new THREE.Vector3(2000, 0, 0) }); assert.equal(F.mesh.visible, false); F.dispose(); assert.equal(P.children.length, 0);
  assert.equal(new FanSmoke(new THREE.Group(), [{ atM: 100 }], { ...at, low: true }).mesh, undefined);
});
test('no other route takes them unasked', () => {
  for (const f of readdirSync(new URL('../routes/scenes/', import.meta.url)).filter((f) => f.endsWith('.json') && !/^(philadelphia|chicago|merzouga|jebeljais|rastro|alpedhuez|angliru|dades|swartberg|tourmalet|flanders|roubaix|wuling|haleakala|kotor|madrid|kigali|marrakech|santorini|masca|teide|sacalobra)/.test(f))) { let S; try { S = scene(f.slice(0, -5)); } catch { continue; } assert.ok(!S.sunkLanes && (!S.fanSmoke || f === 'stelvio.json' || f === 'trollstigen.json') && !S.raceDay?.bankM, f); } for (const [id, r] of Object.entries(ENGINE_ROUTES)) if (!/^alpedhuez|^dades|^flanders|^roubaix|^skaneateles|^eriecanal|^siena|^shimanami|^cairo/.test(id)) assert.ok(!r.ground?.fields && !r.under?.more?.includes?.('fieldcrops'), id);
});
