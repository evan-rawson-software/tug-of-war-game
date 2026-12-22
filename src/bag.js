// The inventory: a grid that holds every building copy you own, each in its real shape (Evan, 2026-12-21: "a new
// inventory that is a grid itself", then "Limited space"). Rules only, no DOM. godot/run/bag.gd is a line-by-line port.
// run.bag = { open, bought }: how many of the grid's tiles are open, and how often room was bought. They open in one fixed order, starting from the
// CFG.start corner block and growing out from it. Every pool entry has at = [x, y, r]: the top-left tile of its
// shape turned r quarter turns clockwise. A building only joins the pool when it has a place.
// "layout" below is { pool key: [x, y, r] } for the whole pool, plus "new" for a building being taken.
(function (root) {
  const inNode = typeof module !== 'undefined' && module.exports;
  const D = inNode ? require('./data.js') : root.DATA;
  const NEW = 'new', BASE = {}; D.BUILDINGS.forEach(b => { BASE[b.id] = b; });
  // a w by h grid whose start corner block is open when the run begins. More room is bought at markets (Evan, 2026-12-22: "Buy it
  // at markets"): tiles more for price crowns, priceStep more for every time you bought some, perShop times at each market. The numbers come
  // from the randomness sims (Dec 22: 200 runs a setting; a run ends with about 30 tiles open, 8 buildings and 2 sold for room).
  // Kept out of RUN_CFG because it doesn't shape battles, so the Echoes' rules version doesn't change with it.
  const CFG = { w: 8, h: 6, start: [5, 4], tiles: 6, price: 40, priceStep: 15, perShop: 2 };
  let ORDER = null;

  // the grid's tiles in the order they open: the start block, then ring after ring: down its right side, then along its foot
  function order() {
    if (ORDER) return ORDER;
    const out = [], [sw, sh] = CFG.start;
    for (let y = 0; y < CFG.h; y++) for (let x = 0; x < CFG.w; x++) {
      const ring = Math.max(0, x - sw + 1, y - sh + 1);
      out.push([ring ? ring * 10000 + (x === sw - 1 + ring ? y : 100 + x) : y * 100 + x, x, y]);
    }
    return ORDER = out.sort((a, b) => a[0] - b[0]).map(v => [v[1], v[2]]);
  }
  const total = () => CFG.w * CFG.h, startOpen = () => CFG.start[0] * CFG.start[1];
  const id = (x, y) => x + ',' + y;
  const openTiles = run => new Set(order().slice(0, run.bag.open).map(t => id(t[0], t[1])));
  // opens n more tiles; the number that did open
  function grow(run, n) { const was = run.bag.open; run.bag.open = Math.min(total(), was + n); return run.bag.open - was; }
  // the market's room for sale: how many tiles one buy opens (0 once the whole grid is open) and what it costs now
  const roomLeft = run => Math.min(CFG.tiles, total() - run.bag.open);
  const roomPrice = run => CFG.price + CFG.priceStep * (run.bag.bought || 0);

  // ---- shapes ----
  // the tiles a building covers, [x, y] from (0, 0): its own cell list when it has one, else its whole w by h
  function zero(c) {
    const lx = Math.min(...c.map(t => t[0])), ly = Math.min(...c.map(t => t[1]));
    return c.map(t => [t[0] - lx, t[1] - ly]).sort((a, b) => a[1] - b[1] || a[0] - b[0]);
  }
  function shape(def) {
    const list = def.cells && def.cells.length ? def.cells : def.shape && def.shape.length ? def.shape : null;
    if (list) return zero(list);
    const out = []; for (let y = 0; y < (def.h || 1); y++) for (let x = 0; x < (def.w || 1); x++) out.push([x, y]);
    return out;
  }
  // r quarter turns clockwise
  function turned(cells, r) { let out = cells; for (let i = 0; i < ((r % 4) + 4) % 4; i++) out = zero(out.map(c => [-c[1], c[0]])); return out; }
  // the turns that look different (a square has 1, a line 2)
  function turns(cells) { const seen = [], out = []; for (let r = 0; r < 4; r++) { const k = turned(cells, r).join(';'); if (!seen.includes(k)) { seen.push(k); out.push(r); } } return out; }
  const tilesAt = (def, at) => turned(shape(def), at[2]).map(c => [c[0] + at[0], c[1] + at[1]]);

  // ---- fitting ----
  function taken(run, layout, but) {
    const out = new Map();
    for (const e of run.pool) if (e.key !== but && layout[e.key]) for (const t of tilesAt(BASE[e.id], layout[e.key])) out.set(id(t[0], t[1]), e.key);
    return out;
  }
  function layoutOf(run) { const out = {}; for (const e of run.pool) out[e.key] = e.at || null; return out; }
  const fits = (open, used, tiles) => tiles.every(t => open.has(id(t[0], t[1])) && !used.has(id(t[0], t[1])));
  // the snuggest free place for a shape: the one whose edges touch the most walls and neighbours, first found on a tie
  function snug(open, used, cells) {
    let best = null, bv = -1;
    for (const r of turns(cells)) {
      const sh = turned(cells, r);
      for (let y = 0; y < CFG.h; y++) for (let x = 0; x < CFG.w; x++) {
        const tiles = sh.map(c => [c[0] + x, c[1] + y]); if (!fits(open, used, tiles)) continue;
        const own = new Set(tiles.map(t => id(t[0], t[1]))); let v = 0;
        for (const t of tiles) for (const d of [[0, -1], [1, 0], [0, 1], [-1, 0]]) { const n = id(t[0] + d[0], t[1] + d[1]); if (!own.has(n) && (used.has(n) || !open.has(n))) v++; }
        if (v > bv) { bv = v; best = [x, y, r]; }
      }
    }
    return best;
  }
  // where a new building would go by itself, or null when there is no place for it as the inventory lies now
  const spot = (run, bid) => snug(openTiles(run), taken(run, layoutOf(run)), shape(BASE[bid]));
  // with this building in the place it would go to by itself, would each of `others` still find a place?
  function leavesRoom(run, bid, others) {
    const at = spot(run, bid); if (!at) return false;
    const open = openTiles(run), used = taken(run, layoutOf(run));
    for (const t of tilesAt(BASE[bid], at)) used.set(id(t[0], t[1]), NEW);
    return others.every(o => { const c = shape(BASE[o]); return turns(c).some(r => { const sh = turned(c, r);
      for (let y = 0; y < CFG.h; y++) for (let x = 0; x < CFG.w; x++) if (fits(open, used, sh.map(t => [t[0] + x, t[1] + y]))) return true;
      return false; }); });
  }
  // is this a whole, legal layout of the pool (and of the new building, when one is being taken)?
  function valid(run, layout, newId) {
    if (!layout || typeof layout !== 'object') return false;
    const open = openTiles(run), used = new Set(), all = run.pool.map(e => [e.key, BASE[e.id]]);
    if (newId) all.push([NEW, BASE[newId]]);
    for (const [k, def] of all) {
      const at = layout[k]; if (!Array.isArray(at) || at.length !== 3 || at.some(v => !Number.isInteger(v) || Math.abs(v) > 99)) return false;
      const tiles = tilesAt(def, at); if (!fits(open, used, tiles)) return false;
      for (const t of tiles) used.add(id(t[0], t[1]));
    }
    return true;
  }
  const apply = (run, layout) => { for (const e of run.pool) e.at = layout[e.key].slice(); };
  // the player moved things about (screens send the whole layout once everything has a place)
  function arrange(run, layout) { if (!valid(run, layout)) return false; apply(run, layout); return true; }
  // the place for a building being taken: the player's layout when they sent one, else the snuggest free place.
  // Moves the rest where the layout says and returns the new one's [x, y, r]; null (and nothing moved) when it has none.
  function makePlace(run, bid, layout) {
    if (!layout) return spot(run, bid);
    if (!valid(run, layout, bid)) return null;
    apply(run, layout); return layout[NEW].slice();
  }
  // packs these buildings into an empty grid with n open tiles: [[x, y, r]] in the order given, or null when no try fits.
  // Biggest first, then other orders; for bots and for saves from before the grid.
  function pack(defs, openN, tries) {
    const open = new Set(order().slice(0, openN).map(t => id(t[0], t[1]))), size = defs.map(d => shape(d).length);
    const by = defs.map((d, i) => i).sort((a, b) => size[b] - size[a] || a - b);
    for (let t = 0; t < (tries || 40); t++) {
      const used = new Set(), out = []; let ok = true;
      for (const i of by) {
        const at = snug(open, used, shape(defs[i]));
        if (!at) { ok = false; by.splice(by.indexOf(i), 1); by.unshift(i); break; } // the one that didn't fit goes first next time
        out[i] = at; for (const c of tilesAt(defs[i], at)) used.add(id(c[0], c[1]));
      }
      if (ok) return out;
    }
    return null;
  }
  // a save from before the grid: everything gets a place, with as many tiles open as that takes
  function settle(run) {
    if (!run.bag) run.bag = { open: startOpen() };
    if (valid(run, layoutOf(run))) return;
    const defs = run.pool.map(e => BASE[e.id]);
    for (;;) {
      const at = pack(defs, run.bag.open);
      if (at) { run.pool.forEach((e, i) => { e.at = at[i]; }); return; }
      if (run.bag.open >= total()) break;
      grow(run, 2);
    }
    // more than the whole grid holds: the last ones wait outside it until the player makes room
    const used = new Set();
    for (const e of run.pool) { e.at = snug(openTiles(run), used, shape(BASE[e.id])); if (e.at) for (const c of tilesAt(BASE[e.id], e.at)) used.add(id(c[0], c[1])); }
  }

  const Bag = { NEW, CFG, reset: () => { ORDER = null; }, order, total, startOpen, openTiles, grow, roomLeft, roomPrice, shape, turned, turns, tilesAt, taken, layoutOf, fits, spot, leavesRoom, valid, arrange, makePlace, pack, settle, id };
  if (inNode) module.exports = Bag; else root.Bag = Bag;
})(typeof window !== 'undefined' ? window : globalThis);
