// [haleakala treatment, 24 Dec 2026] The route's new parts: painted land (land-paint.js), the river of cloud (cloud-fall.js), the rider's shadow in its ring (glory.js); off on every other route.
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, readdirSync } from 'node:fs';
import { landPaint, paintAt, fill, paintSlopes } from '../js/world/toolbox/materials/land-paint.js';
import { paintGround, barePaint } from '../js/engine/land-paint.js';
import { CloudFall, pathOf } from '../js/engine/cloud-fall.js';
import { Glory, gloryAt } from '../js/engine/glory.js';
import { SCENE_FIELDS } from '../js/world/toolbox/scene-schema.js';
import { SUN } from '../js/engine/lit.js';

const read = (id) => JSON.parse(readFileSync(new URL(`../routes/scenes/${id}.json`, import.meta.url), 'utf8')), S = read('haleakala'), local = (la, lo) => ({ x: (lo + 156.24) * 104000, z: -(la - 20.739) * 111320 });

test('painted land: the picture\'s lower half says how much of it lies where, nothing before it has come', async () => {
  const P = landPaint({ file: 'x.webp', box: [1, 0, 0, 1] }, (la, lo) => ({ x: lo * 100, z: (1 - la) * 100 }), () => null); await P.ready; assert.equal(paintAt(P, 10, 10), 0); assert.equal(paintAt(P, -5, 10), 0);
  const d = new Uint8ClampedArray(2 * 4 * 4).fill(255); d.set([255, 0, 0, 255, 0, 255, 0, 255, 3, 0, 0, 255, 128, 0, 0, 255], 2 * 2 * 4); fill(P, { width: 2, height: 4, data: d });      // (two by two, colours above, amounts below)
  assert.equal(paintAt(P, 10, 10, 0), 1); assert.equal(paintAt(P, 90, 10, 1), 1); assert.equal(paintAt(P, 10, 90, 0), 0); assert.ok(Math.abs(paintAt(P, 90, 90, 0) - .5) < .01); assert.equal(paintAt(P, 101, 10), 0);
  const c = { x: 90, z: 10, ok: 1, turf: 1, wild: 1 }; barePaint(P, c); assert.ok(c.turf < .01 && c.lava === 1); assert.ok(paintSlopes(P).color.includes('uPaintC')); assert.equal(paintSlopes(null), null); P.dispose();
  assert.equal(paintGround({}).late, ''); assert.ok(paintGround({ uPaintC: 1 }).late.length > 100);
});
test('the river of cloud: down its path, seen only where its keys say', () => {
  const p = pathOf([{ x: 0, z: 0 }, { x: 3, z: 4 }]); assert.equal(p.lengthM, 5); assert.equal(p.points.length, 10); assert.deepEqual(p.points.at(-1), [3, 4, 5]);
  const [A, B] = S.cloudFall.map((q) => new CloudFall(q, local)); A.tick(100); assert.ok(A.mesh.visible); B.tick(9000); assert.ok(!B.mesh.visible); B.tick(16000); assert.ok(B.mesh.visible); for (const f of [A, B]) { assert.ok(f.u.uFall.value.x > 1500); f.dispose(); }
});
test('the ring: opposite the sun, below the horizon, on its stretch only', () => {
  assert.equal(gloryAt([[100, 900]], 50), 0); assert.equal(gloryAt([[100, 900]], 500), 1); const g = new Glory(S.glory, S.cloudSea.topM), cam = { position: { y: 2760 } }, [a, b] = S.glory.zones[0]; SUN.set(.9, .3, 0).normalize();
  g.tick(a - 10, cam); assert.ok(!g.mesh.visible); g.tick((a + b) / 2, cam); assert.ok(g.mesh.visible); const v = g.u.uAt.value; assert.ok(v.x < 0 && v.y < 0); g.tick((a + b) / 2, cam, false); assert.ok(!g.mesh.visible); g.dispose();
});
test('only this route asks for them; the Canary Islands keep the scene they were made from', () => {
  for (const f of ['landPaint', 'cloudFall', 'glory']) { assert.ok(SCENE_FIELDS[f], f); for (const n of readdirSync(new URL('../routes/scenes/', import.meta.url)).filter((n) => /^[a-z]+\.json$/.test(n) && n !== 'haleakala.json' && !(f === 'landPaint' && (n === 'atlantic.json' || n === 'apostles.json' || n === 'hardknott.json')) && !(f === 'cloudFall' && (n === 'snaefell.json' || n === 'swartberg.json' || n === 'aoraki.json' || n === 'haivan.json' || n === 'tichka.json' || n === 'stelvio.json' || n === 'bigsur.json' || n === 'masca.json' || n === 'icefields.json')) && !(f === 'landPaint' && (n === 'snaefell.json' ||  n === 'olympus.json' || n === 'merzouga.json' ||n === 'swartberg.json' || n === 'lemmon.json' || n === 'fuji.json' || n === 'aoraki.json' || n === 'crownrange.json' || n === 'teide.json' || n === 'tourmalet.json' || n === 'icefields.json' || n === 'timanfaya.json' || n === 'giants.json' || n === 'dynjandi.json' || n === 'roubaix.json' || n === 'hellsgate.json' || n === 'iten.json' || n === 'mapileng.json' || n === 'ninhbinh.json' || n === 'vallesagrado.json' || n === 'jokulsarlon.json' || n === 'vik.json')))) assert.ok(!(f in read(n.slice(0, -5))), `${n}: ${f}`); }
  const T = JSON.parse(readFileSync(new URL('../tools/haleakala/template.json', import.meta.url), 'utf8')); assert.equal(T.cloudSea.topM, 1760); assert.ok(!T.landPaint);
});
