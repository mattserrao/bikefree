// The new engine as a phone's test (js/engine/phone-test.js): off unless switched on, only where it is named, and never twice after the page died with it.
import test from 'node:test'; import assert from 'node:assert/strict';
const box = new Map(); globalThis.localStorage = { getItem: (k) => box.get(k) ?? null, setItem: (k, v) => box.set(k, String(v)), removeItem: (k) => box.delete(k) };
Object.defineProperty(globalThis, 'navigator', { value: { userAgent: 'iPhone Mobile', maxTouchPoints: 5 }, configurable: true });
const { phoneTestBegin, phoneTestEnd, phoneTestDied } = await import('../js/engine/phone-test.js'), { engineFor } = await import('../js/engine/routes.js');
const R = (id) => ({ id, sceneUrl: 'x' }), on = { engine: 'new', phoneEngine: true };
test('a phone rides Classic unless its rider switched the test on, and only on the routes it is for', () => {
  assert.equal(engineFor(R('pghoakland'), { engine: 'new' }), false); assert.equal(engineFor(R('stelvio'), on), false); assert.equal(engineFor(R('pghoakland'), on), true);
});
test('a page that died with it: Classic at the next start, told once; an ordinary end leaves no mark', () => {
  phoneTestBegin(); assert.equal(engineFor(R('pghoakland'), on), true); phoneTestEnd(); assert.equal(phoneTestDied(), false);
  box.set('bikefree.phoneEngine.running', '1'); assert.equal(engineFor(R('pghoakland'), on), false); assert.equal(phoneTestDied(), true); assert.equal(phoneTestDied(), false);
});
