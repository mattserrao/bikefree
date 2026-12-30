// [home, 29 Dec 2026] The menu from the bike: the handlebars' arrows (and the keyboard's) move between what's on the screen, A
// presses it, B goes back. Down is more of the page, sideways another like this: on today's picture the arrows change the ride.
// On the landing page, the home screen, the rider page, Workouts and their cards; the globe and the longer pages keep the pointer.
// (Part of the app: js/app.js imports every module in js/app/. During a ride the buttons are js/session.js _onPress's.)
import { $, ride, session } from './core.js';
import { currentView, setView } from './home.js';
import { stepToday } from './today.js';

const DLGS = ['routeDlg', 'wkDlg', 'devDlg'], VIEWS = { home: 'hub', rider: 'riderView', workouts: 'workoutsView' };
const CAN = 'button:not([disabled]), a[href], input:not([type="hidden"]), select, [role="button"][tabindex="0"]';
const calm = () => matchMedia('(prefers-reduced-motion: reduce)').matches;
session.menuUp = () => !$('setup').hidden;   // (the ride's own buttons rest while the menu is up)

/** Where the arrows move now: the open card, the landing page, or the screen; null where they don't. */
function scope() {
  if ($('setup').hidden) return null;
  const open = [...document.querySelectorAll('dialog[open]')].pop();
  if (open) return DLGS.includes(open.id) ? open : null;
  if (!$('gate').hidden) return $('gate');
  return VIEWS[currentView()] ? $(VIEWS[currentView()]) : null;
}
const seen = (el) => { if (el.closest('[inert], [hidden]') || el.matches('.td-open, .td-nav button, [data-by]')) return null; const r = el.getBoundingClientRect(); return r.width > 0 && r.height > 0 ? r : null; };
function focus(el) {
  if (!el) return;
  el.focus({ preventScroll: true });
  el.classList.add('kf'); el.addEventListener('blur', () => el.classList.remove('kf'), { once: true });
  if ($('hubCont').contains(el)) scrollTo({ top: 0, behavior: calm() ? 'auto' : 'smooth' });
  else {
    const row = el.closest('.h-row, .h-stamps, .wv-pick'), how = calm() ? 'auto' : 'smooth';
    if (row) { const r = el.getBoundingClientRect(), b = row.getBoundingClientRect(), pad = 48; if (r.right > b.right - pad) row.scrollBy?.({ left: r.right - b.right + pad, behavior: how }); else if (r.left < b.left + pad / 3) row.scrollBy?.({ left: r.left - b.left - pad, behavior: how }); }
    const r = el.getBoundingClientRect(), y = r.top + r.height / 2 - innerHeight / 2;
    if (el.closest('dialog, .gate')) el.scrollIntoView?.({ block: 'nearest' }); else scrollBy({ top: y, behavior: how });
  }
}
const first = (box) => box.querySelector('[data-first]') || (box === $('hub') ? go() : null) || [...box.querySelectorAll(CAN)].find(seen);
const go = () => [...$('hubCont').querySelectorAll('.td-slide')].find((s) => !s.inert)?.querySelector('.go');
/** Move: `dx`, `dy` one of -1, 0, 1. True when something here took it. */
export function move(dx, dy) {
  const box = scope(); if (!box) return false;
  const at = box.contains(document.activeElement) && document.activeElement !== box ? document.activeElement : null, hero = $('hubCont').contains(at) || !at;
  if (box === $('hub') && hero && dx) { stepToday(dx); if (at) focus(go()); return true; }
  if (!at || !seen(at)) { focus(box === $('hub') && dy > 0 ? box.querySelector('.hub-mode') : first(box)); return true; }
  const a = at.getBoundingClientRect(), cx = a.left + a.width / 2, cy = a.top + a.height / 2;
  let best = null, score = Infinity;
  for (const el of box.querySelectorAll(CAN)) {
    if (el === at || at.contains(el)) continue;
    const r = seen(el); if (!r) continue;
    const x = r.left + r.width / 2 - cx, y = r.top + r.height / 2 - cy;
    if (dx) { if (Math.sign(x) !== dx || Math.min(a.bottom, r.bottom) - Math.max(a.top, r.top) < Math.min(a.height, r.height) * .3) continue; }   // (sideways: the same row)
    else if (dy > 0 ? r.top < a.bottom - 4 : r.bottom > a.top + 4) continue;
    const s = dx ? Math.abs(x) : Math.abs(dy > 0 ? r.top - a.bottom : a.top - r.bottom) * 3 + Math.max(0, r.left - cx, cx - r.right);
    if (s < score) { score = s; best = el; }
  }
  if (dy && best && box === $('gate') && Math.abs(score) > innerHeight * 2.4) { box.scrollBy?.({ top: dy * innerHeight * .7, behavior: calm() ? 'auto' : 'smooth' }); return true; }   // (nothing near to press: the page goes by)
  if (best) focus(best); else if (dy < 0 && box === $('hub')) focus(go());
  return true;
}
function back() {
  const open = [...document.querySelectorAll('dialog[open]')].pop();
  if (open) { if (open.id !== 'summary') open.close(); } else if ($('gate').hidden && currentView() !== 'home') setView('home');
}
function press() {
  const box = scope(); if (!box) return;
  const at = box.contains(document.activeElement) ? document.activeElement : null;
  (at || first(box))?.click();
}
const ARROWS = { navUp: [0, -1], navDown: [0, 1], navLeft: [-1, 0], navRight: [1, 0] };
ride.addEventListener('press', (e) => {
  if ($('setup').hidden) return;
  if ($('passportDlg').open && /^nav(Left|Right)$/.test(e.detail)) { $(e.detail === 'navLeft' ? 'passPrev' : 'passNext').click(); return; }
  if (ARROWS[e.detail]) move(...ARROWS[e.detail]); else if (e.detail === 'A') press(); else if (e.detail === 'B') back();
});
const KEYS = { ArrowUp: [0, -1], ArrowDown: [0, 1], ArrowLeft: [-1, 0], ArrowRight: [1, 0] };
document.addEventListener('keydown', (e) => {
  if (!KEYS[e.key] || e.defaultPrevented || e.altKey || e.ctrlKey || e.metaKey || e.target.closest?.('input, select, textarea')) return;
  if (move(...KEYS[e.key])) e.preventDefault();
});
