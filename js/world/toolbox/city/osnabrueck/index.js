// Osnabrück's hero models (route scene osnabrueck, docs/osnabrueck/AGENTS.md): each work package's module, merged.
// heroes.js calls this with its build context; the scene's `heroes` list anchors them ({model, lat, lon, …}).
import { altstadtModels } from './altstadt.js';
import { gatesModels } from './gates.js';
import { endsModels } from './ends.js';
import { eventModels } from './event.js';
import { lakeModels } from './lake.js';   // [osn-v2a]
import { westModels } from './west.js';   // [osn-v2b]
import { artModels } from './art.js';     // [osn-v2d]
import { townModels } from './town.js';   // [osn-v2c]
import { town2Models } from './town2.js'; // [osn-v2g]
import { dressingModels } from './dressing.js';   // [osn pass 2]
import { schoellerModels } from './schoeller.js';
import { stationModels } from './extras-station.js';
import { gardenModels } from './extras-garden.js';
import { worksModels } from './extras-works.js';   // [osn pass 4]   // [osn-v2f]

export function osnabrueckModels(ctx) {
  return { ...altstadtModels(ctx), ...gatesModels(ctx), ...endsModels(ctx), ...eventModels(ctx), ...lakeModels(ctx), ...westModels(ctx),
    ...artModels(ctx), ...townModels(ctx),
    ...town2Models(ctx),   // [osn-v2g]
    ...dressingModels(ctx),   // [osn pass 2]
    ...schoellerModels(ctx), ...stationModels(ctx), ...gardenModels(ctx), ...worksModels(ctx) };   // [osn-v2f]
}
