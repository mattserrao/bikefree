// [1.5.1] The home's cards open their screens (owner: "clicking next unlock should open player customization existing
// menu"; "Clicking achievements should open achievements. Shouldn't need to use a small “all” button"; "Clicking rider kit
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
test('the Next unlock card opens the kit at the slot of its item', async () => {
  await page.until(() => !$('hubNext').hidden, 6000, 'a next unlock shown');
  const slot = $('hubNext').dataset.slot;
  assert.ok(slot);
  $('hubNext').querySelector('b').click();
  await page.until(() => $('kitDlg').open, 4000, 'kit open');
  const on = $('kitTabs').querySelector('button.on');
  assert.equal(on?.dataset.slot, $('kitTabs').querySelector(`button[data-slot="${slot}"]`) ? slot : 'jersey');
  $('kitDlg').close();
  assert.deepEqual(page.errors.map(String), []);
});

test('[1.5.2] no All or Change links; the kit card names your jersey and bike; a brand-new rider sees the next goal, greyed', async () => {
  assert.equal($('hubAchAll'), null); assert.equal($('hubKitBtn'), null);
  assert.match($('hubKitName').textContent, / · /, 'jersey · bike');
  assert.match($('hubKitSum').textContent, /of \d+ items earned/);
  await page.until(() => $('hubAchList').querySelector('.ach-card'), 6000, 'the achievement card');
  const c = $('hubAchList').querySelector('.ach-card');
  assert.ok(c.classList.contains('todo'), 'nothing earned yet: the next goal');
  assert.match(c.textContent, /Next goal/);
  assert.ok(c.querySelector('.ach-ic svg'));
  assert.match($('hubAchCount').textContent, /^0 of \d+ earned/);
});

test('[1.5.2] the latest five, one at a time, turning by themselves (achievements, levels, kit unlocks)', async () => {
  const w = page.window, pid = w.JSON.parse(w.localStorage.getItem('bikefree.profiles.v1')).activeId, now = Date.now();
  w.localStorage.setItem(`bikefree.data.v1.achievements.${pid}`, JSON.stringify({ 'general-velo-boards': { unlockedAt: now - 864e5 }, 'general-velo-ftp': { unlockedAt: now - 2 * 864e5 } }));
  w.localStorage.setItem(`bikefree.kitSeen.${pid}`, JSON.stringify({ 'jersey-boards': now - 3600e3 }));
  page.document.dispatchEvent(new w.Event('bf:home'));
  await page.until(() => $('hubAchList').querySelectorAll('.ach-slide').length === 3, 6000, 'three in the feed');
  const slides = [...$('hubAchList').querySelectorAll('.ach-slide')];
  assert.match(slides[0].textContent, /Boards/); assert.match(slides[0].textContent, /Kit unlocked/);
  assert.match(slides[1].textContent, /On the boards/);
  assert.equal($('hubAchList').querySelectorAll('.ach-dots i').length, 3);
  assert.ok(slides[0].classList.contains('on'));
  const { ACH_CARD } = await import('../js/app/home.js');
  assert.equal(ACH_CARD.n, 5);
  // (it turns by itself: each slide its turn in one CSS animation, no timer)
  const slidesNow = [...$('hubAchList').querySelectorAll('.ach-slide')];
  assert.ok($('hubAchList').classList.contains('rotating'));
  slidesNow.forEach((el, i) => assert.match(el.style.animation, new RegExp(`achRot3 ${3 * ACH_CARD.everyS}s ${i * ACH_CARD.everyS}s infinite`)));
  assert.ok(page.document.getElementById('achRotCss3'), 'its keyframes');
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
