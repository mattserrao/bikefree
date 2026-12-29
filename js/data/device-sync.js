// [1.5.1] Syncing a rider across devices (owner: "Supabase for accounts - sign up with email, create PW. Allow users to sync
// data across multiple devices instead of just local. No multiplayer yet."; "need ability to import a local profile into a
// Supabase sync'd profile"). An account is one rider: on each device it is linked to one local profile (imported, or made
// from the account), and that profile's data goes both ways:
//   - its records in localStorage (settings, the profile itself, kit, team, ghosts, velodrome records, tours, and the data
//     layer's efforts, achievements, ride summaries and XP — js/data/local-adapter.js) ↔ the table sync_kv, one row a key
//   - its saved rides (IndexedDB: summary and track) ↔ sync_rides, the track gzipped; a deleted ride is a tombstone
//   - the device's own routes and workouts (IndexedDB library) ↔ sync_kv 'lib.<id>'
// Each key's last synced value is remembered by its hash: changed here only → sent; changed there only → taken; changed
// on both → merged (lists of records by id unioned, objects key by key, a plain value: this device's own edit wins —
// except on a new device's first sync, where the account's wins). The profile's id differs per device, so on the way up
// it is written as '@me' in keys and values, and back as this device's id on the way down.
// Device-only settings (graphics, quality, the HUD's size, the trainer's ratio, debugging) stay on each device.
// Plain fetch to PostgREST (supabase/sync.sql); no SDK. Not during a ride (js/app/account-ui.js decides when).

export const SYNC = { linkKey: 'bikefree.account.v1', me: '@me', ridesPage: 200 };
export const DEVICE_SETTINGS = ['worldQuality', 'engine', 'gfx', 'hudSize', 'minimap', 'minimapView', 'realRatio', 'fpsCounter', 'bugFinder', 'haptics'];
const PER_PROFILE = ['bikefree.kit.', 'bikefree.kitSeen.', 'bikefree.team.', 'bikefree.ghost.', 'bikefree.velodrome.', 'bikefree.tours.v1.'];
const DATA = 'bikefree.data.v1.';
const NOT_DATA = new Set(['bikefree.data.v1.pending', 'bikefree.data.v1.queue', 'bikefree.data.v1.effortKeys', 'bikefree.data.v1.achievementUsers', 'bikefree.data.v1.profiles']);

/** FNV-1a over a string → 8 hex digits (which values changed since the last sync). */
export function hashOf(str) {
  let h = 0x811c9dc5;
  const s = String(str);
  for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 0x01000193); }
  return (h >>> 0).toString(16).padStart(8, '0');
}
/** JSON with every object's keys sorted ([1.5.1] the database's jsonb reorders keys: the same value must hash the same). */
export function canon(v) {
  if (Array.isArray(v)) return `[${v.map(canon).join(',')}]`;
  if (v && typeof v === 'object') return `{${Object.keys(v).sort().filter((k) => v[k] !== undefined).map((k) => `${JSON.stringify(k)}:${canon(v[k])}`).join(',')}}`;
  return JSON.stringify(v ?? null);
}
const hv = (v) => hashOf(canon(v ?? null));
const swap = (v, from, to) => (v == null ? v : JSON.parse(JSON.stringify(v).split(from).join(to)));
const isObj = (x) => x && typeof x === 'object' && !Array.isArray(x);
const keyOf = (x) => (isObj(x) ? x.id ?? x.achievementId ?? x.key ?? null : null);

/**
 * Two versions of a value → one. Lists of records (each with an id) are unioned by id (`pref`'s copy of a shared id
 * kept), and kept in order of their startedAt / at / createdAt when they have one; objects merge key by key; anything
 * else: `pref` ('local' | 'remote') wins.
 */
export function mergeValue(local, remote, pref = 'local') {
  if (local === undefined || local === null) return remote;
  if (remote === undefined || remote === null) return local;
  if (Array.isArray(local) && Array.isArray(remote) && [...local, ...remote].every((x) => keyOf(x) != null)) {
    const byId = new Map();
    for (const x of pref === 'local' ? [...remote, ...local] : [...local, ...remote]) byId.set(String(keyOf(x)), x);
    const out = [...byId.values()], t = (x) => x.startedAt ?? x.at ?? x.createdAt ?? x.unlockedAt;
    if (out.every((x) => Number.isFinite(t(x)))) out.sort((a, b) => t(a) - t(b));
    return out;
  }
  if (isObj(local) && isObj(remote)) {
    const out = {};
    for (const k of new Set([...Object.keys(remote), ...Object.keys(local)])) out[k] = mergeValue(local[k], remote[k], pref);
    return out;
  }
  return pref === 'local' ? local : remote;
}

/** The local keys of profile `pid` that sync, as [{ local, remote }] (the data layer's: those naming the profile). */
export function syncedKeys(storage, pid) {
  const out = [{ local: 'bikefree.settings.v1', remote: 'settings' }];
  for (const p of PER_PROFILE) out.push({ local: p + pid, remote: p + SYNC.me });
  for (let i = 0; i < storage.length; i++) {
    const k = storage.key(i);
    if (!k?.startsWith(DATA) || NOT_DATA.has(k)) continue;
    if (k.split('.').includes(pid)) out.push({ local: k, remote: k.split(pid).join(SYNC.me) });
  }
  return out;
}

async function gzipB64(text) {
  if (typeof CompressionStream === 'undefined') return `raw:${text}`;
  const buf = await new Response(new Blob([text]).stream().pipeThrough(new CompressionStream('gzip'))).arrayBuffer();
  let s = ''; const b = new Uint8Array(buf);
  for (let i = 0; i < b.length; i += 0x8000) s += String.fromCharCode(...b.subarray(i, i + 0x8000));
  return `gz:${btoa(s)}`;
}
async function gunzipB64(data) {
  if (!data) return null;
  if (data.startsWith('raw:')) return data.slice(4);
  const bin = atob(data.slice(3)), b = Uint8Array.from(bin, (c) => c.charCodeAt(0));
  return new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).text();
}

/**
 * @param o.url, o.anonKey   the project
 * @param o.auth            js/data/auth.js (getAccessToken, user)
 * @param o.storage         localStorage
 * @param o.profiles        js/profiles.js Profiles (all, firstId, create, the store's data)
 * @param o.rides           { listRides, getRide, saveRide, deleteRide, listLibrary, saveLibraryItem, deleteLibraryItem } (js/store.js)
 */
export function createDeviceSync({ url, anonKey, auth, storage, profiles, rides, fetch: fetchFn = null, log = () => {} }) {
  const base = String(url || '').replace(/\/+$/, '');
  const doFetch = (...a) => (fetchFn || globalThis.fetch)(...a);
  const readJson = (k, d = null) => { try { const r = storage.getItem(k); return r == null ? d : JSON.parse(r); } catch { return d; } };
  const writeJson = (k, v) => { try { if (v == null) storage.removeItem(k); else storage.setItem(k, JSON.stringify(v)); } catch { /* full or refused */ } };

  /** The link on this device: { userId, profileId, lastSync, hashes, rides: [ids synced], lib: [ids synced], at } | null */
  const link = () => { const l = readJson(SYNC.linkKey); return l && l.userId === auth.user?.id ? l : null; };
  const saveLink = (l) => writeJson(SYNC.linkKey, l);

  async function rest(path, { method = 'GET', body, prefer = null } = {}) {
    const token = await auth.getAccessToken();
    if (!token) throw Object.assign(new Error('Not signed in'), { status: 401 });
    const headers = { apikey: anonKey, Authorization: `Bearer ${token}`, Accept: 'application/json' };
    if (body !== undefined) headers['Content-Type'] = 'application/json';
    if (prefer) headers.Prefer = prefer;
    const res = await doFetch(`${base}/rest/v1/${path}`, { method, headers, body: body === undefined ? undefined : JSON.stringify(body) });
    const text = await res.text().catch(() => '');
    if (!res.ok) { let j = null; try { j = JSON.parse(text); } catch { /* */ } throw Object.assign(new Error(j?.message || `Sync ${res.status}`), { status: res.status }); }
    return text ? JSON.parse(text) : null;
  }
  const upsert = (table, rows) => (rows.length ? rest(`${table}?on_conflict=user_id,${table === 'sync_kv' ? 'key' : 'id'}`, { method: 'POST', body: rows, prefer: 'resolution=merge-duplicates,return=minimal' }) : null);

  // ---------- the profile's own record (in bikefree.profiles.v1) ----------
  const profileRec = (pid) => { const p = profiles.all.find((x) => x.id === pid); if (!p) return null; const { id, ...rest } = p; return rest; };
  function setProfileRec(pid, rec) {
    const p = profiles.all.find((x) => x.id === pid);
    if (!p || !rec) return;
    Object.assign(p, { ...rec, id: pid });
    profiles._save?.();
  }
  const settingsOut = (s) => { if (!s) return s; const o = { ...s }; for (const k of DEVICE_SETTINGS) delete o[k]; return o; };
  const settingsIn = (remote) => { const mine = readJson('bikefree.settings.v1', {}) || {}; const o = { ...mine, ...remote }; for (const k of DEVICE_SETTINGS) if (k in mine) o[k] = mine[k]; else delete o[k]; return o; };

  /** Reads a synced key's value here (in the account's form: '@me' for the profile). */
  function localValue(pid, { local, remote }) {
    if (remote === 'profile') return profileRec(pid);
    const v = readJson(local);
    return swap(remote === 'settings' ? settingsOut(v) : v, pid, SYNC.me);
  }
  function setLocalValue(pid, { local, remote }, value) {
    if (remote === 'profile') return setProfileRec(pid, value);
    const v = swap(value, SYNC.me, pid);
    writeJson(local, remote === 'settings' ? settingsIn(v) : v);
    // the data layer's indexes: this profile's efforts and achievements listed
    if (local.startsWith(`${DATA}efforts.${pid}.`)) {
      const idx = readJson(`${DATA}effortKeys`, []) || [], k = `${pid}|${local.slice(`${DATA}efforts.${pid}.`.length)}`;
      if (!idx.includes(k)) writeJson(`${DATA}effortKeys`, [...idx, k]);
    } else if (local === `${DATA}achievements.${pid}`) {
      const idx = readJson(`${DATA}achievementUsers`, []) || [];
      if (!idx.includes(pid)) writeJson(`${DATA}achievementUsers`, [...idx, pid]);
    }
  }

  /**
   * One sync. first: 'import' (this device's profile into the account: its values win a clash) or 'new' (a profile made
   * here from the account: the account's win). → { pulled, pushed, rides: { up, down, deleted } } (pulled: values changed here).
   */
  async function syncNow({ first = null } = {}) {
    const L = link();
    if (!L) throw new Error('No profile is linked to this account on this device');
    const pid = L.profileId, hashes = { ...(L.hashes || {}) };
    const out = { pulled: 0, pushed: 0, library: 0, rides: { up: 0, down: 0, deleted: 0 } };
    // ---- the keys ----
    const remoteRows = await rest('sync_kv?select=key,value,updated_at');
    const remote = new Map(remoteRows.map((r) => [r.key, r]));
    const keys = [{ local: null, remote: 'profile' }, ...syncedKeys(storage, pid)];
    for (const r of remoteRows) if (!keys.some((k) => k.remote === r.key) && !r.key.startsWith('lib.')) keys.push({ local: r.key.split(SYNC.me).join(pid), remote: r.key });
    const up = [];
    for (const k of keys) {
      const mine = localValue(pid, k), there = remote.get(k.remote)?.value ?? null;
      const hMine = hv(mine), hThere = hv(there), hLast = hashes[k.remote];
      if (hMine === hThere) { hashes[k.remote] = hMine; continue; }
      const changedHere = hMine !== hLast, changedThere = hThere !== hLast && there != null;
      let v;
      if (changedHere && changedThere) v = mergeValue(mine, there, first === 'new' ? 'remote' : 'local');
      else if (changedThere) v = there;
      else v = mine;
      const hNew = hv(v);
      if (hNew !== hMine) { setLocalValue(pid, k, v); out.pulled++; }
      if (hNew !== hThere && v != null) { up.push({ user_id: auth.user.id, key: k.remote, value: v }); out.pushed++; }
      hashes[k.remote] = hNew;
    }
    for (let i = 0; i < up.length; i += 50) await upsert('sync_kv', up.slice(i, i + 50));
    // ---- the library (routes and workouts made on a device) ----
    const lib = new Set(L.lib || []), libUp = [];
    const mineLib = await rides.listLibrary().catch(() => []);
    const mineIds = new Set(mineLib.map((x) => x.id));
    for (const r of remoteRows) {
      if (!r.key.startsWith('lib.')) continue;
      const id = r.key.slice(4);
      if (r.value == null) { if (mineIds.has(id) && lib.has(id)) { await rides.deleteLibraryItem(id); out.pulled++; out.library++; } lib.delete(id); continue; }
      if (!mineIds.has(id) && !lib.has(id)) { await rides.saveLibraryItem(r.value); out.pulled++; out.library++; }
      lib.add(id);
    }
    for (const it of mineLib) if (!remote.has(`lib.${it.id}`)) { libUp.push({ user_id: auth.user.id, key: `lib.${it.id}`, value: it }); lib.add(it.id); }
    for (const id of [...lib]) if (!mineIds.has(id) && remote.get(`lib.${id}`)?.value) { libUp.push({ user_id: auth.user.id, key: `lib.${id}`, value: null }); lib.delete(id); }   // (deleted here)
    await upsert('sync_kv', libUp);
    // ---- the rides ----
    const synced = new Set(L.rides || []);
    const all = await rides.listRides();
    const mine = all.filter((r) => r.profileId === pid || (r.profileId == null && pid === profiles.firstId));
    const mineIds2 = new Set(mine.map((r) => r.id));
    const there = await rest('sync_rides?select=id,deleted,updated_at');
    const thereMap = new Map(there.map((r) => [r.id, r]));
    // down: theirs not here (a tombstone deletes here)
    for (const r of there) {
      if (r.deleted) { if (mineIds2.has(r.id) && synced.has(r.id)) { await rides.deleteRide(r.id); out.rides.deleted++; out.pulled++; } synced.delete(r.id); continue; }
      if (mineIds2.has(r.id) || all.some((x) => x.id === r.id)) { synced.add(r.id); continue; }
      if (synced.has(r.id)) continue;   // (synced before, gone here: deleted on this device — its tombstone goes up below)
      const [row] = await rest(`sync_rides?select=track&id=eq.${encodeURIComponent(r.id)}`);
      const text = await gunzipB64(row?.track);
      if (!text) continue;
      const ride = swap(JSON.parse(text), SYNC.me, pid);
      ride.profileId = pid;
      await rides.saveRide(ride);
      synced.add(r.id); mineIds2.add(r.id); out.rides.down++; out.pulled++;   // (now ours here too: not a tombstone below)
    }
    // up: ours not there; a ride deleted here since it synced: a tombstone
    for (const r of mine) {
      if (thereMap.has(r.id)) { synced.add(r.id); continue; }
      const full = await rides.getRide(r.id);
      if (!full) continue;
      delete full.deviceLog;   // (the devices' log stays on this device)
      const { samples, events, laps, ...meta } = full;
      await upsert('sync_rides', [{ user_id: auth.user.id, id: r.id, summary: swap({ ...meta, profileId: SYNC.me }, pid, SYNC.me), track: await gzipB64(JSON.stringify(swap({ ...full, profileId: SYNC.me }, pid, SYNC.me))), deleted: false }]);
      synced.add(r.id); out.rides.up++;
    }
    for (const id of [...synced]) {
      if (mineIds2.has(id)) continue;
      if (thereMap.get(id) && !thereMap.get(id).deleted) { await upsert('sync_rides', [{ user_id: auth.user.id, id, summary: null, track: null, deleted: true }]); out.rides.deleted++; }
      synced.delete(id);
    }
    saveLink({ ...L, hashes, rides: [...synced], lib: [...lib], at: Date.now() });
    log(`Synced: ${out.pulled} in, ${out.pushed} out, rides ${out.rides.up} up · ${out.rides.down} down · ${out.rides.deleted} removed`);
    return out;
  }

  return {
    get link() { return link(); },
    /** Whether the account already has a rider's data (to offer "use the account's profile"). */
    async accountHasData() { const r = await rest('sync_kv?select=key&key=eq.profile&limit=1'); return !!r?.length; },
    /** Links this device's profile `pid` to the account, and syncs it in (its values win a clash). */
    async importProfile(pid) {
      if (!profiles.all.some((p) => p.id === pid)) throw new Error('No such profile on this device');
      saveLink({ userId: auth.user.id, profileId: pid, hashes: {}, rides: [], lib: [], at: null });
      return syncNow({ first: 'import' });
    },
    /** A rider who synced with this account here before, linked again (another account was used in between): the account's values win. */
    async relink(pid) {
      if (!profiles.all.some((p) => p.id === pid)) throw new Error('No such profile on this device');
      saveLink({ userId: auth.user.id, profileId: pid, hashes: {}, rides: [], lib: [], at: null });
      return syncNow({ first: 'new' });
    },
    /** Makes a new profile on this device from the account's (its values win). → the new profile's id. */
    async newProfileFromAccount() {
      const p = profiles.create({ name: '' });
      saveLink({ userId: auth.user.id, profileId: p.id, hashes: {}, rides: [], lib: [], at: null });
      await syncNow({ first: 'new' });
      return p.id;
    },
    syncNow,
    /** Stops syncing on this device (nothing deleted, here or there). */
    unlink() { writeJson(SYNC.linkKey, null); },
  };
}
