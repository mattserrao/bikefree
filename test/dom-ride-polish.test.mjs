// [1.4.0] The ride's polish (owner: loading tips "such as race commands"; achievements to "linger 2x as long", a bigger
// card with its icon; the HUD's pieces aligned: one grid, one-width right column, an aligned bottom row): test/dom-app.mjs.
import { test, after } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { bootApp } from './dom-app.mjs';

const page = await bootApp({ files: { 'routes/cities/index.json': { cities: [] } } });
after(() => page.restore());
const { tipsFor, showTips, TIPS } = await import('../js/app/load-tips.js');
const { achievementToast, ACH_TOAST, ACH_ICONS } = await import('../js/app/ach-toast.js');

test('loading tips: race calls only in a race (one first), the rest — keys, things to try — always', () => {
  const off = tipsFor(null, false), on = tipsFor(null, true);
  assert.ok(!off.some(([k]) => k === 'race'));
  assert.equal(on[0][0], 'race');
  assert.ok(off.some(([k]) => k === 'keys') && off.some(([k]) => k === 'try'));
  assert.ok(TIPS.everyS >= 5);
  const el = page.document.createElement('p');
  showTips(el, null); assert.match(el.innerHTML, /<b>/); showTips(null);
});

test('an achievement: a card with its icon, on screen twice as long as before (14 s), three at most', () => {
  assert.equal(ACH_TOAST.showS, 14);
  for (let i = 0; i < 5; i++) achievementToast({ name: `A${i}`, description: 'd', icon: 'velodrome' });
  const cards = page.document.querySelectorAll('.ach-toast');
  assert.equal(cards.length, ACH_TOAST.max);
  assert.ok(cards[0].querySelector('.ach-ic svg'));
  assert.ok(ACH_ICONS.velodrome && ACH_ICONS.medal);
});

test('the HUD grid: one width for the right column, the minimap\'s bottom on the strip\'s', () => {
  const src = readFileSync(new URL('../css/style.css', import.meta.url), 'utf8');
  assert.match(src, /--hud-col:\s*252px/);
  assert.match(src, /\.hud-right[^}]*width:\s*var\(--hud-col\)/);
  assert.match(src, /\.minimap[^}]*bottom:\s*var\(--hud-strip-bottom/);
});
