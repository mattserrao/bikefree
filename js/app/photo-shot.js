// A picture of the 3D view to keep or share, with the bikefree mark at its bottom right (owner, 28 Dec 2026). Two kinds:
//   shoot(world)                      as on the screen: the rider's own screenshots (js/app/bug-finder.js)
//   shoot(world, { portrait: true })  the ride photo (js/app/ride-photo.js): always 4:5 and upright, 1080 × 1350, still bare;
//                                     dress(photo, stats) puts the mark and the ride's numbers on it, once they are known
// The upright one is not cut out of a wide screen: the same camera draws one frame as a 4:5 picture over the whole canvas, which is then
// set upright, so every pixel counts and a narrow phone sees more at its sides, not less. The screen's own frame is drawn again in the
// same task, so nothing of it is ever shown.
export const PORTRAIT = 4 / 5;
const OUT_W = 1080, OUT_H = 1350;

// The mark: a bicycle in round strokes on a 48 × 30 field (wheels, frame, fork and bar, saddle).
const BIKE = 'M9.5 11.5a9 9 0 1 0 .01 0ZM38.5 11.5a9 9 0 1 0 .01 0ZM9.5 20.5 17 7.5H33L22.5 20.5ZM17 7.5 22.5 20.5M38.5 20.5 32 3.5H37.5M13.5 3.5H20M15.6 3.5 17 7.5';

/** Draws the mark on a picture of w × h ([small updates, 29 Dec 2026] owner: "small watermark minimal": half the size it was). */
export function drawMark(g, w, h) {
  const u = Math.max(13, Math.min(w, h) * .027), pad = Math.min(w, h) * .037, bw = u * 1.6, gap = u * .36;
  g.save(); g.textBaseline = 'alphabetic'; g.textAlign = 'left'; g.font = `700 ${u}px -apple-system, BlinkMacSystemFont, "SF Pro Display", "Segoe UI", Inter, Roboto, system-ui, sans-serif`;
  const a = g.measureText('bike').width, b = g.measureText('free').width, x = w - pad - bw - gap - a - b, y = h - pad;
  // a soft shade under it, so that it reads on snow as on asphalt
  const R = (a + b + bw + pad) * 1.15, s = g.createRadialGradient(w, h, 0, w, h, R); s.addColorStop(0, 'rgba(8,12,20,.5)'); s.addColorStop(.55, 'rgba(8,12,20,.24)'); s.addColorStop(1, 'rgba(8,12,20,0)');
  g.fillStyle = s; g.fillRect(w - R, h - R, R, R);
  g.shadowColor = 'rgba(0,0,0,.45)'; g.shadowBlur = u * .22; g.shadowOffsetY = u * .03;
  g.fillStyle = '#fff'; g.fillText('bike', x + bw + gap, y); g.fillStyle = '#a9ccff'; g.fillText('free', x + bw + gap + a, y);
  const k = bw / 48; g.translate(x, y - 29.7 * k); g.scale(k, k); g.strokeStyle = '#fff'; g.lineWidth = 2.9; g.lineCap = g.lineJoin = 'round'; g.stroke(new Path2D(BIKE)); g.restore();
}

const face = (wt, px) => `${wt} ${px}px -apple-system, BlinkMacSystemFont, "SF Pro Display", "Segoe UI", Inter, Roboto, system-ui, sans-serif`;
const shade = (g, w, y0, y1, a) => { const s = g.createLinearGradient(0, y0, 0, y1); s.addColorStop(0, 'rgba(8,12,20,0)'); s.addColorStop(1, `rgba(8,12,20,${a})`); g.fillStyle = s; g.fillRect(0, Math.min(y0, y1), w, Math.abs(y1 - y0)); };
/** The ride's numbers, one small column at the bottom left: stats [[value, unit], …], its last line level with the mark. */
export function drawStats(g, w, h, stats) {
  const m = Math.min(w, h), pad = m * .037, big = m * .034, small = m * .021, line = big * 1.32; let y = h - pad - line * (stats.length - 1);
  g.save(); shade(g, w, y - line * 2.2, h, .55);
  g.textBaseline = 'alphabetic'; g.textAlign = 'left'; g.shadowColor = 'rgba(0,0,0,.45)'; g.shadowBlur = big * .2;
  for (const [v, unit] of stats) {
    g.font = face(700, big); g.fillStyle = '#fff'; g.fillText(v, pad, y); const x = pad + g.measureText(v).width + small * .35;
    g.font = face(500, small); g.fillStyle = 'rgba(255,255,255,.82)'; g.fillText(unit, x, y); y += line;
  }
  g.restore();
}
/** The top: the route's name at the left (two lines at most), the country's passport stamp at the right, in white ink. */
export function drawTop(g, w, h, name, stamp) {
  const m = Math.min(w, h), pad = m * .037, S = stamp ? m * .165 : 0, room = w - pad * 2 - (S ? S + pad : 0); let px = m * .05;
  g.save(); shade(g, w, m * .3, 0, .5); g.textBaseline = 'alphabetic'; g.textAlign = 'left'; g.shadowColor = 'rgba(0,0,0,.45)'; g.shadowBlur = px * .2; g.fillStyle = '#fff'; g.font = face(700, px);
  let lines = [''];
  for (const word of String(name || '').split(/\s+/)) { const k = lines.length - 1, t = `${lines[k]} ${word}`.trim(); if (!lines[k] || g.measureText(t).width <= room) lines[k] = t; else lines.push(word); }
  if (lines.length > 2) lines = [lines[0], lines.slice(1).join(' ')];
  const wide = Math.max(...lines.map((t) => g.measureText(t).width)); if (wide > room) { px *= room / wide; g.font = face(700, px); }
  lines.forEach((t, i) => g.fillText(t, pad, pad + px * (.76 + i * 1.14)));
  if (stamp) { g.shadowBlur = m * .006; g.globalAlpha = .94; g.drawImage(stamp, w - pad * .7 - S, pad * .7, S, S); }
  g.restore();
}
/** A stamp's SVG (js/passport-stamps.js) as a picture in white ink; null when it cannot be drawn. */
async function inked(svg) {
  const el = new DOMParser().parseFromString(svg, 'text/html').querySelector('svg'); if (!el) return null;
  el.setAttribute('xmlns', 'http://www.w3.org/2000/svg'); el.setAttribute('width', 480); el.setAttribute('height', 480); const tilt = el.style.getPropertyValue('--tilt') || '0deg'; el.removeAttribute('class');
  el.setAttribute('style', `color:#fff;fill:none;stroke:currentColor;stroke-linecap:round;stroke-linejoin:round;overflow:visible`);
  const css = document.createElementNS('http://www.w3.org/2000/svg', 'style'); css.textContent = 'text{fill:currentColor;stroke:none;text-anchor:middle;font-family:"Avenir Next Condensed","Arial Narrow","Roboto Condensed",Arial,sans-serif;font-weight:700;letter-spacing:.06em}.f{fill:currentColor;stroke:none}'; el.prepend(css);
  const img = new Image(); img.src = `data:image/svg+xml;charset=utf-8,${encodeURIComponent(new XMLSerializer().serializeToString(el))}`;
  try { await img.decode(); } catch { return null; }
  const c = document.createElement('canvas'); c.width = c.height = 480; const g = c.getContext('2d'); g.translate(240, 240); g.rotate((parseFloat(tilt) || 0) * Math.PI / 180); g.scale(.93, .93); g.drawImage(img, -240, -240, 480, 480); return c;
}
/** A bare ride photo with the mark and, given them, the route's name, the country's stamp (SVG) and the ride's numbers → a JPEG. */
export async function dress(blob, { stats = null, name = '', stamp = null } = {}) {
  const [pic, ink] = await Promise.all([createImageBitmap(blob), stamp ? inked(stamp) : null]), out = document.createElement('canvas'); out.width = pic.width; out.height = pic.height;
  const g = out.getContext('2d'); g.drawImage(pic, 0, 0); pic.close?.(); if (name || ink) drawTop(g, out.width, out.height, name, ink); if (stats?.length) drawStats(g, out.width, out.height, stats); drawMark(g, out.width, out.height);
  return pack(out, .93);
}
const pack = (c, q) => new Promise((ok) => c.toBlob((b) => { c.width = c.height = 0; ok(b); }, 'image/jpeg', q));

/** Another rider just behind you, half faded before the lens, is left out of the photo. → undo */
function clearView(w) {
  const R = w.raceRiders, cam = w.camera.position, me = w.camBackM || 0, out = [];
  for (const q of R?.pool || []) { const st = q.id != null && q.model.group.visible ? R.state.get(q.id) : null; if (st && Math.hypot(st.pos.x - cam.x, st.pos.z - cam.z) < me - .3) { q.model.group.visible = false; out.push(q); } }
  return () => { for (const q of out) q.model.group.visible = true; };
}
const wide = (cam, aspect) => { cam.aspect = aspect; cam.updateProjectionMatrix(); };

/** → a JPEG (null: there was nothing to see yet). It draws and copies at once; only the packing is waited for. */
export async function shoot(w, { portrait = false } = {}) {
  const src = w.renderer.domElement, W = portrait ? OUT_W : src.width, H = portrait ? OUT_H : src.height, out = document.createElement('canvas'); out.width = W; out.height = H; const back = portrait ? clearView(w) : null;
  const g = out.getContext('2d'); g.imageSmoothingQuality = 'high';
  try {
  if (!portrait) { w._draw(); g.drawImage(src, 0, 0); }   // (a fresh frame: the canvas can only be read in the task that drew it)
  else if (w.renderer.bfTAA && !w.pic && src.width / src.height > PORTRAIT) {   // (Côte des Brumes and Endless on a computer blend each frame with the last ones: theirs is cut from the middle)
    w._draw(); const cw = src.height * PORTRAIT; g.drawImage(src, (src.width - cw) / 2, 0, cw, src.height, 0, 0, W, H);
  } else {
    const cam = w.camera, was = cam.aspect, again = () => w.thin?.at?.set(1e9, 0, 0);   // (js/engine/thin.js: who is in view, looked at anew)
    try { wide(cam, PORTRAIT); again(); w._draw(); g.drawImage(src, 0, 0, src.width, src.height, 0, 0, W, H); }
    finally { wide(cam, was); again(); back?.(); w._draw(); }
  }
  } finally { back?.(); }
  // an engine still building its first frame draws nothing
  const t = document.createElement('canvas'); t.width = t.height = 8; const q = t.getContext('2d', { willReadFrequently: true }); q.drawImage(out, 0, 0, 8, 8); if (!q.getImageData(0, 0, 8, 8).data.some((v, i) => i % 4 < 3 && v > 6)) return null;
  if (!portrait) drawMark(g, W, H);
  return pack(out, portrait ? .97 : .93);
}
