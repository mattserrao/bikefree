// Build a world for an uploaded route from the app: starts the compiler's worker, reports its steps, keeps the result in the browser's store.
import { saveCompiled } from './store.js';

/** buildWorld({ id, name, points | recipe, choices }, onStep) → the built world's short report; rejects with a plain reason (err.keepPlain: the plain world stays). */
export function buildWorld({ id, name, points, recipe, choices, mirrors }, onStep = () => {}) {
  return new Promise((resolve, reject) => {
    const w = new Worker(new URL('./worker.js', import.meta.url), { type: 'module' });
    const end = (fn, v) => { w.terminate(); fn(v); };
    w.onerror = (e) => end(reject, new Error(e.message || 'The build stopped.'));
    w.onmessage = async (ev) => {
      const m = ev.data;
      if (m.step) return onStep(m.step, m.fraction);
      if (m.fail) { const e = new Error(m.fail); e.keepPlain = m.keepPlain; e.report = m.report; return end(reject, e); }
      try { if (id) await saveCompiled(id, m.built); end(resolve, m.built); } catch (e) { end(reject, e); }
    };
    w.postMessage({ input: { name, points, recipe, choices }, mirrors });
  });
}
