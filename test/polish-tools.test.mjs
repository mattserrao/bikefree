// The route polish tools (tools/polish, 17 Dec 2026): every route has its photo spots on the road, the shards share the
// routes out once each, and the plants' kinds are the packs' own.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { shardOf, plantKinds, speciesOf } from '../tools/polish/shoot.mjs';

const spots = JSON.parse(readFileSync('tools/polish/spots.json', 'utf8'));
const routes = JSON.parse(readFileSync('routes/parks/index.json', 'utf8')).filter((r) => r.scene && !r.retired && !r.id.startsWith('pittsburgh'));

test('photo spots: every route has some, in order, on its road', () => {
  for (const r of routes) {
    if (r.cuts) continue;   // (highlights: the longer lap's road has the spots)
    const s = spots[r.id]; assert.ok(s?.length >= 8, `${r.id}: run npm run polish:score`);
    const end = r.oneWay ? r.stats.turnS : r.stats.total;
    s.forEach((p, i) => { assert.ok(p.atM >= 0 && p.atM <= end, `${r.id} ${p.atM} m of ${end}`); if (i) assert.ok(p.atM > s[i - 1].atM, `${r.id}: in order`); });
  }
});
test('shards: each route once', () => {
  const ids = Object.keys(spots), all = Array.from({ length: 14 }, (_, k) => shardOf(ids, `${k + 1}/14`)).flat();
  assert.deepEqual([...all].sort(), [...ids].sort());
  assert.throws(() => shardOf(ids, '15/14'));
});
test('plant kinds come from the packs', () => {
  const K = plantKinds(); assert.equal(K.gres, 'rocks'); assert.equal(speciesOf('espruce1-lod'), 'espruce'); assert.equal(speciesOf('ash0-far'), 'ash');
});
