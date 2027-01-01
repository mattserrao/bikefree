// The rider's kit in the app ([rider kit, 13 Dec 2026], owner: "competing KM18 you earn a Colombia national jersey.
// Completion of routes, races, xp should all contribute to earning new kit"). Owner's answers: jersey, shorts, frame and
// wheels; earned by route finishes (their achievements), races, XP levels, achievements and segment bests; past rides
// count; the picker in the profile with the rider turning in 3D, locked items greyed with how to earn them; a "New kit
// unlocked" card on the summary with a button to wear it.
//   - what's earned: js/kit/catalog.js unlockedKit, from the saved XP total, achievements and XP awards (the data layer)
//   - what's worn: the choice per rider (localStorage), cleaned against what's earned, resolved to colours and handed to
//     the worlds (js/kit/current.js setPlayerKit → js/world/rider.js setKit)
// (Part of the app: js/app.js imports it.)
import { EMOTE_ITEMS, KIT_ITEMS, KIT_BY_ID, KIT_SLOTS, DEFAULT_KIT, EARNABLE, kitFacts, unlockedKit, cleanChoice, resolveKit, newlyUnlocked } from '../kit/catalog.js';
import { sound } from '../sound.js';
import { setPlayerKit, playerKit } from '../kit/current.js';
import { bodyOf, HAIR_STYLES, HAIR_COLORS, BUILDS, FACES, BEARDS } from '../kit/body.js';
import { levelFor } from '../xp.js';
import { dataStore } from '../data/index.js';
import { inUnits, $, log, profiles, escapeHtml } from './core.js';
import { myTeam, setTeam, cleanCode } from './team.js';   // [1.3.2] the Team tab
import { FLAGS, flagHtml } from './flags.js';
import { countriesRidden, goalStatus } from './general-ui.js';
import { earnedBy, levelGoal } from '../kit/why.js';   // [1.30.0]
import { levelTimes } from './ach-feed.js';
import { goLabel, goOfGeneral, goTo } from './ach-go.js';
import { settled } from './flip.js';

let heardKit = '';
const userId = () => profiles.active?.id || 'local';
const KEY = (u) => `bikefree.kit.${u}`;

// ---------- the choice (per rider, on this device) ----------
function storedChoice(u = userId()) {
  try { return { ...DEFAULT_KIT, ...JSON.parse(localStorage.getItem(KEY(u)) || '{}') }; } catch { return { ...DEFAULT_KIT }; }
}
function storeChoice(c, u = userId()) {
  try { localStorage.setItem(KEY(u), JSON.stringify(c)); } catch { /* private mode: worn for this visit only */ }
}

// ---------- what's earned ----------
let records = { xp: 0, achievements: [], awards: [] };   // ([1.30.0] as last read: how each item was earned)
/** The rider's facts from the data layer; extra: { xp, award } — a ride not yet saved, counted as if it were (the summary). */
async function facts(extra = null) {
  const ds = dataStore(), u = userId();
  const [xp, achievements, awards] = await Promise.all([
    ds.getXp(u).catch(() => ({ xp: 0 })), ds.getAchievements(u).catch(() => []), ds.getXpAwards ? ds.getXpAwards(u).catch(() => []) : [],
  ]);
  const total = (xp?.xp || 0) + (extra?.xp || 0);
  if (!extra) records = { xp: total, achievements, awards };
  return kitFacts({ level: levelFor(total).level, achievements, awards: extra?.award ? [...awards, extra.award] : awards });
}

let unlocked = new Set(KIT_ITEMS.filter((i) => i.unlock.some((r) => r.type === 'default' || r.type === 'free')).map((i) => i.id));
let choice = cleanChoice(storedChoice(), unlocked);

/** Work out what's earned and dress the rider in the (cleaned) choice. Called at start, on a rider change, after a ride. */
const SEEN = (u) => `bikefree.kitSeen.${u}`;
/** [1.5.2] When each earnable item was first seen unlocked ({ id: time }; 0: before this was kept) — the recent feed's kit unlocks. */
export function kitSeen(u = userId()) { try { return JSON.parse(localStorage.getItem(SEEN(u)) || 'null') || {}; } catch { return {}; } }
function noteSeen(set, u = userId()) {
  let seen = null;
  try { seen = JSON.parse(localStorage.getItem(SEEN(u)) || 'null'); } catch { seen = null; }
  const first = !seen; seen ||= {};
  let changed = first;
  for (const it of EARNABLE) if (set.has(it.id) && !(it.id in seen)) { seen[it.id] = first ? 0 : Date.now(); changed = true; }
  if (changed) try { localStorage.setItem(SEEN(u), JSON.stringify(seen)); } catch { /* private mode */ }
}
/** The chosen kit on this profile's body. */
const myKit = () => ({ ...resolveKit(choice), body: bodyOf(profiles.active) });
export async function refreshKit() {
  try { unlocked = unlockedKit(await facts()); noteSeen(unlocked); } catch (err) { log('app', `Kit: ${err?.message || err}`, 'debug'); }
  choice = cleanChoice(storedChoice(), unlocked);
  setPlayerKit(myKit());
  renderProfileKit();
  return unlocked;
}

// ---------- a swatch: the item drawn in CSS ----------
// [1.3.0] the bike's shapes and wheelsets drawn small (side-on, SVG)
// (the SVG's quotes made double and encoded: the swatch's style attribute is double-quoted)
const svgUrl = (body) => `url('data:image/svg+xml,${encodeURIComponent(`<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 40'>${body}</svg>`.replace(/'/g, '"'))}') center / 92% no-repeat`;
const SHAPE_W = { road: [3, 2.4, 2], aero: [2.2, 4.6, 3.4], climb: [2.4, 2.2, 1.8], steel: [1.6, 1.5, 1.3], tt: [2, 5.6, 4.2] };
function bikeSvg(shape) {
  const [rim, dt, st] = SHAPE_W[shape] || SHAPE_W.road, c = '#1f2a44';
  const top = shape === 'steel' ? 'M24 14 L44 14' : shape === 'tt' ? 'M24 17 L44 12' : 'M24 15 L44 12';
  const bars = shape === 'tt' ? `<path d='M44 11 L56 10' stroke='${c}' stroke-width='1.6'/><path d='M46 11 l3 -3' stroke='${c}' stroke-width='1.2'/>` : `<path d='M44 11 q6 -1 5 5' fill='none' stroke='${c}' stroke-width='1.4'/>`;
  return svgUrl(`<g fill='none' stroke='#16171a' stroke-width='${rim}'><circle cx='14' cy='27' r='10'/><circle cx='50' cy='27' r='10'/></g>` +
    `<g stroke='${c}' stroke-linecap='round' fill='none'><path d='M30 27 L44 12' stroke-width='${dt}'/><path d='M30 27 L24 13' stroke-width='${st}'/><path d='${top}' stroke-width='${Math.max(1.3, st * .8)}'/>` +
    `<path d='M30 27 L14 27 L24 15' stroke-width='1.4'/><path d='M44 12 L50 27' stroke-width='${Math.max(1.4, st * .7)}'/></g>${bars}<path d='M20 12 L27 12' stroke='#111' stroke-width='2'/>`);
}
function wheelSvg(depth) {
  const d = { shallow: 2.2, mid: 4, deep: 6.5, disc: 0 }[depth] ?? 4;
  return svgUrl(`<circle cx='32' cy='20' r='16' fill='${depth === 'disc' ? '#1a1b1f' : 'none'}' stroke='#1e1e1f' stroke-width='3'/>` +
    (depth === 'disc' ? '' : `<circle cx='32' cy='20' r='${14.5 - d / 2}' fill='none' stroke='#2a2c31' stroke-width='${d}'/>` + Array.from({ length: 12 }, (_, i) => { const a = i * Math.PI / 6; return `<path d='M32 20 L${(32 + Math.cos(a) * (13 - d)).toFixed(1)} ${(20 + Math.sin(a) * (13 - d)).toFixed(1)}' stroke='#555' stroke-width='.6'/>`; }).join('')));
}

export function swatchCss(it) {
  if (!it) return '#333';
  if (it.slot === 'emote') return svgUrl(`<text x='32' y='29' font-size='26' text-anchor='middle'>${it.icon || '🙌'}</text>`);   // ([1.3.1])
  if (it.slot === 'bike') return bikeSvg(it.shape);
  if (it.slot === 'wheelset') return wheelSvg(it.depth);
  if (it.slot === 'tyres') return `radial-gradient(circle, #eef0f2 0 38%, #2a2c31 38% 52%, ${it.color || '#1e1e1f'} 52% 64%, #1e1e1f 64% 70%, transparent 71%)`;
  if (it.slot === 'tape') return it.pattern === 'twotone' ? `repeating-linear-gradient(60deg, ${it.color} 0 6px, ${it.b} 6px 12px)` : it.pattern === 'camo' ? `radial-gradient(circle at 30% 30%, ${it.b} 0 22%, transparent 23%), radial-gradient(circle at 70% 65%, #2b2f1d 0 20%, transparent 21%), ${it.color}` : (it.color || '#1b1c1f');
  if (it.slot === 'gloves') return it.color || '#1d1e22';
  if (it.slot === 'frame' && it.design && it.design !== 'plain') {
    if (it.design === 'fade') return `linear-gradient(90deg, ${it.b}, ${it.a})`;
    if (it.design === 'splatter') return `radial-gradient(circle at 25% 30%, ${it.b} 0 9%, transparent 10%), radial-gradient(circle at 70% 60%, ${it.b} 0 12%, transparent 13%), radial-gradient(circle at 45% 80%, ${it.b} 0 6%, transparent 7%), ${it.a}`;
    if (it.design === 'storm') return `${svgUrl(`<path d='M36 2 L22 21 L31 21 L25 38 L43 16 L33 16 Z' fill='${it.b}'/>`)}, ${it.a}`;   // [olympus treatment]
    if (it.design === 'twotone') return `linear-gradient(${it.a} 0 50%, ${it.b} 50%)`;
    if (it.design === 'pearl') return `linear-gradient(135deg, ${it.a} 0 40%, ${it.b} 70%, ${it.a})`;
  }
  if (it.bolts || it.sparks) return `${svgUrl(`<path d='M36 2 L22 21 L31 21 L25 38 L43 16 L33 16 Z' fill='${it.bolts ? '#ffcb45' : '#fff'}'/>`)}, ${it.color}`;   // [olympus treatment]
  if (it.wings) return `${svgUrl(`<path d='M30 30 Q8 30 4 6 Q12 14 28 16 Z M34 30 Q56 30 60 6 Q52 14 36 16 Z' fill='#d9a63a'/>`)}, ${it.color}`;
  if (it.slot === 'glasses') return it.color ? `linear-gradient(160deg, #fff6 0 20%, ${it.color} 45%, #0008)` : '#1b2230';
  if (it.slot === 'helmet' || it.slot === 'socks') return it.color || 'linear-gradient(135deg, #ff7a1a 0 50%, #1f2a44 50%)';   // ([home, 14 Dec] "Kit colours" / no socks)
  if (it.slot === 'shorts' || it.slot === 'wheels' || it.slot === 'skin') return it.color;
  if (it.slot === 'frame') return `linear-gradient(135deg, ${it.a} 0 62%, ${it.b} 62% 74%, ${it.a} 74%)`;
  const a = it.a, p = it.p || it.b, q = it.q || it.b;
  if (it.logo) return `url(models/logos/${it.logo}.png) center / 92% auto no-repeat, ${a}`;   // ([rider kit] a logo jersey)
  switch (it.pattern) {
    case 'bands3': return `linear-gradient(${a} 0 50%, ${p} 50% 75%, ${q} 75%)`;
    case 'hoops': return `repeating-linear-gradient(${a} 0 7px, ${p} 7px 14px)`;
    case 'polka': return `radial-gradient(circle, ${p} 0 3.5px, transparent 4px) 0 0 / 12px 12px, ${a}`;
    case 'sash': return `linear-gradient(135deg, ${a} 0 40%, ${p} 40% 58%, ${a} 58%)`;
    case 'panel': return `linear-gradient(90deg, ${a} 0 40%, ${p} 40% 60%, ${a} 60%)`;
    case 'rainbow': return `linear-gradient(${a} 0 30%, #0033a0 30% 38%, #b5050a 38% 46%, #111 46% 54%, #f2b300 54% 62%, #00702a 62% 70%, ${a} 70%)`;
    case 'fade': return `linear-gradient(${a}, ${p})`;
    case 'azulejo': return `radial-gradient(circle at 50% 50%, ${q} 0 1.6px, ${p} 1.7px 3.4px, transparent 3.5px) 0 0 / 14px 14px, linear-gradient(45deg, transparent 46%, ${p} 46% 54%, transparent 54%) 0 0 / 14px 14px, linear-gradient(-45deg, transparent 46%, ${p} 46% 54%, transparent 54%) 0 0 / 14px 14px, ${a}`;   // [spain]
    case 'seigaiha': return `radial-gradient(circle at 50% 100%, ${q} 0 2px, ${p} 2px 3px, ${a} 3px 5px, ${p} 5px 6px, ${a} 6px 8px, ${p} 8px 9px, transparent 9px) 0 0 / 18px 9px, radial-gradient(circle at 50% 100%, ${q} 0 2px, ${p} 2px 3px, ${a} 3px 5px, ${p} 5px 6px, ${a} 6px 8px, ${p} 8px 9px, transparent 9px) 9px 4.5px / 18px 9px, ${a}`;   // [japan]
    case 'meandros': return `repeating-linear-gradient(90deg, ${p} 0 2px, transparent 2px 4px, ${p} 4px 8px, transparent 8px 10px) 0 45% / 100% 5px no-repeat, linear-gradient(${q} 0 1px, ${p} 1px 3px, transparent 3px 10px, ${p} 10px 12px, ${q} 12px 13px) 0 45% / 100% 13px no-repeat, ${a}`;   // [greece]
    case 'fern': return `repeating-linear-gradient(20deg, ${p} 0 1.5px, transparent 1.5px 5px) 60% 50% / 34% 70% no-repeat, linear-gradient(118deg, transparent 47%, ${p} 47% 52%, transparent 52%), repeating-linear-gradient(-70deg, ${q} 0 1.5px, transparent 1.5px 5px) 30% 50% / 30% 60% no-repeat, ${a}`;   // [new zealand]
    case 'knit': return `repeating-conic-gradient(from 45deg at 50% 50%, ${p} 0 25%, ${q} 0 50%) 0 42% / 8px 8px repeat-x, linear-gradient(transparent 30%, ${p} 30% 33%, transparent 33% 52%, ${p} 52% 55%, transparent 55%), radial-gradient(circle, ${p} 1px, transparent 1.2px) 0 0 / 6px 6px, ${a}`;   // [norway]
    case 'edelweiss': return `radial-gradient(circle at 50% 45%, ${q} 0 4px, transparent 4.5px), repeating-conic-gradient(from 10deg at 50% 45%, ${p} 0 25deg, transparent 25deg 45deg) 50% 45% / 24px 24px no-repeat, radial-gradient(circle, ${p} 1.4px, transparent 1.8px) 0 0 / 11px 11px, ${a}`;   // [alps]
    case 'protea': return `radial-gradient(circle at 50% 45%, ${q} 0 4px, transparent 4.5px), repeating-conic-gradient(from 0deg at 50% 45%, ${p} 0 18deg, transparent 18deg 30deg) 50% 45% / 26px 26px no-repeat, radial-gradient(circle, ${p} 1.6px, transparent 2px) 0 0 / 13px 13px, ${a}`;   // [south africa]
    case 'wattle': return `radial-gradient(circle, ${p} 2.6px, transparent 3px) 0 0 / 12px 14px, radial-gradient(circle, ${p} 2.2px, transparent 2.6px) 4px 4px / 12px 14px, radial-gradient(ellipse 5px 1.8px, ${q} 90%, transparent) 6px 8px / 12px 14px, ${a}`;   // [australia]
    case 'palma': return `radial-gradient(circle at 6px 8px, ${p} 3px, transparent 3.5px) 0 0 / 22px 60px, linear-gradient(90deg, transparent 5.4px, ${p} 5.4px 6.6px, transparent 6.6px) 0 8px / 22px 60px, radial-gradient(circle at 6px 8px, ${p} 3px, transparent 3.5px) 12px 10px / 22px 60px, linear-gradient(90deg, transparent 5.4px, ${p} 5.4px 6.6px, transparent 6.6px) 12px 18px / 22px 60px, linear-gradient(${a} 58%, ${q} 58% 78%, ${it.b} 78%)`;   // [colombia 2]
    case 'cardon': return `linear-gradient(${q} 0 4px, ${a} 4px 8px, ${it.b} 8px 11px, transparent 11px), linear-gradient(0deg, ${it.b} 0 4px, ${a} 4px 8px, ${q} 8px 11px, transparent 11px), linear-gradient(90deg, transparent 5px, ${p} 5px 7px, transparent 7px 10px, ${p} 10px 13px, transparent 13px 16px, ${p} 16px 18px, transparent 18px) 0 0 / 24px 100%, ${a}`;   // [colombia 2]
    case 'hairpins': return `repeating-linear-gradient(24deg, ${p} 0 2px, transparent 2px 9px), repeating-linear-gradient(-24deg, transparent 0 4.5px, ${q} 4.5px 6px, transparent 6px 9px), ${a}`;   // [iconic]
    case 'zellige': return `radial-gradient(circle, ${q} 2px, transparent 2.5px) 0 0 / 14px 14px, conic-gradient(from 22.5deg at 50% 50%, ${p} 0 45deg, #2f7a52 45deg 90deg, ${p} 90deg 135deg, #2f7a52 135deg 180deg, ${p} 180deg 225deg, #2f7a52 225deg 270deg, ${p} 270deg 315deg, #2f7a52 315deg) 0 0 / 14px 14px, ${a}`;   // [morocco]
    case 'storm': return `${svgUrl(`<path d='M36 2 L22 21 L31 21 L25 38 L43 16 L33 16 Z' fill='${p}' stroke='${q}' stroke-width='1'/>`)}, linear-gradient(${a}, ${it.b})`;   // [olympus treatment]
    case 'chequer': return `linear-gradient(transparent 39%, ${p} 39% 41%, ${q} 41% 57%, ${p} 57% 59%, transparent 59%), linear-gradient(transparent, ${a} 36% 62%, transparent), repeating-conic-gradient(${p} 0 25%, ${a} 0 50%) 0 0 / 12px 12px`;   // [circuits]
    case 'aguayo': return `repeating-linear-gradient(${q} 0 8px, ${a} 8px 10px, ${p} 10px 12px, ${a} 12px 14px, ${p} 14px 21px, ${a} 21px 23px, ${q} 23px 25px, ${a} 25px 29px)`;   // [peru-bolivia]
    default: return a;
  }
}

const earnedCount = () => EARNABLE.filter((i) => unlocked.has(i.id)).length;

/** [home, 14 Dec] what the rider wears and how much is earned (the home screen's kit card). */
/** [1.0.2] whether an item is earned (the home screen's next unlock). */
export const isUnlocked = (id) => unlocked.has(id);
export const kitNow = () => ({ jersey: KIT_BY_ID[choice.jersey], choice: { ...choice }, earned: earnedCount(), total: EARNABLE.length });
function renderProfileKit() {
  document.dispatchEvent(new (document.defaultView?.CustomEvent || CustomEvent)('bf:home'));   // ([home, 14 Dec] the home screen's kit card)
  const sw = $('pdKitSw'), sum = $('pdKitSum');
  if (sw) sw.style.background = swatchCss(KIT_BY_ID[choice.jersey]);
  if (sum) sum.textContent = `${KIT_BY_ID[choice.jersey]?.name} · ${earnedCount()} of ${EARNABLE.length} earned`;
}

// ---------- the picker ----------
let slot = 'jersey', view = null;
// [1.30.0] (owner: "clicking on items: how to display how to unlock them or show how you included them") the item you tapped,
// beside the rider: how to unlock it, how far along you are and the way there; or how you earned it, and when
let looked = null;
const day = (t) => new Date(t).toLocaleDateString(undefined, { month: 'short', day: 'numeric', year: 'numeric' });
/** Where a locked item is earned (js/app/ach-go.js), or null. */
function goOfItem(it, general = null) {
  for (const r of it.unlock) {
    if (r.type === 'level' || r.type === 'season') return 'easy';
    if (r.type === 'race') return 'race';
    if (r.type === 'tour') { const id = r.kind === 'winAll' ? r.tours[0] : r.tour; return id && id !== 'custom' ? `tour:${id}` : 'tours'; }
    const id = r.type === 'achievement' ? r.ids.find((x) => !x.startsWith('*')) : null;
    if (id?.startsWith('general-')) { if (general) return goOfGeneral(general.a, general); continue; }
    if (id) return `map:${id.startsWith('lv-') ? 'longvalley' : id.split('-')[0]}`;
  }
  return null;
}
function detailHtml(it, general) {
  const got = unlocked.has(it.id), how = escapeHtml(inUnits(it.how)), sw = `<span class="kit-sw${['bike', 'wheelset', 'emote'].includes(it.slot) ? ' drawn' : ''}" style="background:${swatchCss(it)}"></span>`;
  const head = (tag, cls) => `<div class="kd-top">${sw}<div><b>${escapeHtml(it.name)}</b><em class="kd-tag ${cls}">${tag}</em></div></div>`;
  if (got) {
    const e = earnedBy(it, { ...records, levels: levelTimes(records.awards) }), at = e?.at || kitSeen()[it.id] || null;
    const key = it.slot === 'emote' ? `<p>On the ride screen: the 🙌 button or key ${escapeHtml('1234567890-=\\[];\',./`'[EMOTE_ITEMS.indexOf(it)] || '')}</p>` : '';
    return `${head(it.slot !== 'emote' && choice[it.slot] === it.id ? 'Wearing' : 'Unlocked', 'got')}${e?.free ? '<p>Yours from the start.</p>' : `<small>How you earned it</small><p>${how}</p>${at ? `<p class="kd-when">${escapeHtml(day(at))}${e?.note ? ` · ${escapeHtml(e.note)}` : ''}</p>` : ''}`}${key}`;
  }
  const L = levelGoal(it, records.xp), go = goOfItem(it, general);
  const pr = L ? { pct: L.need ? L.have / L.need : 0, text: `Level ${L.level} now · ${L.left.toLocaleString()} XP to go` } : general?.need > 1 ? { pct: general.have / general.need, text: general.text } : null;
  return `${head('🔒 Locked', 'lock')}<small>How to unlock it</small><p>${how}</p>${pr ? `<i class="ach-bar"><i style="width:${Math.round(Math.min(1, pr.pct) * 100)}%"></i></i><p class="kd-when">${escapeHtml(pr.text)}</p>` : ''}${go ? `<button type="button" class="hbtn" data-kit-go="${escapeHtml(go)}">${goLabel(go)} ›</button>` : ''}`;
}
function renderDetail() {
  const it = KIT_BY_ID[looked] || (slot === 'emote' ? null : KIT_BY_ID[choice[slot]]), box = $('kitDetail');
  box.classList.toggle('idle', !looked);   // (a phone: nothing over the items until you tap one)
  if (!it || slot === 'team') { if (slot === 'emote') box.textContent = 'Tap one to see it'; return; }
  box.innerHTML = detailHtml(it, null);
  const id = unlocked.has(it.id) ? null : it.unlock.flatMap((r) => r.ids || []).find((x) => x.startsWith('general-'));
  if (id) goalStatus(id).then((g) => { if (g && box.isConnected && (looked || choice[slot]) === it.id) box.innerHTML = detailHtml(it, g); }).catch(() => {});
}
$('kitDetail').addEventListener('click', (e) => { const b = e.target.closest('[data-kit-go]'); if (b) goTo(b.dataset.kitGo); });
// [1.29.0] (owner: "a toggle that filters unlocked vs all equipment") kept on this device, for every tab but Team
const SHOW = 'bikefree.kitShow';
let show = (() => { try { return localStorage.getItem(SHOW) === 'unlocked' ? 'unlocked' : 'all'; } catch { return 'all'; } })();
$('kitShow').addEventListener('click', (e) => {
  const b = e.target.closest('button[data-show]'); if (!b) return;
  show = b.dataset.show;
  try { localStorage.setItem(SHOW, show); } catch { /* private mode: this visit only */ }
  renderGrid(); $('kitGrid').scrollTop = 0;
});

// [1.3.2] the Team tab: your team's name and code, your teammates' jersey (one you've earned, or yours), your flag
function renderTeam(g) {
  const t = myTeam(), have = new Set(lastFlags);
  const jerseys = KIT_ITEMS.filter((i) => i.slot === 'jersey' && unlocked.has(i.id));
  g.innerHTML = `<div class="team-form">
    <label>Team name <input id="teamName" maxlength="24" value="${escapeHtml(t.name)}"></label>
    <label>Code <input id="teamCode" maxlength="3" value="${escapeHtml(t.code)}" autocapitalize="characters" spellcheck="false"></label>
    <div class="team-row"><span class="lab">Your teammates ride in</span><div class="team-jerseys">
      <button type="button" class="kit-item${t.jersey ? '' : ' on'}" data-team-jersey=""><span class="kit-sw" style="background:${swatchCss(KIT_BY_ID[choice.jersey])}"></span><span>Your jersey</span></button>
      ${jerseys.map((i) => `<button type="button" class="kit-item${t.jersey === i.id ? ' on' : ''}" data-team-jersey="${i.id}"><span class="kit-sw" style="background:${swatchCss(i)}"></span><span>${escapeHtml(i.name)}</span></button>`).join('')}
    </div></div>
    <div class="team-row"><span class="lab">Your flag on your name plate</span><div class="team-flags">
      <button type="button" class="${t.flag ? '' : 'on'}" data-team-flag="">None</button>
      ${FLAGS.map((f) => `<button type="button" class="${t.flag === f.code ? 'on' : ''}" data-team-flag="${f.code}" ${have.has(f.code) ? '' : 'disabled'} title="${escapeHtml(have.has(f.code) ? f.name : `${f.name} — ride there to earn it`)}">${flagHtml(f, have.has(f.code))}</button>`).join('')}
    </div></div>
    <small class="muted">In a team race your team takes this name and code, and your teammates ride in this jersey.</small>
  </div>`;
  const done = () => { $('teamCode').value = myTeam().code; $('kitDetail').textContent = `${myTeam().code} · ${myTeam().name}`; };
  $('teamName').addEventListener('change', () => { setTeam({ name: $('teamName').value }); done(); });
  $('teamCode').addEventListener('input', () => { $('teamCode').value = cleanCode($('teamCode').value); });
  $('teamCode').addEventListener('change', () => { const c = cleanCode($('teamCode').value); setTeam(c.length === 3 ? { code: c, codeSet: true } : { codeSet: false }); done(); });
  $('kitDetail').textContent = `${myTeam().code} · ${myTeam().name}`;
}
// [rider body, 30 Dec 2026] the Hair tab: style and colour, kept with the profile, seen at once on the rider, who turns his back
const HAIR_SHAPE = { '': '', short: '<path d="M21 24h22v4c0 4-22 4-22 0z"/>', shoulder: '<path d="M19 23h26l2 13q-15 5-30 0z"/>', ponytail: '<path d="M28 24h8l1 5q3 6-5 11-8-5-5-11z"/>', braid: '<path d="M29 24h6v3l2 2-2 2 2 2-2 2 1 2-4 3-4-3 1-2-2-2 2-2-2-2 2-2z"/>' };
const hairPic = (style, css) => `url('data:image/svg+xml,${encodeURIComponent(`<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 44"><rect x="27" y="22" width="10" height="9" fill="#d6a07c"/><path d="M8 44q2-13 24-13t24 13z" fill="#ff7a1a"/><g fill="${css}">${HAIR_SHAPE[style]}</g><path d="M18 24q0-19 14-19t14 19q-14 5-28 0z" fill="#e9ecef"/></svg>`).replace(/'/g, '%27')}') center / cover no-repeat #8fa6bd`;
function renderHair(g) {
  const p = profiles.active, style = p.hair || '', color = p.hairColor || 'dark', css = HAIR_COLORS.find(([k]) => k === color)?.[2];
  g.innerHTML = `<div class="team-form hair-form"><div class="team-row"><span class="lab">Style</span><div class="team-jerseys">${HAIR_STYLES.map(([k, name]) => `<button type="button" class="kit-item${k === style ? ' on' : ''}" data-hair="${k}" aria-pressed="${k === style}"><span class="kit-sw drawn" style="background:${escapeHtml(hairPic(k, css))}"></span><span>${name}</span></button>`).join('')}</div></div>
    ${style ? `<div class="team-row"><span class="lab">Color</span><div class="team-jerseys">${HAIR_COLORS.map(([k, name, c]) => `<button type="button" class="kit-item skin${k === color ? ' on' : ''}" data-hair-color="${k}" aria-pressed="${k === color}"><span class="kit-sw" style="background:${c}"></span><span>${name}</span></button>`).join('')}</div></div>` : ''}</div>`;
  $('kitDetail').classList.add('idle'); $('kitDetail').innerHTML = '<p>On the velodrome long hair goes up under the aero helmet.</p>';
}
function setHair(patch) { profiles.update(profiles.active.id, patch); const kit = myKit(); setPlayerKit(kit); view?.setKit(kit); view?.turnBack(); renderGrid(); }
// [riders and fans, 1 Jan 2027] (owner: "Visible face", "Build", "Beard and more hair", "3D preview") the Face tab: build, face and beard, kept with the profile like the hair; the rider
// turns to face you and the view comes up to his head, so what you choose is seen at once. (Glasses off: the first of the Glasses tab.)
function renderFace(g) {
  const p = bodyOf(profiles.active), row = (lab, list, key, on) => `<div class="team-row"><span class="lab">${lab}</span><div class="team-jerseys">${list.map(([k, name]) => `<button type="button" class="kit-item plain${k === on ? ' on' : ''}" data-${key}="${k}" aria-pressed="${k === on}"><span>${name}</span></button>`).join('')}</div></div>`;
  g.innerHTML = `<div class="team-form hair-form">${row('Build', BUILDS, 'build', p.build)}${row('Face', Array.from({ length: FACES }, (_, i) => [String(i), `Face ${i + 1}`]), 'face', String(p.face))}${row('Beard', BEARDS, 'beard', BEARDS[p.beard][0])}</div>`;
  $('kitDetail').classList.add('idle'); $('kitDetail').innerHTML = '<p>Looks only: your build changes nothing about how you ride. To take the glasses off, pick No glasses under Glasses.</p>';
}
function setFace(patch) { profiles.update(profiles.active.id, patch); const kit = myKit(); setPlayerKit(kit); view?.setKit(kit); view?.turnFace(); renderGrid(); }
let lastFlags = [];
countriesRidden().then((s) => { lastFlags = [...s]; }).catch(() => {});

function renderGrid() {
  const g = $('kitGrid'); if (!g) return;
  $('kitShow').hidden = slot === 'team' || slot === 'hair' || slot === 'face'; if (slot !== 'face') view?.turnFace?.(false);
  if (slot === 'face') { for (const t of $('kitTabs').querySelectorAll('button')) t.classList.toggle('on', t.dataset.slot === slot); view?.turnFace?.(); renderFace(g); return; }
  if (slot === 'hair') { for (const t of $('kitTabs').querySelectorAll('button')) t.classList.toggle('on', t.dataset.slot === slot); view?.turnBack?.(); renderHair(g); return; }
  if (slot === 'team') {
    for (const t of $('kitTabs').querySelectorAll('button')) t.classList.toggle('on', t.dataset.slot === slot);
    countriesRidden().then((s) => { lastFlags = [...s]; if (slot === 'team') renderTeam(g); }).catch(() => renderTeam(g));
    renderTeam(g);
    return;
  }
  const all = KIT_ITEMS.filter((i) => i.slot === slot), mine = all.filter((i) => unlocked.has(i.id));
  for (const b of $('kitShow').children) {
    const on = b.dataset.show === show;
    b.classList.toggle('on', on); b.setAttribute('aria-pressed', String(on));
    b.textContent = b.dataset.show === 'all' ? `All ${all.length}` : `Unlocked ${mine.length}`;
  }
  g.innerHTML = (show === 'all' ? all : mine).map((i) => {
    const got = unlocked.has(i.id), on = choice[slot] === i.id;
    return `<button type="button" class="kit-item${on ? ' on' : ''}${got ? '' : ' locked'}${i.slot === 'skin' ? ' skin' : ''}" data-id="${i.id}" title="${escapeHtml(got ? i.name : `${i.name} — ${inUnits(i.how)}`)}">` +
      `<span class="kit-sw${i.slot === 'bike' || i.slot === 'wheelset' || i.slot === 'emote' ? ' drawn' : ''}" style="background:${swatchCss(i)}"></span><span>${escapeHtml(i.name)}</span>${got ? '' : `<span class="lock">🔒 ${escapeHtml(inUnits(i.how))}</span>`}</button>`;
  }).join('') || '<p class="muted small kit-none">None unlocked yet. Tap All to see how to earn them.</p>';
  for (const t of $('kitTabs').querySelectorAll('button')) t.classList.toggle('on', t.dataset.slot === slot);
  for (const b of g.querySelectorAll('.kit-item')) b.classList.toggle('look', b.dataset.id === looked);
  renderDetail();
  $('kitCount').textContent = `${earnedCount()} of ${EARNABLE.length} earned`;
}

function pick(id) {
  const it = KIT_BY_ID[id]; if (!it) return;
  looked = id;
  if (!unlocked.has(id)) { renderGrid(); return; }
  if (it.slot === 'emote') { view?.emote(it.emote); renderGrid(); return; }   // ([1.3.1] played, not worn)
  choice = { ...choice, [it.slot]: id };
  storeChoice(choice);
  const kit = myKit();
  setPlayerKit(kit); view?.setKit(kit);
  renderGrid(); renderProfileKit();
}

/** The picker's camera: how far off, which way round (unit x, z) and the height it looks at. */
const VIEW = { r: 3.85, x: .763, z: .646, y: .78, pitch: .166 }, FACE_VIEW = { r: 1.55, y: 1.40, z0: .36 };      // (FACE_VIEW: up to his head, for the Face tab)
/** [1.29.0] The turntable: { yaw, pitch, step(dt), dispose() }; `held` is called once, when the rider's first taken hold of. */
export function makeSpin(canvas, held = () => {}) {
  const S = { yaw: 0, pitch: VIEW.pitch, v: .5, auto: true };
  const off = new AbortController(), on = (t, f) => canvas.addEventListener(t, f, { signal: off.signal });
  let d = null;
  const take = () => { if (S.auto) { S.auto = false; held(); } S.v = 0; };
  on('pointerdown', (e) => {
    if (e.button > 0 || d) return;
    d = { id: e.pointerId, x: e.clientX, y: e.clientY, t: e.timeStamp };
    take();
    canvas.classList.add('held');
    try { canvas.setPointerCapture(e.pointerId); } catch { /* the pointer's gone */ }
  });
  on('pointermove', (e) => {
    if (!d || e.pointerId !== d.id) return;
    const turn = (e.clientX - d.x) * 2 * Math.PI / Math.max(200, canvas.clientWidth || 340);   // (across the picture: once round)
    S.yaw += turn;
    S.pitch = Math.min(1.1, Math.max(-.1, S.pitch + (e.clientY - d.y) * .006));
    const dt = (e.timeStamp - d.t) / 1000;
    if (dt > 0) S.v = .6 * Math.max(-12, Math.min(12, turn / dt)) + .4 * S.v;
    d.x = e.clientX; d.y = e.clientY; d.t = e.timeStamp;
  });
  const end = (e) => {
    if (!d || e.pointerId !== d.id) return;
    if (e.type === 'pointercancel' || e.timeStamp - d.t > 80) S.v = 0;   // (held still, then let go: it stays)
    d = null; canvas.classList.remove('held');
  };
  on('pointerup', end); on('pointercancel', end);
  on('keydown', (e) => {
    const k = { ArrowLeft: [-.3, 0], ArrowRight: [.3, 0], ArrowUp: [0, .12], ArrowDown: [0, -.12] }[e.key]; if (!k) return;
    e.preventDefault(); take();
    S.yaw += k[0]; S.pitch = Math.min(1.1, Math.max(-.1, S.pitch + k[1]));
  });
  S.step = (dt) => { if (d) return; S.yaw += S.v * dt; if (!S.auto) S.v *= Math.exp(-3 * dt); };   // (the throw dies away)
  S.dispose = () => { off.abort(); canvas.classList.remove('held'); };
  return S;
}

/** The rider turning in 3D on the picker's canvas: its own small renderer, made on open, disposed on close. */
async function openView(canvas) {
  const [THREE, { loadRider }] = await Promise.all([import('../../vendor/three.js'), import('../world/rider.js')]);
  // ([1.5.2] no real WebGL (a test page, an old browser): no preview, and no renderer error)
  const probe = canvas.getContext('webgl2', { antialias: true, alpha: true }) || canvas.getContext('webgl', { antialias: true, alpha: true });
  if (!(probe?.getShaderPrecisionFormat?.(probe.VERTEX_SHADER, probe.HIGH_FLOAT)?.precision > 0)) return { setKit() {}, emote() {}, turnBack() {}, turnFace() {}, dispose() {} };
  const renderer = new THREE.WebGLRenderer({ canvas, context: probe, antialias: true, alpha: true });
  renderer.setPixelRatio(Math.min(2, window.devicePixelRatio || 1));
  renderer.setSize(canvas.clientWidth || 340, canvas.clientHeight || 340, false);
  const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(30, 1, .1, 50);
  cam.position.set(2.6, 1.35, 2.2); cam.lookAt(0, .78, 0);
  scene.add(new THREE.HemisphereLight(0xdfe8ff, 0x3a3328, 1.6));
  const sun = new THREE.DirectionalLight(0xfff2dd, 2.4); sun.position.set(3, 5, 2); scene.add(sun);
  const back = new THREE.DirectionalLight(0x9fc4ff, .9); back.position.set(-3, 2, -3); scene.add(back);
  let rider = null, raf = 0, t0 = performance.now(), dead = false;
  // [1.29.0] (owner: "Allow drag on the 3d bike and ride so the user can spin") the rider on a turntable: it turns by itself
  //  until you take hold, then it's yours (a drag, a throw, the arrow keys). The camera tips with an up-and-down drag.
  //  (the model places itself in the world, whatever it's in: so the camera and the lights go round it, which looks the same)
  const round = new THREE.Group(); round.add(cam, sun, back); scene.add(round);
  const spin = makeSpin(canvas, () => { $('kitSpin').hidden = true; });
  $('kitSpin').hidden = false;
  const V = {
    setKit(k) { rider?.setKit(k); },
    emote(n) { rider?.emote?.(n); },
    /** From behind, and still: his hair. */
    turnBack() { if (V.backed) return; V.backed = true; spin.yaw = -1.75; spin.v = 0; spin.auto = false; },
    /** [riders and fans] To his face, close (and back out again with false): the Face tab. */
    turnFace(on = true) { if (on === V.faced) return; V.faced = on; if (on) { spin.yaw = .62; spin.pitch = .04; spin.v = 0; spin.auto = false; } else spin.pitch = VIEW.pitch; },
    dispose() { dead = true; cancelAnimationFrame(raf); spin.dispose(); if (rider) rider.dispose(); renderer.dispose(); },
  };
  view = V;
  try { rider = await loadRider(); } catch (err) { log('app', `Kit preview: ${err?.message || err}`, 'debug'); }
  if (dead) { rider?.dispose(); return V; }
  if (rider) { scene.add(rider.group); rider.setKit(playerKit() || myKit()); } if (slot === 'hair') V.turnBack(); if (slot === 'face') V.turnFace();
  const fwd = new THREE.Vector3(0, 0, 1), pos = new THREE.Vector3();   // (it rides straight ahead: turning the model itself would lean it into a bend)
  let was = t0, was0 = t0; const at = { r: VIEW.r, y: VIEW.y, z: 0 };
  const frame = (now) => {
    if (dead) return;
    raf = requestAnimationFrame(frame);
    const t = (now - t0) / 1000;
    spin.step(Math.min(.1, Math.max(0, now - was) / 1000)); was = now;
    round.rotation.y = -spin.yaw;
    const k = 1 - Math.exp(-Math.min(.1, Math.max(0, now - was0) / 1000) * 6), F = V.faced ? FACE_VIEW : VIEW; was0 = now; at.r += (F.r - at.r) * k; at.y += (F.y - at.y) * k; at.z += ((F.z0 || 0) - at.z) * k; round.position.z = at.z;
    cam.position.set(Math.cos(spin.pitch) * at.r * VIEW.x, at.y + Math.sin(spin.pitch) * at.r, Math.cos(spin.pitch) * at.r * VIEW.z); cam.lookAt(0, at.y, at.z);
    if (rider) rider.update(pos, fwd, t * 4, 6, 1 / 60);   // (pedalling)
    renderer.render(scene, cam);
  };
  raf = requestAnimationFrame(frame);
  return V;
}

/**
 * [1.5.2] (owner: "the rider kit box should show a preview of your current kitted rider" — "3D still") the model in your
 * kit and on your bike, rendered once from three-quarters front → a PNG data URL (kept for this kit: the next home visit
 * reuses it). null where WebGL isn't to be had.
 */
const SNAP = new Map();
export async function kitSnapshot(w = 320, h = 260) {
  const kit = playerKit() || resolveKit(choice), key = `${w}x${h}|${JSON.stringify(kit)}`;
  if (SNAP.has(key)) return SNAP.get(key);
  const job = (async () => {
    const [THREE, { loadRider }] = await Promise.all([import('../../vendor/three.js'), import('../world/rider.js')]);
    const canvas = document.createElement('canvas'); canvas.width = w * 2; canvas.height = h * 2;
    const gl = canvas.getContext('webgl2', { preserveDrawingBuffer: true, alpha: true, antialias: true });
    if (!(gl?.getShaderPrecisionFormat?.(gl.VERTEX_SHADER, gl.HIGH_FLOAT)?.precision > 0)) return null;   // (no real WebGL: the swatch stays)
    const renderer = new THREE.WebGLRenderer({ canvas, context: gl, alpha: true, antialias: true, preserveDrawingBuffer: true });
    renderer.setSize(w * 2, h * 2, false);
    const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(30, w / h, .1, 50);
    cam.position.set(3.1, 1.35, 1.75); cam.lookAt(0.08, .72, 0);   // (the whole rider and bike, helmet to tyres)
    scene.add(new THREE.HemisphereLight(0xdfe8ff, 0x3a3328, 1.6));
    const sun = new THREE.DirectionalLight(0xfff2dd, 2.4); sun.position.set(3, 5, 2); scene.add(sun);
    const back = new THREE.DirectionalLight(0x9fc4ff, .9); back.position.set(-3, 2, -3); scene.add(back);
    let rider = null;
    try {
      rider = await loadRider();
      scene.add(rider.group);
      await rider.setKit(kit);
      rider.update(new THREE.Vector3(), new THREE.Vector3(0, 0, 1), 0.6, 0, 1 / 60);   // (side on to the camera's left: a three-quarter view; one crank angle)
      renderer.render(scene, cam);
      return canvas.toDataURL('image/png');
    } finally { rider?.dispose(); renderer.dispose(); renderer.forceContextLoss?.(); }
  })().catch((err) => { log('app', `Kit snapshot: ${err?.message || err}`, 'debug'); return null; });
  SNAP.set(key, job);
  return job;
}

/** [1.5.1] The kit dialog, open at a slot's tab. */
export function openKit(at = 'jersey') {
  slot = $('kitTabs')?.querySelector(`button[data-slot="${at}"]`) ? at : 'jersey';
  looked = null;
  renderGrid();
  $('kitDlg').showModal();
  refreshKit().then(renderGrid);
  // ([1.30.0] the card turns over first: the 3D rider's a heavy start)
  settled($('kitDlg')).then(() => { if (!view && $('kitDlg').open) return openView($('kitView')); }).catch((err) => log('app', `Kit preview: ${err?.message || err}`, 'debug'));
}
$('pdKit')?.addEventListener('click', () => openKit());
$('kitTabs')?.addEventListener('click', (e) => { const b = e.target.closest('button[data-slot]'); if (b) { if (view) view.backed = false; slot = b.dataset.slot; looked = null; renderGrid(); } });
$('kitGrid')?.addEventListener('click', (e) => {
  const fb = e.target.closest('[data-build]'), ff = e.target.closest('[data-face]'), fd = e.target.closest('[data-beard]'); if (fb || ff || fd) { setFace(fb ? { build: fb.dataset.build } : ff ? { face: Number(ff.dataset.face) } : { beard: fd.dataset.beard }); return; }
  const hs = e.target.closest('[data-hair]'), hc = e.target.closest('[data-hair-color]'); if (hs || hc) { setHair(hs ? { hair: hs.dataset.hair } : { hairColor: hc.dataset.hairColor }); return; }
  const tj = e.target.closest('[data-team-jersey]'), tf = e.target.closest('[data-team-flag]');   // ([1.3.2] the Team tab)
  if (tj) { setTeam({ jersey: tj.dataset.teamJersey || null }); renderGrid(); return; }
  if (tf) { if (!tf.disabled) { setTeam({ flag: tf.dataset.teamFlag || null }); renderGrid(); } return; }
  const b = e.target.closest('.kit-item'); if (b) pick(b.dataset.id);
});
$('kitDlg')?.addEventListener('close', () => { view?.dispose(); view = null; });

// ---------- the summary's card ----------
/**
 * The summary: kit this ride earns (as if saved: its XP and award lines counted). Fills #sumKit with a card per new item
 * and a "Wear it" button; hidden when there's none (and for a demo ride, which earns nothing).
 */
export async function showKitUnlocks(award) {
  const el = $('sumKit'); if (!el) return;
  el.hidden = true; el.innerHTML = '';
  if (!award || award.demo) return;
  try {
    const before = unlockedKit(await facts()), after = unlockedKit(await facts({ xp: award.xp, award }));
    const fresh = newlyUnlocked(before, after);
    if (!fresh.length) return;
    el.innerHTML = `<b>New kit unlocked</b><small class="muted"> · yours once the ride is saved</small>` + fresh.map((i) =>
      `<div class="kit-new"><span class="kit-sw" style="background:${swatchCss(i)}"></span><b>${escapeHtml(i.name)}</b><button type="button" data-wear="${i.id}">Wear it</button></div>`).join('');
    el.hidden = false;
    const ids = fresh.map((i) => i.id).join(); if (ids !== heardKit) { heardKit = ids; sound.cue('kit'); }   // [1.32.0] (the summary drawn again: once)
  } catch (err) { log('app', `Kit unlocks: ${err?.message || err}`, 'debug'); }
}
$('sumKit')?.addEventListener('click', (e) => {
  const b = e.target.closest('button[data-wear]'); if (!b) return;
  const it = KIT_BY_ID[b.dataset.wear]; if (!it) return;
  choice = { ...choice, [it.slot]: it.id };
  storeChoice(choice);   // (worn from now if the ride is saved; cleaned away again at the next refresh if it's discarded)
  unlocked.add(it.id);
  setPlayerKit(resolveKit(choice)); renderProfileKit();
  b.textContent = 'Wearing'; b.disabled = true;
});

export { KIT_SLOTS };
