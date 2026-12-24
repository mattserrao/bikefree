// [pittsburgh, 24 Dec 2026] The Christmas lap and the free-ride map before it are gone (Pittsburgh: Oakland and its Highlights stay); who earned something keeps it, and what the lap brought to the toolbox still works.
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, existsSync } from 'node:fs';
const read = (p) => JSON.parse(readFileSync(new URL(`../${p}`, import.meta.url), 'utf8')), S = read('routes/scenes/pghoakland.json');

test('two Pittsburgh routes are left; what the old ones gave stays with who earned it', async () => {
  assert.deepEqual(read('routes/parks/index.json').filter((r) => /^pgh/.test(r.id) && !r.retired).map((r) => r.id).sort(), ['pghhighlights', 'pghoakland']); assert.ok(!existsSync(new URL('../routes/scenes/pghchristmas.json', import.meta.url)));
  const A = read('routes/cities/pghoakland-achievements.json'); for (const id of ['pgh-three-rivers', 'pghchristmas-stage', 'pghchristmas-bridges']) assert.ok(A.retired.some((a) => a.id === id), id);
  const { TOURS } = await import('../js/race/tours.js'), live = new Set(read('routes/parks/index.json').filter((r) => !r.retired).map((r) => `builtin-park-${r.id}`)); for (const t of TOURS) for (const s of t.stages) if (/^builtin-park-/.test(s.item)) assert.ok(live.has(s.item), `${t.id}: ${s.item}`);
});
test('what moves keeps to its line: a train goes round, an incline’s cars pass each other, a sledge is gone at the bottom and starts again', async () => {
  const { track, placeAt } = await import('../js/world/toolbox/city/street-movers.js'), T = track([{ x: 0, y: 0, z: 0 }, { x: 30, y: 0, z: 40 }, { x: 30, y: 10, z: 140 }]); assert.equal(T.length, 150); assert.equal(T.at(50).x, 30); assert.equal(T.at(100).y, 5);
  const sh = { kind: 'shuttle', speed: 3, waitS: 10 }; assert.equal(placeAt(sh, 0, 150).s, 0); assert.equal(placeAt(sh, 55, 150).s, 150); assert.equal(placeAt(sh, 115, 150).s, 0); assert.ok(Math.abs(placeAt(sh, 25, 150).s - 75) < 1e-9);
  const sl = { kind: 'sled', speed: 5, waitS: 5 }; assert.ok(placeAt(sl, 3, 30).on && !placeAt(sl, 9, 30).on && placeAt(sl, 12, 30).on); assert.ok(!placeAt({ kind: 'line', speed: 10, restM: 50 }, 16, 150).on);
  
});
