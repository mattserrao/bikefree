// [menu clean-up, 29 Dec 2026] The riders this device knows: { profile id: { email (the account they sync with), at } }, for
// the landing page (js/app/landing.js). Kept here only: never synced, no password.
const KEY = 'bikefree.who.v1';
const read = () => { try { return JSON.parse(localStorage.getItem(KEY) || '{}') || {}; } catch { return {}; } };
const write = (w) => { try { localStorage.setItem(KEY, JSON.stringify(w)); } catch { /* private mode */ } };
export const known = (id) => !!read()[id];
export const emailOf = (id) => read()[id]?.email || null;
/** They rode here (and `email`: with this account; null: with none any more). */
export function remember(id, email = undefined) { const w = read(); w[id] = { ...w[id], at: Date.now(), ...(email !== undefined ? { email } : {}) }; write(w); }
