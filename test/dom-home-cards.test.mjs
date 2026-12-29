// [1.5.1] The home's cards open their screens (owner: "Clicking achievements should open achievements. Shouldn't need to use a small “all” button"; "Clicking rider kit
// should open rider kit").
import { test, after } from 'node:test';
import assert from 'node:assert/strict';
import { bootApp } from './dom-app.mjs';

const page = await bootApp({ files: { 'routes/cities/index.json': { cities: [] } } });

const { $ } = page;
after(() => page.restore());

test('a click anywhere on the Achievements card opens Achievements', async () => {
  $('hubAchCount').click();
  await page.until(() => $('achievements').open, 4000, 'achievements open');
  $('achievements').close();
});
test('a click anywhere on the Rider kit card opens the kit', async () => {
  $('hubKitName').click();
  await page.until(() => $('kitDlg').open, 4000, 'kit open');
  $('kitDlg').close();
});
test('[1.5.2] no All or Change links; the kit card names your jersey and bike; a brand-new rider sees the next goal, greyed', async () => {
  $('profileBtn').click();   // [home, 29 Dec 2026] the rider page
  await page.until(() => / · /.test($('hubKitName').textContent), 4000, 'the kit');
  assert.match($('hubKitName').textContent, / · /, 'jersey · bike');
  assert.equal($('hubKitSum').textContent, '', 'none earned: no count');
  await page.until(() => $('hubAchList').querySelector('.ach-card'), 6000, 'the achievement card');
  assert.ok($('hubAch').hidden, '[menu clean-up] hidden until something is earned');
  const c = $('hubAchList').querySelector('.ach-card');
  assert.ok(c.classList.contains('todo'), 'nothing earned yet: the next goal');
  assert.match(c.textContent, /Goal/);
  assert.ok(c.querySelector('.ach-ic svg'));
  assert.match($('hubAchCount').textContent, /^0 of \d+ earned/);
});

test('[1.28.0] a row to swipe: the latest earned, then the goals nearest done (a map\'s you\'ve started too); no Next unlock card', async () => {
  assert.equal($('hubNext'), null);
  const { ACH_CARD } = await import('../js/app/home.js');
  const cards = () => [...$('hubAchList').querySelectorAll('.ach-row .ach-card')];
  assert.equal(cards().length, ACH_CARD.goals, 'a new rider: goals only');
  assert.equal(new Set(cards().map((c) => c.querySelector('b').textContent)).size, ACH_CARD.goals);
  const w = page.window, pid = w.JSON.parse(w.localStorage.getItem('bikefree.profiles.v1')).activeId, now = Date.now();
  w.localStorage.setItem(`bikefree.data.v1.achievements.${pid}`, JSON.stringify({ 'general-velo-boards': { unlockedAt: now - 864e5 }, 'general-velo-ftp': { unlockedAt: now - 2 * 864e5 },
    'alpedhuez-virages': { unlockedAt: null, progress: { visited: ['virage-21', 'virage-20', 'virage-19'] } } }));
  w.localStorage.setItem(`bikefree.kitSeen.${pid}`, JSON.stringify({ 'jersey-boards': now - 3600e3 }));
  page.document.dispatchEvent(new w.Event('bf:home'));
  await page.until(() => cards().length === 3 + ACH_CARD.goals, 6000, 'three earned, then the goals');
  assert.ok(!$('hubAch').hidden && !$('hubKit').hidden, 'earned something: shown');
  const c = cards();
  assert.match(c[0].textContent, /Boards/); assert.match(c[0].textContent, /Kit unlocked/);
  assert.match(c[1].textContent, /On the boards/);
  assert.ok(c.slice(0, 3).every((x) => !x.classList.contains('todo')) && c.slice(3).every((x) => x.classList.contains('todo') && /Goal/.test(x.textContent)));
  assert.ok(c.slice(3).every((x) => x.dataset.go), 'each goal opens something');
  assert.equal(c[3].dataset.go, 'map:alpedhuez');
  // (a goal opens what earns it, not the Achievements screen)
  const { goTo } = await import('../js/app/ach-go.js');
  await goTo('race');
  assert.equal($('setup').dataset.view, 'races');
  assert.equal(page.document.querySelector('[data-rtab].on').dataset.rtab, 'single');
  assert.equal($('achievements').open, false);
  $('homeLink').click();
  assert.match(c[3].textContent, /Les 21 Virages[\s\S]*\d+ \/ 21 · Alpe d'Huez/);
});

test('[1.5.2] the Achievements screen: a Recent section and a category filter (type, place, levels, kit)', async () => {
  $('achBtn').click();
  await page.until(() => $('achList').querySelector('.ach-recent .ach-r') && $('achCat').options.length > 5, 8000, 'the screen with Recent');
  const opts = [...$('achCat').options].map((o) => o.value);
  for (const v of ['cat:climb', 'cat:sights', 'place:general', 'cat:level', 'cat:kit']) assert.ok(opts.includes(v), v);
  const pick = (v) => { $('achCat').value = v; $('achCat').dispatchEvent(new page.window.Event('change')); };
  pick('cat:kit');
  const shown = () => [...$('achList').querySelectorAll('.ach')].filter((a) => !a.hidden);
  assert.ok(shown().length >= 1 && shown().every((a) => a.dataset.cat === 'kit'));
  pick('cat:climb');
  assert.ok(shown().every((a) => a.dataset.cat === 'climb'));
  pick('place:general');
  assert.ok([...$('achList').querySelectorAll('.ach-sec')].filter((s) => !s.hidden).every((s) => ['general', 'recent'].includes(s.dataset.place)));
  pick('');
  $('achievements').close();
  assert.deepEqual(page.errors.map(String), []);
});
