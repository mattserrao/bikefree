// A picture of the 3D view to keep or share, with the bikefree mark at its bottom right (owner, 28 Dec 2026). Two kinds:
//   shoot(world)                      as on the screen: the rider's own screenshots (js/app/bug-finder.js)
//   shoot(world, { portrait: true })  the ride photo (js/app/ride-photo.js): always 4:5 and upright, 1080 × 1350
// The upright one is not cut out of a wide screen: the same camera draws one frame as a 4:5 picture over the whole canvas, which is then
// set upright, so every pixel counts and a narrow phone sees more at its sides, not less. The screen's own frame is drawn again in the
// same task, so nothing of it is ever shown.
export const PORTRAIT = 4 / 5;
const OUT_W = 1080, OUT_H = 1350;

// The mark: a bicycle in round strokes on a 48 × 30 field (wheels, frame, fork and bar, saddle).
const BIKE = 'M9.5 11.5a9 9 0 1 0 .01 0ZM38.5 11.5a9 9 0 1 0 .01 0ZM9.5 20.5 17 7.5H33L22.5 20.5ZM17 7.5 22.5 20.5M38.5 20.5 32 3.5H37.5M13.5 3.5H20M15.6 3.5 17 7.5';

/** Draws the mark on a picture of w × h. */
export function drawMark(g, w, h) {
  const u = Math.max(20, Math.min(w, h) * .052), pad = u * .75, bw = u * 1.6, gap = u * .36;
  g.save(); g.textBaseline = 'alphabetic'; g.textAlign = 'left'; g.font = `700 ${u}px -apple-system, BlinkMacSystemFont, "SF Pro Display", "Segoe UI", Inter, Roboto, system-ui, sans-serif`;
  const a = g.measureText('bike').width, b = g.measureText('free').width, x = w - pad - bw - gap - a - b, y = h - pad;
  // a soft shade under it, so that it reads on snow as on asphalt
  const R = (a + b + bw) * 1.05, s = g.createRadialGradient(w, h, 0, w, h, R); s.addColorStop(0, 'rgba(8,12,20,.5)'); s.addColorStop(.55, 'rgba(8,12,20,.24)'); s.addColorStop(1, 'rgba(8,12,20,0)');
  g.fillStyle = s; g.fillRect(w - R, h - R, R, R);
  g.shadowColor = 'rgba(0,0,0,.45)'; g.shadowBlur = u * .22; g.shadowOffsetY = u * .03;
  g.fillStyle = '#fff'; g.fillText('bike', x + bw + gap, y); g.fillStyle = '#a9ccff'; g.fillText('free', x + bw + gap + a, y);
  const k = bw / 48; g.translate(x, y - 29.7 * k); g.scale(k, k); g.strokeStyle = '#fff'; g.lineWidth = 2.9; g.lineCap = g.lineJoin = 'round'; g.stroke(new Path2D(BIKE)); g.restore();
}

const wide = (cam, aspect) => { cam.aspect = aspect; cam.updateProjectionMatrix(); };

/** → a JPEG (null: there was nothing to see yet). It draws and copies at once; only the packing is waited for. */
export async function shoot(w, { portrait = false } = {}) {
  const src = w.renderer.domElement, W = portrait ? OUT_W : src.width, H = portrait ? OUT_H : src.height, out = document.createElement('canvas'); out.width = W; out.height = H;
  const g = out.getContext('2d'); g.imageSmoothingQuality = 'high';
  if (!portrait) { w._draw(); g.drawImage(src, 0, 0); }   // (a fresh frame: the canvas can only be read in the task that drew it)
  else if (w.renderer.bfTAA && !w.pic && src.width / src.height > PORTRAIT) {   // (Côte des Brumes and Endless on a computer blend each frame with the last ones: theirs is cut from the middle)
    w._draw(); const cw = src.height * PORTRAIT; g.drawImage(src, (src.width - cw) / 2, 0, cw, src.height, 0, 0, W, H);
  } else {
    const cam = w.camera, was = cam.aspect, again = () => w.thin?.at?.set(1e9, 0, 0);   // (js/engine/thin.js: who is in view, looked at anew)
    try { wide(cam, PORTRAIT); again(); w._draw(); g.drawImage(src, 0, 0, src.width, src.height, 0, 0, W, H); }
    finally { wide(cam, was); again(); w._draw(); }
  }
  // an engine still building its first frame draws nothing
  const t = document.createElement('canvas'); t.width = t.height = 8; const q = t.getContext('2d', { willReadFrequently: true }); q.drawImage(out, 0, 0, 8, 8); if (!q.getImageData(0, 0, 8, 8).data.some((v, i) => i % 4 < 3 && v > 6)) return null;
  drawMark(g, W, H);
  return new Promise((ok) => out.toBlob((b) => { out.width = out.height = 0; ok(b); }, 'image/jpeg', .93));
}
