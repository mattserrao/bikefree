// Hải Vân Pass: what the treatment promised stays so. [haivan treatment, 25 Dec 2026]
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, readdirSync } from 'node:fs';
import { gzipSync } from 'node:zlib';
import { ENGINE_ROUTES } from '../js/engine/routes.js';
import { bankAt } from '../js/engine/fog-sky.js';
import { veilAt } from '../js/engine/cloud-veil.js';
const url = (p) => new URL(`../${p}`, import.meta.url), text = (p) => readFileSync(url(p), 'utf8'), S = JSON.parse(text('routes/scenes/haivan.json')), O = ENGINE_ROUTES.haivan, I = S.roadKit.items;

test('cloud on the north side with two windows, thickest before the gate, none after it', () => {
  const f = (m) => bankAt(m, O.fogSky); assert.ok(f(9100) < .2 && f(11620) < .2); assert.ok(f(12500) > 1.8 && f(12500) > f(8200)); const gates = I.filter((q) => /^quan_/.test(q.asset)).map((q) => q.atM); assert.equal(gates.length, 2);
  assert.ok(S.weather.mist.toM > Math.min(...gates) + 20 && S.weather.mist.toM + S.weather.mist.fadeM < Math.max(...gates) + 20); assert.equal(veilAt(S.cloudVeil.keys, 12000), 0); for (const c of S.cloudFall) assert.ok(c.path.length <= 10 && veilAt(c.keys, 12600) === 0 && veilAt(c.keys, 13700) === 1);
});
test('the road goes through both gates, and nothing else of the kit stands on it', () => {
  for (const q of I) if (q.atM !== undefined && q.lat < 4.4) assert.ok(/^(quan_|day|denlong)/.test(q.asset), `${q.asset} ${q.atM} ${q.lat}`);
});
test('birds of the coast, not of the Andes; its own trees', () => { assert.deepEqual(S.life.birds, { low: 'gull', high: 'gull' }); assert.ok(!S.life.smallBirds); for (const n of readdirSync(url('routes/scenes/')).filter((n) => /^[a-z]+\.json$/.test(n) && n !== 'haivan.json')) assert.ok(!text(`routes/scenes/${n}`).includes('models/haivan/'), n); for (const [k, o] of Object.entries(ENGINE_ROUTES)) if (k !== 'haivan') assert.ok(!Object.values(o.trees || {}).some((t) => t === 'phuongvi' || t === 'banglang'), k); });
test('every model of the kit it uses is there, and the download stays light', () => { const A = JSON.parse(text('models/haivan/street.json')).assets; for (const q of I) assert.ok(A[q.asset], q.asset); const B = JSON.parse(text('models/haivan/sea.json')).assets; for (const q of S.rideBoats.list) assert.ok(B[q.asset], q.asset); const kb = ['street', 'sea'].reduce((n, f) => n + gzipSync(readFileSync(url(`models/haivan/${f}.json`))).length / 1024, 0); assert.ok(kb < 1024, `${kb.toFixed(0)} kB`); });
test('the finish lies by the sea: the old distance, a line of its own', () => { assert.ok(text('routes/parks/haivan.gpx').includes('tools/haivan/road.py')); assert.ok(Math.abs(S.raceDay.finishM - 25228) < 3); });
