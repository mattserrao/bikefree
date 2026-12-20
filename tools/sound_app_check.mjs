#!/usr/bin/env node
// [1.32.0] The menu's music and the events in the app (headless Chrome, a demo ride on the velodrome, a race): nothing before
// a click; the music from it, louder after its lift; Settings › Sound turns it off and on; a ride fades it; the race's
// countdown with its GO at the start line; the finish; the music again on the menu. Exits 1 on a failure.
//   node tools/sound_app_check.mjs [--shot file.png] [--route id]
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
import { serve, findChrome } from './lib/harness.mjs';
const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..');
const arg = (k, d) => (process.argv.includes(k) ? process.argv[process.argv.indexOf(k) + 1] : d);
const { server } = await serve(ROOT), base = `http://127.0.0.1:${server.address().port}`;
const { chromium } = await import('playwright-core');
const browser = await chromium.launch({ executablePath: findChrome(), args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const page = await (await browser.newContext({ viewport: { width: 1000, height: 760 }, serviceWorkers: 'block' })).newPage();
page.setDefaultTimeout(240000);
const errors = [], fails = [], ok = (c, m) => { console.log(`${c ? 'ok  ' : 'FAIL'} ${m}`); if (!c) fails.push(m); };
page.on('pageerror', (e) => errors.push((e.stack || e.message).split('\n').slice(0, 2).join(' | ')));
await page.addInitScript(() => {
  const k = 'bikefree.settings.v1', s = JSON.parse(localStorage.getItem(k) || '{}');
  if (!s.soundCheck) localStorage.setItem(k, JSON.stringify({ ...s, soundCheck: true, race: { on: true, size: 10, mode: 'ffa', difficulty: 'easy' }, worldQuality: 'low' }));
  window.__played = [];
  const start = AudioBufferSourceNode.prototype.start, conn = AudioNode.prototype.connect;
  AudioBufferSourceNode.prototype.start = function (t, from = 0) { window.__played.push({ s: +this.buffer.duration.toFixed(2), loop: this.loop, from, at: performance.now() }); if (this.loop) { window.__menuEnded = false; this.addEventListener('ended', () => { window.__menuEnded = true; }); } return start.apply(this, arguments); };
  AudioNode.prototype.connect = function (d, ...a) { if (d instanceof AudioDestinationNode) { const n = this.context.createAnalyser(); n.fftSize = 32768; window.__an = n; conn.call(this, n); } return conn.call(this, d, ...a); };
  window.__level = () => { if (!window.__an) return -99; const b = new Float32Array(32768); window.__an.getFloatTimeDomainData(b); return Math.round(10 * Math.log10(b.reduce((q, x) => q + x * x, 0) / b.length + 1e-10)); };
});
const level = () => page.evaluate(() => window.__level()), played = () => page.evaluate(() => window.__played);
const click = (sel) => page.evaluate((q) => document.querySelector(q).click(), sel);
await page.goto(`${base}/index.html`); await page.waitForTimeout(2500);
ok(!(await played()).length, 'silent before the first click');
await page.mouse.click(5, 755); await page.waitForTimeout(4000);
let p = await played(); ok(p.length === 1 && p[0].loop && p[0].s > 80, `the menu's music starts with a click (${JSON.stringify(p)})`);
const soft = await level(); await page.waitForTimeout(12000); const full = await level();
ok(soft > -60 && full > soft + 4, `it grows: ${soft} dB at 4 s, ${full} dB at 16 s`);
await click('#settingsBtn'); await page.click('[data-stab="sound"]'); await page.waitForTimeout(300);
if (arg('--shot')) await page.screenshot({ path: arg('--shot') });
await page.click('input[name=menuMusic]'); await page.waitForTimeout(1600); ok(await level() < -70, 'menu music off: silent');
await page.click('input[name=menuMusic]'); await page.waitForTimeout(2500); ok(await level() > -60, 'and on again');
await page.click('input[name=sound]'); await page.waitForTimeout(1600); ok(await level() < -70, 'all sound off: silent');
ok(await page.evaluate(() => JSON.parse(localStorage.getItem('bikefree.settings.v1')).sound === false), 'saved');
await page.click('input[name=sound]'); await page.waitForTimeout(800);
await page.evaluate(() => document.getElementById('settings').close());
// a race, brought near (started as js/app/races-view.js does)
await click('#demoBtn');
await page.evaluate(async (id) => {
  const M = await import('/js/app/routes-menu.js'), L = await import('/js/app/route-loading.js'), O = await import('/js/app/route-options.js'), Ra = await import('/js/app/race-ui.js');
  O.showPane('route'); M.setSelectedRouteId(id); await L.previewSelectedRoute();
  window.__played.length = 0;
  window.bikefree.session.demoSpeedMps = 0;   // (held at the start until the race is timed)
  Ra.armRace(true); (await import('/js/app/ride-screen.js')).startRide();
}, arg('--route', 'builtin-velodrome'));
await page.waitForFunction(() => window.bikefree?.race && document.getElementById('loadScreen').hidden, null, { polling: 500 });
await page.waitForTimeout(3000); {
  // (the rider may be rolling already: an event may sound, but the menu's source has ended)
  const menu = await page.evaluate(async () => { const { sound } = await import('/js/sound.js'); return { playing: !!sound.menu, wanted: sound.wantMenu, ended: window.__menuEnded, level: window.__level(), events: window.__played.filter((x) => !x.loop).map((x) => x.s) }; });
  console.log(JSON.stringify(menu));
  ok(!menu.playing && !menu.wanted && menu.ended && (menu.level < -70 || menu.events.length > 0), 'a ride: the music has gone');
}
await page.evaluate(() => { const w = window.bikefree.world; if (w) w._draw = () => {}; });
const r = await page.evaluate(async () => {
  const { session, race } = window.bikefree, sleep = (ms) => new Promise((q) => setTimeout(q, ms)); let on = null;
  session.demoSpeedMps = 8; session.start?.();
  for (let i = 0; i < 1200 && race.phase === 'neutral'; i++) await sleep(50);
  on = performance.now(); await sleep(3500);
  const c = window.__played.find((x) => Math.abs(x.s - 6.43) < .1);
  // a rival's attack (twice: heard once), then the last kilometer (of a race made long enough for one)
  const heard = (d) => window.__played.filter((x) => Math.abs(x.s - d) < .04).length, line = race.startLineM, end = race.finishM;
  window.__played.length = 0; race._event('attack', 'A rival attacks'); await sleep(4500); race._event('attack', 'Another'); await sleep(3000);
  const attacks = heard(3.17);
  race.startLineM = line - 1000; race.finishM = session.routeRidden + 990; await sleep(4000); const lastKm = heard(4.95);
  race.startLineM = line; race.finishM = end;
  for (const b of race.bots) { b.s = Math.min(b.s, session.routeRidden - 60); }
  race.finishM = session.routeRidden + 20;
  for (let i = 0; i < 400 && race.user.finishT == null; i++) await sleep(50);
  await sleep(800);
  const place = race.result().place, has = (d) => window.__played.some((x) => Math.abs(x.s - d) < .1);
  for (let i = 0; i < 240 && !has(18.65); i++) await sleep(250);
  const podium = has(18.65), scene = !document.getElementById('ceremony')?.hidden; document.getElementById('cerSkip')?.click(); await sleep(3000);
  const quiet = window.__level();
  return { attacks, lastKm, place, win: has(5.69), podium, scene, quiet, phase: race.phase, line: race.startLineM, goOff: c ? +(((c.at + (3 - c.from) * 1000) - on) / 1000).toFixed(2) : null, from: c?.from, finish: window.__played.some((x) => Math.abs(x.s - 5.71) < .012), played: window.__played.map((x) => [x.s, x.from]) };
});
console.log(JSON.stringify(r));
ok(r.goOff != null && Math.abs(r.goOff) < .6, `the countdown's GO ${r.goOff} s from the start line`);
ok(r.attacks === 1, `an attack is heard, and the next one soon after isn't (${r.attacks})`);
ok(r.lastKm === 1, `the last kilometer is heard once (${r.lastKm})`);
ok(r.place === 1 && r.win && !r.finish, 'a win is heard, in place of the finish');
ok(r.podium && r.scene, 'the podium has its music');
ok(r.quiet < -60, `and it stops with a skip (${r.quiet} dB)`);
await page.evaluate(() => { document.querySelectorAll('dialog[open]').forEach((d) => d.close()); window.__played.length = 0; });
await page.evaluate(() => document.dispatchEvent(new Event('bf:ride-closed'))); await page.waitForTimeout(2500);
p = await played(); ok(p.some((x) => x.loop && x.s > 80), 'back on the menu: the music again, from its opening');
ok(!errors.length, `no page errors ${errors.join(' || ').slice(0, 400)}`);
await browser.close(); server.close();
process.exit(fails.length ? 1 : 0);
