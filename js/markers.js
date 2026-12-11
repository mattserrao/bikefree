// Climb km markers (11 Dec 2026, owner: "both" — Long Valley's bornes drawn bigger, and a message as you pass one): the
// kilometre posts up a climb, read from a map's own data, and a tracker that says when the rider rides past one on the way
// up. Pure — no DOM — so the app (js/app/segments-ui.js shows the message) and the tests share it.
//
// Where the markers come from (collectClimbMarkers): any map's heroes file (routes/cities/<map>-heroes.json)
//   landmarks[].signs[] with kind 'borne'   Long Valley's (tools/longvalley/heroes.py, the lv_country piece):
//                                           { p: [lat, lon] (the post), f?: [lat, lon] (the road point it faces),
//                                             lines: [title, 'ALT. n M', 'SOMMET n KM', 'PENTE x %'] }
//   markers[]                               any other map, later: { lat, lon, title, kmToTop, gradePct?, altM? }
// Each → { id, lat, lon, title, kmToTop, gradePct, altM }.
//
// The trigger (MarkerTracker.update once a tick): the rider comes within RADIUS_M of a marker and starts to move away
// again (the closest pass) → the marker, once per pass. Only on the way up: toward the next marker up the same climb
// (or away from the one below, for the last), else — a marker alone — the road climbing over the pass.

export const RADIUS_M = 30;
const R = 6371000, toRad = Math.PI / 180;

/** The numbers on a borne's lines: { title, kmToTop, gradePct, altM } (null when it isn't a climb's km marker). */
export function parseBorne(lines) {
  if (!Array.isArray(lines) || !lines.length) return null;
  const num = (re) => { for (const l of lines.slice(1)) { const m = re.exec(String(l)); if (m) return Number(m[1].replace(',', '.')); } return null; };
  const kmToTop = num(/SOMMET\s+([\d.,]+)\s*KM/i) ?? num(/([\d.,]+)\s*KM/i);
  if (!Number.isFinite(kmToTop)) return null;
  return { title: String(lines[0]).trim(), kmToTop, gradePct: num(/PENTE\s+(-?[\d.,]+)\s*%/i) ?? num(/(-?[\d.,]+)\s*%/), altM: num(/ALT\.?\s+([\d.,]+)\s*M\b/i) };
}

/** A map's climb km markers, from its heroes file (see the header). */
export function collectClimbMarkers(doc) {
  const out = [];
  for (const l of doc?.landmarks || []) {
    for (const s of l?.signs || []) {
      if (s?.kind !== 'borne') continue;
      const at = s.f || s.p, b = parseBorne(s.lines);
      if (!b || !Array.isArray(at) || !Number.isFinite(at[0]) || !Number.isFinite(at[1])) continue;
      out.push({ lat: at[0], lon: at[1], ...b });
    }
  }
  for (const m of doc?.markers || []) {
    if (Number.isFinite(m?.lat) && Number.isFinite(m?.lon) && Number.isFinite(m?.kmToTop) && m.title) out.push({ lat: m.lat, lon: m.lon, title: String(m.title), kmToTop: m.kmToTop, gradePct: m.gradePct ?? null, altM: m.altM ?? null });
  }
  return out.map((m, i) => ({ id: `${m.title}|${m.kmToTop}|${i}`, ...m }));
}

/** The message: "PIC DES BRUMES · 3 km to the top · 8.2 %" (imperial: the km on the post, and its miles); at the summit's
 *  own post (0 km): "COL DU HAUT-COL · the top · 1120 m". */
export function markerMessage(m, { imperial = false } = {}) {
  if (!(m.kmToTop > 0)) return [m.title, 'the top', Number.isFinite(m.altM) ? (imperial ? `${Math.round(m.altM * 3.28084)} ft` : `${m.altM} m`) : null].filter(Boolean).join(' · ');   // ('SOMMET 0 KM': the summit's own post)
  const km = Number.isInteger(m.kmToTop) ? String(m.kmToTop) : m.kmToTop.toFixed(1);
  const dist = imperial ? `${km} km (${(m.kmToTop / 1.609344).toFixed(1)} mi)` : `${km} km`;
  const parts = [m.title, `${dist} to the top`];
  if (Number.isFinite(m.gradePct)) parts.push(`${m.gradePct.toFixed(1)} %`);
  return parts.join(' · ');
}

export class MarkerTracker {
  constructor(markers = [], { radiusM = RADIUS_M } = {}) {
    this.radiusM = radiusM;
    const first = markers[0];
    this.lat0 = first?.lat ?? 0; this.lon0 = first?.lon ?? 0;
    this.kx = R * toRad * Math.cos(this.lat0 * toRad); this.ky = R * toRad;
    this.markers = markers.map((m) => ({ ...m, x: (m.lon - this.lon0) * this.kx, y: (m.lat - this.lat0) * this.ky }));
    // each marker's neighbours on its climb: the next one up (a km less to the top) and the one below
    const byClimb = new Map();
    for (const m of this.markers) { if (!byClimb.has(m.title)) byClimb.set(m.title, []); byClimb.get(m.title).push(m); }
    for (const list of byClimb.values()) {
      for (const m of list) {
        const up = list.filter((q) => q.kmToTop < m.kmToTop).sort((a, b) => b.kmToTop - a.kmToTop)[0];
        const down = list.filter((q) => q.kmToTop > m.kmToTop).sort((a, b) => a.kmToTop - b.kmToTop)[0];
        // (a neighbour more than 2.5 km off along the climb is another stretch: not a guide to the direction)
        m.up = up && m.kmToTop - up.kmToTop <= 2.5 ? up : null;
        m.down = down && down.kmToTop - m.kmToTop <= 2.5 ? down : null;
      }
    }
    this.near = new Map();   // marker id → { minD, refD, ele, fired }: a pass under way
    this.prev = null;
  }

  /** Forget the passes under way (a new ride, a jump). */
  reset() { this.near.clear(); this.prev = null; }

  /** The rider at (lat, lon) (ele: metres, if known) → the markers passed on the way up this tick. */
  update({ lat, lon, ele = null }) {
    if (!Number.isFinite(lat) || !Number.isFinite(lon) || !this.markers.length) return [];
    const x = (lon - this.lon0) * this.kx, y = (lat - this.lat0) * this.ky;
    if (this.prev && Math.hypot(x - this.prev.x, y - this.prev.y) > 400) this.near.clear();   // (a jump: a new route, a restart)
    this.prev = { x, y };
    const out = [], r = this.radiusM;
    const dTo = (m) => (m ? Math.hypot(m.x - x, m.y - y) : null);
    for (const m of this.markers) {
      const st = this.near.get(m.id);
      if (!st && (Math.abs(m.x - x) > r || Math.abs(m.y - y) > r)) continue;
      const d = dTo(m);
      if (d > r) { if (st && !st.fired && st.minD <= r) this._fire(m, st, x, y, ele, out); this.near.delete(m.id); continue; }
      if (!st) { this.near.set(m.id, { minD: d, refUp: dTo(m.up), refDown: dTo(m.down), ele, fired: false }); continue; }
      if (d < st.minD) { st.minD = d; continue; }
      if (!st.fired && d > st.minD + 2) this._fire(m, st, x, y, ele, out);   // (past the closest point: moving away)
    }
    return out;
  }

  _fire(m, st, x, y, ele, out) {
    st.fired = true;
    const dUp = m.up ? Math.hypot(m.up.x - x, m.up.y - y) : null, dDown = m.down ? Math.hypot(m.down.x - x, m.down.y - y) : null;
    let uphill;
    if (dUp != null && st.refUp != null) uphill = dUp < st.refUp;
    else if (dDown != null && st.refDown != null) uphill = dDown > st.refDown;
    else if (Number.isFinite(ele) && Number.isFinite(st.ele) && Math.abs(ele - st.ele) > 0.2) uphill = ele > st.ele;
    else uphill = true;   // (can't tell: say it)
    if (uphill) out.push(m);
  }
}
