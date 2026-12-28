// What the Dadès brought (tools/dades/): rock lying in beds, a finish view that flies out along a bearing of its own, a gorge whose walls look at the road. [dades treatment, 26 Dec 2026]
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, readdirSync } from 'node:fs';
import { gunzipSync } from 'node:zlib';
import { WEATHERED, BEDDED, weathered, beddedRock } from '../js/engine/weathered-rock.js';

const S = JSON.parse(readFileSync(new URL('../routes/scenes/dades.json', import.meta.url)));
test('rock in beds only where a name asks for it', () => {
  assert.ok(BEDDED.test('Sculpted gorged0_vrachosbeds') && WEATHERED.test('Sculpted gorged0_vrachosbeds')); for (const n of ['Placed gr_vrachosb LOD 0', 'Sculpted doigts_vrachos', 'Placed gr_vrachosa LOD 1']) assert.ok(!BEDDED.test(n), n);
  const a = weathered({}, ''), b = beddedRock({}, ''); assert.notEqual(a.key, b.key); assert.ok(!/wbBed/.test(a.after + a.pars)); assert.ok(/float wbBed/.test(b.pars) && /wbBed\(y/.test(b.after) && /own \* \.52 \* \(\.62/.test(b.after) && /float some = 0\./.test(b.after));
});
test('only this route flies out on a bearing of its own', () => { for (const f of readdirSync(new URL('../routes/scenes/', import.meta.url)).filter((f) => /^[a-z0-9]+\.json$/.test(f) && f !== 'jebeljais.json' && f !== 'rastro.json' && f !== 'snaefell.json' && f !== 'dades.json' && f !== 'angliru.json' && f !== 'capepoint.json' && f !== 'swartberg.json' && f !== 'alpedhuez.json' && f !== 'guanajuato.json')) assert.ok(!/"pushDeg"/.test(readFileSync(new URL(`../routes/scenes/${f}`, import.meta.url), 'utf8')), f); assert.equal(S.finishView.pushDeg, 241); });
test('the walls of the gorge look at the road, from both sides', () => {
  const raw = gunzipSync(readFileSync(new URL('../models/dades/rock.bin.gz', import.meta.url))), n = raw.readUInt32LE(0), J = JSON.parse(raw.subarray(4, 4 + n)), walls = J.rocks.filter((r) => /_vrachosbeds$/.test(r.name)); assert.ok(walls.length > 20);
  const mid = (sd) => { const w = walls.filter((r) => r.name.startsWith(sd)); return w[w.length >> 1]; };
  for (const [name, other] of [['gorged', 'gorgeg'], ['gorgeg', 'gorged']]) {      // (the way its middle face looks, against the way to the other wall)
    const r = mid(name), q = r.levels[0], [w, h] = q.grid, at = (k) => [0, 1, 2].map((c) => { let v = 0; for (let i = 0; i <= k; i++) v = (v + raw.readInt16LE(4 + n + q.v[0] + (c * q.v[1] + i) * 2)) << 16 >> 16; return v * J.scale; });
    const a = Math.floor(w / 2), sum = [0, 0]; for (let b = 8; b < 30; b += 3) { const k = a * h + b, p = at(k), u = at(k + 4 * h), v = at(k + 4 * h + 1), A = u.map((x, i) => x - p[i]), B = v.map((x, i) => x - p[i]); sum[0] += A[1] * B[2] - A[2] * B[1]; sum[1] += A[0] * B[1] - A[1] * B[0]; }
    const o = walls.filter((z) => z.name.startsWith(other)).sort((x, y) => Math.hypot(x.at[0] - r.at[0], x.at[1] - r.at[1]) - Math.hypot(y.at[0] - r.at[0], y.at[1] - r.at[1]))[0], east = (o.at[1] - r.at[1]) * Math.cos(r.at[0] * Math.PI / 180), south = r.at[0] - o.at[0]; assert.ok(sum[0] * east + sum[1] * south > 0, name);
  }
});
test('the horsemen gallop on their own side and never come near the lane', async () => {
  const { herdPath } = await import('../js/world/toolbox/life/stampede.js'); assert.equal(S.stampede.length, 1); const c = S.stampede[0]; assert.ok(c.stays); for (let s = c.fromM - 300; s < c.toM + 200; s += 3) { const h = herdPath(c, s); assert.ok(h.lat - c.wideM / 2 > 3, `at ${s}: ${h.lat}`); }
});
