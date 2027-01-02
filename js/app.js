// bikefree: the app. Each part of the page lives in js/app/ (one module per section); this entry wires them up
// and boots the menu.
import * as store from './store.js';
import { registerServiceWorker } from './offline.js';
import { log, profiles, trainer, ride, hrStrap, session } from './app/core.js';
import { deviceStatus } from './app/devices.js';
import { plan } from './app/planner.js';
import { pacer, renderPacerChoice } from './app/pacer-ui.js';
import { applyHudPrefs, world } from './app/ride-screen.js';
import { ftpRun } from './app/hud.js';
import { refreshRouteList, routesLoaded } from './app/routes-menu.js';
import { refreshWorkoutList } from './app/workouts-ui.js';
import { checkRecovery } from './app/summary.js';
import { renderProfile } from './app/profiles-ui.js';
import './app/route-options.js';
import './app/route-list.js';   // [1.26.0] the Routes screen's list view
import './app/home.js';         // [home, 14 Dec] the home screen above the menu
import './app/races-view.js';   // [home, 14 Dec] the Races section
import './app/general-ui.js';   // [home, 14 Dec] the General achievements
import './app/flags.js';   // [1.3.0] country flags
import './app/passport-ui.js';   // [passport, 27 Dec 2026] the flags open it
import './app/emotes-ui.js';   // [1.3.1] emotes
import './app/ceremony.js';   // [1.3.1] the podium and the tour's ceremony
import './app/team.js';   // [1.3.2] your team
import './app/ghost-ui.js';   // [1.3.2] the ghost
import './app/ach-toast.js';   // [1.4.0] achievement cards
import './app/velo-choice.js';   // [1.5.0] the velodrome's pick
import './app/velodrome-ui.js';   // [1.5.0] the velodrome's laps, events, records, calls
import './app/tours-ui.js';     // [home, 14 Dec] stage races (PR B)
import './app/today.js';   // [1.26.0] Today's ride: the top of the home screen
import './app/route-card.js';   // [home, 29 Dec 2026] a route on a card, and straight onto the road
import './app/home-rows.js';   // [home, 29 Dec 2026] the passport and the rows of routes
import './app/workouts-view.js';   // [home, 29 Dec 2026] the Workouts page
import './app/menu-keys.js';   // [home, 29 Dec 2026] the menu from the handlebars and the arrow keys
import './app/preview.js';
import './app/city-panel.js';
import './app/route-loading.js';
import { onUpdateReady } from './app/offline-ui.js';
import './app/gpx-world.js';   // [gpx upload] "Build the world" for an uploaded route
import './app/hall-sound-ui.js';   // [hour sound] the velodrome's crowd and commentators
import './app/sound-ui.js';   // [1.32.0] the menu's music and the events' sounds
import './app/settings-ui.js';
import './app/pause-graphics.js';
import './app/hud-layout.js';
import './app/bug-finder.js';
import './app/segments-ui.js';   // [11 Dec] timed segments (KOMs, sprints) and achievements
import './app/landing.js';   // [menu clean-up, 29 Dec 2026] who's riding
import './app/account-ui.js';    // [11 Dec] the online account (inert without a Supabase project: docs/supabase.md)
import './app/leaderboard-ui.js';   // [11 Dec] leaderboards (per segment, this month, achievements)
import { renderRaceChoice, currentRace } from './app/race-ui.js';   // [features, 12 Dec] races against bot riders
import { refreshXp } from './app/xp-ui.js';   // [features, 12 Dec] XP and levels
import { refreshKit } from './app/kit-ui.js';   // [rider kit, 13 Dec] the rider's kit

if (typeof location !== 'undefined' && new URLSearchParams(location.search).get('bench') === 'hour') import('./app/hour-bench.js');   // [hour record] its test bench

// ---------- Boot ----------
renderPacerChoice();
renderRaceChoice();
refreshXp();
refreshKit();
applyHudPrefs();
renderProfile();
session.autoStart = false;
deviceStatus();
const listShown = refreshRouteList();
refreshWorkoutList();
checkRecovery();
// The service worker's first install precaches the app (code, styles and the catalogs, ~4 MB): not while the menu is
// loading (PLAN 7.11) — once the list and its background routes are in and the page is idle
const whenIdle = (fn) => (window.requestIdleCallback ? requestIdleCallback(fn, { timeout: 5000 }) : setTimeout(fn, 1000));
listShown.catch((err) => log('app', `Could not show the routes: ${err?.message || err}`, 'error')).then(() => routesLoaded).catch(() => {}).then(() => whenIdle(() => registerServiceWorker(log, onUpdateReady)));   // ([review 27 Nov] A7: "Update ready")
log('app', 'Ready. Close Zwift, Zwift Companion and the Wahoo app, then connect your devices.');

// For debugging in the browser console.
window.bikefree = { pacer, session, trainer, ride, hrStrap, store, profiles, get world() { return world; }, get race() { return currentRace(); }, get ftpRun() { return ftpRun; }, get plan() { return plan; } };
