// [Wuling Pass, 24 Dec 2026] Taiwan's mountain plants (js/engine/formosa.js): trees and ground cover that a route has only when it names them.
import { test } from 'node:test'; import assert from 'node:assert/strict'; import { readFileSync } from 'node:fs';
import { FORMOSA_KINDS, MORE_FORMOSA } from '../js/engine/formosa.js'; import { ENGINE_ROUTES } from '../js/engine/routes.js';
const scene = JSON.parse(readFileSync(new URL('../routes/scenes/wuling.json', import.meta.url)));

test('every tree has a form, a height, a reach and a colour', () => { for (const [k, [form, h, r, c]] of Object.entries(FORMOSA_KINDS)) { assert.equal(typeof form, 'string', k); assert.ok(h > 3 && h < 40 && r > 1 && r < h, k); assert.ok(c.length === 3 && c.every((v) => v > 0 && v < .3), k); } });
test('bamboo and rhododendrons grow only where a route names them', () => { for (const [id, r] of Object.entries(ENGINE_ROUTES)) { const m = r.under?.more || []; for (const k of Object.keys(MORE_FORMOSA)) assert.equal(m.includes(k), id === 'wuling', `${id} ${k}`); } });
test('bamboo and rhododendrons build their plants', () => { let s = 7; const r = () => (s = s * 16807 % 2147483647) / 2147483647; for (const f of Object.values(MORE_FORMOSA)) for (const p of f({ place: {}, uni: {}, pars: '', read() {} }, r)) assert.ok(p.name && p.count > 100 && p.build && typeof p.where === 'function', p.name); });
test('the tunnel is ridden through, no arch stands before it, and the cloud lies below the road', () => {
  const t = scene.mountainRoad.tunnels; assert.equal(t.length, 1); assert.ok(t[0].toM - t[0].fromM > 60 && t[0].hewn); assert.ok(scene.cloudSea.topM < 2367); assert.equal(scene.braidSheet, false);      // (an empty list of braids needs it, or phones lose the ground)
});
