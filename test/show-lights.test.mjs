// [lasvegas, 28 Dec 2026] js/world/toolbox/city/show-lights.js
import test from 'node:test'; import assert from 'node:assert/strict'; import { readdirSync, readFileSync } from 'node:fs';
import { expand, moving } from '../js/world/toolbox/city/show-lights.js';
const D = (strokes) => ({ s: 100, colors: ['#ff0000', '#00ff00'], strokes });
test('a tube has four corners a piece and carries its phase along', () => { const [c] = expand(D([[0, 1, 1, .25, .1, 3000, .05, 0, 1, [0, 0, 0, 1000, 0, 0, 1000, 500, 0]]])); assert.equal(c.n, 8); assert.equal(c.i.length, 12); assert.deepEqual(c.c.slice(0, 3), [0, 1, 0]); assert.ok(Math.abs(c.k[1] - .25) < 1e-9 && Math.abs(c.k.at(-2) - 1.75) < 1e-9); assert.equal(c.k[2], 3000); });
test('bulbs stand evenly round a corner', () => { const [c] = expand(D([[1, 0, 4, 0, 0, 0, .1, 1, 1, [0, 0, 0, 350, 0, 0, 350, 350, 0]]])); assert.equal(c.n / 4, 7); assert.ok(Math.abs(c.p[4 * 3 * 4 + 1] - 1) < 1e-9); });
test('letters are triangles; far apart strokes go into squares of their own', () => { const q = expand(D([[2, 0, 0, 0, 0, 0, 0, 0, 1, [0, 0, 0, 100, 0, 0, 0, 100, 0]], [0, 0, 0, 0, 0, 0, .1, 0, 1, [90000, 0, 0, 90100, 0, 0]]])); assert.equal(q.length, 2); assert.equal(q[0].i.length, 3); });
test('Light has half the bulbs', () => { const s = [[1, 0, 0, 0, 0, 0, .1, .5, 1, [0, 0, 0, 1000, 0, 0]]]; assert.ok(expand(D(s), true)[0].n < expand(D(s))[0].n * .6); });
test('still first, moving later', () => { assert.equal(moving(100, [9000, 13000]), 0); assert.equal(moving(11000, [9000, 13000]), .5); assert.equal(moving(18000, [9000, 13000]), 1); });
test('off unless a route asks', () => { const dir = new URL('../routes/scenes/', import.meta.url); assert.deepEqual(readdirSync(dir).filter((f) => /^[a-z0-9]+\.json$/.test(f) && readFileSync(new URL(f, dir), 'utf8').includes('"showLights"')).filter((f) => f !== 'lasvegas.json' && f !== 'chicago.json'), []); });
