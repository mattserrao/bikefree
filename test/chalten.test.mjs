// Fitz Roy's own parts: the first light on the summits, the herd that runs along, the wall of granite. [chalten treatment, 24 Dec 2026]
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, readdirSync } from 'node:fs';
import { summitAt } from '../js/engine/summit-light.js';
import { herdAt } from '../js/world/toolbox/life/herd-run.js';
import { SCENE_FIELDS } from '../js/world/toolbox/scene-schema.js';

const read = (p) => readFileSync(new URL(`../${p}`, import.meta.url), 'utf8'), S = JSON.parse(read('routes/scenes/chalten.json'));

test('the light comes down the wall and is gone once the sun is up', () => {
  const k = S.summitLight.keys; let h = 1e9; for (let s = 0; s <= 6800; s += 200) { const [y] = summitAt(k, s); assert.ok(y <= h, `${s}`); h = y; } assert.ok(summitAt(k, 0)[1] > 3); assert.equal(summitAt(k, 9000)[1], 0); assert.ok(k.every((q) => q[1] > 450), 'the road itself is never red');
});

test('the herd stands until the rider comes, keeps ahead of him, and turns away', () => {
  const c = S.herdRun[0]; assert.deepEqual(herdAt(c, c.fromM - 300), { m: c.fromM, lat: c.lat, run: 0 }); let m = 0; for (let s = c.fromM - 60; s < c.toM; s += 5) { const q = herdAt(c, s); assert.ok(q.m >= m && q.m >= s - 1, `${s}`); assert.ok(q.lat >= 12); m = q.m; } assert.ok(herdAt(c, c.toM + 200).lat > 60);
});

test('both are off unless a scene asks', () => {
  for (const f of ['summitLight', 'herdRun']) { assert.ok(SCENE_FIELDS[f], f); for (const n of readdirSync(new URL('../routes/scenes/', import.meta.url)).filter((n) => n.endsWith('.json') && n !== 'chalten.json' && n !== 'songkul.json' && !(f === 'summitLight' && (n === 'monaco.json' || n === 'olympus.json' ||n === 'buttevalley.json' || n === 'furka.json' || n === 'aoraki.json' || n === 'trecime.json' || n === 'stelvio.json' || n === 'meteora.json' || n === 'fuji.json')) && !(f === 'herdRun' && (n === 'atlantic.json' || n === 'alpedhuez.json' || n === 'lemmon.json' || n === 'bealach.json' || n === 'angliru.json' || n === 'giants.json' || n === 'dynjandi.json' || n === 'hardknott.json' || n === 'hellsgate.json' || n === 'jokulsarlon.json' || n === 'vik.json')))) assert.ok(!read(`routes/scenes/${n}`).includes(`"${f}"`), n); }
});

test('one wall, the old mountain gone, within its weight', () => {
  const A = JSON.parse(read('models/chalten/chalten.json')).assets; assert.equal(S.place.filter((p) => p.asset === 'ch_muro').length, 1); assert.ok(!S.place.some((p) => p.asset === 'pt_macizofitz' || p.asset === 'pt_camper')); assert.ok(A.ch_muro.triangles > 15000 && A.ch_muro.triangles < 36000);
});
