// Leaderboards (11 Dec 2026): per segment, all-time and this month, and who has unlocked the most achievements on a map.
// With an online account set up (js/app/account-ui.js) they come from Supabase (the segment_leaderboard and
// segment_leaderboard_month views, the achievement_counts function: supabase/schema.sql), your own rows marked. Without
// one (or when Supabase can't be reached) the screen shows only your own times and achievements on this device, and says
// that leaderboards need an account. Opened from the Achievements panel.
// (Part of the app: js/app.js imports every module in js/app/.)
import { dataStore, monthStart } from '../data/index.js';
import { fmtSegTime } from '../segments.js';
import { $, log, profiles, fmtDist, distUnit, escapeHtml } from './core.js';
import { segmentMaps, currentMenuMap } from './segments-ui.js';
import { account } from './account-ui.js';

const L = { map: null, seg: null, period: 'all', defs: [], achIds: null };
const userId = () => profiles.active?.id || 'local';
const kindTag = (d) => `<span class="kom-kind ${d.kind}">${d.kind === 'climb' ? 'KOM' : 'Sprint'}</span>`;
const when = (t) => (t ? new Date(t).toLocaleDateString([], { dateStyle: 'medium' }) : '');

/** A leaderboard's rows → a table (`me`: the rider's own id, marked). */
export function leaderboardTable(rows, { me = null, empty = 'No times yet.' } = {}) {
  if (!rows?.length) return `<p class="muted small">${escapeHtml(empty)}</p>`;
  return `<table><thead><tr><th>#</th><th>Rider</th><th>Time</th><th>When</th></tr></thead><tbody>${rows.map((r) =>
    `<tr${me && r.userId === me ? ' class="me"' : ''}><td class="rank">${r.rank}</td><td>${escapeHtml(r.name || (me && r.userId === me ? 'You' : 'Rider'))}</td>` +
    `<td>${fmtSegTime(r.elapsedS)}</td><td>${when(r.startedAt)}</td></tr>`).join('')}</tbody></table>`;
}

/** Achievement counts → a table. */
export function countsTable(rows, { me = null, total = null, empty = 'No achievements yet.' } = {}) {
  if (!rows?.length) return `<p class="muted small">${escapeHtml(empty)}</p>`;
  return `<table><thead><tr><th>#</th><th>Rider</th><th>Unlocked</th></tr></thead><tbody>${rows.map((r) =>
    `<tr${me && r.userId === me ? ' class="me"' : ''}><td class="rank">${r.rank}</td><td>${escapeHtml(r.name || (me && r.userId === me ? 'You' : 'Rider'))}</td>` +
    `<td>${r.unlocked}${total ? ` / ${total}` : ''}</td></tr>`).join('')}</tbody></table>`;
}

/** Your own efforts on a segment (this device), fastest first, as leaderboard rows. */
async function ownRows(segId, period) {
  const name = profiles.active?.name || 'You', from = period === 'month' ? monthStart() : -Infinity;
  const list = (await dataStore().getSegmentEfforts(userId(), segId, { limit: 200 }).catch(() => []))
    .filter((e) => (e.startedAt ?? e.createdAt) >= from).sort((a, b) => a.elapsedS - b.elapsedS).slice(0, 10);
  return list.map((e, i) => ({ rank: i + 1, userId: userId(), name, elapsedS: e.elapsedS, effortId: e.id, startedAt: e.startedAt ?? e.createdAt }));
}

async function ownCount() {
  const ids = new Set(L.achIds || []);
  const n = (await dataStore().getAchievements(userId()).catch(() => [])).filter((a) => a.unlockedAt && ids.has(a.achievementId)).length;
  return n ? [{ rank: 1, userId: userId(), name: profiles.active?.name || 'You', unlocked: n }] : [];
}

/** Draws the chosen map's segment's leaderboard and the map's achievement counts. */
export async function renderLeaderboard() {
  const acct = account(), note = $('lbNote'), table = $('lbTable'), ach = $('lbAch');
  for (const b of document.querySelectorAll('#leaderboard [data-period]')) { const on = b.dataset.period === L.period; b.classList.toggle('on', on); b.setAttribute('aria-selected', String(on)); }
  const seg = L.defs.find((d) => d.id === L.seg) || null;
  const total = L.achIds?.length || null;
  if (acct.configured && acct.remote) {
    try {
      const me = acct.user?.id || null;
      const [rows, counts] = await Promise.all([
        seg ? acct.remote.getLeaderboard(seg.id, { limit: 20, period: L.period }) : [],
        L.map ? acct.remote.getAchievementCounts(L.map, { limit: 10, ids: L.achIds }) : [],
      ]);
      table.innerHTML = seg ? leaderboardTable(rows, { me, empty: L.period === 'month' ? 'No times this month yet.' : 'No times yet.' }) : '<p class="muted small">This map has no timed segments.</p>';
      ach.innerHTML = countsTable(counts, { me, total });
      note.hidden = acct.signedIn;
      note.textContent = acct.signedIn ? '' : 'Sign in (Settings › Online account) to put your own times on the leaderboards.';
      return;
    } catch (err) {
      log('app', `Leaderboards: ${err?.message || err}`, 'debug');
    }
  }
  note.hidden = false;
  note.textContent = acct.configured ? 'Couldn\'t reach the leaderboards: only your own times on this device are shown.'
    : 'Leaderboards need an online account. Only your own times on this device are shown.';
  table.innerHTML = seg ? leaderboardTable(await ownRows(seg.id, L.period), { me: userId(), empty: L.period === 'month' ? 'You have no times on it this month.' : 'You have no times on it yet.' })
    : '<p class="muted small">This map has no timed segments.</p>';
  ach.innerHTML = countsTable(await ownCount(), { me: userId(), total, empty: 'You have no achievements on this map yet.' });
}

async function chooseMap(map) {
  L.map = map;
  const [defs, doc] = await Promise.all([
    dataStore().getSegments(map).catch(() => []),
    fetch(`routes/cities/${map}-achievements.json`).then((r) => (r.ok ? r.json() : null)).catch(() => null),
  ]);
  if (L.map !== map) return;
  L.defs = defs; L.achIds = (doc?.achievements || []).map((a) => a.id);
  if (!defs.some((d) => d.id === L.seg)) L.seg = defs[0]?.id || null;
  $('lbSeg').innerHTML = defs.map((d) => `<option value="${escapeHtml(d.id)}">${d.kind === 'climb' ? 'KOM' : 'Sprint'} · ${escapeHtml(d.name)} · ${fmtDist(d.lengthM, 1)} ${distUnit()}</option>`).join('');
  $('lbSeg').value = L.seg || '';
  $('lbSeg').disabled = !defs.length;
}

/** Opens the leaderboards (on `map`, or the last one shown, or the first with segments). */
export async function openLeaderboard(map = null) {
  const maps = ((await segmentMaps()) || [{ id: 'longvalley', name: 'Côte des Brumes', segments: 1 }]).filter((m) => !m.retired && (m.segments || m.achievements));   // (a retired route: no more times to set)
  $('lbMap').innerHTML = maps.map((m) => `<option value="${escapeHtml(m.id)}">${escapeHtml(m.name)}</option>`).join('');
  const pick = (maps.some((m) => m.id === map) ? map : null) || L.map || maps.find((m) => m.segments)?.id || maps[0]?.id || null;
  $('lbMap').value = pick || '';
  $('lbTable').innerHTML = $('lbAch').innerHTML = '<p class="muted small">Loading…</p>';
  if (!$('leaderboard').open) $('leaderboard').showModal();
  if (pick) await chooseMap(pick);
  await renderLeaderboard();
}

// [features, 12 Dec] (menu review) the leaderboards open on the map the menu has selected, not the list's first (PGH)
$('lbBtn')?.addEventListener('click', () => { openLeaderboard(currentMenuMap()).catch((err) => { $('lbTable').innerHTML = `<p class="muted small">Could not load the leaderboards (${escapeHtml(err?.message || err)}).</p>`; }); });
$('lbMap')?.addEventListener('change', async (e) => { await chooseMap(e.target.value); await renderLeaderboard(); });
$('lbSeg')?.addEventListener('change', (e) => { L.seg = e.target.value; renderLeaderboard(); });
for (const b of document.querySelectorAll('#leaderboard [data-period]')) b.addEventListener('click', () => { L.period = b.dataset.period; renderLeaderboard(); });
