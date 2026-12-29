// [1.30.0] The menu's one way of opening a card (owner: "last ride has a card flip-up animation. I'd like all main menu card
// clicks to carry this same design language"): the card lifts off the page, turns over and grows into what it opens — as the
// Tours cards and the last ride do (.tf, css/style.css). Two kinds:
//   flipDialog(card, dlg, open)  a dialog: it's the card's back; closed, however that's done, it turns back into the card
//   flipView(card, go)           a whole screen (Routes, Races, a goal's route): the card's back fills the window, then clears
// settled(dlg): once a dialog has stopped moving (what's slow to draw waits for it). Under reduced motion, or where the
// browser can't, they just open. (Part of the app: js/app.js imports every module in js/app/.)
export const FLIP_MS = 550;
const COVER_MS = 360;   // (the window's covered by then: the screen under it changes)
const EASE = 'cubic-bezier(.2,.8,.2,1)';
const calm = () => typeof matchMedia !== 'function' || matchMedia('(prefers-reduced-motion: reduce)').matches;
const place = (el, r) => Object.assign(el.style, { left: `${r.left}px`, top: `${r.top}px`, width: `${r.width}px`, height: `${r.height}px` });
const px = (r) => ({ left: `${r.left}px`, top: `${r.top}px`, width: `${r.width}px`, height: `${r.height}px` });
const shown = (r) => r.width > 0 && r.height > 0;
const on = new Map();   // dialog → { card, rect, watch }
let flying = new Set();

/** The card's likeness: a copy that does nothing, its drawn pictures copied too. */
function likeness(card) {
  const c = card.cloneNode(true), from = card.querySelectorAll('canvas'), to = c.querySelectorAll('canvas');
  c.removeAttribute('id'); for (const x of c.querySelectorAll('[id]')) x.removeAttribute('id');
  from.forEach((x, i) => { to[i].width = x.width; to[i].height = x.height; try { to[i].getContext('2d')?.drawImage(x, 0, 0); } catch { /* nothing drawn yet */ } });
  const rows = card.querySelectorAll('.ach-row, .h-stamps'); c.querySelectorAll('.ach-row, .h-stamps').forEach((x, i) => { x.dataset.left = rows[i].scrollLeft; });
  c.classList.add('tf-like'); c.inert = true; c.style.visibility = '';
  return c;
}
function sheet(card, back = null) {
  const el = document.createElement('div');
  el.className = 'tf tf-ghost'; el.setAttribute('aria-hidden', 'true');
  el.innerHTML = '<div class="tf-in"><div class="tf-face tf-front"></div><div class="tf-face tf-back"></div></div>';
  el.querySelector('.tf-front').append(likeness(card));
  if (back === false) el.querySelector('.tf-back').remove(); else if (back) el.querySelector('.tf-back').append(back);
  return el;
}
const scrollLike = (el) => { for (const x of el.querySelectorAll('[data-left]')) x.scrollLeft = Number(x.dataset.left) || 0; };
const turn = (el, a, b) => [el.animate([px(a.r), px(b.r)], { duration: FLIP_MS, easing: EASE, fill: 'forwards' }),
  el.firstChild.animate([{ transform: `rotateY(${a.deg}deg)` }, { transform: `rotateY(${b.deg}deg)` }], { duration: FLIP_MS, easing: EASE, fill: 'forwards' })];
const can = (card) => !calm() && typeof card?.animate === 'function' && card.isConnected && shown(card.getBoundingClientRect());
function land(el) { flying.delete(el); el.remove(); }

export function flipDialog(card, dlg, open) {
  const from = can(card) && !dlg.open ? card.getBoundingClientRect() : null;
  const ghost = from && typeof card.showPopover === 'function' ? sheet(card, false) : null;   // (over the dialog: the top layer; its back is the dialog itself)
  open();
  if (!from || !dlg.open) return;
  const to = dlg.getBoundingClientRect();
  if (!shown(to)) return;
  const S = { card, rect: to, moving: true };
  on.set(dlg, S);
  const dx = from.left + from.width / 2 - to.left - to.width / 2, dy = from.top + from.height / 2 - to.top - to.height / 2;
  dlg.classList.add('flipping');
  const a = dlg.animate([{ transform: `perspective(1600px) translate(${dx}px, ${dy}px) scale(${from.width / to.width}, ${from.height / to.height}) rotateY(-180deg)` },
    { transform: 'perspective(1600px) translate(0px, 0px) scale(1, 1) rotateY(0deg)' }], { duration: FLIP_MS, easing: EASE });
  try { dlg.animate([{ opacity: 0 }, { opacity: 1 }], { duration: 350, pseudoElement: '::backdrop' }); } catch { /* the backdrop just shows */ }
  if (ghost) {
    ghost.popover = 'manual'; place(ghost, from); document.body.append(ghost);
    try { ghost.showPopover(); } catch { /* under the dialog, then */ }
    scrollLike(ghost); flying.add(ghost);
    turn(ghost, { r: from, deg: 0 }, { r: to, deg: 180 })[0].finished.then(() => land(ghost), () => land(ghost));
  }
  card.style.visibility = 'hidden';
  const still = () => { S.moving = false; dlg.classList.remove('flipping'); if (dlg.open) S.rect = dlg.getBoundingClientRect(); };
  a.finished.then(still, still);
  S.watch = typeof ResizeObserver === 'function' ? new ResizeObserver(() => { if (dlg.open && !S.moving) S.rect = dlg.getBoundingClientRect(); }) : null;
  S.watch?.observe(dlg);
  dlg.addEventListener('close', () => {
    on.delete(dlg); S.watch?.disconnect();
    for (const x of dlg.getAnimations()) x.cancel();
    if (ghost?.isConnected) land(ghost);
    const back = card.getBoundingClientRect();
    if (calm() || !shown(back) || document.querySelector('dialog[open]')) { card.style.visibility = ''; return; }
    const title = dlg.querySelector('h2')?.cloneNode(true); title?.removeAttribute('id');
    const el = sheet(card, title), scrim = document.createElement('div');
    scrim.className = 'tf-scrim on tf-ghost'; place(el, S.rect); document.body.append(scrim, el); scrollLike(el); flying.add(el);
    scrim.animate([{ opacity: 1 }, { opacity: 0 }], { duration: 350, fill: 'forwards' });
    const done = () => { land(el); scrim.remove(); card.style.visibility = ''; };
    turn(el, { r: S.rect, deg: 180 }, { r: back, deg: 0 })[0].finished.then(done, done);
  }, { once: true });
}

let going = false;
export function flipView(card, go) {
  if (going) return;
  if (!can(card)) { go(); return; }
  going = true;
  const from = card.getBoundingClientRect(), el = sheet(card);
  el.classList.add('tf-screen'); place(el, from); document.body.append(el); scrollLike(el);
  card.style.visibility = 'hidden';
  turn(el, { r: from, deg: 0 }, { r: { left: 0, top: 0, width: innerWidth, height: innerHeight }, deg: 180 });
  const done = async () => {
    try { await Promise.race([Promise.resolve(go()), new Promise((r) => setTimeout(r, 700))]); } finally {   // (a slow route: not a blank screen)
      card.style.visibility = ''; going = false;
      const f = el.animate([{ opacity: 1 }, { opacity: 0 }], { duration: 200, fill: 'forwards' });
      f.finished.then(() => el.remove(), () => el.remove());
    }
  };
  setTimeout(done, COVER_MS);
}

/** Once the dialog has stopped moving. */
export async function settled(dlg) {
  await new Promise((r) => setTimeout(r, 0));
  if (dlg?.classList.contains('flipping')) await Promise.all(dlg.getAnimations().map((a) => a.finished.catch(() => {})));
}
// (another screen: nothing left in the air, no card left hidden)
document.addEventListener('bf:view', () => { for (const el of [...flying]) { for (const a of el.getAnimations?.() || []) a.finish(); } });
