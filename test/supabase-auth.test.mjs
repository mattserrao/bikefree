// Signing in by magic link (js/data/auth.js) and the project config (js/data/config.js), 11 Dec 2026, over a mocked fetch:
// the link request, the redirect's tokens parsed from the URL's hash (and the hash cleared), an error redirect, the token
// refreshed before it expires (one request for many callers), a refused refresh signing out, sign-out; and no config →
// nothing (no request at all).
import test from 'node:test';
import assert from 'node:assert/strict';
import { createAuth, parseAuthRedirect, decodeJwt } from '../js/data/auth.js';
import { supabaseConfig, saveSupabaseConfig, normConfig } from '../js/data/config.js';
import { memoryStorage } from '../js/data/local-adapter.js';

const b64 = (o) => Buffer.from(JSON.stringify(o)).toString('base64url');
const jwt = (claims) => `${b64({ alg: 'HS256' })}.${b64(claims)}.sig`;
function mockFetch(reply) {
  const calls = [];
  const f = async (url, init = {}) => {
    calls.push({ url: String(url), method: init.method || 'GET', headers: init.headers || {}, body: init.body ? JSON.parse(init.body) : undefined });
    const r = await reply(String(url), init, calls.length);
    return new Response(r.body === undefined ? '' : JSON.stringify(r.body), { status: r.status || 200 });
  };
  f.calls = calls;
  return f;
}

test('parseAuthRedirect: the session from the hash (the user from the token), an error, or nothing', () => {
  const at = jwt({ sub: 'user-1', email: 'ann@example.com', exp: 2000 });
  const r = parseAuthRedirect(`#access_token=${at}&expires_in=3600&refresh_token=rt1&token_type=bearer&type=magiclink`, 1000);
  assert.equal(r.session.accessToken, at);
  assert.equal(r.session.refreshToken, 'rt1');
  assert.equal(r.session.expiresAt, 2000);   // (the token's exp when the hash has no expires_at)
  assert.deepEqual(r.session.user, { id: 'user-1', email: 'ann@example.com' });
  assert.equal(parseAuthRedirect(`#access_token=${at}&expires_at=1500&refresh_token=x`, 1000).session.expiresAt, 1500);
  assert.equal(parseAuthRedirect('#access_token=opaque&expires_in=60', 1000).session.expiresAt, 1060);
  assert.deepEqual(parseAuthRedirect('#error=access_denied&error_code=otp_expired&error_description=Email+link+is+invalid+or+has+expired'), { error: 'Email link is invalid or has expired' });
  assert.equal(parseAuthRedirect(''), null);
  assert.equal(parseAuthRedirect('#route=longvalley'), null);
  assert.deepEqual(decodeJwt(jwt({ sub: 'é' })), { sub: 'é' });
  assert.equal(decodeJwt('nope'), null);
});

test('the magic link: POST /auth/v1/otp with the email and the page to come back to', async () => {
  const f = mockFetch(() => ({ body: {} }));
  const auth = createAuth({ url: 'https://p.supabase.co/', anonKey: 'anon', fetch: f, storage: memoryStorage() });
  await auth.sendMagicLink(' ann@example.com ', { redirect: 'https://bikefree.test/app/' });
  const c = f.calls[0];
  assert.equal(c.method, 'POST');
  assert.equal(c.url, 'https://p.supabase.co/auth/v1/otp?redirect_to=https%3A%2F%2Fbikefree.test%2Fapp%2F');
  assert.equal(c.headers.apikey, 'anon');
  assert.deepEqual(c.body, { email: 'ann@example.com', create_user: true });
  await assert.rejects(auth.sendMagicLink('not an email'), /email/);
  assert.equal(f.calls.length, 1);
});

test('handleRedirect keeps the session, clears the hash; the token is refreshed before it expires, once for many callers', async () => {
  let now = 1000;
  const storage = memoryStorage();
  const at1 = jwt({ sub: 'user-1', email: 'ann@example.com', exp: 1100 });
  const at2 = jwt({ sub: 'user-1', email: 'ann@example.com', exp: 4700 });
  const f = mockFetch((url) => (url.includes('grant_type=refresh_token') ? { body: { access_token: at2, refresh_token: 'rt2', expires_in: 3600, expires_at: 4700, user: { id: 'user-1', email: 'ann@example.com' } } } : { status: 404 }));
  const auth = createAuth({ url: 'https://p.supabase.co', anonKey: 'anon', fetch: f, storage, now: () => now });
  const replaced = [];
  const loc = { hash: `#access_token=${at1}&expires_at=1100&refresh_token=rt1&type=magiclink`, pathname: '/bikefree/', search: '' };
  const changes = [];
  auth.onChange((s) => changes.push(s?.accessToken || null));
  assert.equal(await auth.handleRedirect({ location: loc, history: { replaceState: (...a) => replaced.push(a[2]) } }), 'signed-in');
  assert.deepEqual(replaced, ['/bikefree/']);
  assert.equal(auth.signedIn, true);
  assert.equal(auth.user.email, 'ann@example.com');
  assert.equal(await auth.getAccessToken(), at1, 'still 100 s left: no refresh');
  assert.equal(f.calls.length, 0);
  now = 1050;   // (50 s left: refreshed first)
  const [a, b] = await Promise.all([auth.getAccessToken(), auth.getAccessToken()]);
  assert.equal(a, at2); assert.equal(b, at2);
  assert.equal(f.calls.length, 1, 'one refresh for both');
  assert.equal(f.calls[0].url, 'https://p.supabase.co/auth/v1/token?grant_type=refresh_token');
  assert.deepEqual(f.calls[0].body, { refresh_token: 'rt1' });
  assert.equal(auth.session.refreshToken, 'rt2');
  // kept: a new page load is signed in
  const again = createAuth({ url: 'https://p.supabase.co', anonKey: 'anon', fetch: f, storage, now: () => now });
  assert.equal(again.signedIn, true);
  assert.equal(await again.getAccessToken(), at2);
  assert.deepEqual(changes, [at1, at2]);
  // not a sign-in redirect: nothing
  assert.equal(await auth.handleRedirect({ location: { hash: '', pathname: '/' } }), null);
});

test('a refused refresh signs out; a network failure keeps the session; sign-out calls logout and forgets it', async () => {
  let now = 1000, mode = 'offline';
  const f = mockFetch((url) => {
    if (url.endsWith('/logout')) return { status: 204 };
    if (mode === 'offline') throw new TypeError('Failed to fetch');
    return { status: 400, body: { error: 'invalid_grant', error_description: 'Invalid Refresh Token: Already Used' } };
  });
  const storage = memoryStorage();
  const auth = createAuth({ url: 'https://p.supabase.co', anonKey: 'anon', fetch: f, storage, now: () => now });
  await auth.handleRedirect({ location: { hash: `#access_token=${jwt({ sub: 'u' })}&expires_at=1010&refresh_token=rt`, pathname: '/' }, history: null });
  assert.equal(await auth.getAccessToken(), null, 'offline: no token now');
  assert.equal(auth.signedIn, true, '…but still signed in');
  mode = 'refused';
  assert.equal(await auth.getAccessToken(), null);
  assert.equal(auth.signedIn, false, 'refused: signed out');
  await auth.handleRedirect({ location: { hash: `#access_token=${jwt({ sub: 'u' })}&expires_at=9999&refresh_token=rt`, pathname: '/' } });
  await auth.signOut();
  assert.equal(auth.signedIn, false);
  assert.equal(storage.getItem('bikefree.auth.v1'), null);
  assert.match(f.calls.at(-1).url, /\/auth\/v1\/logout$/);
  assert.match(f.calls.at(-1).headers.Authorization, /^Bearer /);
});

test('the config: none by default (inert), from the page or this browser, only a usable URL and key', () => {
  const storage = memoryStorage();
  delete globalThis.BIKEFREE_SUPABASE;
  assert.equal(supabaseConfig({ storage }), null);
  assert.equal(normConfig({ url: 'http://evil.example', anonKey: 'k' }), null);
  assert.equal(normConfig({ url: 'https://p.supabase.co/', anonKey: '' }), null);
  assert.deepEqual(saveSupabaseConfig({ url: ' https://p.supabase.co/ ', anonKey: ' k ' }, { storage }), { url: 'https://p.supabase.co', anonKey: 'k' });
  assert.deepEqual(supabaseConfig({ storage }), { url: 'https://p.supabase.co', anonKey: 'k', source: 'settings' });
  globalThis.BIKEFREE_SUPABASE = { url: 'https://q.supabase.co', anonKey: 'k2' };
  assert.equal(supabaseConfig({ storage }).url, 'https://q.supabase.co');
  delete globalThis.BIKEFREE_SUPABASE;
  saveSupabaseConfig(null, { storage });
  assert.equal(supabaseConfig({ storage }), null);
});
