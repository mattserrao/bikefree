// Osnabrück's hero models (route scene osnabrueck, docs/osnabrueck/AGENTS.md): each work package's module, merged.
// heroes.js calls this with its build context; the scene's `heroes` list anchors them ({model, lat, lon, …}).
import { altstadtModels } from './altstadt.js';
import { gatesModels } from './gates.js';
import { endsModels } from './ends.js';
import { eventModels } from './event.js';
<<<<<<< HEAD
import { lakeModels } from './lake.js';   // [osn-v2a]

export function osnabrueckModels(ctx) {
  return { ...altstadtModels(ctx), ...gatesModels(ctx), ...endsModels(ctx), ...eventModels(ctx), ...lakeModels(ctx) };
=======
import { westModels } from './west.js';

export function osnabrueckModels(ctx) {
  return { ...altstadtModels(ctx), ...gatesModels(ctx), ...endsModels(ctx), ...eventModels(ctx), ...westModels(ctx) };
>>>>>>> osn-v2b-west
}
