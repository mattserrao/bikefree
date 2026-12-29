// Death Road's parts (deathroad treatment, 24 Dec 2026): living rock along a ledge, water that falls on it, a one-lane road, wet green rock; all off unless a route asks.
import test from 'node:test'; import assert from 'node:assert/strict'; import { readFileSync, readdirSync } from 'node:fs';
import { LedgeRock, held, relief } from '../js/world/toolbox/roadside/ledge-rock.js';
import { LedgeFalls, wayOf } from '../js/world/toolbox/roadside/ledge-falls.js';
import { narrowAt } from '../js/engine/shoulder.js';
import { jungleGround, jungleUniforms } from '../js/engine/jungle-rock.js';
const read = (p) => JSON.parse(readFileSync(new URL(p, import.meta.url))), S = read('../routes/scenes/deathroad.json'), whole = (m) => { const a = m.geometry.attributes.position.array; for (let i = 0; i < a.length; i++) if (!Number.isFinite(a[i])) return false; return a.length > 0; };
const frameAt = (s) => ({ x: 0, y: 100, z: -s, fx: 0, fz: -1 }), hill = (x) => 100 + (x < -5 ? (-x - 5) * 2 : x > 4 ? -(x - 4) * 2 : 0);      // (rises on the left, falls on the right)

test('the rock stands up on the hill\'s side and goes down on the other, and never into the lane', () => {
  const kids = [], R = new LedgeRock({ add: (g) => kids.push(g) }, { spans: [[0, 240]] }, { frameAt, heightAt: hill, end: 240 }), eye = { position: { x: 0, y: 102, z: -60 } };
  for (let i = 0; i < 400 && R.pieces.size < 2; i++) R.tick(.016, eye); for (let i = 0; i < 900; i++) R.tick(.016, eye); assert.equal(R.pieces.size, 2);
  let up = 0, down = 0; for (const p of R.pieces.values()) { assert.ok(whole(p.rock)); const a = p.rock.geometry.attributes.position; for (let i = 0; i < a.count; i++) { const x = a.getX(i), y = a.getY(i) - 100; if (y > .3 && y < 5) assert.ok(x < -3.4, `rock in the lane at ${x}, ${y}`); up = Math.max(up, y); down = Math.min(down, y); } }
  assert.ok(up > 8 && down < -15, `${up} ${down}`); assert.ok([...R.pieces.values()].some((p) => p.leaves[0]?.geometry || p.leaves[1]?.geometry), 'something grows on it'); R.dispose(); assert.equal(R.pieces.size, 0);
});
test('no rock outside its spans; a lay-by moves the wall back', () => { const R = new LedgeRock({ add() {} }, { spans: [[0, 100]], bays: [[40, 60, 9]] }, { frameAt, heightAt: hill, end: 240 }); assert.ok(!R._on(150) && R._on(50)); assert.equal(R._foot(50), 9); assert.equal(R._foot(5), 4.3); R.dispose(); assert.equal(held(50, 40, 60), 1); assert.equal(held(0, 40, 60), 0); assert.equal(relief(7, 3, 2), relief(7, 3, 2)); });
test('water always goes down: on the road and across it, or clear past its edge', () => {
  for (const q of [{}, { toLat: -5 }, { fromLat: -2, toLat: -3.4, highM: 12, downM: 40 }]) { const P = wayOf(q); for (let i = 1; i < P.length; i++) { assert.ok(P[i][1] <= P[i - 1][1] + 1e-9, `${JSON.stringify(q)} ${i}`); assert.ok(P[i][0] <= P[i - 1][0] + 1e-9); } assert.ok(P.at(-1)[1] < -20); }
  const F = new LedgeFalls({ add() {} }, [{ atM: 60, side: 'left', deepM: 4, aboveM: 20, mist: 1 }], { frameAt, heightAt: hill }), g = F.group.children[0]; assert.equal(g.children.length, 2); assert.ok(g.children.every(whole)); F.tick(0, { position: { x: 0, z: 5000 } }); assert.ok(!g.visible); F.tick(0, { position: { x: 0, z: 0 } }); assert.ok(g.visible); F.dispose();
});
test('one lane, but full width where it is kept', () => { const w = narrowAt({ k: .64, keep: [[0, 300]], easeM: 60 }); assert.equal(w(100), 1); assert.ok(Math.abs(w(1000) - .64) < 1e-9); assert.ok(w(330) > .64 && w(330) < 1); assert.equal(narrowAt(undefined), null); });
test('a route that does not ask keeps its shader and its road', () => {
  assert.deepEqual(jungleUniforms({}), {}); assert.equal(jungleGround({}).key, ''); assert.equal(jungleGround({}).late, ''); assert.equal(jungleGround(jungleUniforms({ jungle: {} })).key, '-jungle');
  for (const f of readdirSync(new URL('../routes/scenes/', import.meta.url)).filter((f) => /^[a-z0-9]+\.json$/.test(f) && f !== 'deathroad.json' && f !== 'hardknott.json' && f !== 'bealach.json' && f !== 'angliru.json' && f !== 'mapileng.json' && f !== 'machupicchu.json' && f !== 'rastro.json' && f !== 'sleepyhollow.json')) { const t = readFileSync(new URL(`../routes/scenes/${f}`, import.meta.url), 'utf8'); if (/"ledgeRock"|"narrow": \{|"soaked"/.test(t)) assert.fail(`${f} uses Death Road's parts: name it here`); }
});
test('the scene: the great wall, water over the road, plain crosses, no rail, nothing in the lane', () => {
  assert.ok(S.ledgeFalls.length >= 7 && S.ledgeFalls.some((f) => f.name === 'San Juan' && f.toLat < 0)); assert.equal(S.mountainRoad.guardwalls.length, 0); assert.ok(S.place.filter((q) => /^dr_cruz/.test(q.asset)).length >= 12);
  for (const q of S.place) if (/^dr_/.test(q.asset)) assert.ok(q.lateralM >= 3.4, `${q.asset} ${q.atM}`); assert.ok(S.ledgeRock.roofs.every((r) => r.highM >= 8), 'room over the riders');
});
