// Achievements (11 Dec 2026, owner: "landmark achievements, e.g. visited all the chapels"): a map's list
// (routes/cities/<map>-achievements.json, "bikefree-achievements-1", e.g. tools/longvalley/achievements.py) checked as you
// ride. Pure — the app keeps the progress through the data layer (js/data/) and shows the toasts and the panel.
//
//   { format, map, sets: { <set>: [{ id, name, lat, lon, r }] },
//     achievements: [{ id, name, description, icon, criteria }] }
// criteria:
//   { type: 'visit', sets: [set…] }                          pass within r m of every point of the sets (any rides)
//   { type: 'visit', sets: [set…], any: true }               …of at least one point of each set (e.g. a bridge on each river)
//   { type: 'segments', ids: [segment id…] }                 complete each of these segments
//   { type: 'segments', kind: 'climb' | 'sprint', count: n } complete n different segments of a kind
//   { type: 'segments', kind, all: true }                    …every one of that kind on the map
//   { type: 'distance', km, scope: 'total' | 'ride' }        ride km on the map, all rides together or in one ride
// Progress (kept per rider and achievement): { visited: [point id…] } | { done: [segment id…] } | { m: metres }.

export const ACHIEVEMENTS_FORMAT = 'bikefree-achievements-1';
const R = 6371000, toRad = Math.PI / 180;

export class AchievementTracker {
  /**
   * @param doc       the map's achievements file
   * @param state     the rider's saved records: [{ achievementId, unlockedAt, progress }] (dataStore().getAchievements)
   * @param segments  the map's segment definitions (for 'segments' with a kind)
   */
  constructor(doc, { state = [], segments = [] } = {}) {
    this.map = doc?.map || null;
    this.defs = (doc?.achievements || []).filter((a) => a?.id && a.criteria);
    this.sets = doc?.sets || {};
    this.segments = segments || [];
    this.state = new Map();
    for (const s of state || []) this.state.set(s.achievementId, { unlockedAt: s.unlockedAt ?? null, progress: s.progress ?? null });
    this.dirty = new Set();   // achievements whose progress changed since takeDirty()
    this.rideM = 0;
    // every point of every set, in a local frame (the first point's), for the position checks
    const first = Object.values(this.sets).flat()[0];
    this.lat0 = first?.lat ?? 0; this.lon0 = first?.lon ?? 0;
    this.kx = R * toRad * Math.cos(this.lat0 * toRad); this.ky = R * toRad;
    this.points = new Map();
    for (const [set, pts] of Object.entries(this.sets)) for (const p of pts || []) {
      if (!this.points.has(p.id)) this.points.set(p.id, { ...p, set, x: (p.lon - this.lon0) * this.kx, y: (p.lat - this.lat0) * this.ky });
    }
  }

  isUnlocked(id) { return !!this.state.get(id)?.unlockedAt; }
  progressOf(id) { return this.state.get(id)?.progress || null; }

  /** The points an achievement asks for (a visit), or the segments (a segments one). */
  _targets(a) {
    const c = a.criteria;
    if (c.type === 'visit') return (c.sets || []).flatMap((s) => (this.sets[s] || []).map((p) => p.id)).filter((v, i, all) => all.indexOf(v) === i);
    if (c.type === 'segments') {
      if (c.ids) return c.ids;
      return this.segments.filter((s) => !c.kind || s.kind === c.kind).map((s) => s.id);
    }
    return [];
  }

  /** How far along an achievement is: { done, total } (metres for a distance one). */
  status(a) {
    const c = a.criteria, p = this.progressOf(a.id), unlocked = this.isUnlocked(a.id);
    if (c.type === 'distance') {
      const total = c.km * 1000;
      const done = c.scope === 'ride' ? Math.max(p?.best || 0, this.rideM) : (p?.m || 0);
      return { done: unlocked ? total : Math.min(total, done), total, unlocked };
    }
    const targets = this._targets(a);
    const have = new Set(c.type === 'visit' ? p?.visited || [] : p?.done || []);
    if (c.type === 'visit' && c.any) {   // (one point of each set is enough: the sets count, not the points)
      const sets = (c.sets || []).filter((s) => this.sets[s]?.length);
      const done = sets.filter((s) => this.sets[s].some((q) => have.has(q.id))).length;
      return { done: unlocked ? sets.length : done, total: sets.length, unlocked };
    }
    let total = targets.length;
    if (c.type === 'segments' && c.count) total = Math.min(c.count, targets.length || c.count);
    const done = Math.min(total, targets.filter((t) => have.has(t)).length);
    return { done: unlocked ? total : done, total, unlocked };
  }

  _met(a) {
    const s = this.status(a);
    return s.total > 0 && s.done >= s.total;
  }

  _progress(id, fn) {
    const st = this.state.get(id) || { unlockedAt: null, progress: null };
    const next = fn(st.progress);
    if (next) { st.progress = next; this.state.set(id, st); this.dirty.add(id); }
  }

  /** Mark achievements met now as unlocked (at `at`) → the newly unlocked definitions. */
  _unlock(at) {
    const out = [];
    for (const a of this.defs) {
      if (this.isUnlocked(a.id) || !this._met(a)) continue;
      const st = this.state.get(a.id) || { progress: null };
      st.unlockedAt = at; this.state.set(a.id, st);
      out.push(a);
    }
    return out;
  }

  /** The rider is at (lat, lon) → achievements newly unlocked. */
  onPosition(lat, lon, at = Date.now()) {
    if (!Number.isFinite(lat) || !Number.isFinite(lon) || !this.points.size) return [];
    const x = (lon - this.lon0) * this.kx, y = (lat - this.lat0) * this.ky;
    const near = [];
    for (const p of this.points.values()) if (Math.abs(p.x - x) <= p.r && Math.abs(p.y - y) <= p.r && Math.hypot(p.x - x, p.y - y) <= p.r) near.push(p.id);
    if (!near.length) return [];
    let changed = false;
    for (const a of this.defs) {
      if (a.criteria.type !== 'visit' || this.isUnlocked(a.id)) continue;
      const want = new Set(this._targets(a));
      const hits = near.filter((id) => want.has(id));
      if (!hits.length) continue;
      this._progress(a.id, (p) => {
        const v = new Set(p?.visited || []), n = v.size;
        for (const h of hits) v.add(h);
        if (v.size === n) return null;
        changed = true;
        return { ...(p || {}), visited: [...v] };
      });
    }
    return changed ? this._unlock(at) : [];
  }

  /** A segment completed → achievements newly unlocked. */
  onSegment(segmentId, at = Date.now()) {
    let changed = false;
    for (const a of this.defs) {
      if (a.criteria.type !== 'segments' || this.isUnlocked(a.id)) continue;
      if (!this._targets(a).includes(segmentId)) continue;
      this._progress(a.id, (p) => {
        const d = new Set(p?.done || []);
        if (d.has(segmentId)) return null;
        d.add(segmentId); changed = true;
        return { ...(p || {}), done: [...d] };
      });
    }
    return changed ? this._unlock(at) : [];
  }

  /** Ridden `dm` more metres on the map → achievements newly unlocked. */
  onDistance(dm, at = Date.now()) {
    if (!(dm > 0)) return [];
    this.rideM += dm;
    for (const a of this.defs) {
      if (a.criteria.type !== 'distance' || this.isUnlocked(a.id)) continue;
      if (a.criteria.scope === 'ride') {
        // (the best single ride: saved as it grows, a few times a km at most)
        const best = this.progressOf(a.id)?.best || 0;
        if (this.rideM - best >= 250 || this.rideM >= a.criteria.km * 1000) this._progress(a.id, (p) => (this.rideM > (p?.best || 0) ? { ...(p || {}), best: Math.round(this.rideM) } : null));
      } else this._progress(a.id, (p) => ({ ...(p || {}), m: Math.round(((p?.m || 0) + dm) * 10) / 10 }));
    }
    return this._unlock(at);
  }

  /** A new ride: the one-ride distance starts again. */
  newRide() { this.rideM = 0; }

  /** The achievements whose progress changed since the last call: [{ achievementId, progress }]. */
  takeDirty() {
    const out = [...this.dirty].map((id) => ({ achievementId: id, progress: this.progressOf(id) }));
    this.dirty.clear();
    return out;
  }
}

/** Checks an achievements file: the problems found. */
export function validateAchievements(doc, segments = []) {
  const errs = [];
  if (doc?.format !== ACHIEVEMENTS_FORMAT) errs.push(`format is not ${ACHIEVEMENTS_FORMAT}`);
  const ids = new Set(), segIds = new Set(segments.map((s) => s.id));
  for (const a of doc?.achievements || []) {
    if (!a.id || ids.has(a.id)) errs.push(`duplicate or missing id ${a.id}`);
    ids.add(a.id);
    const c = a.criteria || {};
    if (c.type === 'visit') for (const s of c.sets || []) { if (!doc.sets?.[s]?.length) errs.push(`${a.id}: no set ${s}`); }
    else if (c.type === 'segments') { for (const s of c.ids || []) if (segments.length && !segIds.has(s)) errs.push(`${a.id}: no segment ${s}`); }
    else if (c.type === 'distance') { if (!(c.km > 0)) errs.push(`${a.id}: km`); }
    else errs.push(`${a.id}: criteria ${c.type}`);
  }
  return errs;
}
