// [1.5.0] What the velodrome's preview has chosen: laps (the route), a free ride, or a track event — read by the route
// options (the ride's plan), the start, and the arena's app side (js/app/velodrome-ui.js).
// velo.hour: the Hour record as it stands, for the ride screen (js/app/hud.js), null when it isn't being ridden: { clock, count, done, projM, gapM, bestM, lap };
// velo.bench: the test bench (js/app/hour-bench.js): { best } stands for your best hour, and nothing is kept.
// (Part of the app: js/app.js imports every module in js/app/.)
export const velo = { mode: 'laps', event: 'pursuit', hour: null, bench: null };   // mode: 'laps' | 'free' | 'event'
