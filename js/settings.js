// User settings, saved in this browser.
const KEY = 'bikefree.settings.v1';

export const DEFAULT_SETTINGS = {
  units: 'imperial',      // 'imperial' | 'metric'
  riderKg: 80,
  bikeKg: 9,
  shiftMode: 'erg',       // 'erg' | 'sim'
  difficulty: 100,        // % of physics resistance
  hillFeel: 50,           // % of the road grade the trainer passes on (Zwift's trainer difficulty; 25/50/75/100)
  realRatio: 0,           // 0 = auto-estimate from the trainer
  haptics: true,
  leftShiftsBoth: false,  // [handlebars, 29 Dec 2026] the left side's upper button shifts harder (its lower one and paddle easier): for a right side that's stopped
  engine: 'new',          // [engine, 21 Dec 2026] how the scenic routes are drawn on a computer: new (js/engine) | classic; phones: always classic
  phoneEngine: false,     // [23 Dec 2026] a phone's test of the new engine, on the routes js/engine/phone-test.js names (off: Classic)
  cobbleShake: false,     // [5 Dec, Kerbrume] the camera shakes a little on cobbles, setts and pavé (off by default)
  // [1.32.0] sound (js/sound.js): all of it; the menu's music and the events' sounds, each on or off with its volume (0–100)
  sound: true, menuMusic: true, menuMusicVol: 60, eventSounds: true, eventVol: 70,
  hallSound: true, hallVol: 70, commentary: true, commentaryVol: 80,   // [hour sound] the Hour record's crowd and its commentators (js/app/hall-sound-ui.js)
  kmMarkers: true,        // [11 Dec] a message as you pass a climb's km marker ("PIC DES BRUMES · 3 km to the top · 8.2 %")
  startGear: 12,
  ftp: 200,               // watts, for % FTP workouts
  worldTime: 'auto',      // 3D time of day: auto (the route's default) | morning | midday | golden | night
  worldQuality: 'balanced', // stylized scenery: low | balanced | high (phones: low, set once in loadSettings)
  camera: 'close',        // chase camera: close (speed feel, the default since 23 Nov) | closest (Zwift-style chase, further back) | classic (4.5 m back, fixed)
  hudSize: 'small',       // ride-screen power bar: small (default) | medium | large (the original size)
  minimap: 'follow',      // ride-screen minimap: follow (zoomed in, ~3 km across: the default) | course (whole route) | off (phones: off, set once)
  minimapView: 'follow',  // the minimap's view when it's turned back on (Settings: Minimap on/off + its view)
  worldWeather: 'clear',  // 3D weather: clear | marine | clouds | rain
  scenery: 'builtin-velodrome',   // ([1.4.0] the velodrome: the FTP test's and the workouts' home) // 3D loop shown behind free rides and workouts
  mapLandmarks: true,
  routesView: 'globe',    // [1.26.0] the Routes screen: globe (and the regions' cards) | list (every route, sortable)
  routesSort: 'az', routesDesc: false,   // the list's sort (az | length | climb | diff | time) and its direction
  fpsCounter: false,      // [test ride 28 Nov] a small frame-rate readout on the ride screen (More graphics)
  bugFinder: false,       // [test ride 28 Nov] handlebar Up flags a visual issue (saved for a .txt), Down saves a screenshot     // the city panel's map shows its landmarks (PLAN 7.9; the toggle at the map's bottom right)
  // the graphics menu's finer settings (laptops; user, 23 Nov): fps cap (0 none, 60, 30), battery saver (off | on |
  // auto: while unplugged), draw distance and tree density (×), and on/off for live shadows, atmosphere (sun beams,
  // mist), roadside grass and brush, and people & cars
  gfx: { fps: 0, battery: 'off', distance: 1, trees: 1, shadows: true, atmosphere: true, verge: true, life: true, post: true, taa: false, motionBlur: true, autoRes: false, res: 1, arena: false, flashes: true },
};

/**
 * [review 27 Nov] The ride's numbers, each [min, max, whole number?]: a stored value that isn't a finite number (NaN,
 * a string, null) falls back to its default, and one out of range is clamped (a NaN bike weight or gear poisoned the
 * whole ride's physics). The ranges are the settings form's.
 */
const NUMERIC = {
  riderKg: [20, 300], bikeKg: [1, 100], difficulty: [50, 150], hillFeel: [0, 100], realRatio: [0, 6],
  startGear: [1, 24, true], ftp: [30, 2000, true],
  menuMusicVol: [0, 100, true], eventVol: [0, 100, true], hallVol: [0, 100, true], commentaryVol: [0, 100, true],
};
/** Coerce and clamp the numeric settings in place (see NUMERIC). @returns the same object */
export function sanitizeSettings(s) {
  for (const [k, [lo, hi, int]] of Object.entries(NUMERIC)) {
    let v = typeof s[k] === 'string' && s[k].trim() !== '' ? Number(s[k]) : s[k];
    if (typeof v !== 'number' || !Number.isFinite(v)) v = DEFAULT_SETTINGS[k];
    v = Math.min(hi, Math.max(lo, int ? Math.round(v) : v));
    s[k] = v;
  }
  return s;
}

export function loadSettings() {
  try {
    const raw = localStorage.getItem(KEY);
    const stored = raw ? JSON.parse(raw) : {};
    const s = sanitizeSettings({ ...DEFAULT_SETTINGS, ...(stored && typeof stored === 'object' ? stored : {}) });
    s.gfx = { ...DEFAULT_SETTINGS.gfx, ...(s.gfx || {}) };
    delete s.worldSound;   // [1.32.0] (the old synthesized ambience's switch)
    // v0.13: 'midday' was the old default, so a saved 'midday' becomes "Route's default" once.
    if (!s.timeAuto) { if (s.worldTime === 'midday') s.worldTime = 'auto'; s.timeAuto = true; }
    // 18 Nov: the minimap zooms in and follows you by default, so a saved 'course' (the old default) becomes 'follow' once.
    if (!s.mapFollow) { if (s.minimap === 'course') s.minimap = 'follow'; s.mapFollow = true; }
    // 19 Nov (PLAN 6.10): the Closest camera is the default, so a saved 'close' (the old default) becomes 'closest' once;
    // a choice made after that (Close included) is kept
    if (!s.camClosest) { if (s.camera === 'close') s.camera = 'closest'; s.camClosest = true; }
    // 23 Nov (user: "ensure the default camera is close"): Close is the default again, so a saved 'closest' becomes
    // 'close' once; a choice made after that (Chase included) is kept
    if (!s.camClose) { if (s.camera === 'closest') s.camera = 'close'; s.camClose = true; }
    // 21 Nov: phones ride on Light scenery (no antialiasing, pixel ratio 1, the simpler shaders, a nearer horizon) — set
    // once, so a phone already saved on Balanced moves to Light; a choice made after that is kept
    if (!s.phoneQuality) { if (isPhone()) s.worldQuality = 'low'; s.phoneQuality = true; }
    // 11 Dec (user: "by default, auto resolution adjustment unchecked. Resolution starts at 100%"): set once — a saved
    // auto resolution goes off at 100 %; turning it back on after that is kept
    if (!s.resFixed) { s.gfx.autoRes = false; s.gfx.res = 1; s.resFixed = true; }
    // [mobile quality, 21 Dec 2026] (owner: "Phones should target 30fps") a phone draws at 2× now (render-core.js PHONE_PR),
    // capped at a steady 30 fps, with auto resolution as its safety net — set once; a choice made after that is kept
    if (!s.phoneSharp) { if (isPhone()) Object.assign(s.gfx, { fps: 30, autoRes: true, res: 1 }); s.phoneSharp = true; }
    // [1.4.0] the velodrome is the workouts' and the FTP test's home: the old default scenery (Going-to-the-Sun) moves there
    // once; a choice made after that is kept
    if (s.scenery === 'builtin-graph-pgh' || s.scenery === 'builtin-park-pghchristmas') s.scenery = 'builtin-park-pghoakland';   // [pittsburgh, 21 Dec 2026]
    if (/^builtin-graph-cny\b/.test(s.scenery)) s.scenery = 'builtin-park-eriecanal';   // [grid replacements, 24 Dec 2026]
    if (/^builtin-graph-skan\b/.test(s.scenery)) s.scenery = 'builtin-park-skaneateles';
    if (/^builtin-graph-(outwest|ow)\b/.test(s.scenery)) s.scenery = 'builtin-park-buttevalley';
    if (s.scenery === 'builtin-graph-nyc') s.scenery = 'builtin-park-centralpark';   // [central park, 19 Dec 2026]
    { const gone = { windypoint: 'lemmon', queenstown: 'crownrange', franschhoek: 'swartberg', ushuaia: 'chalten', buttertubs: 'hardknott', jaizkibel: 'sacalobra', cipressapoggio: 'amalfi', kanab: 'buttevalley' }, id = /^builtin-park-(\w+)$/.exec(s.scenery)?.[1]; if (gone[id]) s.scenery = `builtin-park-${gone[id]}`; }   // [retired routes, 26 Dec 2026]
    if (!s.veloHome) { if (s.scenery === 'builtin-park-goingtothesun') s.scenery = 'builtin-velodrome'; s.veloHome = true; }
    if (s.worldQuality === 'ultra') s.worldQuality = 'high';   // [visual rework, 6 Dec] Ultra folded into High (its PBR trims and look are High's now)
    // 23 Nov (user: "on mobile set default to off"): phones ride without the minimap — set once; turning it on is kept
    if (!s.phoneMap) { if (isPhone()) { if (s.minimap !== 'off') s.minimapView = s.minimap; s.minimap = 'off'; } s.phoneMap = true; }
    return s;
  } catch {
    return { ...DEFAULT_SETTINGS };
  }
}

/** A phone (a touch screen as the main pointer and a small screen, or a phone's browser). */
export function isPhone() {
  try {
    if (/iPhone|iPod|Android.+Mobile|Mobile.+Firefox/i.test(navigator.userAgent)) return true;
    return matchMedia('(pointer: coarse)').matches && Math.min(screen.width, screen.height) < 600;
  } catch { return false; }
}

export function saveSettings(s) {
  sanitizeSettings(s);   // [review 27 Nov] (the form's empty or odd numbers too: the settings the ride uses, in place)
  try { localStorage.setItem(KEY, JSON.stringify(s)); } catch { /* storage unavailable */ }
}

export const KG_PER_LB = 0.45359237;
export const MI_PER_KM = 0.621371;

/** A phone or a tablet (iPadOS reports a Mac with touch): Ultra isn't offered there. */
export function isTouchDevice() {
  const nav = globalThis.navigator, ua = nav?.userAgent || '';
  return /iPhone|iPad|iPod|Android|Mobile/.test(ua) || (/Macintosh/.test(ua) && nav?.maxTouchPoints > 1);
}
/** Hide the Ultra choice (data-desktop options) on phones and tablets. */
export function hideDesktopOnlyOptions(root = globalThis.document) {
  if (!isTouchDevice()) return;
  for (const o of root?.querySelectorAll?.('option[data-desktop]') || []) o.remove();
}
