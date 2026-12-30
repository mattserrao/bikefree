// A race's field of bot riders ([features, 12 Dec 2026], owner: "difficulty Easy / Medium / Hard = a multiplier on the
// rider's FTP that sets the field's average power (spread riders around it, e.g. ±15–20 %, plus each bot's own
// stamina/fade and climb/sprint traits)"). Pure and seeded: the same setup makes the same field.
//
//   makeField({ size, mode, difficulty, ftp, riderKg, seed, userName }) → { bots, teams, avgW }
//     size: riders in the race, you included (5–40); mode: 'ffa' | 'teams'; difficulty: 'easy' | 'medium' | 'hard'
//   bot: { id, name, team, role, baseW, cp, wPrime, kg, cda, climber, sprinter, stamina, aggression, hue, light }
//     baseW: the power it rides on the flat at the front (the field's spread is in these: their mean is avgW),
//     cp: its threshold (baseW is ~90 % of it), wPrime: its anaerobic reserve (J) for attacks and the sprint.

/** Difficulty → the field's average power as a share of your FTP. */
import { skinFor } from '../kit/body.js';
import { botKit } from '../kit/catalog.js';   // [rider kit] bots' outfits
export const DIFFICULTY = {
  easy: { mult: 0.65, label: 'Easy' },
  medium: { mult: 0.8, label: 'Medium' },
  hard: { mult: 0.95, label: 'Hard' },
};
export const FIELD_SPREAD = 0.16;     // the riders' baseW: avg × (1 ± this), spread evenly (their mean is exactly avg)
export const SIZE_MIN = 5, SIZE_MAX = 40;
export const BASE_OF_CP = 0.9;        // baseW = this × cp: they ride a little under threshold

// team colours: the kit's hue turn (degrees) and lightness (js/world/rider.js kitHue / kitLight), and a name
export const TEAM_KITS = [   // ([1.3.2] each with its 3-letter code: the name plates, the standings)
  { name: 'Brume Blue', code: 'BRU', hue: 205, light: 1, css: '#2f7bd8' },
  { name: 'Lande Green', code: 'LAN', hue: 115, light: 0.9, css: '#3f9a3a' },
  { name: 'Kerbrume Red', code: 'KER', hue: -28, light: 0.95, css: '#d8342f' },
  { name: 'Granit Violet', code: 'GRA', hue: 255, light: 1, css: '#8a45d6' },
  { name: 'Phare Teal', code: 'PHA', hue: 160, light: 0.95, css: '#1aa39a' },
];
// free-for-all: each rider in one of these
export const SOLO_KITS = [[205, 1], [115, 0.9], [-28, 0.95], [255, 1], [160, 0.95], [30, 1.1], [190, 0.7], [300, 0.9], [60, 0.85], [-60, 1]];
const kitCss = (hue, light) => `hsl(${(((28 + hue) % 360) + 360) % 360} 75% ${Math.round(50 * light)}%)`;   // (the atlas's orange is ~28°)

const FIRST = ['Yann', 'Loïc', 'Erwan', 'Gaël', 'Ronan', 'Tanguy', 'Maël', 'Goulven', 'Brieuc', 'Corentin', 'Anouk', 'Nolwenn',
  'Soizic', 'Klervi', 'Rozenn', 'Enora', 'Matthieu', 'Hugo', 'Léa', 'Inès', 'Tom', 'Lucas', 'Sam', 'Noé', 'Jules', 'Zoé', 'Malo',
  'Élise', 'Iwan', 'Paol', 'Bleuenn', 'Tifenn', 'Glenn', 'Morgan', 'Owen', 'Alan', 'Riwal', 'Gwen', 'Armel', 'Katell'];
const LAST = ['Le Gall', 'Kervella', 'Tanguy', 'Le Bihan', 'Morvan', 'Quéré', 'Riou', 'Le Goff', 'Guivarc’h', 'Jaouen', 'Le Roux',
  'Cariou', 'Prigent', 'Le Meur', 'Kerhervé', 'Abgrall', 'Le Floch', 'Corre', 'Salaün', 'Bodénès'];

/** A small seeded generator (0 ≤ x < 1). */
export function seeded(seed = 1) {
  let s = (seed >>> 0) || 1;
  return () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296);
}

// [1.3.2] a team's 3-letter code
/** A name's code: its first three letters (of the first word with three, else of the name), upper case. */
export function codeOf(name) {
  const letters = (s) => String(s || '').normalize('NFD').replace(/[^A-Za-z]/g, '');
  const w = String(name || '').split(/\s+/).find((x) => letters(x).length >= 3);
  return (letters(w || name).slice(0, 3) || 'BKF').toUpperCase().padEnd(3, 'X');
}
/** A code as typed: letters only, three, upper case ('' while it's being typed). */
export const cleanCode = (s) => String(s || '').normalize('NFD').replace(/[^A-Za-z]/g, '').slice(0, 3).toUpperCase();

export function clampSize(n) { return Math.max(SIZE_MIN, Math.min(SIZE_MAX, Math.round(Number(n) || 20))); }
/** Teams for a field: 3 to 5 (about one per 6 riders). */
export const teamCount = (size) => Math.max(3, Math.min(5, Math.round(clampSize(size) / 6)));

/**
 * [1.3.2] userTeam: your own team ({ name, code, kit }: js/app/team.js) — in a team race your team (team 0) takes its name
 * and code, and your teammates ride in its kit (the rest of the field as before).
 */
export function makeField({ size = 20, mode = 'ffa', difficulty = 'medium', ftp = 200, riderKg = 75, seed = 1, userName = 'You', userRole = 'leader', fatigue = null, userTeam = null } = {}) {
  const n = clampSize(size) - 1;   // (you're one of the riders)
  const rand = seeded(seed);
  const avgW = Math.max(40, ftp) * (DIFFICULTY[difficulty]?.mult ?? DIFFICULTY.medium.mult);
  // an even spread over ±FIELD_SPREAD in a shuffled order: the mean is avgW exactly, whatever the size
  const k = Array.from({ length: n }, (_, i) => (n > 1 ? -1 + (2 * i) / (n - 1) : 0));
  for (let i = k.length - 1; i > 0; i--) { const j = Math.floor(rand() * (i + 1)); [k[i], k[j]] = [k[j], k[i]]; }
  const teams = mode === 'teams' ? TEAM_KITS.slice(0, teamCount(size)).map((t, i) => ({ id: i, ...t, members: [] })) : [];
  const names = new Set([userName]);
  const bots = k.map((f, i) => {
    let name;
    for (let tries = 0; tries < 20; tries++) { name = `${FIRST[Math.floor(rand() * FIRST.length)]} ${LAST[Math.floor(rand() * LAST.length)]}`; if (!names.has(name)) break; }
    names.add(name);
    const climber = rand(), sprinter = rand() * (1 - 0.6 * climber);   // (seldom both)
    const baseW = avgW * (1 + FIELD_SPREAD * f);
    const kg = Math.round(riderKg * (1 + 0.1 * (sprinter - climber) + (rand() - 0.5) * 0.06) * 10) / 10;
    const bot = {
      id: `b${i + 1}`, name, team: null, role: 'rider',
      baseW, cp: baseW / BASE_OF_CP, wPrime: Math.round(12000 + 9000 * sprinter + 4000 * rand()),
      kg, cda: 0.3 + 0.04 * rand(), climber, sprinter, stamina: 0.6 + 0.4 * rand(), aggression: rand(),
      hue: 0, light: 1, css: '',
    };
    return bot;
  });
  if (teams.length) {
    // [home, 14 Dec] (owner: "Even teams") a snake draft — 1, 2, 3, 3, 2, 1 … — strongest first, you counted in as an average
    // rider of this field (avgW / BASE_OF_CP): every team's total within a few percent. (It was round the teams from the
    // second, so your team was dealt the weaker bots.) The draft's team that drew you is team 0, your team.
    const you = { id: 'you', cp: avgW / BASE_OF_CP };
    const order = [...bots, you].sort((a, b) => b.cp - a.cp), n = teams.length;
    const slot = new Map(order.map((r, i) => { const round = Math.floor(i / n), k = i % n; return [r, round % 2 ? n - 1 - k : k]; }));
    const mine = slot.get(you), swap = (k) => (k === mine ? 0 : k === 0 ? mine : k);
    teams[0].members.push('you');
    if (userTeam?.name) { teams[0].name = userTeam.name; teams[0].code = userTeam.code || teams[0].code; teams[0].mine = true; }
    if (userTeam?.kit?.jersey) { teams[0].kit = userTeam.kit; teams[0].css = userTeam.kit.jersey.a; }
    for (const b of bots) { const t = teams[swap(slot.get(b))]; b.team = t.id; t.members.push(b.id); b.hue = t.hue; b.light = t.light; b.css = t.css; if (t.kit) b.kit = { ...t.kit, skin: skinFor(b.name) }; }      // (the team's kit, his own skin)
    for (const t of teams) {
      const mine = bots.filter((b) => b.team === t.id);
      if (!mine.length) continue;
      // the leader (the strongest; on your team you are), a sprinter (the best sprinter left), domestiques
      // ([home, 14 Dec] riding as a domestique: your team's strongest bot leads it)
      const leader = t.id === 0 && userRole !== 'domestique' ? null : mine.reduce((a, b) => (b.cp * (1 + b.climber * 0.3) > a.cp * (1 + a.climber * 0.3) ? b : a));
      if (leader) leader.role = 'leader';
      const rest = mine.filter((b) => b !== leader);
      const spr = rest.length >= 2 ? rest.reduce((a, b) => (b.sprinter > a.sprinter ? b : a)) : null;
      if (spr) spr.role = 'sprinter';
      for (const b of rest) if (b !== spr) b.role = 'domestique';
      t.leader = leader ? leader.id : 'you';
    }
  } else {
    // ([rider kit, 13 Dec] owner: "bots wear a mix, including locked kits": each its own outfit from the kit catalog; the hue
    //  kept for anything that draws the old way)
    const kr = seeded((seed || 1) * 7 + 3);
    bots.forEach((b, i) => { const [hue, light] = SOLO_KITS[i % SOLO_KITS.length]; b.hue = hue; b.light = light; b.kit = botKit(kr); b.css = b.kit.jersey.a; });
  }
  // ([home, 14 Dec] a tour's later stages: each bot as tired as its last stages left it — js/race/stage-race.js fatigue)
  if (fatigue) for (const b of bots) { const f = Number(fatigue[b.id]); if (f > 0 && f < 1) { b.cp *= f; b.baseW *= f; } }
  return { bots, teams, avgW, ftp: Math.max(40, ftp), userRole: teams.length && userRole === 'domestique' ? 'domestique' : 'leader', mode: teams.length ? 'teams' : 'ffa', difficulty: DIFFICULTY[difficulty] ? difficulty : 'medium', size: n + 1 };
}
