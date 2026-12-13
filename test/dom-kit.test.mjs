// [rider kit, 13 Dec 2026] The kit in the page: the profile's kit button opens the picker; a new rider has the defaults,
// the rest locked with how to earn them; an earned item (KM18's achievement) can be worn and is handed to the worlds.
import { test, after } from 'node:test';
import assert from 'node:assert/strict';
import { bootApp } from './dom-app.mjs';

const page = await bootApp({ files: { 'routes/cities/index.json': { cities: [] } } });
const { $ } = page;
const { profiles } = page.bike;
after(() => page.restore());
const { dataStore } = await import('../js/data/index.js');
const { refreshKit } = await import('../js/app/kit-ui.js');
const { playerKit } = await import('../js/kit/current.js');

test('the picker: defaults worn, locked items say how; earning KM18 unlocks the tricolour, which can be worn', async () => {
  assert.deepEqual(page.errors.map(String), [], 'errors while booting');
  await refreshKit();
  assert.equal(playerKit().jersey.a, '#ff7a1a');
  $('profileBtn').click();
  $('pdKit').click();
  assert.ok($('kitDlg').open);
  const tri = $('kitGrid').querySelector('[data-id="jersey-tricolor"]');
  assert.ok(tri.classList.contains('locked'));
  tri.click();
  assert.match($('kitDetail').textContent, /KM18/);
  assert.equal(playerKit().jersey.a, '#ff7a1a', 'a locked item is not worn');
  await dataStore().unlockAchievement(profiles.active.id, 'km18-km18');
  await refreshKit();
  $('kitTabs').querySelector('[data-slot="shorts"]').click(); $('kitTabs').querySelector('[data-slot="jersey"]').click();
  $('kitGrid').querySelector('[data-id="jersey-tricolor"]').click();
  assert.equal(playerKit().jersey.pattern, 'bands3');
  assert.ok($('kitGrid').querySelector('[data-id="jersey-tricolor"]').classList.contains('on'));
  $('kitDlg').close();
});
