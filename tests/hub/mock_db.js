// Mock of the artifact `db` capability for tests: deep-merge update (arrays replace), set replaces,
// onSnapshot per collection, and a write log on window.__writes.
(() => {
  const store = JSON.parse(JSON.stringify(window.__SEED__ || {}));
  const subs = {};
  window.__writes = [];
  const isObj = v => v && typeof v === 'object' && !Array.isArray(v);
  const merge = (a, b) => { const o = { ...a }; for (const [k, v] of Object.entries(b)) o[k] = isObj(v) && isObj(a?.[k]) ? merge(a[k], v) : v; return o; };
  const snapOf = col => { const docs = Object.entries(store[col] || {}).map(([id, d]) => ({ id, exists: true, data: () => JSON.parse(JSON.stringify(d)) }));
    return { docs, size: docs.length, empty: !docs.length, metadata: { fromCache: false, hasPendingWrites: false }, docChanges: () => [] }; };
  const fire = col => (subs[col] || []).forEach(f => setTimeout(() => f(snapOf(col)), 0));
  const doc = path => { const [col, id] = path.split('/'); if (!id) throw new TypeError('bad path');
    return { id, path,
      get: async () => ({ id, exists: !!store[col]?.[id], data: () => store[col]?.[id] }),
      set: async d => { (store[col] ||= {})[id] = JSON.parse(JSON.stringify(d)); window.__writes.push({ op: 'set', path, d }); fire(col); },
      update: async d => { if (!store[col]?.[id]) { const e = new Error('missing'); e.code = 'invalid_argument'; throw e; }
        store[col][id] = merge(store[col][id], JSON.parse(JSON.stringify(d))); window.__writes.push({ op: 'update', path, d }); fire(col); },
      delete: async () => { delete store[col]?.[id]; window.__writes.push({ op: 'delete', path }); fire(col); } }; };
  const db = { doc, collection: col => ({ path: col, doc: id => doc(col + '/' + id),
    onSnapshot: (next, err) => { (subs[col] ||= []).push(next); setTimeout(() => next(snapOf(col)), 5); return () => {}; } }) };
  window.__store = store;
  window.claude = { use: async name => name === 'db' ? (window.__NO_DB__ ? null : db) : name === 'user' ? (window.__USER__ || null) : ((window.__CAPS__ && window.__CAPS__[name]) || null) };
})();
