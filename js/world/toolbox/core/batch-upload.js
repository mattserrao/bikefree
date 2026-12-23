// A batch (THREE.BatchedMesh) keeps every thing's place and colour in a picture, and sends the whole of it to the graphics card again
// when one of them moves, and the whole list of what is drawn at every frame: a megabyte a frame for one motorbike among a street's
// fourteen thousand things. This sends only the places that changed, and the list as far as it is used. Nothing drawn changes.
const MOST = 64;   // (past so many at once the whole picture goes, in one piece)

export function lightUploads(B) {
  const list = B._indirectTexture, whole = new WeakSet(); if (!B._matricesTexture?.addUpdateRange || !list?.addUpdateRange) return B;
  const part = (t, at, n) => { if (!t || whole.has(t)) return; if (t.updateRanges.length < MOST) { t.addUpdateRange(at, n); return; } t.clearUpdateRanges(); whole.add(t); t.onUpdate = () => whole.delete(t); };
  const place = B.setMatrixAt, paint = B.setColorAt;
  B.setMatrixAt = function (i, m) { place.call(this, i, m); part(this._matricesTexture, i * 16, 16); return this; };
  B.setColorAt = function (i, c) { paint.call(this, i, c); part(this._colorsTexture, i * 4, 4); return this; };
  // before it is drawn: what the card has not had yet (the first time, or after it was lost) goes whole
  const ready = (r) => { for (const t of [B._matricesTexture, B._colorsTexture]) if (t?.updateRanges.length && !r.properties.get(t).__webglTexture) t.clearUpdateRanges(); };
  const used = (r, v) => { const t = B._indirectTexture; if (t.version === v) return; t.clearUpdateRanges(); if (!r.properties.get(t).__webglTexture) return; const w = t.image.width, n = Math.max(1, B._multiDrawCount); for (let a = 0; a < n; a += w) t.addUpdateRange(a * 4, Math.min(w, n - a) * 4); };   // (three counts four numbers to a point, whatever the picture; a row at a time)
  for (const k of ['onBeforeRender', 'onBeforeShadow']) { const own = B[k]; B[k] = function (r, ...a) { if (r.isWebGPURenderer) return own.call(this, r, ...a); const v = this._indirectTexture.version; own.call(this, r, ...a); ready(r); used(r, v); }; }
  return B;
}
