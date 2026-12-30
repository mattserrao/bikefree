// [1.3.1] Emotes on the ride screen (owner: "Salutes and emotes: automatic on wins … a button to play one anytime").
//   - the 🙌 button (or E) opens the list of emotes earned (js/kit/catalog.js EMOTE_ITEMS: unlocked like kit); a pick, or
//     its key (1–9, 0 the tenth, - the eleventh) while the list is open, plays it on your rider (js/world/rider.js emote: the arms leave the bars only
//     when it's safe — seated, not sprinting, not on a steep climb — so in a sprint it waits for you to ease off)
//   - a win plays one by itself ('bf:celebrate' { kind }): a race or a stage won (arms up), a segment's top time over
//     another rider (fist pump, once earned), a tour won — and the camera goes round to his face for it (win-swing.js) — (the bow for the grand tour, crossed arms, once earned)
// (Part of the app: js/app.js imports every module in js/app/.)
import { EMOTE_ITEMS } from '../kit/catalog.js';
import { isUnlocked } from './kit-ui.js';
import { world, onRideScreen } from './ride-screen.js';
import { $, log, toast, escapeHtml } from './core.js';

const KEYS = [...'1234567890-=\\[];\',./`'];   // ([spain] the eleventh emote: the key after 0)
const menu = () => $('emoteMenu');
const earned = () => EMOTE_ITEMS.filter((i) => isUnlocked(i.id));

/** Play an emote by its name (EMOTES); false when there's no rider to play it. */
export function playEmote(name, { quiet = false, win = false } = {}) {
  const ok = !!world?.emote?.(name, { win });
  if (!ok && !quiet) log('app', `Emote ${name}: no rider model`, 'debug');
  return ok;
}

function render() {
  const m = menu(); if (!m) return;
  m.innerHTML = EMOTE_ITEMS.map((it, k) => {
    const got = isUnlocked(it.id);
    return `<button type="button" data-emote="${it.emote}" ${got ? '' : 'disabled'} title="${escapeHtml(got ? `${it.name} (${KEYS[k] || ''})` : `${it.name} — ${it.how}`)}"><span class="em-i">${it.icon}</span><span>${escapeHtml(it.name)}</span><kbd>${KEYS[k] || ''}</kbd></button>`;
  }).join('') + '<small>Plays when you ease off: never in a sprint or up a steep climb</small>';
}
export function toggleEmoteMenu(open = menu()?.hidden) {
  const m = menu(); if (!m) return;
  if (open) render();
  m.hidden = !open;
  $('emoteBtn')?.classList.toggle('on', !!open);
}
$('emoteBtn')?.addEventListener('click', () => toggleEmoteMenu());
menu()?.addEventListener('click', (e) => {
  const b = e.target.closest('button[data-emote]'); if (!b || b.disabled) return;
  playEmote(b.dataset.emote); toggleEmoteMenu(false);
});
document.addEventListener('keydown', (e) => {
  if (!onRideScreen || e.target.closest?.('input, select, textarea') || document.querySelector('dialog[open]')) return;
  if (e.key === 'e' || e.key === 'E') { toggleEmoteMenu(); e.preventDefault(); return; }
  if (menu()?.hidden) return;
  if (e.key === 'Escape') { toggleEmoteMenu(false); e.preventDefault(); return; }
  const n = e.key === '' ? 0 : KEYS.indexOf(e.key) + 1;
  if (n >= 1 && n <= EMOTE_ITEMS.length) {
    const it = EMOTE_ITEMS[n - 1];
    if (isUnlocked(it.id)) { playEmote(it.emote); toggleEmoteMenu(false); } else toast(`${it.name}: ${it.how}`);
    e.preventDefault(); e.stopImmediatePropagation();   // (not a race call while the list is open)
  }
}, true);

/** The emote a win plays: the best one earned for the occasion. */
export function celebrationFor(kind, detail = {}) {
  const has = (id) => isUnlocked(id);
  if (kind === 'tour-win') return detail.grand && has('emote-bow') ? 'bow' : has('emote-crossed-arms') ? 'crossedArms' : 'armsUp';
  if (kind === 'segment-top') return has('emote-fist-pump') ? 'fistPump' : 'armsUp';
  return 'armsUp';
}
document.addEventListener('bf:celebrate', (e) => {
  const d = e.detail || {}, name = celebrationFor(d.kind, d);
  if (playEmote(name, { quiet: true, win: d.kind !== 'segment-top' || !world?.raceSource?.()?.length })) log('app', `Celebrating (${d.kind}): ${name}`, 'ok');
});
