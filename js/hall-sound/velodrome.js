// The velodrome's sound pack: where you hear what round the lap, which chants there are, and how the hour builds. The files: audio/hall/ (where they
// come from: audio/hall/SOURCES.md). A pack for another route is another file like this one. [hour sound, 30 Dec 2026]
import { LAP_M, BRIDGE_S } from '../velodrome/track.js';
import { TUNNEL, LEG, ARC_M } from '../velodrome/ring.js';

export const LAP = LAP_M;
const Z = (id, crowd, bike, tunnel = false) => ({ id, crowd, bike, tunnel });
const TUNNEL_Z = Z('tunnel', .4, 1.7, true);
/** [from, zone] by the lap's own metres; 0 is the middle of the tunnel. crowd, bike: how much of each you hear there. */
export const ZONES = [[0, TUNNEL_Z], [TUNNEL.halfM, Z('finish', 1, .5)], [LEG, Z('east', .62, .75)], [LEG + ARC_M, Z('bridge', .8, .6)], [BRIDGE_S + LEG, Z('west', .85, .55)], [LAP_M - LEG, Z('back', .34, 1)], [LAP_M - TUNNEL.halfM, TUNNEL_Z]];
export function zoneAt(s) { s = ((s % LAP_M) + LAP_M) % LAP_M; let i = ZONES.length - 1; while (i > 0 && s < ZONES[i][0]) i--; return ZONES[i][1]; }
/** Metres from here to the tunnel's mouth. */
export const toTunnel = (s) => { s = ((s % LAP_M) + LAP_M) % LAP_M; return s < TUNNEL.halfM ? 0 : Math.max(0, LAP_M - TUNNEL.halfM - s); };

/** The hall's mood through the hour: [seconds, 0–1]. Quiet in the middle, so that the end has somewhere to go. */
export const BUILD = [[0, 1], [25, .8], [120, .5], [1200, .45], [1500, .15], [2250, .12], [2700, .42], [3300, .78], [3540, .95], [3600, 1]];
export function heatAt(t) { let i = BUILD.length - 1; while (i > 0 && t < BUILD[i][0]) i--; const [a, x] = BUILD[i], n = BUILD[i + 1]; return n ? x + (n[1] - x) * (t - a) / (n[0] - a) : x; }

/** One at a time, none twice until all have been heard. min: how warm the hall must be. */
export const CHANTS = [
  ...['fan-basket', 'fan-letsgo', 'fan-finnish', 'fan-english', 'fan-french3', 'soc-poland', 'soc-czech', 'soc-spain', 'clap-figure', 'drum-march', 'real-chant', 'chant-allez', 'vuvu-toots'].map((id) => ({ id, min: 0 })),
  ...['fan-french1', 'fan-french2', 'fan-belgian', 'soc-chile-1', 'soc-chile-2', 'soc-german-1', 'soc-german-2', 'soc-german-3', 'soc-turkey-song', 'soc-turkey-whistles', 'clap-stamp', 'drum-samba', 'drum-fast', 'chant-drums', 'vuvu-wall'].map((id) => ({ id, min: .3 })),
];
/** What the hall does at a moment: one of these, in turn. */
export const MOMENTS = {
  attack: ['surge', 'vuvu-toots', 'soc-spain'], fade: ['rally'], small: ['ripple', 'cow0', 'cow1'], miss: ['ooh'], goal: ['vuvu-goal', 'soc-portugal-goal', 'soc-france-goal'],
  bell: ['bell'], count: ['countcrowd'], finish: ['finish', 'goal2'], go: ['surge'],
};
