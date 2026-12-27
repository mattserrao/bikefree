// [castillo treatment, 24 Dec 2026] Cerro Castillo's parts any route can use: the autumn lenga by name, the leaf gust, the cloud round a peak; and that the castle stays one closed rock, seen from the road.
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, readdirSync } from 'node:fs';
import { LENGA_KINDS, LENGA_FORMS } from '../js/engine/lenga-trees.js';
import { KINDS, FORMS, BARK_MORE } from '../js/engine/more-trees.js';
import { gustAt, LeafGust } from '../js/engine/leaf-gust.js';
import { veilAt, CloudVeil } from '../js/engine/cloud-veil.js';
import { ENGINE_ROUTES } from '../js/engine/routes.js';
import { SCENE_FIELDS } from '../js/world/toolbox/scene-schema.js';

const S = JSON.parse(readFileSync(new URL('../routes/scenes/castillo.json', import.meta.url)));

test('each lenga has its form and bark, and grows at every level of detail', () => {
  for (const [k, [form]] of Object.entries(LENGA_KINDS)) assert.ok(KINDS[k] && FORMS[form] && BARK_MORE[form], k);
  for (const k of Object.values(ENGINE_ROUTES.castillo.trees)) assert.ok(KINDS[k], k);
  for (const [form, grow] of Object.entries(LENGA_FORMS)) for (const detail of [0, 1, 2]) {
    let s = 7, tris = 0; const r = () => ((s = (s * 16807) % 2147483647) - 1) / 2147483646, P = [], g = { tube: (L) => P.push(...L), card: (p) => { P.push(p.clone()); tris += 2; } }; grow(g, { H: 14, R: 3.4, r, detail, SPRAY: { small: 6 } });
    assert.ok(P.length > 10 && P.every((p) => Number.isFinite(p.x + p.y + p.z) && Math.hypot(p.x, p.z) < 9 && p.y < 17), `${form} ${detail}`); assert.ok(tris < 5000, `${form} ${detail}: ${tris}`);
  }
});

test('the leaf gust blows only on its stretches; the cloud follows its keys', () => {
  const z = [{ fromM: 1000, toM: 2000, k: .8 }]; assert.equal(gustAt(z, 900), 0); assert.equal(gustAt(z, 1500), .8); assert.equal(gustAt(z, 2100), 0); assert.equal(gustAt(null, 5), 0);
  const k = [[0, .1], [1000, .9], [1200, 0]]; assert.equal(veilAt(k, -5), .1); assert.equal(veilAt(k, 1000), .9); assert.equal(veilAt(k, 5000), 0); assert.ok(veilAt(k, 500) > .1 && veilAt(k, 500) < .9);
  const g = new LeafGust(S.leafGust), v = new CloudVeil(S.cloudVeil, () => ({ x: 0, z: 0 })); g.tick(12300); assert.ok(g.mesh.visible); g.tick(14500); assert.ok(!g.mesh.visible); v.tick(14500); assert.ok(v.u.uAmt.value > .5); v.tick(15600); assert.ok(v.u.uAmt.value < .2); g.dispose(); v.dispose();
});

test('both are off unless a scene asks', () => {
  for (const f of ['leafGust', 'cloudVeil']) { assert.ok(SCENE_FIELDS[f], f); for (const n of readdirSync(new URL('../routes/scenes/', import.meta.url)).filter((n) => n.endsWith('.json') && n !== 'castillo.json' && !((f === 'cloudVeil' && ['snaefell.json', 'hunza.json', 'machupicchu.json', 'fuji.json', 'haivan.json', 'transfagarasan.json', 'rastro.json'].includes(n)) || (f === 'leafGust' && (n === 'shimanami.json' || n === 'crownrange.json' || n === 'meteora.json'))))) assert.ok(!readFileSync(new URL(`../routes/scenes/${n}`, import.meta.url), 'utf8').includes(`"${f}"`), n); }
});

test('the crown is one rock without an underside, and the old mountain model is gone', () => {
  const a = JSON.parse(readFileSync(new URL('../models/castillo/castillo.json', import.meta.url))).assets.cs_corona, b = Buffer.from(a.position, 'base64'), P = new Int16Array(b.buffer.slice(b.byteOffset, b.byteOffset + b.length)); let under = 0;
  for (let i = 0; i < P.length; i += 9) { const ux = P[i + 3] - P[i], uz = P[i + 5] - P[i + 2], vx = P[i + 6] - P[i], vz = P[i + 8] - P[i + 2]; if (uz * vx - ux * vz < -40) under++; }
  assert.equal(under, 0); assert.ok(a.triangles > 8000 && a.triangles < 26000); assert.ok(!S.place.some((p) => p.asset === 'pt_macizocastillo')); assert.equal(S.place.filter((p) => p.asset === 'cs_corona').length, 1);
});
