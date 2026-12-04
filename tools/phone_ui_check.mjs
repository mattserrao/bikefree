#!/usr/bin/env node
// The app's menu and ride screen on a phone (and the menu on a laptop), in headless Chrome. Exits 1 on a failure.
// ([2 Dec, user: "On mobile, no longer a pause button. On both platforms, main menu is defaulting to PGH map instead
//  of globe"]) Checks:
//   - the menu opens on all places (the US map), not a picked place's map — phone and laptop
//   - on a phone, riding (Demo, the default route): 4.5 s after a tap the pause button is still shown (a tap's
//     compatibility mousemove used to start the mouse-idle fade)
//   - no page errors
// Shots in tools/.cache/phone-ui/.   node tools/phone_ui_check.mjs [--landscape]
import { mkdirSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
import { serve, findChrome } from './lib/harness.mjs';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..');
const OUT = join(ROOT, 'tools/.cache/phone-ui'); mkdirSync(OUT, { recursive: true });
const land = process.argv.includes('--landscape');
const { server } = await serve(ROOT);
const base = `http://127.0.0.1:${server.address().port}`;
const { chromium } = await import('playwright-core');
const browser = await chromium.launch({ executablePath: findChrome(), args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const fails = [];
const menuOn = async (page, what) => {
  await page.goto(`${base}/index.html`);
  await page.waitForFunction(() => document.querySelector('#placeMap .pm-svg'), null, { timeout: 120000 });
  await page.waitForTimeout(1500);
  await page.screenshot({ path: join(OUT, `menu-${what}.png`) });
  const m = await page.evaluate(() => ({ us: !document.getElementById('pmUS')?.hidden, place: document.getElementById('pmPlace')?.hidden ? null : document.getElementById('pmName')?.textContent }));
  if (!m.us || m.place) fails.push(`${what}: the menu opened on ${m.place || 'no US map'}, not all places`);
  // (3 Dec, user: "fix the label issue" — on a phone Big Sur's label lay under Hetch Hetchy's): no pin label over
  // another label or a pin, and no pin under the map's buttons ("+ Add a GPX route")
  const clash = await page.evaluate(() => {
    const vis = (e) => e.offsetParent !== null && e.getClientRects().length;
    const R = (e) => e.getBoundingClientRect(), hit = (a, b, pad = 1) => a.left < b.right - pad && a.right > b.left + pad && a.top < b.bottom - pad && a.bottom > b.top + pad;
    const pins = [...document.querySelectorAll('#pmUS .pm-pin, .pm-eu .pm-pin')].filter(vis).map((p) => ({ name: p.title.split(' · ')[0], dot: R(p.querySelector('.pm-dot')), lab: p.querySelector('.pm-label') ? R(p.querySelector('.pm-label')) : null }));
    const btns = [...document.querySelectorAll('.pm-add, .pm-back')].filter(vis).map(R), out = [];
    for (const a of pins) {
      for (const b of pins) if (a !== b) {
        if (a.lab && hit(a.lab, b.dot)) out.push(`${a.name}'s label over ${b.name}'s pin`);
        if (a.lab && b.lab && a.name < b.name && hit(a.lab, b.lab)) out.push(`${a.name} / ${b.name} labels overlap`);
      }
      for (const r of btns) { if (hit(a.dot, r, 0)) out.push(`${a.name}'s pin under a button`); if (a.lab && hit(a.lab, r)) out.push(`${a.name}'s label under a button`); }
    }
    return out;
  });
  for (const c of clash) fails.push(`${what}: ${c}`);
  return m;
};
const errorsOf = (page) => { const e = []; page.on('pageerror', (x) => e.push((x.stack || x.message).split('\n').slice(0, 3).join(' | '))); return e; };

// a laptop: the menu
{ const ctx = await browser.newContext({ viewport: { width: 1280, height: 800 }, serviceWorkers: 'block' });
  const page = await ctx.newPage(), errors = errorsOf(page);
  console.log('laptop menu', JSON.stringify(await menuOn(page, 'laptop')));
  if (errors.length) fails.push(`laptop: ${errors[0]}`);
  await ctx.close(); }

// a phone: the menu, then a ride
{ const ctx = await browser.newContext({ viewport: land ? { width: 844, height: 390 } : { width: 390, height: 844 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true, serviceWorkers: 'block' });
  const page = await ctx.newPage(), errors = errorsOf(page);
  page.setDefaultTimeout(240000);
  console.log('phone menu', JSON.stringify(await menuOn(page, 'phone')));
  await page.evaluate(() => { document.getElementById('demoBtn')?.click(); document.getElementById('startBtn')?.click(); });
  await page.waitForFunction(() => window.bikefree?.session?.running && document.getElementById('loadScreen').hidden, null, { timeout: 600000, polling: 1000 });
  await page.waitForTimeout(2000);
  await page.touchscreen.tap(200, 300);
  await page.waitForTimeout(4500);
  await page.screenshot({ path: join(OUT, 'ride-phone.png') });
  const p = await page.evaluate(() => {
    const b = document.getElementById('pauseBtn'), r = b.getBoundingClientRect();
    let op = 1; for (let e = b; e; e = e.parentElement) { const s = getComputedStyle(e); if (s.display === 'none' || s.visibility === 'hidden') op = 0; op *= +s.opacity; }
    return { op, inView: r.width > 0 && r.right <= innerWidth && r.bottom <= innerHeight && r.left >= 0 && r.top >= 0 };
  });
  console.log('phone pause', JSON.stringify(p));
  if (p.op < .5 || !p.inView) fails.push(`phone: the pause button isn't shown (opacity ${p.op}, in view ${p.inView})`);
  if (errors.length) fails.push(`phone: ${errors[0]}`);
  await ctx.close(); }

await browser.close(); server.close();
if (fails.length) { console.log('FAIL\n  ' + fails.join('\n  ')); process.exit(1); }
console.log('phone/laptop UI: ok');
