// Trollstigen's parts (trollstigen treatment, 24 Dec 2026): beds and blocks of rock, a waterfall in leaps, road cuts, great walls; all off unless a scene asks.
import test from 'node:test'; import assert from 'node:assert/strict'; import { readFileSync } from 'node:fs';
import { bedRows, blockOut, chance, wave } from '../js/world/toolbox/landscape/bedrock.js';
import { rowsOf, StepFalls } from '../js/world/toolbox/landscape/step-falls.js';
import { heights, RockCuts } from '../js/world/toolbox/roadside/rock-cut.js';
import { reachAt, CliffFaces } from '../js/world/toolbox/landscape/cliff-face.js';
const S = JSON.parse(readFileSync(new URL('../routes/scenes/trollstigen.json', import.meta.url))), whole = (m) => { const a = m.geometry.attributes.position.array; for (let i = 0; i < a.length; i++) if (!Number.isFinite(a[i])) return false; return a.length > 0; };

test('beds go up in order, blocks stay within their depth, chance is the same every time', () => {
  const R = bedRows(100, 130, 3); for (let i = 1; i < R.length; i++) assert.ok(R[i][0] > R[i - 1][0]); assert.equal(R[0][0], 100); assert.equal(R.at(-1)[0], 130);
  for (let i = 0; i < 400; i++) { assert.ok(Math.abs(blockOut(i % 9, i * .7, { deepM: 2 })) <= 2.8); const c = chance(i, 3); assert.ok(c >= 0 && c < 1); assert.equal(c, chance(i, 3)); assert.ok(Math.abs(wave(i * .37)) <= 1); }
});
test('Stigfossen runs down all the way, in at least four leaps, under the road and past it', () => {
  const q = S.stepFalls[0], R = rowsOf(q.line, q.bedM); for (let i = 1; i < R.length; i++) assert.ok(R[i].y <= R[i - 1].y + 1e-6 && R[i].s >= R[i - 1].s - 1e-6, `row ${i}`);
  let leaps = 0; for (let i = 1; i < q.line.length; i++) if (q.line[i - 1][1] - q.line[i][1] > 20 && q.line[i][0] - q.line[i - 1][0] < 10) leaps++; assert.ok(leaps >= 4, String(leaps)); assert.ok(q.line[0][0] < -200 && q.line.at(-1)[0] > 100);
  const under = q.line.filter((p) => Math.abs(p[0]) < 9).map((p) => p[1]); assert.ok(under.every((y) => y < 456), 'below the bridge');
});
test('the fall, the cuts and the walls build whole meshes, and go away again', () => {
  const kids = [], parent = { add: (g) => kids.push(g) }, slope = (x, z) => 400 - z * .8, local = (a, b) => ({ x: b, z: a });
  const F = new StepFalls(parent, [{ at: [0, 0], bearing: 180, line: [[-60, 470, 5, 20, 20, 0], [-40, 460, 5, 22, 22, 4], [-36, 425, 8, 22, 22, 4], [0, 420, 6, 20, 20, 0]], spray: [{ along: -30, y: 426, n: 4 }], bow: { sun: [16, 340], along: 0, y: 430 } }], { heightAt: slope, toLocal: local });
  assert.equal(F.group.children.length, 4); for (const m of F.group.children.slice(0, 3)) assert.ok(whole(m), m.name); F.tick(.1, { position: { x: 0, y: 0, z: 0 } }); F.dispose();
  const C = new RockCuts(parent, [{ fromM: 20, toM: 120, side: 'right' }], { frameAt: (s) => ({ x: 0, y: 100, z: -s, fx: 0, fz: -1 }), heightAt: (x) => 100 + Math.max(0, x - 6) * .9, end: 200 }); assert.ok(C.group.children.length && C.group.children.every(whole)); C.dispose();
  const W = new CliffFaces(parent, [{ from: [0, 0], to: [0, 120], into: 0, low: 5, high: 60, reachM: 90 }], { heightAt: (x, z) => -z * 1.6, toLocal: local }); assert.ok(W.group.children.length === 1 && whole(W.group.children[0])); W.dispose();
});
test('a cut has no wall where the land lies low, and runs out at both ends', () => { const H = heights([...Array(10).fill(0), ...Array(30).fill(6), ...Array(10).fill(0)]); assert.equal(H[2], 0); assert.ok(H[25] > 5); assert.ok(H.find((v) => v > 0) < 2); assert.ok(heights(Array(30).fill(1)).every((v) => !v)); });
test('a wall is found where the ground first reaches each height', () => { const T = reachAt([-1, 10, 20, 500], (t) => t * 2, 100); assert.equal(T[0], null); assert.ok(Math.abs(T[1] - 5) < .01 && Math.abs(T[2] - 10) < .01); assert.equal(T[3], null); });
test('the scene: peaks, sights, bends as they were, nothing in the lane', () => {
  assert.ok(S.place.some((q) => q.asset === 'tr_troll_crag')); assert.ok(S.sights.length === 4); assert.equal(S.boards.filter((b) => /^Sving/.test(b.lines?.[0] || '')).length, 8); assert.ok(S.rockCuts.length >= 13 && S.cliffFaces.length === 5); assert.ok(S.mountainRoad.tunnels[0].hewn);
  for (const q of S.place) if (q.asset === 'tr_fallstein_crag') assert.ok(q.lateralM - 4.4 * q.scale > 4.5, `${q.atM}`);
});
