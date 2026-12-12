// [cdb polish, 11 Dec] The ride's line on a map's painted picture (review claude/cote-des-brumes-polish-review-2026-12-11.md,
// the Strava task: "an optional downloadable image of the ride's line on the map picture"): the summary offers it when
// the ride's positions lie on a map that has a picture (routes/places/<id>-map.json + .webp: tools/longvalley/map_image.py).
// Pure parts here (testable without a DOM); the drawing takes a 2D context.
import { S } from './recorder.js';

/** The maps with a painted picture (their routes/places/<id>-map.json). */
export const MAP_PICTURES = ['longvalley'];

/** The ride's positions as [lat, lon] (every sample that has one). */
export function ridePositions(ride) {
  const out = [];
  for (const s of ride?.samples || []) if (s[S.LAT] != null && s[S.LON] != null) out.push([s[S.LAT], s[S.LON]]);
  return out;
}

/** Does the picture's box [w, s, e, n] hold the ride? (≥ 95 % of its positions, and at least two) */
export function rideOnPicture(pts, box) {
  if (!box || pts.length < 2) return false;
  const [w, s, e, n] = box;
  const inside = pts.filter(([la, lo]) => la >= s && la <= n && lo >= w && lo <= e).length;
  return inside / pts.length >= 0.95;
}

/** Picture pixels of [lat, lon] on a picture W × H over box [w, s, e, n] (a plain lat/lon frame, as the picture is drawn). */
export const toPicture = ([la, lo], box, W, H) => [(lo - box[0]) / (box[2] - box[0]) * W, (box[3] - la) / (box[3] - box[1]) * H];

/** Draw the ride's line, its start and finish, and a caption on ctx (the picture already drawn, W × H). */
export function drawRideLine(ctx, pts, box, W, H, caption = '') {
  const P = pts.map((p) => toPicture(p, box, W, H));
  // (thinned to ~2 px steps: an hour is 3600 points)
  const L = [P[0]];
  for (const p of P) { const q = L[L.length - 1]; if (Math.hypot(p[0] - q[0], p[1] - q[1]) >= 2) L.push(p); }
  L.push(P[P.length - 1]);
  const k = Math.max(1, W / 1200);
  ctx.lineJoin = 'round'; ctx.lineCap = 'round';
  for (const [col, w] of [['rgba(20,16,12,.85)', 9 * k], ['#ff7a1a', 4.5 * k]]) {
    ctx.strokeStyle = col; ctx.lineWidth = w; ctx.beginPath();
    L.forEach(([x, y], i) => (i ? ctx.lineTo(x, y) : ctx.moveTo(x, y)));
    ctx.stroke();
  }
  const dot = ([x, y], fill) => { ctx.fillStyle = 'rgba(20,16,12,.9)'; ctx.beginPath(); ctx.arc(x, y, 9 * k, 0, Math.PI * 2); ctx.fill(); ctx.fillStyle = fill; ctx.beginPath(); ctx.arc(x, y, 6 * k, 0, Math.PI * 2); ctx.fill(); };
  dot(L[0], '#3fbf5f'); dot(L[L.length - 1], '#f2f2ee');
  if (caption) {
    const fs = Math.round(22 * k);
    ctx.font = `600 ${fs}px system-ui, sans-serif`;
    const tw = ctx.measureText(caption).width;
    ctx.fillStyle = 'rgba(20,16,12,.72)'; ctx.fillRect(12 * k, H - fs * 2.1 - 12 * k, tw + 28 * k, fs * 2.1);
    ctx.fillStyle = '#fff8e6'; ctx.fillText(caption, 26 * k, H - fs * .78 - 12 * k);
  }
}
