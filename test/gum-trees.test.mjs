// [falls treatment, 23 Dec 2026] Australia's mountain trees, the fog that closes over the sky, the cloud that gathers as a road climbs out of it: each off unless a route asks.
import { test } from 'node:test'; import assert from 'node:assert/strict'; import { readFileSync } from 'node:fs';
import * as THREE from '../vendor/three.js';
import { GUM_KINDS, GUM_FORMS, GUM_BARK, GUM_CROWNS } from '../js/engine/gum-trees.js';
import { kindOf } from '../js/engine/species.js';
import { FORMS } from '../js/engine/more-trees.js';
import { hidden, bankAt } from '../js/engine/fog-sky.js';
import { ENGINE_ROUTES } from '../js/engine/routes.js';
import { CloudSea } from '../js/world/toolbox/effects/cloud-sea.js';

const v3 = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), scenes = JSON.parse(readFileSync(new URL('../routes/parks/index.json', import.meta.url))).map((r) => r.id);

test('every gum has a form, a bark and a crown, and grows within its height and a near model’s budget', () => {
  for (const [name, [form, H, R, col]] of Object.entries(GUM_KINDS)) {
    assert.ok(GUM_FORMS[form] && FORMS[form] === GUM_FORMS[form] && GUM_BARK[form] && GUM_CROWNS[form], name); assert.equal(kindOf(name)[0], name); assert.equal(col.length, 3);
    for (const detail of [0, 1, 2]) {
      let tris = 0, top = 0, wide = 0, s = 7; const r = () => (s = (s * 16807) % 2147483647) / 2147483647, see = (p) => { for (const q of [p.x, p.y, p.z]) assert.ok(Number.isFinite(q), name); top = Math.max(top, p.y); wide = Math.max(wide, Math.hypot(p.x, p.z)); };
      const g = { v: (p) => { see(p); return 0; }, q: () => { tris += 2; }, card: (p) => { see(p); tris += 2; } }, line = (h, b, _, n = 8) => Array.from({ length: n + 1 }, (_, i) => v3(0, h * i / n, 0)), along = (L, t) => { const f = Math.max(0, Math.min(1, t)) * (L.length - 1), i = Math.min(L.length - 2, Math.floor(f)); return L[i].clone().lerp(L[i + 1], f - i); };
      GUM_FORMS[form](g, { H, R, r, detail, along, trunkLine: line, SPRAY: { fine: 3, long: 4, frond: 7 } }); assert.ok(tris < [4200, 1500, 2600][detail], `${name} ${detail}: ${tris}`); assert.ok(top > H * .7 && top < H * 1.15, `${name} ${top}`); assert.ok(wide < R * 1.7, `${name} ${wide}`);
    }
  }
});

test('only a route that names them has them', () => {
  const users = Object.entries(ENGINE_ROUTES).filter(([, o]) => Object.values(o.trees || {}).some((k) => GUM_KINDS[k])).map(([id]) => id); assert.ok(users.includes('falls'));
  for (const [id, o] of Object.entries(ENGINE_ROUTES)) if (o.fogSky) assert.ok(JSON.parse(readFileSync(new URL(`../routes/scenes/${id}.json`, import.meta.url))).weather?.mist, `${id}: a foggy sky needs the bank (weather.mist)`);
  for (const k of Object.values(ENGINE_ROUTES.falls.trees)) assert.ok(kindOf(k), k); assert.ok(scenes.includes('falls'));
});

test('the fog hides the skyline and leaves a little of the zenith; no bank, no veil', () => { assert.equal(hidden(0, .1), 0); assert.ok(hidden(.0052, .02) > .99); const up = hidden(.0052, 1); assert.ok(up > .6 && up < .95); assert.ok(hidden(.0005, 1) < .25); });

test('a sea of cloud with aboveM and riseM gathers and lifts with the camera; without them it is as before', () => {
  const at = (y) => { const c = new THREE.PerspectiveCamera(); c.position.set(0, y, 0); return c; }, a = new CloudSea({ topM: 1000, reachM: 4000, nearM: 1000, aboveM: [1050, 1150], riseM: [1200, 1300, 1180] }, { x: 0, z: 0 }), U = a.uniforms;
  a.tick(0, at(900)); assert.equal(a.mesh.visible, false); a.tick(0, at(1100)); assert.ok(a.mesh.visible && Math.abs(U.uCover.value - .5) < 1e-6 && U.uTop.value === 1000); a.tick(0, at(1400)); assert.ok(U.uCover.value === 1 && U.uTop.value === 1180); a.dispose();
  const b = new CloudSea({ topM: 1000, reachM: 4000, nearM: 1000 }, { x: 0, z: 0 }); b.tick(0, at(100)); assert.ok(b.mesh.visible && b.uniforms.uCover.value === 1 && b.uniforms.uTop.value === 1000); b.dispose();
});

test('the bank opens in a gap and is whole again outside it; no gaps, no change', () => { const o = { bank: 3, gaps: [[1000, 1400]] }; assert.equal(bankAt(500, o), 3); assert.ok(bankAt(1200, o) < .5 && bankAt(1000, o) < .5); assert.ok(bankAt(920, o) > bankAt(960, o)); assert.equal(bankAt(1700, o), 3); assert.equal(bankAt(1200, {}), 1); });
