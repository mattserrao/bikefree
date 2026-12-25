// Rio's own parts (25 Dec 2026): the houses, the boards, the trees, a road that is one surface only as far as the town goes, and what the route promises.
import test from 'node:test'; import assert from 'node:assert/strict'; import { readFileSync, readdirSync } from 'node:fs';
import { RIO, RIO_SHOPS, wideRio, uprightRio } from '../js/world/toolbox/city/kinds-rio.js';
const scene = (id) => JSON.parse(readFileSync(new URL(`../routes/scenes/${id}.json`, import.meta.url), 'utf8')), S = scene('rio');

test('every kind is whole, sells something, and stands behind a kind there is', () => { for (const [k, q] of Object.entries(RIO)) { assert.ok(k.startsWith('rj-') && q.minM < q.maxM && q.walls.length > 3, k); assert.ok(Math.abs(q.mix.reduce((a, [, w]) => a + w, 0) - 1) < 1e-9, k); assert.ok(RIO_SHOPS[k].every((r) => r >= 0 && r < 13), k); if (q.back) assert.ok(RIO[q.back[0]], k); } });
test('the boards: 104 wide, 96 upright, none empty', () => { for (let i = 0; i < 104; i++) assert.match(wideRio(i), /^\S+ \S/); for (let i = 0; i < 96; i++) assert.ok(uprightRio(i).length > 2); });
test('no other route asks for the houses, the boards or a road that is one only so far', () => { for (const f of readdirSync(new URL('../routes/scenes/', import.meta.url))) if (/^[a-z]+\.json$/.test(f) && f !== 'rio.json') { const q = scene(f.slice(0, -5)); assert.ok(q.road?.oneToM == null && q.cityBlocks?.boards !== 'carioca' && !JSON.stringify(q.cityBlocks?.zones || []).includes('"rj-'), f); } });
test('the ride: beach on the left, palms, bamboo, the party, gliders and fireworks; no statue', () => {
  const n = (a) => S.street.items.filter((q) => q.asset.startsWith(a)).length; assert.ok(n('rj_onda') > 300 && n('rj_barraca') > 500 && n('rj_rede') > 6 && n('rj_quiosque') > 9 && n('rj_bambu') > 40 && n('rj_trio') === 2 && n('rj_balaustrada') > 25); assert.ok(S.treeRows.filter((q) => q.species[0].startsWith('palma')).length > 60);
  assert.ok(S.life.movers.some((q) => q.kit === 'mv_hangglider')); assert.ok(S.fireworks.during[1] > 15000); assert.equal(S.road.oneToM, 10960); assert.ok(!/redentor|redeemer|cristo/i.test(JSON.stringify(S)));
});
