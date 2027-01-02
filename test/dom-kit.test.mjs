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
  $('hpEdit').click();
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

test('[1.3.0] the bike\'s tabs: frame shapes and wheels drawn, the default worn, a locked one says how; tape worn; flags shown', async () => {
  $('hpEdit').click();
  $('pdKit').click();
  const tabs = [...$('kitTabs').querySelectorAll('button[data-slot]')].map((b) => b.dataset.slot);
  for (const s of ['bike', 'frame', 'wheelset', 'wheels', 'tyres', 'tape', 'gloves']) assert.ok(tabs.includes(s), s);
  $('kitTabs').querySelector('[data-slot="bike"]').click();
  const items = [...$('kitGrid').querySelectorAll('.kit-item')];
  assert.deepEqual(items.map((b) => b.dataset.id), ['bike-road', 'bike-aero', 'bike-climb', 'bike-steel', 'bike-tt', 'bike-track']);
  assert.ok(items[0].classList.contains('on') && items[0].querySelector('.kit-sw').classList.contains('drawn'));
  items[4].click();
  assert.match($('kitDetail').textContent, /hard/);
  assert.equal(playerKit().bike, 'road');
  $('kitTabs').querySelector('[data-slot="tape"]').click();
  $('kitGrid').querySelector('[data-id="tape-white"]').click();   // (free)
  assert.equal(playerKit().tape.a, '#efeee9');
  $('kitDlg').close();
  const { renderFlags, FLAGS } = await import('../js/app/flags.js');
  await renderFlags();
  assert.ok($('pdFlags').querySelectorAll('.flag').length < FLAGS.length, 'the earned ones only');
  assert.deepEqual(page.errors.map(String).filter((e) => !/WebGLRenderer/.test(e)), [], '(the 3D preview has no WebGL here)');
});

test('[1.3.1] the emotes: a tab in the kit screen (played, not worn); the ride screen\'s list — earned ones on, locked ones saying how', async () => {
  $('hpEdit').click();
  $('pdKit').click();
  $('kitTabs').querySelector('[data-slot="emote"]').click();
  const items = [...$('kitGrid').querySelectorAll('.kit-item')];
  assert.equal(items.length, 21);
  assert.ok(!items[0].classList.contains('locked') && !items[1].classList.contains('locked') && items[6].classList.contains('locked'));
  items[0].click();
  assert.match($('kitDetail').textContent, /key 1/);
  $('kitDlg').close();
  $('emoteBtn').click();
  const menu = $('emoteMenu');
  assert.equal(menu.hidden, false);
  const bs = [...menu.querySelectorAll('button[data-emote]')];
  assert.deepEqual(bs.map((b) => b.dataset.emote), ['armsUp', 'wave', 'fistPump', 'pointSky', 'zip', 'crossedArms', 'bow', 'bacio', 'sante', 'inti', 'ole', 'taiko', 'syrtaki', 'whistle', 'poling', 'jodel', 'penguin', 'roo', 'the', 'view', 'thunder']);
  assert.deepEqual(bs.map((b) => b.disabled), [false, false, true, true, true, true, true, true, true, true, true, true, true, true, true, true, true, true, true, true, true]);
  assert.match(bs[6].title, /Grand Tour des Brumes/);
  $('emoteBtn').click();
  assert.equal(menu.hidden, true);
  assert.deepEqual(page.errors.map(String).filter((e) => !/WebGLRenderer/.test(e)), []);
});

test('[1.3.2] the Team tab: your team\'s name and code (letters only, three), your teammates\' jersey, your flag (earned ones only)', async () => {
  const { myTeam } = await import('../js/app/team.js');
  assert.equal(myTeam().code, 'BKF', 'the default');
  $('hpEdit').click();
  $('pdKit').click();
  $('kitTabs').querySelector('[data-slot="team"]').click();
  const name = $('teamName'), code = $('teamCode');
  name.value = 'Atelier Brumes'; name.dispatchEvent(new page.window.Event('change', { bubbles: true }));
  assert.deepEqual([myTeam().name, myTeam().code], ['Atelier Brumes', 'ATE'], 'a name: its code');
  code.value = 'a-t9b'; code.dispatchEvent(new page.window.Event('input', { bubbles: true })); assert.equal(code.value, 'ATB');
  code.dispatchEvent(new page.window.Event('change', { bubbles: true }));
  assert.equal(myTeam().code, 'ATB');
  $('kitGrid').querySelector('[data-team-jersey="jersey-schoeller"]').click();
  assert.equal(myTeam().jersey, 'jersey-schoeller');
  assert.ok($('kitGrid').querySelector('[data-team-jersey="jersey-schoeller"]').classList.contains('on'));
  const flags = [...$('kitGrid').querySelectorAll('[data-team-flag]')];
  assert.equal(flags.length, 41, 'none and the forty');
  assert.ok(flags.slice(1).every((b) => b.disabled), 'no flag earned yet');
  const { raceTeam } = await import('../js/app/team.js');
  assert.equal(raceTeam().kit.jersey.logo, 'schoeller');
  $('kitDlg').close();
});

test('[1.30.0] an item tapped: a locked one says how to unlock it and takes you there; an earned one says how and when', async () => {
  const w = page.window, pid = profiles.active.id, tab = (s) => $('kitTabs').querySelector(`[data-slot="${s}"]`).click(), tap = (id) => $('kitGrid').querySelector(`[data-id="${id}"]`).click();
  const says = () => $('kitDetail').textContent;
  tab('jersey'); tap('jersey-lacets');
  assert.match(says(), /Les Lacets[\s\S]*Locked[\s\S]*How to unlock it[\s\S]*Finish the Alpe/);
  assert.equal($('kitDetail').querySelector('[data-kit-go]').dataset.kitGo, 'map:alpedhuez');
  tab('socks'); tap('socks-fluo');
  assert.match(says(), /Reach level 7[\s\S]*Level 1 now · [\d,]+ XP to go/);
  w.localStorage.setItem(`bikefree.data.v1.achievements.${pid}`, w.JSON.stringify({ 'alpedhuez-stage': { unlockedAt: new Date(2026, 4, 3, 12).getTime() } }));
  await refreshKit();
  tab('jersey'); tap('jersey-lacets');
  assert.match(says(), /Wearing[\s\S]*How you earned it[\s\S]*Finish the Alpe[\s\S]*2026/);
  tap('jersey-bikefree'); assert.match(says(), /Yours from the start/);
});

test('[1.29.0] All / Unlocked: only what\'s earned, kept between tabs and remembered; not on the Team tab', () => {
  const w = page.window, tab = (s) => $('kitTabs').querySelector(`[data-slot="${s}"]`).click(), items = () => [...$('kitGrid').querySelectorAll('.kit-item')];
  const btn = (k) => $('kitShow').querySelector(`[data-show="${k}"]`);
  tab('jersey');
  const all = items().length, mine = items().filter((i) => !i.classList.contains('locked')).length;
  assert.ok(mine > 0 && mine < all);
  assert.equal(btn('all').textContent, `All ${all}`); assert.equal(btn('unlocked').textContent, `Unlocked ${mine}`);
  btn('unlocked').click();
  assert.equal(items().length, mine); assert.ok(items().every((i) => !i.classList.contains('locked')));
  assert.equal(btn('unlocked').getAttribute('aria-pressed'), 'true');
  tab('helmet'); assert.ok(items().length && items().every((i) => !i.classList.contains('locked')));
  assert.equal(w.localStorage.getItem('bikefree.kitShow'), 'unlocked');
  tab('team'); assert.equal($('kitShow').hidden, true);
  tab('jersey'); assert.equal($('kitShow').hidden, false);
  btn('all').click(); assert.equal(items().length, all);
});

test('[1.29.0] the turntable: turns by itself, a drag takes it over, a throw dies away, the tip is kept in bounds', async () => {
  const { makeSpin } = await import('../js/app/kit-ui.js');
  const w = page.window, c = page.document.createElement('canvas');
  let held = 0;
  const s = makeSpin(c, () => held++);
  const ev = (type, x, y, t) => { const e = new w.Event(type); Object.assign(e, { pointerId: 1, button: 0, clientX: x, clientY: y }); Object.defineProperty(e, 'timeStamp', { value: t }); c.dispatchEvent(e); };
  s.step(1); assert.ok(s.yaw > 0, 'turning by itself');
  const y0 = s.yaw;
  ev('pointerdown', 100, 100, 1000); s.step(1); assert.equal(s.yaw, y0, 'held: still');
  ev('pointermove', 185, 100, 1016);
  assert.ok(Math.abs(s.yaw - y0 - Math.PI / 2) < 1e-6, 'a quarter of the picture: a quarter turn');
  ev('pointermove', 185, 5000, 1032); assert.ok(s.pitch <= 1.1);
  ev('pointermove', 205, 5000, 1048); ev('pointerup', 205, 5000, 1050);
  const y1 = s.yaw; s.step(.1); assert.ok(s.yaw > y1, 'thrown: carries on');
  for (let i = 0; i < 100; i++) s.step(.1);
  const y2 = s.yaw; s.step(.1); assert.ok(Math.abs(s.yaw - y2) < 1e-6, 'then stops, and stays');
  assert.equal(held, 1);
  const y3 = s.yaw; s.dispose(); ev('pointerdown', 0, 0, 2000); ev('pointermove', 90, 0, 2016); assert.equal(s.yaw, y3, 'closed: lets go');
});

test('[new riders] the Person tab: who you ride as, his build, head, glasses and socks; kept with the profile and worn at once', async () => {
  const click = (q) => $('kitGrid').querySelector(q).click(), b = () => playerKit().body; $('hpEdit').click(); $('pdKit').click(); $('kitTabs').querySelector('[data-slot="person"]').click(); assert.ok($('kitShow').hidden && $('kitGrid').querySelectorAll('[data-body="face"]').length === 8);
  click('[data-value="f3"]'); click('[data-value="strong"]'); click('[data-value="cap"]'); click('[data-body="noGlasses"][data-value="1"]'); click('[data-value="high"]'); assert.deepEqual([b().face, b().shape, b().build, b().headwear, b().noGlasses, b().socks], ['f3', 'woman', 1, 'cap', true, 'high']); assert.equal(profiles.active.face, 'f3');
  click('[data-body="noGlasses"][data-value=""]'); click('[data-body="headwear"][data-value=""]'); assert.deepEqual([b().headwear, b().noGlasses], ['', false]); profiles.update(profiles.active.id, { face: '', build: '', socks: '' }); $('kitTabs').querySelector('[data-slot="jersey"]').click(); $('kitDlg').close();
});

test('[rider body] the Hair tab: a style and a colour, kept with the profile and worn at once', async () => {
  const click = (q) => $('kitGrid').querySelector(q).click(); $('hpEdit').click(); $('pdKit').click(); $('kitTabs').querySelector('[data-slot="hair"]').click();
  assert.ok($('kitShow').hidden && $('kitGrid').querySelector('[data-hair=""]').classList.contains('on') && !$('kitGrid').querySelector('[data-hair-color].on')); click('[data-hair="braid"]'); click('[data-hair-color="red"]');
  assert.equal(profiles.active.hair, 'braid'); assert.equal(profiles.active.hairColor, 'red'); assert.equal(playerKit().body.hair, 'braid'); assert.equal(playerKit().body.color, '#9a3f1c'); click('[data-hair=""]'); assert.equal(playerKit().body.hair, ''); $('kitTabs').querySelector('[data-slot="jersey"]').click(); assert.ok(!$('kitShow').hidden); $('kitDlg').close();
});
