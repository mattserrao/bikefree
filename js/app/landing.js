// [menu clean-up, 29 Dec 2026] The landing page (owner: "a “main” landing page where the user selects their account, logs in,
// creates one"; "should still allow the user to confirm that's the account they're logging on with"): over the menu when the
// app opens. Riders on this device, each with the account they sync with: tap yours. New here: create an account, sign in, or
// ride without one; then a name and a weight. A reload within the half hour goes straight back in; the profile's Switch rider
// opens it again. Not in the headless tools (navigator.webdriver) unless ?landing=1; index.html hides it before it paints.
// (Part of the app: js/app.js imports every module in js/app/. Accounts: js/app/account-ui.js.)
import { $, escapeHtml, imperial, profiles, session } from './core.js';
import * as store from '../store.js';
import { KG_PER_LB } from '../settings.js';
import { initials } from '../profiles.js';
import { paintAvatar } from './country-flags.js';
import { account, signIn, signUp, forgotPassword, settleRider, chooseRider, openAccount } from './account-ui.js';
import { riderName, useActiveProfile } from './profiles-ui.js';
import { emailOf, remember, known } from './riders.js';

const IN = 'bikefree.in', KEEP_MS = 30 * 60e3;
const gate = $('gate'), card = $('gateCard');
let state = 'who', arg = null, ridden = new Set();

const riders = () => profiles.all.filter((p) => p.name?.trim() || known(p.id) || ridden.has(p.id));
const signedInAs = (p) => { const a = account(); return a.signedIn && a.linked?.profileId === p.id; };
const back = (to) => `<button type="button" class="gt-back" data-to="${to}" aria-label="Back">‹</button>`;
const err = '<p class="gt-err" id="gtErr" role="alert"></p>';
const ac = (v) => `autocomplete="${v}"`;

const VIEWS = {
  /** Who's riding: one rider and Continue, or a tile each. */
  who() {
    const all = [...riders()].sort((a, b) => (b.id === profiles.active.id) - (a.id === profiles.active.id));
    const sub = (p) => escapeHtml(emailOf(p.id) || 'This device only');
    if (all.length === 1) {
      const p = all[0];
      return `<div class="gt-me"><span class="avatar" data-av="${p.id}"></span><b>${escapeHtml(riderName(p))}</b><small>${sub(p)}</small></div>
        <button type="button" class="primary gt-go" data-rider="${p.id}" data-first>Continue</button><button type="button" class="gt-more" data-to="new">Someone else</button>`;
    }
    return `<div class="gt-riders" role="group" aria-label="Riders">${all.map((p, i) => `<button type="button" class="gt-rider" data-rider="${p.id}"${i ? '' : ' data-first'}><span class="avatar" data-av="${p.id}"></span><b>${escapeHtml(riderName(p))}</b><small>${sub(p)}</small></button>`).join('')}</div>
      <button type="button" class="gt-more" data-to="new">Someone else</button>`;
  },
  new() {
    const b = riders().length ? back('who') : '';
    if (!account().configured) return `${b}<button type="button" class="primary gt-go" data-to="you" data-first>Ride</button>`;
    return `${b}<button type="button" class="primary gt-go" data-to="create" data-first>Create account</button><button type="button" class="gt-go" data-to="signin">Sign in</button>
      <button type="button" class="gt-more" data-to="you">Ride without an account</button>`;
  },
  /** `arg`: a rider here whose account isn't the one signed in now (their email filled in; they can ride anyway). */
  signin() {
    return `${back(arg ? 'who' : 'new')}<form class="gt-form" data-do="signin" novalidate><label>Email <input type="email" name="email" ${ac('email')} value="${escapeHtml(arg ? emailOf(arg) || '' : '')}"${arg ? '' : ' data-first'}></label>
      <label>Password <input type="password" name="pw" ${ac('current-password')}${arg ? ' data-first' : ''}></label>${err}<button class="primary gt-go">Sign in</button></form>
      <button type="button" class="gt-more" data-forgot>Forgot password?</button>${arg ? '<button type="button" class="gt-more" data-offline>Ride without signing in</button>' : ''}`;
  },
  create() {
    return `${back('new')}<form class="gt-form" data-do="create" novalidate><label>Email <input type="email" name="email" ${ac('email')} data-first></label>
      <label>Password <input type="password" name="pw" ${ac('new-password')}></label>${err}<button class="primary gt-go">Create account</button></form>`;
  },
  mail() { return `<p class="gt-say">We sent a link to <b>${escapeHtml(arg)}</b>. Open it to finish.</p><button type="button" class="gt-more" data-to="you">Ride now, finish later</button>`; },
  /** Signed in, and there are riders here who could be this account. */
  which() {
    return `<p class="gt-say">Is one of these you?</p><div class="gt-riders">${arg.map((id, i) => `<button type="button" class="gt-rider" data-link="${id}"${i ? '' : ' data-first'}><span class="avatar" data-av="${id}"></span><b>${escapeHtml(riderName(profiles.all.find((p) => p.id === id)))}</b></button>`).join('')}</div>
      ${err}<button type="button" class="gt-more" data-link="">No, I'm new on this device</button>`;
  },
  you() {
    const p = arg && profiles.all.find((x) => x.id === arg), kg = p?.weightKg ?? 80, imp = imperial();
    return `${arg ? '' : back('new')}<form class="gt-form" data-do="you" novalidate><label>Name <input type="text" name="name" maxlength="40" ${ac('name')} data-first></label>
      <label>Weight <span class="gt-unit"><input type="number" name="kg" min="20" max="600" step="any" inputmode="decimal" value="${Math.round(imp ? kg / KG_PER_LB : kg)}"><i>${imp ? 'lb' : 'kg'}</i></span></label><button class="primary gt-go">Continue</button></form>`;
  },
};
function show(s, a = null) {
  state = s; arg = a;
  card.innerHTML = VIEWS[s](); card.dataset.state = s;
  for (const el of card.querySelectorAll('[data-av]')) { const p = profiles.all.find((x) => x.id === el.dataset.av); paintAvatar(el, p, initials(p.name)); }
  card.querySelector('[data-first]')?.focus({ preventScroll: true });
}
const say = (t) => { const e = $('gtErr'); if (e) e.textContent = t; };
async function busy(fn) {
  const all = [...card.querySelectorAll('button, input')]; for (const b of all) b.disabled = true;
  card.classList.add('busy'); say('');
  try { await fn(); } catch (e) { say(e?.message || String(e)); } finally { card.classList.remove('busy'); for (const b of all) b.disabled = false; }
}

/** In: this rider's the one riding. */
function enter(id) {
  if (id !== profiles.active.id) profiles.setActive(id);
  remember(id);
  useActiveProfile();
  stamp();
  gate.classList.add('gone'); $('setup').inert = false;
  setTimeout(() => { gate.hidden = true; $('gateClip')?.pause?.(); }, matchMedia('(prefers-reduced-motion: reduce)').matches ? 0 : 350);
  for (const ev of ['bf:home', 'bf:synced']) document.dispatchEvent(new (document.defaultView?.Event || Event)(ev));   // (this rider's rides, achievements, tours)
}
function pick(id) {
  const p = profiles.all.find((x) => x.id === id); if (!p) return;
  if (account().configured && emailOf(id) && !signedInAs(p)) show('signin', id); else enter(id);
}
/** Signed in: the rider this account is here, else ask which; a rider with no name yet gives one. */
async function after() {
  const r = await settleRider();
  if (r.choose) { show('which', r.choose); return; }
  named(r.id);
}
const named = (id) => { if (profiles.all.find((p) => p.id === id)?.name?.trim()) enter(id); else { profiles.setActive(id); show('you', id); } };

card.addEventListener('click', (e) => {
  const b = e.target.closest('button'); if (!b) return;
  const d = b.dataset;
  if (d.rider) pick(d.rider);
  else if (d.to) show(d.to);
  else if ('offline' in d) enter(arg);
  else if ('forgot' in d) busy(async () => { await forgotPassword(card.querySelector('[name=email]').value); say('Check your email for a link.'); });
  else if ('link' in d) busy(async () => named(await chooseRider(d.link || null)));
});
card.addEventListener('submit', (e) => {
  e.preventDefault();
  const f = e.target, v = (n) => f.elements[n].value;
  if (f.dataset.do === 'signin') busy(async () => { await signIn(v('email'), v('pw')); await after(); });
  else if (f.dataset.do === 'create') busy(async () => { const mail = v('email'); if (await signUp(mail, v('pw')) === 'confirm') show('mail', mail); else await after(); });
  else {
    const n = Number(v('kg')) * (imperial() ? KG_PER_LB : 1), fields = { name: v('name').trim(), ...(n > 20 ? { weightKg: Math.round(n * 100) / 100 } : {}) };
    // (a rider nobody has used is this one's; else a new one)
    const p = (arg && profiles.all.find((x) => x.id === arg)) || profiles.all.find((x) => !riders().includes(x)) || profiles.create();
    profiles.update(p.id, fields); enter(p.id);
  }
});

function stamp() { try { sessionStorage.setItem(IN, String(Date.now())); } catch { /* private mode */ } }
addEventListener('pagehide', () => { if (gate.hidden) stamp(); });

/** The landing page, up (the profile's Switch rider too; never during a ride). */
export function openLanding() {
  if (session.hasRide) return;
  for (const d of document.querySelectorAll('dialog[open]')) d.close();
  gate.hidden = false; gate.classList.remove('gone'); $('setup').inert = true;
  if (!matchMedia('(prefers-reduced-motion: reduce)').matches) $('gateClip')?.play?.()?.catch?.(() => {});
  show(riders().length ? 'who' : 'new');
}
/** Whether opening the app asks (index.html's own small script decides the same before the page paints). */
export function asks() {
  const q = new URLSearchParams(globalThis.location?.search || '');
  if (q.get('landing') === '1') return true;
  if (globalThis.navigator?.webdriver || q.has('bench') || q.get('landing') === '0') return false;
  try { return Date.now() - Number(sessionStorage.getItem(IN) || 0) > KEEP_MS; } catch { return true; }
}
if (asks()) {
  openLanding();
  store.listRides().then((l) => { ridden = new Set((l || []).map((r) => profiles.ownerOf(r))); if (ridden.size && state === 'new' && !gate.hidden) show('who'); }).catch(() => {});   // (rides here, but never a name)
} else gate.hidden = true;
document.addEventListener('bf:ride-open', () => { gate.hidden = true; $('setup').inert = false; });
// (the page opened from an email's link: signed in by js/app/account-ui.js; a new password is asked for in its own dialog)
document.addEventListener('bf:signed-in', () => { if (!gate.hidden) after().catch(() => openAccount()); });
