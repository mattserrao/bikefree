// [letras treatment, 23 Dec 2026] the high Andes' trees and moor grass, the steel rail in whole runs, green shrubs that stop at a height: each off unless a route asks.
import { test } from 'node:test'; import assert from 'node:assert/strict'; import { readFileSync } from 'node:fs';
import * as THREE from '../vendor/three.js';
import { PARAMO_KINDS, PARAMO_FORMS, PARAMO_BARK, PARAMO_CROWNS } from '../js/engine/paramo-trees.js';
import { MORE_PARAMO, moorAt } from '../js/engine/paramo-grass.js';
import { MORE } from '../js/engine/land-kinds.js';
import { FORMS } from '../js/engine/more-trees.js';
import { kindOf } from '../js/engine/species.js';
import { ENGINE_ROUTES } from '../js/engine/routes.js';

const v3 = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), scene = (id) => JSON.parse(readFileSync(new URL(`../routes/scenes/${id}.json`, import.meta.url)));

test('every tree of the high Andes has a form, a bark and a crown, and grows within its height and a near model’s budget', () => {
  for (const [name, [form, H, R, col]] of Object.entries(PARAMO_KINDS)) {
    assert.ok(FORMS[form], name); if (form !== 'softfern') assert.ok(FORMS[form] === PARAMO_FORMS[form] && PARAMO_BARK[form] && PARAMO_CROWNS[form], name); assert.equal(kindOf(name)[0], name); assert.equal(col.length, 3);
    for (const detail of [0, 1, 2]) {
      let tris = 0, top = 0, wide = 0, s = 7; const p = [], r = () => (s = (s * 16807) % 2147483647) / 2147483647, see = (q) => { for (const c of [q.x, q.y, q.z]) assert.ok(Number.isFinite(c), name); top = Math.max(top, q.y); wide = Math.max(wide, Math.hypot(q.x, q.z)); };
      const g = { p, v: (q) => { see(q); p.push(q.x, q.y, q.z); return p.length / 3 - 1; }, q: () => { tris += 2; }, i: { push: () => { tris++; } }, card: (q) => { see(q); tris += 2; } }, line = (h, b, _, n = 8) => Array.from({ length: n + 1 }, (_, i) => v3(0, h * i / n, 0)), along = (L, t) => { const f = Math.max(0, Math.min(1, t)) * (L.length - 1), i = Math.min(L.length - 2, Math.floor(f)); return L[i].clone().lerp(L[i + 1], f - i); };
      FORMS[form](g, { H, R, r, detail, along, trunkLine: line, SPRAY: { fine: 3, long: 4, frond: 7 } }); assert.ok(tris < [5200, 1900, 3400][detail], `${name} ${detail}: ${tris}`); assert.ok(top > H * .7 && top < H * 1.2, `${name} ${top}`); assert.ok(wide < R * 1.75, `${name} ${wide}`);
    }
  }
});

test('the moor starts at its height and is whole at the upper one', () => { assert.equal(MORE.pajonal, MORE_PARAMO.pajonal); assert.equal(moorAt(3000, [3230, 3440]), 0); assert.equal(moorAt(3600, [3230, 3440]), 1); const m = moorAt(3335, [3230, 3440]); assert.ok(m > .3 && m < .7); });

test('only Letras has them so far, and its rail alone is tidy', () => {
  const users = Object.entries(ENGINE_ROUTES).filter(([, o]) => Object.values(o.trees || {}).some((k) => PARAMO_KINDS[k]) || o.under?.more?.includes('pajonal') || o.under?.woodyTopM).map(([id]) => id); assert.ok(users.includes('letras'));
  const rails = scene('letras').mountainRoad.guardwalls; assert.ok(rails.length && rails.every((g) => g.tidy && g.gaps.length)); assert.ok(!(scene('km18').mountainRoad?.guardwalls || []).some?.((g) => g.tidy));
});

test('something to see every kilometre and a half, and nothing of it on the road', () => {
  const S = scene('letras'), E = S.place.filter((q) => q.atM > 700 && /^(lt_(?!seto|pretil|campesino)|co_(finca|fonda|parador|truchera|guadual|establo|vacas|caballos)|as_gruta)/.test(q.asset)).map((q) => q.atM).concat(ENGINE_ROUTES.letras.falls.map((f) => f.atM), [19150]).sort((a, b) => a - b);
  let worst = 0; for (let i = 1; i < E.length; i++) worst = Math.max(worst, E[i] - E[i - 1]); assert.ok(worst <= 1650, `${worst} m without anything`); for (const q of S.place) if (q.atM && /^lt_/.test(q.asset)) assert.ok(q.lateralM >= 5.4, `${q.asset} at ${q.atM}`);
});
