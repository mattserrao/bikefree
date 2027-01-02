// The online account (11 Dec 2026: built now, switched on when the owner has a Supabase project — docs/supabase.md).
// Inert without a config (js/data/config.js: none is committed): no request to Supabase, the account box in Settings
// says it isn't set up, and the leaderboards show only your own times. With one:
//   - the page opened from a magic link signs the rider in (js/data/auth.js handleRedirect: the tokens in the URL's hash)
//   - Settings › Online account: sign in (an email gets a link) / signed in as … / sign out, and what's waiting to sync
//   - signed in: the data layer becomes the synced store (js/data/sync-queue.js) — the device's store stays the source of
//     truth, and each write is queued for Supabase and sent when online (retried with backoff)
//   - the leaderboards read Supabase (js/app/leaderboard-ui.js) with the anon key, or the rider's token when signed in
// Settings › Advanced: the project URL and anon key (kept in this browser; reload to apply).
// (Part of the app: js/app.js imports every module in js/app/.)
import { supabaseConfig, saveSupabaseConfig, storedSupabaseConfig } from '../data/config.js';
import { createAuth, PASSWORD_MIN } from '../data/auth.js';
import { createSupabaseAdapter } from '../data/supabase-adapter.js';
import { createLocalAdapter } from '../data/local-adapter.js';
import { setDataStore } from '../data/index.js';
import { createDeviceSync } from '../data/device-sync.js';
import * as store from '../store.js';
import { openProfile } from './profiles-ui.js';
import { $, toast, log, escapeHtml, profiles, session } from './core.js';
import { emailOf, remember } from './riders.js';   // [menu clean-up, 29 Dec 2026]

// [1.5.1] (owner: "Supabase for accounts - sign up with email, create PW. Allow users to sync data across multiple devices
// instead of just local. No multiplayer yet."; "need ability to import a local profile into a Supabase sync'd profile")
// Sign up and sign in with an email and a password (a reset link by email); an account is one rider, linked on each device
// to one local profile — imported from this device, or made here from the account — and synced both ways
// (js/data/device-sync.js): at start, after each saved ride, when the page is put away, and on Sync now. Never during a
// ride. The data layer stays on the device (no shared leaderboards yet).
const config = supabaseConfig();
const A = { config, auth: null, remote: null, sync: null, busy: false, last: null, err: null, recovery: false };

/** The account's state for the other screens: { configured, signedIn, user, remote (a Supabase reader), linked }. */
export function account() {
  return { configured: !!A.config, signedIn: !!A.auth?.signedIn, user: A.auth?.user || null, remote: A.remote, queued: 0, linked: A.sync?.link || null };
}

function useStore() {
  // (the records stay on the device; the leaderboards' reader is kept for later)
  A.remote = createSupabaseAdapter({ url: A.config.url, anonKey: A.config.anonKey, getAccessToken: async () => (A.auth?.signedIn ? A.auth.getAccessToken() : null) });
  setDataStore(createLocalAdapter());
  A.sync = A.auth?.signedIn ? createDeviceSync({ url: A.config.url, anonKey: A.config.anonKey, auth: A.auth, storage: localStorage, profiles, rides: store, log: (m) => log('sync', m, 'debug') }) : null;
}

/** A sync now (when linked, signed in, online, not riding). What came down is shown in place ([1.30.0] no reload: synced.js). */
export async function syncNow({ quiet = true } = {}) {
  if (!A.sync?.link || A.busy || session.running || (typeof navigator !== 'undefined' && navigator.onLine === false)) return null;
  A.busy = true; A.err = null; renderAccount();
  try {
    const r = await A.sync.syncNow();
    A.last = Date.now();
    if (!quiet) toast(r.pulled ? 'Synced — updated from your account' : 'Synced');
    if (r.pulled) await (await import('./synced.js')).applySynced(r);
    return r;
  } catch (err) {
    A.err = err?.message || String(err);
    log('sync', `Sync failed: ${A.err}`, err?.status === 401 ? 'error' : 'debug');
    if (!quiet) toast(`Sync failed: ${A.err}`);
    return null;
  } finally { A.busy = false; renderAccount(); }
}

if (config) {
  A.auth = createAuth({ url: config.url, anonKey: config.anonKey });
  A.auth.onChange(() => { useStore(); renderAccount(); document.dispatchEvent(new Event('bf:account')); });
  useStore();
  // the page opened from an email's link (a confirmed sign-up, a password reset): its session
  A.auth.handleRedirect().catch((err) => err?.message || 'Sign-in failed').then((r) => {
    if (r === 'signed-in') { document.dispatchEvent(new (document.defaultView?.Event || Event)('bf:signed-in')); toast(`Signed in as ${A.auth.user?.email || 'your account'}`); log('app', `Signed in (${A.auth.user?.email})`, 'ok'); }
    else if (r === 'recovery') { A.recovery = true; openAccount(); }
    else if (r) { toast(`Sign-in: ${r}`); log('app', `Sign-in failed: ${r}`, 'error'); }
    renderAccount();
    // at start: what changed elsewhere comes down
    syncNow();
  });
  document.addEventListener('bf:ride-saved', () => setTimeout(() => syncNow(), 1500));
  document.addEventListener('visibilitychange', () => { if (document.visibilityState === 'hidden') syncNow(); });
  addEventListener('online', () => syncNow());
}

// ---------- [menu clean-up, 29 Dec 2026] for the landing page (js/app/landing.js) ----------
/** [gpx upload] the signed-in rider's token for a request of their own (js/compiler/share.js), or null */
export const getToken = async () => (A.auth?.signedIn ? A.auth.getAccessToken() : null);
export const signIn = (email, pw) => A.auth.signIn(email, pw);
export const signUp = (email, pw) => A.auth.signUp(email, pw);
export const forgotPassword = (email) => A.auth.resetPassword(email);
const shown = async () => { A.last = Date.now(); await (await import('./synced.js')).applySynced({ library: 1 }); renderAccount(); };
/**
 * Just signed in: which rider here is this account? The one it's linked to, or was before; on a device nobody has used, a new
 * one from the account. → { id }, or { choose: [ids] } — riders here with no account of their own, to ask about.
 */
export async function settleRider() {
  const L = A.sync.link, mail = A.auth.user?.email || null;
  if (L && profiles.all.some((p) => p.id === L.profileId)) { syncNow(); return { id: L.profileId }; }
  const before = mail && profiles.all.find((p) => emailOf(p.id)?.toLowerCase() === mail.toLowerCase());
  if (before) { await A.sync.relink(before.id); profiles.setActive(before.id); await shown(); return { id: before.id }; }
  const rides = await store.listRides().catch(() => []), used = (p) => !!p.name?.trim() || rides.some((r) => profiles.ownerOf(r) === p.id);
  const mine = profiles.all.filter((p) => used(p) && !emailOf(p.id));
  if (mine.length) return { choose: mine.map((p) => p.id) };
  return { id: await chooseRider(null) };
}
/** This account is rider `id` here (their rides go up to it), or null: a new rider from the account. → the rider's id. */
export async function chooseRider(id) {
  if (id) { await A.sync.importProfile(id); profiles.setActive(id); } else {
    const rides = await store.listRides().catch(() => []), blank = profiles.all.filter((p) => !p.name?.trim() && !emailOf(p.id) && !rides.some((r) => profiles.ownerOf(r) === p.id));
    id = await A.sync.newProfileFromAccount();
    for (const p of blank) if (p.id !== id) profiles.remove(p.id);   // (the app's first, never used)
    profiles.setActive(id);
  }
  remember(id, A.auth.user?.email || null);
  await shown();
  return id;
}

// ---------- Settings › Online account ----------
const ago = (t) => { if (!t) return 'not yet'; const s = Math.round((Date.now() - t) / 1000); return s < 60 ? 'just now' : s < 3600 ? `${Math.round(s / 60)} min ago` : `${Math.round(s / 3600)} h ago`; };
const nameOf = (p, i) => escapeHtml(p?.name?.trim() || `Rider ${i + 1}`);
/** [1.5.2] The account dialog (the home's Sign in): the same box, on its own. */
export function openAccount() {
  if (!$('acctDlg')) return;
  if ($('acctBody')) $('acctBody').innerHTML = '';   // (one box at a time: the same ids)
  $('acctDlg').showModal();
  renderAccount();
  setTimeout(() => $('acctDlgBody').querySelector('input')?.focus(), 0);   // (the email box first, not the link)
}
function renderAccount() {
  const inDlg = !!$('acctDlg')?.open;
  // [1.6.2] "Or set up a profile on this device only": only for someone with no profile yet and not signed in
  const local = $('acctDlgLocal')?.closest('p');
  if (local) local.hidden = !!A.auth?.signedIn || !!profiles.active?.name?.trim();
  const box = inDlg ? $('acctDlgBody') : $('acctBody');
  if (!box) return;
  if ($('acctDlgTitle')) $('acctDlgTitle').textContent = A.auth?.signedIn ? 'Your account' : 'Sign in';
  const pill = $('hpAcct');
  if (!A.config) {
    box.innerHTML = '<p class="muted small">Syncing across devices needs an online account, which isn\'t set up on this copy of bikefree.</p>';
    return;
  }
  if (A.auth.signedIn && A.recovery) {
    box.innerHTML = `<div class="acct-form"><label>New password <input type="password" id="acctNewPw" autocomplete="new-password" minlength="${PASSWORD_MIN}"></label>
      <button type="button" id="acctSetPw">Set password</button></div><p class="muted small" id="acctMsg">At least ${PASSWORD_MIN} characters.</p>`;
    $('acctSetPw').addEventListener('click', async () => {
      try { await A.auth.setPassword($('acctNewPw').value); A.recovery = false; toast('Password changed'); renderAccount(); } catch (err) { $('acctMsg').textContent = err?.message || String(err); }
    });
    return;
  }
  // [1.6.2] (review: Sign out sat against the email, easy to hit; Stop syncing as loud as Sync now) Sign out on its own row at the end
  const OUT = '<div class="acct-out"><button type="button" class="ghost" id="acctOut">Sign out</button></div>';
  if (A.auth.signedIn) {
    if (A.sync?.link && A.auth.user.email && emailOf(A.sync.link.profileId) !== A.auth.user.email) remember(A.sync.link.profileId, A.auth.user.email);
    const L = A.sync?.link, who = escapeHtml(A.auth.user.email || A.auth.user.id);
    if (!L) {
      // linking: which rider is this account on this device?
      box.innerHTML = `<p class="small acct-who">Signed in as <b>${who}</b></p>
        <p class="small"><b>Which rider is this account?</b> Import a profile from this device — its rides, progress, kit and settings go up to your account and merge with anything already there — or make a new profile here from your account.</p>
        <div class="acct-profiles">${profiles.all.map((p, i) => `<button type="button" data-import="${escapeHtml(p.id)}">Import ${nameOf(p, i)}</button>`).join('')}
        <button type="button" class="ghost" id="acctFromAcct">New profile from my account</button></div><p class="muted small" id="acctMsg"></p>${OUT}`;
      for (const b of box.querySelectorAll('[data-import]')) b.addEventListener('click', () => link(async () => { await A.sync.importProfile(b.dataset.import); profiles.setActive(b.dataset.import); }, 'Imported — this profile now syncs with your account', true));
      $('acctFromAcct').addEventListener('click', () => link(async () => { const id = await A.sync.newProfileFromAccount(); profiles.setActive(id); }, 'Your account\'s profile is on this device', true));
    } else {
      const i = profiles.all.findIndex((p) => p.id === L.profileId);
      box.innerHTML = `<p class="small acct-who">Signed in as <b>${who}</b></p>
        <p class="small">Syncing <b>${nameOf(profiles.all[i], i)}</b> · ${A.busy ? 'syncing…' : `last synced ${ago(A.last || L.at)}`}${A.err ? ` · <span class="bad">${escapeHtml(A.err)}</span>` : ''}</p>
        <div class="acct-row"><button type="button" id="acctSync"${A.busy ? ' disabled' : ''}>Sync now</button></div>
        <p class="small"><button type="button" class="link quiet" id="acctUnlink">Stop syncing this profile on this device</button></p>${OUT}`;
      $('acctSync').addEventListener('click', () => syncNow({ quiet: false }));
      $('acctUnlink').addEventListener('click', () => { if (confirm('Stop syncing this profile on this device? Nothing is deleted here or in your account.')) { remember(A.sync.link.profileId, null); A.sync.unlink(); renderAccount(); } });
    }
    $('acctOut').addEventListener('click', async () => { await A.auth.signOut(); log('app', 'Signed out', 'ok'); renderAccount(); });
    if (pill) pill.textContent = L ? A.auth.user.email || 'Your account' : 'Choose a rider to sync';
    return;
  }
  if (pill) pill.textContent = 'Sign in to sync';
  box.innerHTML = `<div class="acct-form"><label>Email <input type="email" id="acctEmail" placeholder="you@example.com" autocomplete="email"></label>
    <label>Password <input type="password" id="acctPw" autocomplete="current-password" minlength="${PASSWORD_MIN}"></label>
    <div class="acct-row"><button type="button" id="acctIn">Sign in</button><button type="button" class="ghost" id="acctUp">Create account</button><button type="button" class="link" id="acctForgot">Forgot password?</button></div></div>
    <p class="muted small" id="acctMsg">An account keeps your rides, progress and kit in sync across your devices. Without one, everything stays on this device.</p>`;
  const msg = (t) => { $('acctMsg').textContent = t; };
  const run = (fn) => async () => {
    for (const b of box.querySelectorAll('button')) b.disabled = true;
    try { await fn(); } catch (err) { msg(err?.message || String(err)); } finally { for (const b of box.querySelectorAll('button')) b.disabled = false; }
  };
  $('acctIn').addEventListener('click', run(async () => { await A.auth.signIn($('acctEmail').value, $('acctPw').value); toast('Signed in'); }));
  $('acctUp').addEventListener('click', run(async () => {
    const r = await A.auth.signUp($('acctEmail').value, $('acctPw').value);
    if (r === 'confirm') msg('Check your email: the link confirms your account and signs you in here.'); else toast('Account created');
  }));
  $('acctForgot').addEventListener('click', run(async () => { await A.auth.resetPassword($('acctEmail').value); msg('Check your email for a link to set a new password.'); }));
  for (const id of ['acctEmail', 'acctPw']) $(id).addEventListener('keydown', (e) => { if (e.key === 'Enter') { e.preventDefault(); $('acctIn').click(); } });   // (not the settings form's Save)
}
async function link(fn, done, reload = false) {
  const m = $('acctMsg');
  for (const b of $('acctBody').querySelectorAll('button')) b.disabled = true;
  if (m) m.textContent = 'Syncing…';
  try {
    await fn(); A.last = Date.now(); toast(done);
    if (reload) setTimeout(() => location.reload(), 600); else renderAccount();
  } catch (err) { if (m) m.textContent = `Couldn't sync: ${err?.message || err}`; for (const b of $('acctBody').querySelectorAll('button')) b.disabled = false; }
}

// the project's URL and key (Advanced): filled when Settings opens, kept when it's saved
const dlg = $('settings');
$('settingsBtn')?.addEventListener('click', () => {
  const c = storedSupabaseConfig() || {};
  if ($('sbUrl')) $('sbUrl').value = c.url || '';
  if ($('sbKey')) $('sbKey').value = c.anonKey || '';
  renderAccount();
});
dlg?.addEventListener('close', () => {
  if (dlg.returnValue !== 'save' || !$('sbUrl')) return;
  const before = JSON.stringify(storedSupabaseConfig() || null);
  const url = $('sbUrl').value.trim(), anonKey = $('sbKey').value.trim();
  const saved = saveSupabaseConfig(url || anonKey ? { url, anonKey } : null);
  if ((url || anonKey) && !saved) log('app', 'Online account: that project URL or key doesn\'t look right (an https://…supabase.co URL and the anon key)', 'error');
  else if (JSON.stringify(saved) !== before) log('app', 'Online account settings saved: reload the page to use them', 'ok');
});
$('acctDlg')?.addEventListener('close', () => { $('acctDlgBody').innerHTML = ''; document.dispatchEvent(new Event('bf:account')); });
$('acctDlgLocal')?.addEventListener('click', () => { $('acctDlg').close(); openProfile(); });
$('hpAcct')?.addEventListener('click', () => { if (A.config) openAccount(); });
renderAccount();

export { renderAccount };
