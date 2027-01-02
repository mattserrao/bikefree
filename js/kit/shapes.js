// The shapes the helmets and the glasses come in (models/look/gear-*.bin), shared out among the kit's items: every item keeps its name, its colour and how it is earned. [new riders, 2 Jan 2027]
export const HELMET_SHAPES = { road: 'Road', aero: 'Aero', trail: 'Trail' }, GLASSES_SHAPES = { shield: 'Shield', sport: 'Sport', round: 'Round' };
const set = (o) => Object.fromEntries(Object.entries(o).flatMap(([k, l]) => l.split(' ').map((id) => [id, k])));
const H = set({
  aero: 'helmet-black helmet-blue helmet-chrome helmet-gold helmet-azzurro helmet-neve helmet-condor helmet-postkutsche helmet-galah helmet-zeus',
  trail: 'helmet-green helmet-lapize helmet-hajar helmet-redcanyon helmet-nube helmet-helecho helmet-elia helmet-merino helmet-palma' });
const G = set({
  sport: 'glasses-smoke glasses-red glasses-green glasses-tirreno glasses-balea glasses-attabad glasses-lagoon glasses-berg glasses-thousandhills glasses-firn glasses-hielo glasses-atlantic-sa glasses-swell glasses-midnight',
  round: 'glasses-or glasses-sakura glasses-riviera glasses-lantern glasses-carnevale glasses-ravine glasses-canon glasses-lamplight glasses-ocaso glasses-valleyfog' });
export const helmetShape = (id) => H[id] || 'road', glassesShape = (id) => G[id] || 'shield';
