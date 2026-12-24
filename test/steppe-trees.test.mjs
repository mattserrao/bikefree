// [paine treatment, 24 Dec 2026] Patagonia's wind-bent trees: known to the engine by name, all bent one way, and grown at every level of detail. The Towers and Horns stay one surface without holes.
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import * as THREE from '../vendor/three.js';
import { STEPPE_KINDS, STEPPE_FORMS } from '../js/engine/steppe-trees.js';
import { KINDS, FORMS, BARK_MORE } from '../js/engine/more-trees.js';
import { WINDWARD } from '../js/engine/wind-trees.js';
import { ENGINE_ROUTES } from '../js/engine/routes.js';

test('each kind has its form, its bark and one lean', () => {
  for (const [k, [form]] of Object.entries(STEPPE_KINDS)) { assert.ok(KINDS[k] && FORMS[form] && BARK_MORE[form], k); assert.match(form, WINDWARD); }
  for (const k of Object.values(ENGINE_ROUTES.paine.trees)) assert.ok(KINDS[k], k);
});

test('they lean to the south-east at every level of detail', () => {
  for (const [form, grow] of Object.entries(STEPPE_FORMS)) for (const detail of [0, 1, 2]) {
    let s = 7; const r = () => ((s = (s * 16807) % 2147483647) - 1) / 2147483646, P = [], g = { tube: (L) => P.push(...L), card: (p) => P.push(p.clone()) }; grow(g, { H: 8, R: 4, r, detail, SPRAY: { small: 6 } });
    assert.ok(P.length > 10 && P.every((p) => Number.isFinite(p.x + p.y + p.z)), `${form} ${detail}`); const top = P.filter((p) => p.y > 1.5), m = top.reduce((a, p) => a.add(p), new THREE.Vector3()).divideScalar(top.length); assert.ok(m.x + m.z > .05, `${form} ${detail} leans`);
  }
});

test('the Towers and the Horns have no underside', () => {
  const kit = JSON.parse(readFileSync(new URL('../models/paine/paine.json', import.meta.url))), a = kit.assets.pn_crag, b = Buffer.from(a.position, 'base64'), P = new Int16Array(b.buffer.slice(b.byteOffset, b.byteOffset + b.length)); let under = 0;
  for (let i = 0; i < P.length; i += 9) { const ux = P[i + 3] - P[i], uz = P[i + 5] - P[i + 2], vx = P[i + 6] - P[i], vz = P[i + 8] - P[i + 2]; if (uz * vx - ux * vz < -40) under++; }
  assert.equal(under, 0); assert.ok(a.triangles > 12000 && a.triangles < 26000);
});
