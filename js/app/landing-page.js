// [landing page, 30 Dec 2026] What bikefree is, below the landing page's buttons, for someone new (owner's mock:
// claude/landing-page-mock-2026-12-30.md): routes to swipe, how it works, a real ride screen, races, workouts and the passport,
// what you need. Built once, the first time it is needed; a rider coming back never loads it. Also the pictures at the top.
// (Used by js/app/landing.js.)
import { $, escapeHtml } from './core.js';
import { routeFacts } from './route-browser.js';
import { once, rideNums, profileSvg } from './route-card.js';
import { dragScroll } from './drag-scroll.js';
import { stampsNow } from './passport-ui.js';
import { stampSvg } from '../passport-stamps.js';

const calm = () => matchMedia('(prefers-reduced-motion: reduce)').matches;

// ---------- The pictures at the top ----------
const PICS = [['tokyo', 'Tokyo'], ['stelvio', 'Stelvio'], ['santorini', 'Santorini'], ['lasvegas', 'Las Vegas'], ['uyuni', 'Salar de Uyuni'], ['paris', 'Paris']], TURN_MS = 4500;
const pics = $('gatePics');
let at = 0, timer = 0;
const small = (img) => { img.onerror = () => { img.onerror = null; img.src = img.src.replace('/large/', '/'); }; return img; };   // (offline: the menu's own picture)
/** The next picture once it is here; the one after it is fetched meanwhile. */
function turn() {
  const next = (at + 1) % PICS.length, img = picAt(next);
  if (!img.complete || !img.naturalWidth) return;   // (still coming: this one stays)
  pics.children[at].classList.remove('on'); img.classList.add('on'); at = next;
  $('gatePlace').textContent = PICS[at][1];
  picAt((at + 1) % PICS.length);
}
function picAt(i) {
  while (pics.children.length <= i) { const img = small(document.createElement('img')); img.alt = ''; img.decoding = 'async'; img.src = `routes/places/large/${PICS[pics.children.length][0]}.webp`; pics.append(img); }
  return pics.children[i];
}
small(pics.children[0]);
/** Turn the pictures while the landing page is up. */
export function picsRun(on) {
  clearInterval(timer); timer = 0;
  if (on && !calm()) { timer = setInterval(turn, TURN_MS); timer.unref?.(); }
}

// ---------- The page ----------
const ROUTES = ['tokyo', 'stelvio', 'santorini', 'lasvegas', 'lofoten', 'kyoto', 'cairo', 'rio', 'uyuni', 'monaco', 'venice', 'machupicchu', 'guanajuato', 'sydney'];
const STAMPS = ['JP', 'IT', 'PE', 'EG', 'NO', 'FR', 'GR', 'BX', 'MC', 'IS'];
const chev = (r) => `<svg class="ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="${r ? 'M9 5l7 7-7 7' : 'M15 5l-7 7 7 7'}"/></svg>`;
const DRAWN = {
  setUp: `<svg viewBox="0 0 320 180" preserveAspectRatio="xMidYMid slice" aria-hidden="true"><rect y="146" width="320" height="34" fill="#8ea6c8"/><g fill="none" stroke-linecap="round" stroke-linejoin="round"><circle cx="212" cy="114" r="33" stroke="#292929" stroke-width="5"/><circle cx="212" cy="114" r="3" fill="#292929" stroke="#292929"/><path d="M118 114 150 116 194 70 138 70 118 114M150 116 134 58" stroke="#e8702a" stroke-width="6"/><path d="M212 114 192 60" stroke="#e8702a" stroke-width="6"/><path d="M192 60h14q9 0 6 11" stroke="#292929" stroke-width="5"/><path d="M122 57h24" stroke="#292929" stroke-width="7"/><circle cx="150" cy="116" r="11" stroke="#292929" stroke-width="4"/><path d="M150 116l9 17M154 134h12" stroke="#292929" stroke-width="4"/></g><path d="M84 146 108 112h18l22 34z" fill="#3d4149"/><circle cx="116" cy="114" r="27" fill="#292c33"/><circle cx="116" cy="114" r="17" fill="#4a4f5a"/><circle cx="116" cy="114" r="5" fill="#8db8ff"/></svg>`,
  connect: `<svg viewBox="0 0 320 180" preserveAspectRatio="xMidYMid slice" aria-hidden="true"><rect y="146" width="320" height="34" fill="#8ea6c8"/><rect x="92" y="38" width="136" height="92" rx="8" fill="#292c33"/><rect x="99" y="45" width="122" height="78" rx="3" fill="#9fc4f5"/><path d="M99 100 128 74l20 18 26-32 47 44v19H99z" fill="#6f9a63"/><path d="M150 123 163 84h5l22 39z" fill="#4a4f5a"/><path d="M76 134h168l8 12H68z" fill="#4a4f5a"/><g fill="none" stroke="#2563eb" stroke-width="5" stroke-linecap="round"><path d="M62 74a22 22 0 0 0 0 32M50 63a38 38 0 0 0 0 54"/></g></svg>`,
  ride: `<svg viewBox="0 0 320 180" preserveAspectRatio="xMidYMid slice" aria-hidden="true"><path d="M0 180V142C90 138 130 60 206 50s80 40 114 62v68z" fill="#7da56f"/><path d="M0 142C90 138 130 60 206 50s80 40 114 62" fill="none" stroke="#4a4f5a" stroke-width="7"/><g transform="translate(128 84) rotate(-36)" fill="none" stroke-linecap="round" stroke-linejoin="round"><circle cx="-16" cy="-11" r="10" stroke="#292929" stroke-width="3"/><circle cx="18" cy="-11" r="10" stroke="#292929" stroke-width="3"/><path d="M-16-11-8-25h20L0-11zM18-11 11-29" stroke="#fff" stroke-width="3"/><path d="M-8-27 4-46l10 14" stroke="#e8702a" stroke-width="8"/><path d="M-8-27 3-20 0-9" stroke="#292929" stroke-width="5"/><circle cx="9" cy="-54" r="5" fill="#fff" stroke="#fff" stroke-width="3"/></g></svg>`,
};
const routeCard = (f) => `<div class="lp-rt"><img src="${escapeHtml(f.pic)}" alt="" loading="lazy" decoding="async"><div><b>${escapeHtml(f.name)}</b><span class="nums">${rideNums(once(f))}</span>${profileSvg(f, null, 'lp-prof')}</div></div>`;
const buttons = (accounts) => (accounts ? `<button type="button" class="primary gt-go" data-to="create">Create account</button><button type="button" class="gt-go" data-demo>Try the demo</button><button type="button" class="gt-more" data-to="signin">Sign in</button><button type="button" class="gt-more" data-to="you">Ride without an account</button>`
  : `<button type="button" class="primary gt-go" data-to="you">Ride</button><button type="button" class="gt-go" data-demo>Try the demo</button>`);

let built = false;
/** `accounts`: whether this copy of the app has them. */
export function fillPage(accounts) {
  if (built) return; built = true;
  $('gateMore').innerHTML = `<section class="lp-sec" id="lpRoutes"><div class="lp-col lp-hd"><h2></h2><div class="lp-ar"><button type="button" data-by="-1" aria-label="Previous routes">${chev(0)}</button><button type="button" data-by="1" aria-label="More routes">${chev(1)}</button></div></div><div class="lp-strip" tabindex="0" role="group" aria-label="Routes"></div></section>
  <section class="lp-sec lp-col"><h2>Your bike, your computer, any road</h2><div class="lp-how">
    <div>${DRAWN.setUp}<h3>Set up</h3><p class="muted">Works with most smart trainers.</p></div>
    <div>${DRAWN.connect}<h3>Connect</h3><p class="muted">Open bikefree in Chrome on a computer. It finds your trainer over Bluetooth.</p></div>
    <div>${DRAWN.ride}<h3>Ride</h3><p class="muted">Pedaling gets harder uphill and easier down the other side.</p></div></div></section>
  <section class="lp-sec lp-col"><h2>On the road</h2><p class="muted lp-sub" id="lpRoad"></p><img class="lp-shot" src="routes/home/landing-ride.webp" width="1280" height="720" alt="The ride screen: a rider in an Alpine village street, with speed, grade, power and heart rate around the edges" loading="lazy" decoding="async"></section>
  <section class="lp-sec lp-col"><div class="lp-two"><div class="lp-tl"><img src="routes/home/races-pic.webp" alt="" loading="lazy" decoding="async"><div><h2>Races</h2><p>Take on a pack, drafting included.</p></div></div><div class="lp-tl"><img src="routes/home/workouts-velodrome.webp" alt="" loading="lazy" decoding="async"><div><h2>Workouts</h2><p>From an easy spin to the Hour Record.</p></div></div></div>
    <div class="lp-pass" id="lpPass" hidden><h2>Tour the World</h2><p></p><div class="lp-stamps" aria-hidden="true"></div></div></section>
  <footer class="lp-end"><div class="lp-col"><div><h2>What you need</h2><ul><li>A smart trainer with Bluetooth</li><li>A computer with Chrome<small>On a phone, you can still try the demo.</small></li></ul></div><div class="lp-go">${buttons(accounts)}</div></div></footer>`;
  for (const b of $('lpBar').querySelectorAll('button')) b.hidden = !accounts;
  routes(); stamps().catch(() => {});
  document.addEventListener('bf:routes', routes);
}
/** The routes, with their real numbers (once the catalog is in, and again if the units or a route change). */
function routes() {
  const facts = routeFacts(), box = $('lpRoutes'), list = ROUTES.map((id) => facts.find((f) => f.id === `builtin-park-${id}`)).filter((f) => f?.pic && f.km > 0);
  box.hidden = !list.length; if (!list.length) return;
  const n = Math.floor(facts.filter((f) => f.region !== 'mine').length / 10) * 10;   // (a round number that stays true: 100+ until there are 200)
  box.querySelector('h2').textContent = `${n >= 100 ? Math.floor(n / 100) * 100 : n}+ routes on six continents`;
  const html = list.map(routeCard).join(''), strip = box.querySelector('.lp-strip');
  if (strip.dataset.html !== String(html.length) || !strip.childElementCount) { strip.innerHTML = html; strip.dataset.html = html.length; }
  const s = facts.find((f) => f.id === 'builtin-park-stelvio');
  if (s) { const [km, up] = [...new DOMParser().parseFromString(rideNums({ f: s }), 'text/html').querySelectorAll('span')].map((x) => x.textContent); $('lpRoad').textContent = `The start of the Stelvio in Italy: ${km}, climbing ${up} to the top.`; }
}
/** A passport filling up: a few countries' stamps, a few days apart. */
async function stamps() {
  const { list } = await stampsNow(), had = STAMPS.map((c) => list.find((x) => x.code === c)).filter(Boolean); if (!had.length) return;
  const day = (i) => new Date(Date.now() - (i * 9 + 2) * 864e5).toLocaleDateString(undefined, { day: 'numeric', month: 'short', year: 'numeric' });
  $('lpPass').querySelector('p').textContent = `${list.length} stamps to collect in your passport.`;
  $('lpPass').querySelector('.lp-stamps').innerHTML = had.map((c, i) => stampSvg({ code: c.code, name: c.name, date: day(i), uid: `${c.code}-lp` })).join('');
  $('lpPass').hidden = false;
}
dragScroll($('gateMore'), '.lp-strip, .lp-stamps', { calm });   // (a mouse can swipe them too)
$('gateMore').addEventListener('click', (e) => {
  const b = e.target.closest('[data-by]'); if (!b) return;
  const r = $('gateMore').querySelector('.lp-strip'); r.scrollBy?.({ left: Number(b.dataset.by) * r.clientWidth * .6, behavior: calm() ? 'auto' : 'smooth' });
});
