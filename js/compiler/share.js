// Sharing an uploaded route: the recipe (not the world) as one row in Supabase, owned by an account and read by its link; the friend's browser builds the world from it.
// Behind a switch that is OFF: nothing here runs, and no request is made, until the owner has applied supabase/gpx-routes.sql and turned it on
// (globalThis.BIKEFREE_GPX_SHARE = true in a small script before js/app.js, or localStorage 'bikefree.gpxShare' = '1' to try it on one device).
// Plain fetch to PostgREST, as js/data/device-sync.js does; no SDK.
import { unpackLine, packLine, roadRevision } from './road.js';

export const shareOn = () => { try { return globalThis.BIKEFREE_GPX_SHARE === true || globalThis.localStorage?.getItem('bikefree.gpxShare') === '1'; } catch { return false; } };
export const UUID = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;
/** The link a friend opens: the app's own address with ?route=<id>. */
export const shareLink = (id, base = globalThis.location ? location.origin + location.pathname : '') => `${base}?route=${id}`;
/** The id in a page address, or null. */
export const linkId = (search = globalThis.location?.search || '') => { const id = new URLSearchParams(search).get('route'); return id && UUID.test(id) ? id.toLowerCase() : null; };

/**
 * Privacy before sharing: the first and last metres cut off (a ride that starts at a front door), and nothing but the line, the heights and the choices kept.
 * A recipe never holds times or heart rate (the cleaning drops them); this also drops the rider's own name for the route if asked.
 * → { recipe, trimmedM: [start, end], km }     The road revision changes with the cut: it is another road.
 */
export function privacyTrim(recipe, { startM = 300, endM = 300, name = null } = {}) {
  const u = unpackLine(recipe.line), n = u.line.length, a = Math.max(0, Math.round(startM / 10)), b = Math.max(0, Math.round(endM / 10));
  if (n - a - b < 100) throw new Error('The route is too short to cut that much off.');
  const line = u.line.slice(a, n - b), ele = u.ele.slice(a, n - b), packed = packLine(line, ele);
  return { recipe: { v: recipe.v, roadV: recipe.roadV, worldV: recipe.worldV, name: (name ?? recipe.name).slice(0, 80), line: packed, seed: recipe.seed, choices: { dress: recipe.choices?.dress !== false }, revision: roadRevision(packed) }, trimmedM: [a * 10, b * 10], km: (line.length - 1) / 100 };
}

/** The share service for one signed-in rider: { share(recipe, opts) → { id, link }, open(id) → row | null, mine() → rows, revoke(id) }. Throws when the switch is off. */
export function createShare({ url, anonKey, getAccessToken, fetch: fetchFn = null }) {
  const base = String(url || '').replace(/\/+$/, ''), doFetch = (...a) => (fetchFn || globalThis.fetch)(...a);
  async function rest(path, { method = 'GET', body, prefer = null } = {}) {
    if (!shareOn()) throw new Error('Sharing routes is not switched on.');
    const token = await getAccessToken?.(); if (!token) throw Object.assign(new Error('Sign in to share or open a shared route.'), { status: 401 });
    const headers = { apikey: anonKey, Authorization: `Bearer ${token}`, Accept: 'application/json' }; if (body !== undefined) headers['Content-Type'] = 'application/json'; if (prefer) headers.Prefer = prefer;
    const res = await doFetch(`${base}/rest/v1/${path}`, { method, headers, body: body === undefined ? undefined : JSON.stringify(body) }), text = await res.text().catch(() => '');
    if (!res.ok) { let j = null; try { j = JSON.parse(text); } catch { /* not JSON */ } throw Object.assign(new Error(j?.message || `Sharing failed (${res.status})`), { status: res.status }); }
    return text ? JSON.parse(text) : null;
  }
  return {
    /** Put a recipe up; trim: { startM, endM } (default 300 m each end). → { id, link, km, trimmedM } */
    async share(recipe, { trim = {}, place = null } = {}) {
      const t = privacyTrim(recipe, trim), rows = await rest('shared_routes', { method: 'POST', prefer: 'return=representation', body: { name: t.recipe.name, recipe: t.recipe, road_rev: t.recipe.revision, km: +t.km.toFixed(2), place: place ? String(place).slice(0, 120) : null, trimmed_m: t.trimmedM } });
      return { id: rows[0].id, link: shareLink(rows[0].id), km: t.km, trimmedM: t.trimmedM };
    },
    /** A friend's link → { id, name, recipe, road_rev, km, place } or null (unknown or revoked). */
    async open(id) { if (!UUID.test(id)) return null; const rows = await rest('rpc/shared_route', { method: 'POST', body: { link: id } }); const r = Array.isArray(rows) ? rows[0] : rows; if (!r?.recipe) return null; if (roadRevision(r.recipe.line) !== r.road_rev) throw new Error('This shared route is damaged (its road does not match its number).'); return r; },
    mine: () => rest('shared_routes?select=id,name,km,place,opened,revoked,created_at&order=created_at.desc'),
    revoke: (id) => rest(`shared_routes?id=eq.${encodeURIComponent(id)}`, { method: 'PATCH', body: { revoked: true }, prefer: 'return=minimal' }),
  };
}
/**
 * The "route revision" a race or a drop-in room goes by (multiplayer review, point 8): two riders are on the same road only when this is the same.
 * A compiled route: its road's number (the same on every device that built the same recipe). A built-in route: null here (the app's version covers it).
 */
export const roomRevision = (route) => route?.scene?.compiled?.revision || null;
/** A shared row as a library item a friend's device can list, ride plain and build: { id, kind, name, text (GPX), recipe, sharedFrom }. */
export function itemOf(row, toGpx) {
  const u = unpackLine(row.recipe.line);
  return { id: `route-s${row.id.replace(/-/g, '').slice(0, 12)}`, kind: 'route', name: row.name, text: toGpx(row.name, u.line, u.ele), recipe: row.recipe, sharedFrom: row.id };
}
