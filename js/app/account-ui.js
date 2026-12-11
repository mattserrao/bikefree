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
import { createAuth } from '../data/auth.js';
import { createSupabaseAdapter } from '../data/supabase-adapter.js';
import { createSyncQueue, createSyncedStore } from '../data/sync-queue.js';
import { createLocalAdapter } from '../data/local-adapter.js';
import { setDataStore } from '../data/index.js';
import { $, toast, log, escapeHtml } from './core.js';

const config = supabaseConfig();
const A = { config, auth: null, remote: null, queue: null };

/** The account's state for the other screens: { configured, signedIn, user, remote (a Supabase reader), queued }. */
export function account() {
  return { configured: !!A.config, signedIn: !!A.auth?.signedIn, user: A.auth?.user || null, remote: A.remote, queued: A.queue?.size || 0 };
}

function useStore() {
  if (A.auth?.signedIn) {
    A.remote = createSupabaseAdapter({ url: A.config.url, anonKey: A.config.anonKey, getAccessToken: () => A.auth.getAccessToken(), userId: A.auth.user.id });
    if (!A.queue) { A.queue = createSyncQueue({ remote: A.remote, log: (m) => log('sync', m, 'debug') }); A.queue.onChange(() => renderAccount()); }
    setDataStore(createSyncedStore({ local: createLocalAdapter(), remote: A.remote, queue: A.queue }));
    A.queue.flush().catch(() => {});
  } else {
    // (signed out: the leaderboards still read with the anon key; everything else stays on the device)
    A.remote = createSupabaseAdapter({ url: A.config.url, anonKey: A.config.anonKey, getAccessToken: async () => null });
    setDataStore(createLocalAdapter());
  }
}

if (config) {
  A.auth = createAuth({ url: config.url, anonKey: config.anonKey });
  A.auth.onChange((s) => { if (!s) { useStore(); renderAccount(); } });
  useStore();   // (a session kept from before: signed in at once)
  addEventListener('online', () => A.queue?.flush().catch(() => {}));
  // the page opened from a magic link: its session (before any ride: the menu is still loading)
  A.auth.handleRedirect().catch((err) => err?.message || 'Sign-in failed').then((r) => {
    if (r === 'signed-in') { useStore(); toast(`Signed in as ${A.auth.user?.email || 'your account'}`); log('app', `Signed in (${A.auth.user?.email || A.auth.user?.id})`, 'ok'); }
    else if (r) { toast(`Sign-in: ${r}`); log('app', `Sign-in failed: ${r}`, 'error'); }
    renderAccount();
  });
}

// ---------- Settings › Online account ----------
function renderAccount() {
  const box = $('acctBody');
  if (!box) return;
  if (!A.config) {
    box.innerHTML = '<p class="muted small">Leaderboards and syncing need an online account, which isn\'t set up on this copy of bikefree.</p>';
    return;
  }
  if (A.auth.signedIn) {
    const n = A.queue?.size || 0;
    box.innerHTML = `<div class="acct-row"><span>Signed in as <b>${escapeHtml(A.auth.user.email || A.auth.user.id)}</b></span>
      <button type="button" class="ghost" id="acctOut">Sign out</button></div>
      <p class="muted small">${n ? `${n} change${n === 1 ? '' : 's'} waiting to sync (sent when online).` : 'Your segment times, achievements and rides sync to your account.'}</p>`;
    $('acctOut').addEventListener('click', async () => {
      const left = A.queue?.size || 0;
      if (left && !confirm(`${left} change${left === 1 ? ' hasn\'t' : 's haven\'t'} reached your account yet. Sign out anyway? (They stay on this device.)`)) return;
      A.queue?.clear();
      await A.auth.signOut();
      log('app', 'Signed out', 'ok');
      renderAccount();
    });
    return;
  }
  box.innerHTML = `<div class="acct-row"><input type="email" id="acctEmail" placeholder="you@example.com" autocomplete="email" aria-label="Email">
    <button type="button" id="acctIn">Email me a sign-in link</button></div>
    <p class="muted small" id="acctMsg">Sign in to put your times on the leaderboards. Everything stays on this device too.</p>`;
  const send = async () => {
    const btn = $('acctIn'), msg = $('acctMsg');
    btn.disabled = true;
    try {
      await A.auth.sendMagicLink($('acctEmail').value);
      msg.textContent = 'Check your email: the link signs you in on this page.';
    } catch (err) { msg.textContent = `Could not send the link: ${err?.message || err}`; } finally { btn.disabled = false; }
  };
  $('acctIn').addEventListener('click', send);
  $('acctEmail').addEventListener('keydown', (e) => { if (e.key === 'Enter') { e.preventDefault(); send(); } });   // (not the settings form's Save)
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
renderAccount();

export { renderAccount };
