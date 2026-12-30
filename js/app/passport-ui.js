// [passport, 27 Dec 2026] (owner: "on the main menu when click on flags we need a way to better explore where you've been
// and haven't"; his choices: a real passport, countries A to Z, Ride opens the route, a star for a route's full length over
// any number of rides) The flags on the home screen and in the profile open it: a page about you, then a stamp for every
// country — inked with the day of your first ride there, or an empty outline — and, a stamp pressed, that country: your
// totals, its routes done and not yet, and the achievements and kit still to earn there.
// (Part of the app: js/app.js imports every module in js/app/. The facts: js/passport.js; the drawings: js/passport-stamps.js.)
import { $, escapeHtml, inUnits, fmtDist, distUnit, fmtElev, elevUnit, fmtTime, profiles } from './core.js';
import { FLAGS } from './flags.js';
import { passportFacts } from './general-ui.js';
import { passportOf, shown, kitFor } from '../passport.js';
import { stampSvg } from '../passport-stamps.js';
import { routeItems } from './routes-menu.js';
import { factOf, drawRowTraces } from './route-browser.js';
import { segmentMaps, loadAchievementsDoc } from './segments-ui.js';
import { AchievementTracker } from '../achievements.js';
import { generalStatus } from '../general-achievements.js';
import { goOfMap, goOfGeneral } from './ach-go.js';
import { isUnlocked, swatchCss } from './kit-ui.js';
import { ACH_ICONS } from './ach-toast.js';
import { KIT_ITEMS } from '../kit/catalog.js';
import { paintAvatar } from './country-flags.js';
import { dataStore } from '../data/index.js';
import { flipDialog, settled } from './flip.js';

const PER = 6, TURN_MS = 620;   // (stamps on a page; a page's turn)
const dlg = $('passportDlg'), book = $('passBook'), chips = $('passShow');
const calm = () => typeof matchMedia !== 'function' || matchMedia('(prefers-reduced-motion: reduce)').matches || typeof book.animate !== 'function';
const wide = () => typeof matchMedia === 'function' && matchMedia('(min-width: 800px)').matches;
const day = (t) => new Date(t).toLocaleDateString(undefined, { day: 'numeric', month: 'short', year: 'numeric' });
const flagSvg = (code) => `<svg viewBox="0 0 30 20" aria-hidden="true">${FLAGS.find((f) => f.code === code)?.svg || ''}</svg>`;
const n = (v, one, many = `${one}s`) => `${Math.round(v).toLocaleString()} ${v === 1 ? one : many}`;
const km = (m) => `${Number(fmtDist(m, m < 100000 ? 1 : 0)).toLocaleString()} ${distUnit()}`, up = (m) => `${Math.round(fmtElev(m)).toLocaleString()} ${elevUnit()}`;
const hours = (s) => (s < 3600 ? `${Math.round(s / 60)} min` : `${(s / 3600).toFixed(1)} h`);
const mapOfItem = (it) => (it.graph ? String(it.baseId || '').replace(/^builtin-graph-/, '') : it.routeId);

let list = [], facts = null, show = 'all', at = 0, country = null, lit = null, run = 0;

// ---------- the facts ----------
/** The menu's routes in a country (a draft's too where it's a country's own route — Osnabrück; not the coast's drafts). */
const routes = () => routeItems.filter((it) => it.kind === 'route' && !it.free && !it.endless && !it.custom && it.group !== 'My routes' && !(it.graph && it.stage === 'draft'))
  .map((it) => { const f = factOf(it); return { id: it.id, place: mapOfItem(it), name: it.name, km: f.km, f }; });
async function load() {
  facts = await passportFacts();
  list = passportOf({ flags: FLAGS, codeOf: facts.codeOf, routes: routes(), rides: facts.rides.map((r) => ({ ...r, name: r.onRoute || r.name })) });
}

// ---------- the pages ----------
const page = (html, no = '', cls = '') => `<section class="pp ${cls}">${html}${no ? `<span class="pp-no">${no}</span>` : ''}</section>`;
const mrz = (t) => escapeHtml(t.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toUpperCase().replace(/[^A-Z0-9<]+/g, '<').padEnd(34, '<').slice(0, 34));
function youPage() {
  const been = list.filter((c) => c.been), all = list.flatMap((c) => c.routes), sum = (k) => been.reduce((t, c) => t + c[k], 0);
  const first = [...been].sort((a, b) => a.firstAt - b.firstAt)[0], last = [...been].sort((a, b) => b.lastAt - a.lastAt)[0], name = profiles.active?.name?.trim() || 'Rider';
  const line = (k, v) => `<div><dt>${k}</dt><dd>${v}</dd></div>`;
  return `<div class="pp-you"><span class="avatar lg" data-avatar></span><div><small>Rider</small><b>${escapeHtml(name)}</b></div></div>
    <dl class="pp-facts">${line('Countries', `${been.length} of ${list.length}`)}${line('Routes ridden', `${all.filter((r) => r.state !== 'open').length} of ${all.length}`)}
    ${line('Finished', `<span class="pp-star">★</span> ${all.filter((r) => r.state === 'finished').length}`)}${line('Rides', sum('rides').toLocaleString())}
    ${line('Distance', km(sum('distanceM')))}${line('Climbed', up(sum('ascentM')))}
    ${first ? line('First stamp', `${escapeHtml(first.name)}, ${escapeHtml(day(first.firstAt))}`) : ''}${last && last !== first ? line('Last seen in', escapeHtml(last.name)) : ''}</dl>
    <p class="pp-mrz" aria-hidden="true">${mrz(`P<BIKEFREE<<${name}`)}<br>${mrz(`${been.length}<COUNTRIES<<${all.filter((r) => r.state !== 'open').length}<ROUTES`)}</p>`;   // (the two lines a machine reads)
}
const stampBtn = (c) => `<button type="button" class="p-cell${c.been ? ' been' : ''}${c.code === lit ? ' lit' : ''}" data-pass="${c.code}" aria-label="${escapeHtml(`${c.name}: ${c.been ? `${n(c.rides, 'ride')}, first on ${day(c.firstAt)}` : 'not ridden yet'}, ${c.ridden} of ${n(c.total, 'route')}`)}">
  ${stampSvg({ code: c.code, name: c.name, date: c.been ? day(c.firstAt) : null })}
  <span class="p-cap"><span class="p-fl">${flagSvg(c.code)}</span><span>${c.ridden} of ${c.total}</span>${c.total && c.finished === c.total ? '<span class="pp-star">★</span>' : ''}</span></button>`;   // (the stamp says the country's name)
function stampPages() {
  const cs = shown(list, show), out = [page(youPage(), '', 'pp-id')];
  for (let i = 0; i < cs.length; i += PER) out.push(page(`<div class="p-grid">${cs.slice(i, i + PER).map(stampBtn).join('')}</div>`, String(out.length + 1)));
  if (!cs.length) out.push(page(`<p class="pp-none">${show === 'been' ? 'No stamps yet.' : 'You have been everywhere.'}</p>`, '2'));
  return out;
}

const STATE = { finished: '<span class="p-st fin"><span class="pp-star">★</span> Finished</span>', ridden: '<span class="p-st did">✓ Ridden</span>', open: '' };   // (a route not ridden: its picture greyed, nothing said)
function routeRow(r) {
  const f = r.f, pct = Math.min(100, Math.round((r.riddenM / Math.max(1, r.lengthM)) * 100));
  return `<li class="p-route ${r.state}">${f.pic ? `<img src="${escapeHtml(f.pic)}" alt="" loading="lazy" decoding="async">` : `<canvas class="rb-trace" data-trace="${escapeHtml(f.id)}" aria-hidden="true"></canvas>`}
    <div><b>${escapeHtml(f.name)}</b><small>${f.km != null ? km(f.km * 1000) : ''}${f.climb != null ? ` · ${up(f.climb)}` : ''}</small>${STATE[r.state]}${r.state === 'ridden' && r.lengthM ? `<small> · ${pct} % of the way</small>` : r.state === 'finished' ? `<small> · ${n(r.rides, 'ride')}</small>` : ''}</div>
    <button type="button" class="p-ride" data-pass-ride="${escapeHtml(r.id)}" aria-label="Ride ${escapeHtml(f.name)}">Ride</button></li>`;
}
function countryPages(c) {
  const fact = (v, l) => `<span><b>${v}</b><small>${l}</small></span>`;
  const left = `<div class="pc-top">${stampSvg({ code: c.code, name: c.name, date: c.been ? day(c.firstAt) : null, uid: `${c.code}-big` })}<div><h3 tabindex="-1"><span class="p-fl">${flagSvg(c.code)}</span> ${escapeHtml(c.name)}</h3>
      ${c.been ? `<p>First ride ${escapeHtml(day(c.firstAt))}</p>` : ''}</div></div>
    ${c.been ? `<div class="pc-tot">${fact(c.rides.toLocaleString(), c.rides === 1 ? 'ride' : 'rides')}${fact(km(c.distanceM), 'ridden')}${fact(up(c.ascentM), 'climbed')}${fact(hours(c.timerS), 'riding')}</div>` : ''}
    <div class="pc-earn" data-earn></div>`;
  const right = `<h4>Routes <small>${c.ridden} of ${c.total} ridden${c.finished ? ` · <span class="pp-star">★</span> ${c.finished} finished` : ''}</small></h4>
    ${c.total ? `<ul class="p-routes">${c.routes.map(routeRow).join('')}</ul>` : '<p class="pp-none">No route here at the moment.</p>'}`;
  return wide() ? [page(left, '', 'pc'), page(right, '', 'pc')] : [page(left.replace(/<div class="pc-earn"[\s\S]*$/, '') + right + '<div class="pc-earn" data-earn></div>', '', 'pc')];
}

/** What a country still has to earn: its maps' achievements (begun first), the General ones it counts towards, the kit they bring. */
async function earnHtml(c) {
  const ds = dataStore(), u = profiles.active?.id || 'local', places = [...new Set(c.routes.map((r) => r.place))];
  const [maps, state] = await Promise.all([segmentMaps(), ds.getAchievements(u).catch(() => [])]);
  const mine = (maps || []).filter((m) => places.includes(m.id) && m.achievements && !m.retired), on = new Set(state.filter((s) => s.unlockedAt).map((s) => s.achievementId));
  const docs = await Promise.all(mine.map(async (m) => [m, await loadAchievementsDoc(m.id).catch(() => null), await ds.getSegments(m.id).catch(() => [])]));
  const ids = [], todo = []; let total = 0;
  for (const [m, doc, segments] of docs) {
    if (!doc) continue;
    const t = new AchievementTracker(doc, { state, segments });
    for (const a of t.defs) { ids.push(a.id); total++; if (on.has(a.id)) continue; const s = t.status(a); todo.push({ a, pct: s.total > 0 ? Math.min(1, s.done / s.total) : 0, go: goOfMap(a, m.id), where: mine.length > 1 ? m.name : '' }); }
  }
  const ridden = new Set(facts.rides.map((r) => r.place).filter(Boolean)), R = facts.doc?.regions || {};
  for (const x of generalStatus(facts.doc || {}, { rides: facts.rides })) {
    const k = x.a.criteria;
    if (k.type !== 'region' || k.region === 'all' || !R[k.region]?.some((p) => places.includes(p))) continue;
    ids.push(x.a.id); total++;
    if (!on.has(x.a.id) && !x.done) todo.push({ a: x.a, pct: x.have / x.need, go: goOfGeneral(x.a, { ridden, doc: facts.doc }), where: '' });
  }
  todo.sort((a, b) => b.pct - a.pct);
  const row = (x) => `<li><button type="button" data-go="${escapeHtml(x.go)}"><span class="pe-ic">${ACH_ICONS[x.a.icon] || ACH_ICONS.medal}</span><span><b>${escapeHtml(inUnits(x.a.name))}</b><small>${escapeHtml(inUnits(x.a.description))}${x.where ? ` · ${escapeHtml(x.where)}` : ''}</small>${x.pct > 0 ? `<i class="ach-bar"><i style="width:${Math.round(x.pct * 100)}%"></i></i>` : ''}</span></button></li>`;
  const kitRow = (it) => `<li><span class="kit-sw${['bike', 'wheelset', 'emote'].includes(it.slot) ? ' drawn' : ''}" style="background:${swatchCss(it)}"></span><span><b>${escapeHtml(it.name)}</b><small>${escapeHtml(inUnits(it.how))}</small></span></li>`;
  const some = (rows, k) => `<ul>${rows.slice(0, k).join('')}</ul>${rows.length > k ? `<details><summary>Show ${rows.length - k} more</summary><ul>${rows.slice(k).join('')}</ul></details>` : ''}`;
  const kit = kitFor(ids, KIT_ITEMS, isUnlocked), allKit = kitFor(ids, KIT_ITEMS, () => false);
  return `<h4>Achievements to earn <small>${total - todo.length} of ${total} earned</small></h4>${todo.length ? some(todo.map(row), 4) : `<p class="pp-help">${total ? 'All earned here.' : 'None here yet.'}</p>`}
    ${allKit.length ? `<h4>Kit to earn <small>${allKit.length - kit.length} of ${allKit.length} earned</small></h4>${kit.length ? some(kit.map(kitRow), 4) : '<p class="pp-help">All yours.</p>'}` : ''}`;
}

// ---------- the book ----------
const pagesNow = () => (country ? countryPages(list.find((c) => c.code === country)) : stampPages());
/** One page's turn over the pages just drawn (`was`: the ones before it). The passport's cover is the first leaf. */
function turn(was, dir, cover = false) {
  const now = [...book.children], two = now.length === 2;
  if (calm() || !now.length || (!was.length && !cover)) return;
  const leaf = document.createElement('div'); leaf.className = `p-leaf ${two && dir > 0 ? 'r' : two ? 'l' : ''}`; leaf.inert = true; leaf.setAttribute('aria-hidden', 'true');
  const face = (el, side) => { const d = document.createElement('div'); d.className = `p-face ${side}`; d.append(el); leaf.append(d); }, copy = (el) => { const c = el.cloneNode(true); return c; };
  const lid = () => { const d = document.createElement('section'); d.className = 'p-cover'; d.innerHTML = $('passCover').innerHTML; return d; };
  const hold = [];
  if (two) {
    face(cover ? lid() : copy(dir > 0 ? was[1] || was[0] : was[0]), 'a'); face(copy(dir > 0 ? now[0] : now[1]), 'b');
    const under = dir > 0 ? now[0] : now[1];   // (this side still shows the old page, or the empty desk, until the leaf is down)
    under.style.visibility = 'hidden'; hold.push(() => { under.style.visibility = ''; });
    if (!cover) { const old = copy(dir > 0 ? was[0] : was[1] || was[0]); old.classList.add('p-old', dir > 0 ? 'l' : 'r'); old.inert = true; book.append(old); hold.push(() => old.remove()); }
  } else { face(cover ? lid() : copy(dir > 0 ? was[0] : now[0]), 'a'); if (dir < 0) { now[0].style.visibility = 'hidden'; const old = copy(was[0]); old.classList.add('p-old'); old.inert = true; book.append(old); hold.push(() => { old.remove(); now[0].style.visibility = ''; }); } }
  book.append(leaf);
  const end = two ? -180 * dir : -105, from = !two && dir < 0 ? end : 0, to = !two && dir < 0 ? 0 : end;
  const a = leaf.animate([{ transform: `rotateY(${from}deg)` }, { transform: `rotateY(${to}deg)` }], { duration: cover ? TURN_MS * 1.4 : TURN_MS, easing: 'cubic-bezier(.35,.1,.25,1)', fill: 'forwards' });
  let over = false; const done = () => { if (over) return; over = true; leaf.remove(); for (const f of hold) f(); };
  finishTurn = done; a.finished.then(done, done);
}
let finishTurn = () => {};
function draw(dir = 0) {
  finishTurn();
  const me = ++run, was = dir ? [...book.children].map((x) => x) : [], all = pagesNow(), step = !country && wide() ? 2 : 1, spreads = country ? 1 : Math.ceil(all.length / step);
  at = Math.max(0, Math.min(at, spreads - 1));
  const now = country ? all : all.slice(at * step, at * step + step);
  if (!country && wide() && now.length < 2) now.push(page('', String(at * step + 2), 'pp-empty'));
  book.innerHTML = now.join(''); book.classList.toggle('spread', now.length === 2);
  const av = book.querySelector('[data-avatar]'), p = profiles.active;
  if (av) paintAvatar(av, p, (String(p?.name || '').trim().split(/\s+/).map((w) => w[0]).join('').slice(0, 2) || '?').toUpperCase());
  drawRowTraces(book);
  turn(was, dir);
  $('passTitle').textContent = 'Passport';
  $('passBack').hidden = !country; chips.hidden = !!country;
  for (const b of chips.children) { const on = b.dataset.show === show, k = shown(list, b.dataset.show).length; b.classList.toggle('on', on); b.setAttribute('aria-pressed', String(on)); b.textContent = `${{ all: 'All', been: 'Been', not: 'Not yet' }[b.dataset.show]} ${k}`; }
  const cs = shown(list, show), i = cs.findIndex((c) => c.code === country);
  $('passAt').textContent = country ? `${i + 1} of ${cs.length}` : wide() ? `${at * 2 + 1}–${at * 2 + 2} of ${spreads * 2}` : `${at + 1} of ${spreads}`;
  $('passPrev').disabled = country ? i <= 0 : at <= 0; $('passNext').disabled = country ? i >= cs.length - 1 : at >= spreads - 1;
  $('passPrev').setAttribute('aria-label', country ? 'The country before' : 'The page before'); $('passNext').setAttribute('aria-label', country ? 'The next country' : 'The next page');
  if (country) { const c = list.find((x) => x.code === country); earnHtml(c).catch(() => '').then((html) => { if (me === run) for (const el of book.querySelectorAll('[data-earn]')) el.innerHTML = html; }); }
}
/** The spread a country's stamp is on. */
const spreadOf = (code) => { const i = shown(list, show).findIndex((c) => c.code === code); return i < 0 ? 0 : Math.floor((1 + Math.floor(i / PER)) / (wide() ? 2 : 1)); };
function step(d) {
  if ((d < 0 ? $('passPrev') : $('passNext')).disabled) return;
  lit = null;
  if (country) { const cs = shown(list, show); country = cs[cs.findIndex((c) => c.code === country) + d].code; } else at += d;
  draw(d);
}
function openCountry(code) { country = code; lit = null; draw(1); book.querySelector('h3')?.focus({ preventScroll: true }); }
function back() { const code = country; country = null; at = spreadOf(code); draw(-1); book.querySelector(`[data-pass="${code}"]`)?.focus({ preventScroll: true }); }

/** [home, 29 Dec 2026] The countries as they stand, and a country's stamp, for the home screen's open book (js/app/home-rows.js) and the finish. */
export async function stampsNow() { await load(); return { list, svg: (c) => stampSvg({ code: c.code, name: c.name, date: c.been ? day(c.firstAt) : null, uid: `${c.code}-home` }) }; }
/** The stamp this ride is about to earn: { code, name, svg }, or null (no country, there already, the demo). */
export async function stampOf(ride) {
  if (ride.demo || !ride.itemId || !(ride.summary?.distanceM > 0)) return null;
  await load();
  const c = list.find((x) => !x.been && x.routes.some((r) => r.id === ride.itemId));
  return c ? { code: c.code, name: c.name, svg: stampSvg({ code: c.code, name: c.name, date: day(ride.startedAt), uid: `${c.code}-sum` }) } : null;
}
/** A route's country's stamp with this ride's day, for the ride photo (js/app/ride-photo.js), ridden there before or not; null: no country. */
export async function stampFor(itemId, at) {
  if (!itemId) return null;
  await load();
  const c = list.find((x) => x.routes.some((r) => r.id === itemId));
  return c ? stampSvg({ code: c.code, name: c.name, date: day(at), uid: `${c.code}-photo` }) : null;
}
/** Open it, from a card that turns over into it; `code`: the page with that country's stamp. */
export async function openPassport({ card = null, code = null } = {}) {
  await load();
  if (dlg.open) return;
  show = 'all'; country = null; lit = code; at = code ? spreadOf(code) : 0;
  const open = () => { draw(); if (!calm()) dlg.classList.add('shut'); dlg.showModal(); };
  if (card) flipDialog(card, dlg, open); else open();
  await settled(dlg);
  if (!dlg.open) return;
  dlg.classList.remove('shut'); turn([], 1, true);
}

// ---------- the ways in, and around ----------
document.addEventListener('click', (e) => {
  const b = e.target.closest?.('[data-passport]'); if (!b) return;
  openPassport({ code: e.target.closest('.flag')?.dataset.code || null }).catch(() => {});
});
dlg.addEventListener('click', async (e) => {
  const b = e.target.closest('button'); if (!b) return;
  if (b.dataset.pass) openCountry(b.dataset.pass);
  else if (b.dataset.passRide) { const it = routeItems.find((x) => x.id === b.dataset.passRide); dlg.close(); if ($('profileDlg').open) $('profileDlg').close(); (await import('./home.js')).openRoute(it); }
  else if (b.dataset.show) { show = b.dataset.show; at = 0; lit = null; if (show !== 'all') at = wide() ? 0 : 1; draw(); }
  else if (b === $('passBack')) back(); else if (b === $('passPrev')) step(-1); else if (b === $('passNext')) step(1);
});
dlg.addEventListener('keydown', (e) => { if (e.key === 'ArrowLeft' || e.key === 'ArrowRight') { e.preventDefault(); step(e.key === 'ArrowLeft' ? -1 : 1); } });
dlg.addEventListener('cancel', (e) => { if (country) { e.preventDefault(); back(); } });   // (Escape: from a country to its page first)
dlg.addEventListener('close', () => { finishTurn(); dlg.classList.remove('shut'); });
let touch = null;
book.addEventListener('touchstart', (e) => { const t = e.touches[0]; touch = e.touches.length === 1 ? [t.clientX, t.clientY] : null; }, { passive: true });
book.addEventListener('touchend', (e) => { const t = e.changedTouches[0]; if (!touch || !t) return; const dx = t.clientX - touch[0], dy = t.clientY - touch[1]; touch = null; if (Math.abs(dx) > 45 && Math.abs(dx) > Math.abs(dy) * 1.6) step(dx < 0 ? 1 : -1); }, { passive: true });
if (typeof matchMedia === 'function') matchMedia('(min-width: 800px)').addEventListener?.('change', () => { if (dlg.open) { if (!country) at = wide() ? Math.floor(at / 2) : at * 2; draw(); } });
