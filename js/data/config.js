// Which Supabase project the app talks to (11 Dec 2026: built now, switched on later). Nothing is committed: with no
// config the app stays on the device and makes no request to Supabase at all. A config comes from, first found:
//   1. globalThis.BIKEFREE_SUPABASE = { url, anonKey }   (a deploy can set it in a small script before js/app.js)
//   2. localStorage 'bikefree.supabase.v1'               (Settings › Advanced › Online account: the project URL and anon key)
// The anon key is public by design (row-level security guards the data); never put the service-role key here.
const KEY = 'bikefree.supabase.v1';

const storageOf = (storage) => {
  if (storage) return storage;
  try { return globalThis.localStorage || null; } catch { return null; }
};

/** A config's fields cleaned up, or null when it isn't usable (an https URL — or a local one — and a key). */
export function normConfig(c) {
  const url = String(c?.url || '').trim().replace(/\/+$/, ''), anonKey = String(c?.anonKey || '').trim();
  if (!url || !anonKey) return null;
  if (!/^https:\/\/[^/\s]+$/i.test(url) && !/^http:\/\/(localhost|127\.0\.0\.1)(:\d+)?$/i.test(url)) return null;
  return { url, anonKey };
}

/** The Supabase config in use, or null (the app stays on the device). */
export function supabaseConfig({ storage = null } = {}) {
  const g = normConfig(globalThis.BIKEFREE_SUPABASE);
  if (g) return { ...g, source: 'page' };
  try {
    const st = storageOf(storage), raw = st?.getItem(KEY);
    const c = normConfig(raw ? JSON.parse(raw) : null);
    return c ? { ...c, source: 'settings' } : null;
  } catch { return null; }
}

/** Saves (or with null / empty fields clears) the config kept in this browser. → the config, or null. */
export function saveSupabaseConfig(c, { storage = null } = {}) {
  const st = storageOf(storage), n = normConfig(c);
  try { if (n) st?.setItem(KEY, JSON.stringify(n)); else st?.removeItem(KEY); } catch { /* refused: nothing kept */ }
  return n;
}

/** The config kept in this browser, as typed (for the settings fields), even if not usable. */
export function storedSupabaseConfig({ storage = null } = {}) {
  try { const raw = storageOf(storage)?.getItem(KEY); return raw ? JSON.parse(raw) : null; } catch { return null; }
}
