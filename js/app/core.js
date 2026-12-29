// Shared foundations: the log, the trainer / handlebars / heart-rate / session objects, settings, profiles and the number formatters.
// (Part of the app: js/app.js imports every module in js/app/.)
import { Trainer } from '../trainer.js';
import { Ride } from '../ride.js';
import { HeartRate } from '../hr.js';
import { Session } from '../session.js';
import { loadSettings } from '../settings.js';
import { Profiles } from '../profiles.js';
import { VERSION } from '../version.js';
import { ROUND_MI, ROUND_FT } from '../ach-units.js';   // [1.28.1]

const $ = (id) => document.getElementById(id);

// The app version, shown faintly at the bottom right of the menu. Bump with each release (see PLAN.md).
$('ver').textContent = `bikefree v${VERSION}`;

// ---------- Log (lives in Settings › Advanced) ----------
const logEl = $('log');
const logLines = [];
let toastTimer = 0;
function toast(msg) {
  $('toast').textContent = msg;
  $('toast').hidden = false;
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => { $('toast').hidden = true; }, 7000);
}
function log(source, msg, level = 'info') {
  const t = new Date().toLocaleTimeString([], { hour12: false });
  const line = `${t} [${source}] ${msg}`;
  logLines.push(line);
  if (logLines.length > 3000) logLines.shift();
  if (['ride', 'trainer', 'hr'].includes(source)) { deviceLines.push({ t: Date.now(), line }); if (deviceLines.length > 2000) deviceLines.shift(); }
  if (level === 'error') console.error(line); else console.log(line);
  const li = document.createElement('li');
  li.className = `lvl-${level}`;
  li.textContent = line;
  logEl.prepend(li);
  while (logEl.childElementCount > 500) logEl.lastChild.remove();
  if (level === 'error') toast(msg);
}
/** [handlebars, 29 Dec 2026] What the devices said since `from` (ms), and the handlebars' last button messages: kept with a saved ride, on this device. */
const deviceLines = [];
function deviceLog(from = 0) {
  return [...deviceLines.filter((x) => x.t >= from).map((x) => x.line), ...(ride.frames.length ? ['', 'Handlebar messages (last 400 that differed):', ...ride.frames] : [])].join('\n');
}
document.body.classList.add('hide-debug');
$('debugToggle').addEventListener('change', (e) => document.body.classList.toggle('hide-debug', !e.target.checked));
$('clearLog').addEventListener('click', () => { logEl.innerHTML = ''; logLines.length = 0; });
$('copyLog').addEventListener('click', async () => {
  await navigator.clipboard.writeText(logLines.join('\n'));
  log('app', 'Log copied to clipboard', 'ok');
});
$('toast').addEventListener('click', () => { $('toast').hidden = true; });

const hasBluetooth = !!navigator.bluetooth;
if (!hasBluetooth) for (const id of ['rideBtn', 'hrBtn']) $(id).disabled = true;

// ---------- Core objects ----------
const settings = loadSettings();
// The active rider's weight drives the physics.
const profiles = new Profiles(localStorage, settings.riderKg, settings.ftp);
settings.riderKg = profiles.active.weightKg;
settings.ftp = profiles.active.ftp;   // each rider has their own FTP
const trainer = new Trainer(log);
const ride = new Ride(log);
const hrStrap = new HeartRate(log);
const session = new Session({ trainer, ride, hr: hrStrap, log, settings });
const imperial = () => settings.units === 'imperial';
const fmtDist = (m, dp = 2) => (imperial() ? (m / 1609.344).toFixed(dp) : (m / 1000).toFixed(dp));
const distUnit = () => (imperial() ? 'mi' : 'km');
const fmtElev = (m) => Math.round(imperial() ? m * 3.28084 : m);
const elevUnit = () => (imperial() ? 'ft' : 'm');
/** [1.6.2] (owner: "the app's units everywhere") the distances and climbs written in an achievement's words, in your units:
 *  a round milestone's a round one ("Ride 100 km in all" → "Ride 60 mi in all": js/ach-units.js), "Climb 8,848 m" → "Climb 29,029 ft" (metric settings: unchanged). */
function inUnits(text) {
  const t = String(text ?? '');
  if (!imperial()) return t;
  const num = (n) => Number(String(n).replace(/,/g, ''));
  return t.replace(/(\d[\d,]*(?:\.\d+)?)\s?km\b/g, (_, n) => `${(ROUND_MI[num(n)] || Math.round(num(n) / 1.609344)).toLocaleString()} mi`)
    .replace(/(\d[\d,]*)\s?m\b/g, (_, n) => `${(ROUND_FT[num(n)] || Math.round(num(n) * 3.28084)).toLocaleString()} ft`);
}

function fmtTime(s) {
  s = Math.max(0, Math.floor(s));
  const h = Math.floor(s / 3600);
  const m = Math.floor((s % 3600) / 60);
  const sec = String(s % 60).padStart(2, '0');
  return h ? `${h}:${String(m).padStart(2, '0')}:${sec}` : `${m}:${sec}`;
}
// Zone and grade colours are tuned for dark glass; on light panels darken them so the text stays readable.
function readable(hex) {
  if (window.BFTheme?.mode() !== 'light') return hex;
  const n = parseInt(hex.slice(1), 16), k = 0.62;
  const c = (v) => Math.round(v * k).toString(16).padStart(2, '0');
  return `#${c(n >> 16)}${c((n >> 8) & 255)}${c(n & 255)}`;
}
/** [1.26.0] (owner, 18 Dec: "75% of FTP") the steady power the route list's times and the preview's estimate assume. */
const PLAN_SHARE = 0.75;
const steadyWatts = () => Math.max(60, Math.round((settings.ftp * PLAN_SHARE) / 5) * 5);
const fmtGrade = (g) => `${(Math.abs(g) < 0.05 ? 0 : g).toFixed(1)}%`;
function escapeHtml(s) {
  return String(s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]);
}

export {
  inUnits, steadyWatts,
  $, toast, log, deviceLog, hasBluetooth, settings, profiles, trainer, ride, hrStrap, session, imperial, fmtDist, distUnit,
  fmtElev, elevUnit, fmtTime, readable, fmtGrade, escapeHtml,
};
