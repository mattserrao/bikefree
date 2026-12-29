// The parts Jebel Jais brought (tools/jebeljais/): the zip line with people on it, air that is measured from the sea on an inland route, an even car park. [jebeljais treatment, 26 Dec 2026]
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, readdirSync } from 'node:fs';
import { gunzipSync } from 'node:zlib';
import { measure, along, flierGeometry } from '../js/world/toolbox/effects/zip-line.js';
import { ENGINE_ROUTES } from '../js/engine/routes.js';
import { SCENE_FIELDS } from '../js/world/toolbox/scene-schema.js';
const read = (f) => readFileSync(new URL(`../${f}`, import.meta.url), 'utf8'), S = JSON.parse(read('routes/scenes/jebeljais.json'));

test('a flier hangs on the rope all the way down, and the rope only falls', () => {
  const P = measure(S.zipLine[0].path, (la, lo) => ({ x: (lo - 56.13) * 1e5, z: -(la - 25.94) * 1.11e5 })), L = P.at(-1).d; assert.ok(L > 2000 && L < 2800); for (let i = 1; i < P.length; i++) assert.ok(P[i].y <= P[i - 1].y);
  for (const d of [0, L / 3, L]) { const q = along(P, d); assert.ok(Number.isFinite(q.x + q.y + q.z) && Math.abs(Math.hypot(q.fx, q.fy, q.fz) - 1) < 1e-6); } assert.equal(along(P, 0).y, P[0].y); assert.ok(Math.abs(along(P, L).y - P.at(-1).y) < 1e-6);
  const g = flierGeometry(); assert.equal(g.position.length, g.normal.length); assert.equal(g.position.length, g.color.length); assert.ok(g.position.every(Number.isFinite) && Math.max(...g.index) < g.position.length / 3);
});
test('the great walls look at the road', () => {
  const raw = gunzipSync(readFileSync(new URL('../models/jebeljais/rock.bin.gz', import.meta.url))), n = raw.readUInt32LE(0), J = JSON.parse(raw.subarray(4, 4 + n)); assert.ok(J.rocks.length > 50 && J.rocks.every((r) => /^jais[a-z]+\d+_vrachosbeds$/.test(r.name) && r.levels.length === 3));
});
test('off unless a route asks', () => {
  assert.ok(SCENE_FIELDS.zipLine); for (const f of readdirSync(new URL('../routes/scenes/', import.meta.url)).filter((f) => /^[a-z0-9]+\.json$/.test(f) && f !== 'jebeljais.json')) assert.ok(!read(`routes/scenes/${f}`).includes('"zipLine"'), f);
  assert.deepEqual(Object.entries(ENGINE_ROUTES).filter(([, r]) => r.airM != null || r.tarPads === 'even').map(([id]) => id).sort(), ['jebeljais', 'monza']); assert.match(read('js/engine/lit.js'), /uAirM: \{ value: -1e4 \}/); assert.match(read('js/engine/lit.js'), /max\(uSea, uAirM\)/);
});
