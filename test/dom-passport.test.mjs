// [passport, 27 Dec 2026] The flags open the passport (js/app/passport-ui.js): stamps, a country's page, Ride.
import { test, after } from 'node:test';
import assert from 'node:assert/strict';
import { bootApp } from './dom-app.mjs';

const page = await bootApp({ files: { 'routes/cities/index.json': { cities: [] } } });
const { $ } = page;
after(() => page.restore());

test('a flag opens the passport at its stamp; the country\'s page lists its routes, what is left to earn, and Ride opens the route', async () => {
  const store = await import('../js/store.js'), me = page.bike.profiles.active.id;
  await store.saveRide({ id: 'pp-1', name: 'Tempo', onRoute: 'Paris', mode: 'workout', startedAt: Date.now(), profileId: me, summary: { distanceM: 9000, timerS: 1800, ascentM: 40 }, samples: [] });
  const { renderFlags } = await import('../js/app/flags.js'), have = await renderFlags();
  assert.ok(have.has('FR'), 'a workout on a route counts');
  assert.equal($('pdFlags').querySelectorAll('.flag').length, 1, 'the earned ones only'); assert.doesNotMatch($('pdFlags').textContent, /passport/i);
  $('pdFlags').querySelector('.flag[data-code="FR"]').click();
  await page.until(() => $('passportDlg').open, 3000, 'the passport');
  assert.equal($('profileDlg').open, false, 'not the profile card behind it');
  const fr = $('passBook').querySelector('[data-pass="FR"]');
  assert.ok(fr.classList.contains('been') && fr.classList.contains('lit'));
  fr.click();
  assert.match($('passBook').textContent, /First ride/); assert.match($('passBook').textContent, /1 of 5 ridden/);
  await page.until(() => /Achievements to earn/.test($('passBook').textContent) && /Kit to earn/.test($('passBook').textContent), 4000, 'what is left to earn');
  $('passBack').click();
  $('passShow').querySelector('[data-show="been"]').click();
  assert.match($('passShow').textContent, /Been 1/);
  $('passNext').disabled || $('passNext').click();
  $('passBook').querySelector('[data-pass="FR"]').click();
  $('passBook').querySelector('[data-pass-ride="builtin-park-paris"]').click();
  await page.until(() => !$('passportDlg').open, 2000, 'closed');
  const { currentView } = await import('../js/app/home.js');
  await page.until(() => currentView() === 'routes', 3000, 'the route');
  assert.deepEqual(page.errors.map(String), []);
});
