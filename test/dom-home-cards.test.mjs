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
