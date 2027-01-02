// What the Vík treatment added to the toolbox: great rock sculpted beforehand and packed small. [vik treatment, 25 Dec 2026]
import test from 'node:test'; import assert from 'node:assert/strict'; import { gunzipSync } from 'node:zlib'; import { readFileSync, readdirSync } from 'node:fs';
import { SculptedRock, thinGrid, unpackLevel } from '../js/world/toolbox/landscape/sculpted-rock.js';
import { SCENE_FIELDS } from '../js/world/toolbox/scene-schema.js';
const S = JSON.parse(readFileSync(new URL('../routes/scenes/vik.json', import.meta.url), 'utf8')), raw = new Uint8Array(gunzipSync(readFileSync(new URL(`../${S.sculptedRock.file}`, import.meta.url))));
const n = new DataView(raw.buffer, raw.byteOffset).getUint32(0, true), J = JSON.parse(new TextDecoder().decode(raw.subarray(4, 4 + n))), body = raw.subarray(4 + n);

test('every rock comes out of the file whole, in three levels, none finer than the one before', () => {
  assert.ok(J.rocks.length > 40); for (const r of J.rocks) { assert.equal(r.levels.length, 3); let was = 1e9; for (const q of r.levels) { const a = unpackLevel(q.thin ? r.levels[0] : q, body, J.scale), { pos, col } = a, index = q.thin ? thinGrid(r.levels[0].grid, q.thin) : a.index; assert.ok(index.length <= was, r.name); was = index.length; assert.equal(pos.length, col.length); let top = 0; for (const i of index) top = Math.max(top, i); assert.ok(top < pos.length / 3, r.name); for (const v of pos) assert.ok(Math.abs(v) < 660); for (const v of col) assert.ok(v >= 0 && v <= 1); } }
});
test('the nearest level shows close by, the plainest far off, one at a time', () => {
  const G = { add() {} }, R = new SculptedRock(G, S.sculptedRock, raw, { toLocal: () => ({ x: 0, z: 0 }) }), r = R.rocks[0], tris = () => r.levels.filter((m) => m.visible).map((m) => m.geometry.index.count); R.tick(0, { x: 0, z: 0 }); const a = tris(); R.tick(0, { x: 5000, z: 0 }); const b = tris(); assert.ok(a.length === 1 && b.length === 1 && a[0] > b[0]); R.dispose();
});
test('only the routes that ask have it', () => { assert.ok(SCENE_FIELDS.sculptedRock); for (const f of readdirSync(new URL('../routes/scenes/', import.meta.url)).filter((f) => /^[a-z]+\.json$/.test(f) && f !== 'apostles.json' && f !== 'atlantic.json' && f !== 'hardknott.json' && f !== 'jebeljais.json' && f !== 'olympus.json' && f !== 'lemmon.json' && f !== 'swartberg.json' && f !== 'buttevalley.json' && f !== 'dades.json' && f !== 'angliru.json' && f !== 'vik.json' && f !== 'monaco.json' && f !== 'bealach.json' && f !== 'crownrange.json' && f !== 'aoraki.json' && f !== 'sacalobra.json')) assert.ok(!readFileSync(new URL(`../routes/scenes/${f}`, import.meta.url), 'utf8').includes('"sculptedRock"'), f); });
