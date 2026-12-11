// The app's data layer (js/data/contract.js): every segment effort, achievement, ride summary and rider name goes through
// dataStore(). On this device by default (js/data/local-adapter.js); js/data/supabase-adapter.js is ready for a Supabase
// project and is switched on by handing one to setDataStore (docs/supabase.md) — nothing in the app does that yet.
import { createLocalAdapter } from './local-adapter.js';
import { assertContract } from './contract.js';

let current = null;

/** The data store in use (the device's own until setDataStore says otherwise). */
export function dataStore() {
  return (current ||= createLocalAdapter());
}

/** Use another adapter from now on (it must have the whole contract). Returns it. */
export function setDataStore(adapter) {
  current = assertContract(adapter);
  return current;
}

export { DATA_METHODS, assertContract } from './contract.js';
export { createLocalAdapter, memoryStorage, fetchSegments } from './local-adapter.js';
export { createSupabaseAdapter } from './supabase-adapter.js';
