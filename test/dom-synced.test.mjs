// [1.30.0] What a sync brings down is shown in place: no reload of the page (owner: "shortly after it loads it refreshes once").
import { test, after } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { bootApp } from './dom-app.mjs';

const page = await bootApp({ files: { 'routes/cities/index.json': { cities: [] } } });
const { $ } = page;
after(() => page.restore());

test('the account sync never reloads the page', () => {
  const src = readFileSync(new URL('../js/app/account-ui.js', import.meta.url), 'utf8'), fn = src.slice(src.indexOf('export async function syncNow'), src.indexOf('\nif (config)'));
  assert.ok(fn.includes('applySynced')); assert.ok(!/location\.reload/.test(fn));
});
test('settings, the rider and the kit from another device: on the screen, and kept', async () => {
  const { applySynced } = await import('../js/app/synced.js');
  const { settings } = await import('../js/app/core.js');
  const { playerKit } = await import('../js/kit/current.js');
  const w = page.window, p = page.bike.profiles.active, LS = w.localStorage;
  const was = settings.units, to = was === 'imperial' ? 'metric' : 'imperial';
  LS.setItem('bikefree.settings.v1', JSON.stringify({ ...JSON.parse(LS.getItem('bikefree.settings.v1') || '{}'), units: to }));
  LS.setItem(`bikefree.kit.${p.id}`, JSON.stringify({ jersey: 'jersey-schoeller' }));
  Object.assign(p, { name: 'Ana', ftp: 251 });
  await applySynced({ pulled: 3, library: 1 });
  assert.equal(settings.units, to); assert.equal(settings.ftp, 251);
  $('profileBtn').click();
  await page.until(() => $('hpName').textContent === 'Ana' && /FTP 251/.test($('hpFacts').textContent), 4000, 'the profile card');
  await page.until(() => playerKit().jersey.logo === 'schoeller', 4000, 'the kit');
  assert.equal(JSON.parse(LS.getItem('bikefree.settings.v1')).units, to, 'not written over by the old settings');
  assert.deepEqual(page.errors.map(String), []);
});
