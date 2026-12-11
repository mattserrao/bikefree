// The app's data layer (js/data/contract.js): every segment effort, achievement, ride summary and rider name goes through
// dataStore(). On this device by default (js/data/local-adapter.js). With a Supabase project configured
// (js/data/config.js) and a rider signed in (js/data/auth.js), js/app/account-ui.js hands setDataStore a synced store
// (js/data/sync-queue.js: the device's store plus a queue to Supabase); docs/supabase.md.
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

export { DATA_METHODS, assertContract, monthStart } from './contract.js';
export { createLocalAdapter, memoryStorage, fetchSegments } from './local-adapter.js';
export { createSupabaseAdapter } from './supabase-adapter.js';
export { createRideJournal, mergeProgress } from './ride-journal.js';
export { createSyncQueue, createSyncedStore } from './sync-queue.js';
export { createAuth, parseAuthRedirect } from './auth.js';
export { supabaseConfig, saveSupabaseConfig } from './config.js';
