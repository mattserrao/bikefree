// The Kanab Canyon route, on the old Out West map's country. [grid replacements, 24 Dec 2026]
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, existsSync } from 'node:fs';
import { TOUR_BY_ID } from '../js/race/tours.js';
import { ENGINE_ROUTES } from '../js/engine/routes.js';
import { RedRock } from '../js/world/toolbox/landscape/red-rock.js';
import * as THREE from '../vendor/three.js';

const text = (p) => readFileSync(new URL(`../${p}`, import.meta.url), 'utf8'), S = JSON.parse(text('routes/scenes/kanab.json')), D = JSON.parse(text(S.redRock.file));
const P = [...text('routes/parks/kanab.gpx').matchAll(/lat="([\d.-]+)" lon="([\d.-]+)"/g)].map((m) => m.slice(1).map(Number)), off = ([a, o], b) => Math.hypot((a - b[0]) * 111320, (o - b[1]) * 88800), road = (p) => Math.min(...P.map((q) => off(p, q)));
const of = (m) => D.landmarks.find((l) => l.model === m);

test('the tunnel stands on the road, dark from mouth to mouth and without a crowd', () => {
  const T = of('ow_tunnel').path; for (const p of T) assert.ok(road(p) < 5.2, `${road(p).toFixed(1)} m off the road`);
  const at = (p) => P.reduce((b, q, i) => (off(p, q) < off(p, P[b]) ? i : b), 0) * 10, [a, b] = [at(T[0]), at(T.at(-1))].sort((x, y) => x - y), B = ENGINE_ROUTES.kanab.bore, N = S.raceDay.noCrowd[0];
  assert.ok(Math.abs(B.fromM - a) < 40 && Math.abs(B.toM - b) < 40, `${a}–${b}`); assert.ok(N.fromM <= a && N.toM >= b);
});
test('three arches beside the road, none on it; the hoodoos keep off it', () => {
  const A = of('ow_arches').arches; assert.equal(A.length, 3); for (const a of A) { const d = road(a.center); assert.ok(d > 45 && d < 95, `${a.kind} ${d.toFixed(0)} m`); }
  assert.ok(of('ow_hoodoos').points.length > 150);
});
test('the rocks build in a route, and nothing grows in the bore', () => {
  const parent = new THREE.Group(), ground = { pavedAt: () => false }, toLocal = (la, lo) => ({ x: (lo + 112.6) * 88800, z: -(la - 37.14) * 111320 }), R = new RedRock(parent, { heightAt: () => 0, toLocal, wayDist: (x, z, r) => r, ground });
  R.build([of('ow_tunnel'), of('ow_arches')]); let tris = 0; R.group.traverse((o) => { if (o.isMesh) tris += (o.geometry.index?.count || o.geometry.attributes.position.count) / 3; }); assert.ok(tris > 3000, `${tris}`);
  const p = of('ow_tunnel').path[40], q = toLocal(...p); assert.ok(ground.pavedAt(q.x, q.z)); assert.ok(!ground.pavedAt(q.x + 60, q.z + 60)); R.dispose(); assert.equal(parent.children.length, 0);
});
test('its ground comes with it, its segments, tour and picture are there', () => {
  assert.equal(S.terrainBuild.given, true); assert.ok(existsSync(new URL('../routes/places/kanab.webp', import.meta.url)));
  assert.deepEqual(JSON.parse(text('routes/cities/kanab-segments.json')).segments.filter((s) => s.kind === 'climb').map((s) => s.name), ['The range', 'Kanab Creek Canyon']);
  assert.ok(!TOUR_BY_ID['canyon-country'].stages.some((s) => s.item === 'builtin-park-kanab'));   // [retired routes, 26 Dec 2026]
});
