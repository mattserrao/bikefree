// Regional pack registry: the one place the scene builder looks up a pack's geometry and materials.
// To add a pack: write its module (built on ../core/model-builder.js), describe it in ./meta.js, and
// register it here. Any route can then list it in "packs".
import { makeNortheastPack } from './northeast.js';
import { makeNorthernRockiesPack, decorateTreeMaterial } from './northern-rockies.js';
import { makeAlpsPack } from './alps.js';
import { makeAndesPack } from './andes.js';   // [km18, 12 Dec]
import { makeItaliaPack } from './italia.js';   // [italy, 15 Dec]
import { makeFrancePack } from './france.js';   // [france, 15 Dec]
import { makeJapanPack } from './japan.js';   // [japan, 16 Dec]
import { makeAotearoaPack } from './aotearoa.js';   // [new zealand, 16 Dec]
import { makeNorgePack } from './norge.js';   // [norway, 17 Dec]
import { makeMaghrebPack } from './maghreb.js';   // [morocco, 17 Dec]
import { makeCordilleraPack } from './cordillera.js';   // [colombia 2, 17 Dec]
import { makeAustralPack } from './austral.js';   // [patagonia, 18 Dec]
import { makeParklandPack } from './parkland.js';   // [central park, 19 Dec]
import { makeSouthernPack } from './southern.js';   // [australia, 17 Dec]
import { makeKaapPack } from './kaap.js';   // [south africa, 17 Dec]
import { makePacificPack, makeFormosaPack, makeManxPack } from './iconic.js';   // [iconic, 17 Dec]
import { makeIberiaPack } from './iberia.js';   // [toolbox regions, 21 Dec]
import { makeHellasPack } from './hellas.js';   // [toolbox regions, 21 Dec]
import { makePyreneesPack } from './pyrenees.js';   // [toolbox regions, 21 Dec]
import { makeCarpathiaPack } from './carpathia.js';   // [toolbox regions, 21 Dec]
import { makeCanariaPack } from './canaria.js';   // [new regions, 22 Dec]
import { NEW_LAND_PACKS } from './newlands.js';   // [new regions, 22 Dec]
import { makeLowlandPack } from './lowland.js';   // [toolbox regions, 21 Dec]
import { makeAppalachiaPack } from './appalachia.js';   // [toolbox regions, 21 Dec]
import { makeSierraPack } from './sierra.js';   // [toolbox regions, 21 Dec]
import { PACK_META, packId } from './meta.js';

const categories = (id) => Object.fromEntries(PACK_META[id].groundcover.map((n) => [n, 'groundcover']));

export const PACKS = {
  northeast: { make: makeNortheastPack, category: categories('northeast') },
  // near trees get the bark / foliage / moss surface shader (the pack tags each surface in its aTree attribute)
  'northern-rockies': { make: makeNorthernRockiesPack, category: categories('northern-rockies'), decorateNear: decorateTreeMaterial },
  alps: { make: makeAlpsPack, category: categories('alps'), decorateNear: decorateTreeMaterial },
  andes: { make: makeAndesPack, category: categories('andes'), decorateNear: decorateTreeMaterial },
  italia: { make: makeItaliaPack, category: categories('italia'), decorateNear: decorateTreeMaterial },
  france: { make: makeFrancePack, category: categories('france'), decorateNear: decorateTreeMaterial },
  japan: { make: makeJapanPack, category: categories('japan'), decorateNear: decorateTreeMaterial },
  norge: { make: makeNorgePack, category: categories('norge'), decorateNear: decorateTreeMaterial },
  maghreb: { make: makeMaghrebPack, category: categories('maghreb'), decorateNear: decorateTreeMaterial },
  cordillera: { make: makeCordilleraPack, category: categories('cordillera'), decorateNear: decorateTreeMaterial },
  pacific: { make: makePacificPack, category: categories('pacific'), decorateNear: decorateTreeMaterial },
  formosa: { make: makeFormosaPack, category: categories('formosa'), decorateNear: decorateTreeMaterial },
  manx: { make: makeManxPack, category: categories('manx'), decorateNear: decorateTreeMaterial },
  austral: { make: makeAustralPack, category: categories('austral'), decorateNear: decorateTreeMaterial },
  parkland: { make: makeParklandPack, category: categories('parkland'), decorateNear: decorateTreeMaterial },
  southern: { make: makeSouthernPack, category: categories('southern'), decorateNear: decorateTreeMaterial },
  kaap: { make: makeKaapPack, category: categories('kaap'), decorateNear: decorateTreeMaterial },
  aotearoa: { make: makeAotearoaPack, category: categories('aotearoa'), decorateNear: decorateTreeMaterial },
  iberia: { make: makeIberiaPack, category: categories('iberia'), decorateNear: decorateTreeMaterial },
  hellas: { make: makeHellasPack, category: categories('hellas'), decorateNear: decorateTreeMaterial },
  pyrenees: { make: makePyreneesPack, category: categories('pyrenees'), decorateNear: decorateTreeMaterial },
  carpathia: { make: makeCarpathiaPack, category: categories('carpathia'), decorateNear: decorateTreeMaterial },
  sonora: { make: NEW_LAND_PACKS.sonora, category: categories('sonora'), decorateNear: decorateTreeMaterial },
  annam: { make: NEW_LAND_PACKS.annam, category: categories('annam'), decorateNear: decorateTreeMaterial },
  savanna: { make: NEW_LAND_PACKS.savanna, category: categories('savanna'), decorateNear: decorateTreeMaterial },
  grove: { make: NEW_LAND_PACKS.grove, category: categories('grove'), decorateNear: decorateTreeMaterial },
  mata: { make: NEW_LAND_PACKS.mata, category: categories('mata'), decorateNear: decorateTreeMaterial },
  isles: { make: NEW_LAND_PACKS.isles, category: categories('isles'), decorateNear: decorateTreeMaterial },
  canaria: { make: makeCanariaPack, category: categories('canaria'), decorateNear: decorateTreeMaterial },
  lowland: { make: makeLowlandPack, category: categories('lowland'), decorateNear: decorateTreeMaterial },
  appalachia: { make: makeAppalachiaPack, category: categories('appalachia'), decorateNear: decorateTreeMaterial },
  sierra: { make: makeSierraPack, category: categories('sierra'), decorateNear: decorateTreeMaterial },
};

/** The packs a scene asks for, in the order it lists them (old names accepted). */
export function scenePacks(scene) {
  return (scene.packs || scene.kitExtensions || []).map(packId).filter((id) => id && PACKS[id]).map((id) => ({ id, ...PACKS[id] }));
}

export { PACK_META, packId };
