// Signing in to Supabase by email magic link (11 Dec 2026: built now, switched on when a project is configured —
// js/data/config.js; docs/supabase.md). Plain fetch to Supabase Auth (GoTrue) — no SDK:
//   sendMagicLink(email)   POST /auth/v1/otp?redirect_to=<this page>  { email, create_user: true }
//   handleRedirect()       the link lands back on the page with the session in the URL's hash
//                          (#access_token=…&refresh_token=…&expires_in=…&expires_at=…&type=magiclink, or #error=…);
//                          the tokens are kept and the hash cleared from the address bar
//   getAccessToken()       the current access token, refreshed first when it's within REFRESH_EARLY_S of expiring
//                          (POST /auth/v1/token?grant_type=refresh_token { refresh_token }); one refresh at a time
//   signOut()              POST /auth/v1/logout (best effort) and the session forgotten
// The session is kept in localStorage 'bikefree.auth.v1': { accessToken, refreshToken, expiresAt (s), user: { id, email } }.
const KEY = 'bikefree.auth.v1';
export const REFRESH_EARLY_S = 60;

/** A JWT's payload (no check of its signature: the server checks it; the app reads the user's id and email). */
export function decodeJwt(token) {
  try {
    const part = String(token).split('.')[1];
    const b64 = part.replace(/-/g, '+').replace(/_/g, '/').padEnd(Math.ceil(part.length / 4) * 4, '=');
    const bin = typeof atob === 'function' ? atob(b64) : Buffer.from(b64, 'base64').toString('binary');
    const bytes = Uint8Array.from(bin, (c) => c.charCodeAt(0));
    return JSON.parse(new TextDecoder().decode(bytes));
  } catch { return null; }
}

/**
 * The magic link's redirect hash → { session } | { error } | null (not a sign-in redirect).
 * `now`: seconds (for expires_at when the hash only has expires_in).
 */
export function parseAuthRedirect(hash, now = Date.now() / 1000) {
  const h = String(hash || '').replace(/^#/, '');
  if (!h) return null;
  const q = new URLSearchParams(h);
  if (q.get('error') || q.get('error_description')) return { error: q.get('error_description') || q.get('error') || 'Sign-in failed' };
  const accessToken = q.get('access_token');
  if (!accessToken) return null;
  const expiresIn = Number(q.get('expires_in')), expiresAt = Number(q.get('expires_at'));
  const claims = decodeJwt(accessToken) || {};
  return {
    session: {
      accessToken, refreshToken: q.get('refresh_token') || null, tokenType: q.get('token_type') || 'bearer', type: q.get('type') || null,
      expiresAt: Number.isFinite(expiresAt) && expiresAt > 0 ? expiresAt : Number.isFinite(claims.exp) ? claims.exp : now + (Number.isFinite(expiresIn) ? expiresIn : 3600),
      user: claims.sub ? { id: claims.sub, email: claims.email || null } : null,
    },
  };
}

export const PASSWORD_MIN = 8;
function checkEmail(email) {
  const e = String(email || '').trim();
  if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(e)) throw new Error('Enter an email address');
  return e;
}
function checkPassword(p) { if (String(p || '').length < PASSWORD_MIN) throw new Error(`Use a password of at least ${PASSWORD_MIN} characters`); }

export function createAuth({ url, anonKey, fetch: fetchFn = null, storage = null, now = () => Date.now() / 1000, redirectTo = null } = {}) {
  const base = String(url || '').replace(/\/+$/, '');
  const st = storage || (() => { try { return globalThis.localStorage; } catch { return null; } })();
  const doFetch = (...a) => (fetchFn || globalThis.fetch)(...a);
  const listeners = new Set();
  let session = (() => { try { return JSON.parse(st?.getItem(KEY) || 'null'); } catch { return null; } })();
  let refreshing = null;

  const keep = (s) => {
    session = s;
    try { if (s) st?.setItem(KEY, JSON.stringify(s)); else st?.removeItem(KEY); } catch { /* refused */ }
    for (const fn of listeners) { try { fn(s); } catch { /* a listener's own problem */ } }
  };
  async function call(path, { method = 'POST', body, token = null, query = '' } = {}) {
    if (!base || !anonKey) throw new Error('Supabase is not configured');
    const headers = { apikey: anonKey, 'Content-Type': 'application/json', Accept: 'application/json' };
    if (token) headers.Authorization = `Bearer ${token}`;
    const res = await doFetch(`${base}/auth/v1/${path}${query}`, { method, headers, body: body === undefined ? undefined : JSON.stringify(body) });
    const text = await res.text().catch(() => '');
    let json = null;
    try { json = text ? JSON.parse(text) : null; } catch { /* not JSON */ }
    if (!res.ok) throw Object.assign(new Error(json?.msg || json?.error_description || json?.message || json?.error || `Auth ${res.status}`), { status: res.status });
    return json;
  }
  const fromTokenReply = (j, prev = null) => {
    const claims = decodeJwt(j.access_token) || {};
    return {
      accessToken: j.access_token, refreshToken: j.refresh_token || prev?.refreshToken || null, tokenType: j.token_type || 'bearer',
      expiresAt: Number(j.expires_at) || claims.exp || now() + (Number(j.expires_in) || 3600),
      user: j.user?.id ? { id: j.user.id, email: j.user.email || null } : claims.sub ? { id: claims.sub, email: claims.email || null } : prev?.user || null,
    };
  };

  const auth = {
    get session() { return session; },
    get user() { return session?.user || null; },
    get signedIn() { return !!session?.accessToken && !!session?.user?.id; },
    /** Called with the new session (or null) whenever it changes. → an unsubscribe function. */
    onChange(fn) { listeners.add(fn); return () => listeners.delete(fn); },

    /** Emails a sign-in link that brings the rider back to `redirectTo` (this page by default). */
    async sendMagicLink(email, { redirect = redirectTo } = {}) {
      const e = String(email || '').trim();
      if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(e)) throw new Error('Enter an email address');
      const to = redirect ?? (globalThis.location ? `${location.origin}${location.pathname}` : null);
      await call('otp', { body: { email: e, create_user: true }, query: to ? `?redirect_to=${encodeURIComponent(to)}` : '' });
      return true;
    },

    /**
     * The page was opened from a magic link: keep its session (and clear the tokens from the address bar). → 'signed-in',
     * an error message, or null (not a sign-in redirect).
     */
    async handleRedirect({ location: loc = globalThis.location, history: hist = globalThis.history } = {}) {
      const r = parseAuthRedirect(loc?.hash, now());
      if (!r) return null;
      try { hist?.replaceState?.(null, '', `${loc.pathname}${loc.search || ''}`); } catch { /* not allowed: leave it */ }
      if (r.error) return r.error;
      let s = r.session;
      if (!s.user) {   // (an opaque token: ask who it is)
        const u = await call('user', { method: 'GET', token: s.accessToken }).catch(() => null);
        if (u?.id) s = { ...s, user: { id: u.id, email: u.email || null } };
      }
      if (!s.user) return 'Sign-in failed (no user in the link)';
      keep(s);
      return r.session.type === 'recovery' ? 'recovery' : 'signed-in';   // ([1.5.1] a password reset's link: set a new one)
    },

    // ---------- [1.5.1] (owner: "sign up with email, create PW") email and password ----------
    /**
     * A new account. → 'signed-in' (the project doesn't ask to confirm emails) or 'confirm' (a link was emailed: it signs
     * the rider in when opened — handleRedirect).
     */
    async signUp(email, password, { redirect = redirectTo } = {}) {
      const e = checkEmail(email); checkPassword(password);
      const to = redirect ?? (globalThis.location ? `${location.origin}${location.pathname}` : null);
      const j = await call('signup', { body: { email: e, password }, query: to ? `?redirect_to=${encodeURIComponent(to)}` : '' });
      if (j?.access_token) { keep(fromTokenReply(j)); return 'signed-in'; }
      return 'confirm';
    },
    async signIn(email, password) {
      const e = checkEmail(email);
      if (!password) throw new Error('Enter your password');
      const j = await call('token', { query: '?grant_type=password', body: { email: e, password } });
      keep(fromTokenReply(j));
      return true;
    },
    /** Emails a link to set a new password (it opens the app signed in, with type=recovery: setPassword then). */
    async resetPassword(email, { redirect = redirectTo } = {}) {
      const e = checkEmail(email);
      const to = redirect ?? (globalThis.location ? `${location.origin}${location.pathname}` : null);
      await call('recover', { body: { email: e }, query: to ? `?redirect_to=${encodeURIComponent(to)}` : '' });
      return true;
    },
    async setPassword(password) {
      checkPassword(password);
      const token = await auth.getAccessToken();
      if (!token) throw new Error('Sign in first');
      await call('user', { method: 'PUT', token, body: { password } });
      return true;
    },

    /** The access token, refreshed first when it's about to expire (null: not signed in, or the refresh was refused). */
    async getAccessToken() {
      if (!session?.accessToken) return null;
      if (session.expiresAt - now() > REFRESH_EARLY_S) return session.accessToken;
      return (await auth.refresh()) ? session.accessToken : null;
    },

    /** Swaps the refresh token for a new session (one at a time). → true when refreshed. */
    refresh() {
      if (!session?.refreshToken) return Promise.resolve(false);
      refreshing ||= (async () => {
        const prev = session;
        try {
          const j = await call('token', { query: '?grant_type=refresh_token', body: { refresh_token: prev.refreshToken } });
          keep(fromTokenReply(j, prev));
          return true;
        } catch (err) {
          // refused (the refresh token used or revoked): signed out; offline / a server error: keep it, try later
          if (err?.status >= 400 && err.status < 500) keep(null);
          return false;
        } finally { refreshing = null; }
      })();
      return refreshing;
    },

    async signOut() {
      const token = session?.accessToken;
      keep(null);
      if (token) await call('logout', { token }).catch(() => {});
    },
  };
  return auth;
}
