// [1.29.0] A sideways row you can drag with a mouse (owner: "able the user to swipe them along"): a finger and a trackpad
// scroll it natively, a mouse couldn't. Delegated on a box that holds the row, so a redrawn row needs nothing. Let go, the
// row glides on to the nearest card; a drag is never a click on the card under it.
// (Part of the app: js/app.js imports every module in js/app/.)
const START_PX = 6, GLIDE_MS = 160;   // (how far before it's a drag; how much of the throw is carried on)

export function dragScroll(box, sel, { calm = () => false } = {}) {
  let d = null, blockUntil = 0;
  box.addEventListener('pointerdown', (e) => {
    const row = e.target.closest?.(sel);
    if (!row || e.pointerType !== 'mouse' || e.button !== 0 || row.scrollWidth - row.clientWidth < 8) return;
    d = { row, id: e.pointerId, x: e.clientX, left: row.scrollLeft, on: false, v: 0, px: e.clientX, pt: e.timeStamp };
  });
  addEventListener('pointermove', (e) => {
    if (!d || e.pointerId !== d.id) return;
    const dx = e.clientX - d.x;
    if (!d.on) {
      if (Math.abs(dx) < START_PX) return;
      d.on = true;
      d.row.classList.add('dragging');
      d.row.style.scrollSnapType = 'none';   // (else each step jumps to a card)
      try { d.row.setPointerCapture(d.id); } catch { /* the pointer's gone */ }
    }
    d.row.scrollLeft = d.left - dx;
    const dt = e.timeStamp - d.pt;
    if (dt > 0) { d.v = .6 * (e.clientX - d.px) / dt + .4 * d.v; d.px = e.clientX; d.pt = e.timeStamp; }
  });
  const end = (e) => {
    if (!d || e.pointerId !== d.id) return;
    const { row, on, v, pt } = d; d = null;
    if (!on) return;
    blockUntil = e.timeStamp + 50;
    row.classList.remove('dragging');
    const max = row.scrollWidth - row.clientWidth, want = row.scrollLeft - (e.timeStamp - pt > 80 ? 0 : v * GLIDE_MS);
    const first = row.children[0]?.offsetLeft || 0, stops = [...row.children].map((c) => Math.min(max, c.offsetLeft - first));
    const left = want >= max - 8 ? max : stops.reduce((a, b) => (Math.abs(b - want) < Math.abs(a - want) ? b : a), 0);
    row.scrollTo?.({ left, behavior: calm() ? 'auto' : 'smooth' });
    setTimeout(() => { if (d?.row !== row) row.style.scrollSnapType = 'x proximity'; }, 600);   // (once it has settled)
  };
  addEventListener('pointerup', end);
  addEventListener('pointercancel', end);
  box.addEventListener('click', (e) => { if (e.timeStamp < blockUntil) { e.preventDefault(); e.stopImmediatePropagation(); } }, true);
  box.addEventListener('dragstart', (e) => { if (e.target.closest?.(sel)) e.preventDefault(); });
}
