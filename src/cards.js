// Tug of War: building cards, their icons and the shop shelf used by the starting shop, rewards, market and deck.
// Loaded before ui.js and run-ui.js. Window global: Cards. The layout and icon set are written up in docs/cards.md,
// so the Godot port can build the same thing. All names here (ability names, icon names) were picked by Claude.
(function (root) {
  const DATA = root.DATA, CFG = DATA.CFG;
  const FCOL = { Humans: '#3F6FB5', Dwarves: '#A8742A', Elves: '#2E8B57', Orcs: '#8A4B2A', Undead: '#6B5B95', Demons: '#A12F3B', Beastkin: '#8A9430', Automata: '#2F8A8F' };
  const ECOL = { Fire: '#F28A3C', Frost: '#9FD8F5', Storm: '#D9C8FF', Earth: '#C9A66B', Shadow: '#B9A4E6', Light: '#F2E3A0' };
  const RCOL = { Bronze: '#c0804a', Silver: '#c9cdd6', Gold: '#e8b84f' };
  const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const r1 = x => Math.round(x * 10) / 10;

  // ---------- short card text ----------
  // One ability line per building, cut down from the full text in data.js (which stays the reference; tests/cards.js
  // checks every number here still appears there). a = ability name, d = what it does.
  const SHORT = {
    h_fire: { a: 'Mark', d: 'Your melee deal +30% to enemies it hits.' },
    h_frost: { a: 'Challenge', d: 'Every 6s a Knight makes up to 3 enemies in reach attack it for 3s.' },
    h_storm: { a: 'Thunder charge', d: 'Its first hit stuns the target for 1s.' },
    h_earth: { a: 'Set spears', d: 'First enemy to reach a Pikeman: ×2 damage, knocked back 1.5m. Hits flyers.' },
    h_shadow: { a: 'Cloak', d: 'Touching spawners\' units can\'t be targeted until they attack.' },
    h_light: { a: 'Consecrate', d: 'Every 8s: your units near a Paladin take 30% less damage for 3s.' },
    d_fire: { a: 'Flame spray', d: 'Short range. Each burst hits up to 3 enemies in front.' },
    d_frost: { a: 'Sunder', d: 'Enemies hit take +25% damage for 3s.' },
    d_storm: { a: 'Arc', d: 'Touching spawners\' attacks arc to 1 more enemy for 25%.' },
    d_earth: { a: 'Quake', d: 'Every hit slows the enemies around the target for 2s.' },
    d_shadow: { a: 'Rune of Weakness', d: 'Enemies hit deal 25% less damage for 3s.' },
    d_light: { a: 'Breach shot', d: 'Long range. Splash (3 enemies). Every 3rd tower shell: ×3. Can\'t hit flyers.' },
    e_fire: { a: 'Burn', d: 'Enemies hit burn for 3s.' },
    e_frost: { a: 'Dive', d: 'Waits for the front lines to meet, then dives on ranged, casters and siege.' },
    e_storm: { a: 'Piercing shot', d: 'Each arrow also hits the enemy behind for 60%.' },
    e_earth: { a: 'Regrowth', d: 'Touching spawners\' units heal 2% of their health a second.' },
    e_shadow: { a: 'Finisher', d: 'Double damage to enemies below 30% health.' },
    e_light: { a: 'Moonrise', d: 'The strongest touching spawner triggers twice a round.' },
    o_fire: { a: 'Flings goblins', d: 'Splash (3 enemies). Every 2nd shot drops a goblin. Can\'t hit flyers.' },
    o_frost: { a: 'Howl', d: 'Every 6s: wolves nearby deal +30% damage for 3s.' },
    o_storm: { a: 'Harpoon', d: 'Flyers. Every 3rd javelin at a flyer deals ×3 damage.' },
    o_earth: { a: 'Bloodlust', d: '+15% damage per kill (max +150%).' },
    o_shadow: { a: 'Snipe', d: 'Shoots ranged units, casters and siege first.' },
    o_light: { a: 'Bristle', d: 'Every 5s spikes rise for 2s: melee attackers take 60% back.' },
    u_fire: { a: 'Cinderburst', d: 'Explodes when it dies, hitting up to 3 enemies.' },
    u_frost: { a: 'Undying', d: 'Touching spawners\' units rise once as a Skeleton.' },
    u_storm: { a: 'Life drain', d: 'Heals 30% of the damage it deals.' },
    u_earth: { a: 'Grave shot', d: 'Splash (3 enemies). Its kills rise as your Skeletons. Can\'t hit flyers.' },
    u_shadow: { a: 'Soul harvest', d: 'Each Wraith kill makes later Wraiths 2% stronger.' },
    u_light: { a: 'Mend', d: 'Each attack heals the most wounded ally nearby.' },
    de_fire: { a: 'Pact', d: 'Touching spawners\' units deal +35% damage but have 20% less health.' },
    de_frost: { a: 'Ice spikes', d: 'Every hit slows the target by 30%.' },
    de_storm: { a: 'Tempest', d: 'Splash (3 enemies). Each attack is 10% stronger than the last.' },
    de_earth: { a: 'Tower dive', d: 'Waits until your front line reaches the enemy tower, then flies straight at it.' },
    de_shadow: { a: 'Hex', d: 'Enemies hit deal 10% less damage for 3s.' },
    de_light: { a: 'Lance charge', d: 'Its first attack deals +50% damage.' },
    b_fire: { a: 'Ember trail', d: 'Near enemies it leaves burning ground behind it.' },
    b_frost: { a: 'Trample', d: 'Walks through enemies under a third of its health, slowing them for 2s.' },
    b_storm: { a: 'Mob', d: '+10% damage for each other Stormcrow on the same target.' },
    b_earth: { a: 'Tunnel', d: 'Digs under the enemy front line once and comes up behind it.' },
    b_shadow: { a: 'Pounce', d: 'Its first hit on each enemy deals double damage.' },
    b_light: { a: 'Pride', d: 'Touching spawners\' units: +4% health and damage per different spawner.' },
    a_fire: { a: 'Meltdown', d: 'Below 30% health it deals double damage but burns itself.' },
    a_frost: { a: 'Lock on', d: 'Each shot in a row at the same enemy: +10% damage (max +100%).' },
    a_storm: { a: 'Relay', d: 'Hits jump to 1 more enemy per other drone nearby (max 3) for 50%.' },
    a_earth: { a: 'Reassemble', d: 'When two fall close together, one rises again.' },
    a_shadow: { a: 'Lure', d: 'Ranged enemies must shoot a Decoy in reach first.' },
    a_light: { a: 'Charged shells', d: 'Each touching spawner\'s first unit a round gets a 40% health shield.' },
  };
  const baseId = def => def.base || def.id;
  // a building added later without a short entry falls back to its full text
  const short = def => SHORT[baseId(def)] || { a: '', d: def.text || '' };

  // ---------- icons ----------
  // Every icon is a 24×24 stroked glyph on a round badge, with a tooltip. Faction badges are filled in the faction's
  // colour; element badges are dark with the glyph in the element's colour; aura, damage type and armor badges are brass.
  const GLY = { // the same glyphs the 3D banners use (screens3d.js)
    Humans: 'M12 3v18M6 9h12M8 20h8', Dwarves: 'M5 5h11v5H5zM10.5 10v11', Elves: 'M12 3C5 9 6 16 12 21C18 16 19 9 12 3M12 7v13', Orcs: 'M7 4c-3 6-1 12 4 15M17 4c3 6 1 12-4 15',
    Undead: 'M6 11a6 6 0 1 1 12 0v4H6zM9 15v4M12 15v4M15 15v4M9.5 10h.1M14.5 10h.1', Demons: 'M5 3c0 6 3 8 7 8s7-2 7-8M7 21l5-8 5 8',
    Beastkin: 'M12 12.5c3 0 4.8 2.6 4.8 4.8S15 20 12 20s-4.8-.5-4.8-2.7S9 12.5 12 12.5M5 9.5V11M9.3 5v1.8M14.7 5v1.8M19 9.5V11', Automata: 'M8 4h8l4.5 8L16 20H8L3.5 12zM12 9a3 3 0 1 1 0 6a3 3 0 1 1 0-6', // a paw and a hex nut
    Fire: 'M12 3c4 5 6 8 6 11a6 6 0 0 1-12 0c0-3 2-4 3-6c1 2 1 3 3 4c0-3-1-6 0-9', Frost: 'M12 3v18M4 7.5l16 9M4 16.5l16-9', Storm: 'M14 2L6 13h6l-2 9 8-12h-6z',
    Earth: 'M3 20L10 8l4 6 2-3 5 9z', Shadow: 'M15 3a9 9 0 1 0 6 13A7 7 0 0 1 15 3', Light: 'M12 8a4 4 0 1 1 0 8a4 4 0 1 1 0-8M12 2v3M12 19v3M2 12h3M19 12h3M5 5l2 2M17 17l2 2M5 19l2-2M17 7l2-2',
    // the one building kind with a mark (spawners show their unit instead: Evan, 2026-12-22, no icons for spawners or unit types)
    aura: 'M12 9a3 3 0 1 1 0 6a3 3 0 1 1 0-6M12 3v2M12 19v2M3 12h2M19 12h2M5.6 5.6l1.4 1.4M17 17l1.4 1.4M5.6 18.4L7 17M17 7l1.4-1.4',
    // damage types and armor
    Slashing: 'M5 19L19 5M15 5h4v4', Piercing: 'M4 20L20 4M20 4h-6M20 4v6M7 17l-3-1M7 17l1 3', Magic: 'M12 3l2 6 6 .5-4.6 3.8L17 20l-5-3.4L7 20l1.6-6.7L4 9.5 10 9z', Siege: 'M12 4a6 6 0 1 1 0 12a6 6 0 1 1 0-12M4 21h16',
    Unarmored: 'M12 3l7 3v6c0 4-3 7-7 9-4-2-7-5-7-9V6z', LightArmor: 'M12 3l7 3v6c0 4-3 7-7 9-4-2-7-5-7-9V6zM8 10h8', Medium: 'M12 3l7 3v6c0 4-3 7-7 9-4-2-7-5-7-9V6zM8 9h8M8 13h8', Heavy: 'M12 3l7 3v6c0 4-3 7-7 9-4-2-7-5-7-9V6zM8 8h8M8 12h8M9 16h6',
    // market wares
    relic: 'M12 2L20 9 12 22 4 9z M4 9h16M12 2L9 9l3 13 3-13z', walls: 'M3 21V8h4v3h3V8h4v3h3V8h4v13z', arrows: 'M4 20L20 4M20 4h-6M20 4v6M4 14l3 3M8 18l-2 2', room: 'M4 4h7v7H4zM13 4h7v7h-7zM4 13h7v7H4zM13 13h7v7h-7z',
  };
  const KIND = { spawner: 'Spawner', aura: 'Aura' };
  const KIND_TIP = { aura: 'Aura: boosts the spawners it touches' };
  // the four stats have their own small pictures (Evan, 2026-12-22): a filled red heart, a plain sword, an archery target, a gust of wind
  const pic = inner => `<svg viewBox="0 0 24 24" aria-hidden="true">${inner}</svg>`;
  const STAT = {
    hp: pic('<path d="M12 21C5 15.8 2 12.2 2 8.2A5.2 5.2 0 0 1 12 6a5.2 5.2 0 0 1 10 2.2c0 4-3 7.6-10 12.8z" fill="#d3352b" stroke="#6e1410" stroke-width="1.4" stroke-linejoin="round"/>'),
    dmg: pic('<path d="M21.5 2.5l-1 4.8L10.6 17.2 6.8 13.4 16.7 3.5z" fill="currentColor"/><path d="M4.6 12.4l7 7M7.4 16.6l-4 4" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round"/>'),
    range: pic('<circle cx="12" cy="12" r="10" fill="#d3352b" stroke="#6e1410" stroke-width="1.2"/><circle cx="12" cy="12" r="7" fill="#fff6e2"/><circle cx="12" cy="12" r="4.4" fill="#d3352b"/><circle cx="12" cy="12" r="1.7" fill="#fff6e2"/>'),
    speed: pic('<path d="M2 9h10.5a3 3 0 1 0-2.6-4.5M2 13h16a3 3 0 1 1-2.6 4.5M2 17h7.5a2.4 2.4 0 1 1-2 3.6" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/>'),
  };
  const TT = DATA.TYPE_TABLE, ARM = ['Unarmored', 'Light', 'Medium', 'Heavy'], DMG = ['Slashing', 'Piercing', 'Magic', 'Siege'];
  const dmgTip = dt => { const s = ARM.find(a => TT[dt][a] > 1), w = ARM.find(a => TT[dt][a] < 1); return dt + ' damage' + (s ? ': strong vs ' + s : '') + (w ? (s ? ', ' : ': ') + 'weak vs ' + w : '') + (dt === 'Siege' ? ', +' + Math.round((CFG.structSiege - 1) * 100) + '% vs towers' : ''); };
  const armTip = at => { const w = DMG.find(d => TT[d][at] > 1), r = DMG.find(d => TT[d][at] < 1); return at + ' armor' + (w ? ': weak to ' + w : '') + (r ? (w ? ', ' : ': ') + 'resists ' + r : ''); };

  // ---------- the footprint: which tiles a building takes, as [x, y] pairs from its top left corner ----------
  // A building with its own shape says so in data.js, as cells or shape: [[x, y], ...], [{ x, y }, ...], ['x,y', ...] or rows
  // of text (['XX', 'X.']: any mark but a dot, a dash, a 0 or a space is a tile). Without one it fills its w by h rectangle.
  function cellsOf(def, turned) { // turned: quarter turns clockwise, 0-3 (true: one)
    const raw = def.cells || def.shape; let c = [];
    if (Array.isArray(raw)) raw.forEach((r, y) => {
      if (Array.isArray(r)) c.push([+r[0], +r[1]]);
      else if (r && typeof r === 'object') c.push([+r.x, +r.y]);
      else if (/^\s*-?\d+\s*,\s*-?\d+\s*$/.test(r)) c.push(String(r).split(',').map(Number));
      else [...String(r)].forEach((ch, x) => { if (!/[.\-_0 ]/.test(ch)) c.push([x, y]); });
    });
    c = c.filter(p => Number.isFinite(p[0]) && Number.isFinite(p[1]));
    if (!c.length) for (let y = 0; y < (def.h || 1); y++) for (let x = 0; x < (def.w || 1); x++) c.push([x, y]);
    for (let i = (+turned || 0) & 3; i > 0; i--) c = c.map(([x, y]) => [-y, x]);
    const x0 = Math.min(...c.map(p => p[0])), y0 = Math.min(...c.map(p => p[1]));
    return c.map(([x, y]) => [x - x0, y - y0]);
  }

  const svg = (d, col, w) => `<svg viewBox="0 0 24 24" aria-hidden="true"><path d="${d}" fill="none" stroke="${col}" stroke-width="${w || 2.2}" stroke-linecap="round" stroke-linejoin="round"/></svg>`;
  // one icon badge: cls picks the badge style (f = faction, e = element, k = brass), tip is its tooltip and label
  function badge(cls, glyph, col, tip, bg) {
    return `<span class="ci ${cls}" data-tip="${esc(tip)}" role="img" aria-label="${esc(tip)}"${bg ? ` style="--cb:${bg}"` : ''}>${svg(GLY[glyph] || '', col)}</span>`;
  }
  const icon = {
    faction: f => badge('f', f, '#fff', f + ' faction', FCOL[f]),
    element: e => badge('e', e, ECOL[e] || '#fff', e + ' element'),
    kind: k => KIND_TIP[k] ? badge('k', k, '#3a2508', KIND_TIP[k]) : '',
    dmg: dt => badge('k', dt, '#3a2508', dmgTip(dt)),
    armor: at => badge('k', at === 'Light' ? 'LightArmor' : at, '#3a2508', armTip(at)),
    rarity: r => `<span class="ci gem" data-tip="${esc(r)} rarity" role="img" aria-label="${esc(r)} rarity" style="--cb:${RCOL[r] || RCOL.Bronze}"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3l8 7-8 11-8-11z" fill="currentColor" stroke="#2a1806" stroke-width="1.5" stroke-linejoin="round"/><path d="M4 10h16M12 3l-3 7 3 11 3-11z" fill="none" stroke="#fff8" stroke-width="1"/></svg></span>`,
    // the footprint, drawn: the tiles it takes with one outline around them; turned: quarter turns from the way the card shows it
    foot: (def, turned) => {
      const list = cellsOf(def, turned), has = new Set(list.map(c => c[0] + ',' + c[1])), T = 10;
      const W = (Math.max(...list.map(c => c[0])) + 1) * T, H = (Math.max(...list.map(c => c[1])) + 1) * T;
      let tiles = '', edge = '';
      for (const [x, y] of list) {
        const X = x * T, Y = y * T; tiles += `M${X} ${Y}h${T}v${T}h-${T}z`;
        if (!has.has(x + ',' + (y - 1))) edge += `M${X} ${Y}h${T}`;
        if (!has.has(x + ',' + (y + 1))) edge += `M${X} ${Y + T}h${T}`;
        if (!has.has((x - 1) + ',' + y)) edge += `M${X} ${Y}v${T}`;
        if (!has.has((x + 1) + ',' + y)) edge += `M${X + T} ${Y}v${T}`;
      }
      const tip = `Takes ${list.length} ${list.length === 1 ? 'tile' : 'tiles'}`;
      return `<span class="ci ft" data-tip="${tip}" role="img" aria-label="${tip}, ${W / T} wide and ${H / T} deep"><svg viewBox="-2 -2 ${W + 4} ${H + 4}" aria-hidden="true" style="width:${Math.round((W + 4) * .8)}px;height:${Math.round((H + 4) * .8)}px">` +
        `<path d="${tiles}" fill="currentColor" fill-opacity=".18" stroke="currentColor" stroke-opacity=".45" stroke-width="1"/><path d="${edge}" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="square"/></svg></span>`;
    },
    stat: (glyph, text, tip) => `<span class="cs" data-tip="${esc(tip)}" role="img" aria-label="${esc(tip)}: ${esc(String(text).replace(/<[^>]*>/g, ''))}">${STAT[glyph] || svg(GLY[glyph], 'currentColor', 2)}${text}</span>`,
  };
  // the badge row every card shows: faction, element, aura (spawners have no mark: their unit is named below), rarity
  const badges = (def, o = {}) => icon.faction(def.faction) + icon.element(def.element) + icon.kind(def.kind) +
    (o.noRarity ? '' : icon.rarity(def.rarity)) + (o.foot ? icon.foot(def) : '');

  // ---------- previews: what the building looks like ----------
  // The 3D model (screens3d.js) rendered once to a picture; until it's ready, or on a device without 3D, a flat
  // drawing of the same shape stands in, so the shape always shows.
  function flatPreview(def) {
    // isometric: the building's tiles in stone with low walls in the faction colour, and on the tile nearest the middle a taller
    // block with a roof (a spawner) or an open top (an aura) under an element crystal
    const T = 16, cells = cellsOf(def).sort((a, b) => a[0] + a[1] - b[0] - b[1]), has = new Set(cells.map(String)), at = (x, y) => has.has(x + ',' + y);
    const mx = Math.max(...cells.map(c => c[0])) / 2, my = Math.max(...cells.map(c => c[1])) / 2, far = c => Math.hypot(c[0] - mx, c[1] - my), main = cells.slice().sort((a, b) => far(a) - far(b))[0];
    let x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9, s = '';
    const pt = (x, y, z) => { const p = [(x - y) * T * .87, (x + y) * T * .5 - z]; x0 = Math.min(x0, p[0]); x1 = Math.max(x1, p[0]); y0 = Math.min(y0, p[1]); y1 = Math.max(y1, p[1]); return p.map(n => n.toFixed(1)).join(','); };
    const poly = (a, fill, o = '') => { s += `<polygon points="${a.map(p => pt(...p)).join(' ')}" fill="${fill}" stroke="#2a1d14" stroke-width="1" stroke-linejoin="round"${o}/>`; };
    const fc = FCOL[def.faction] || '#888', ec = ECOL[def.element] || '#fff', spawner = def.kind === 'spawner', top = spawner ? 17 : 11, m = .12;
    for (const [x, y] of cells) poly([[x, y, 0], [x + 1, y, 0], [x + 1, y + 1, 0], [x, y + 1, 0]], '#8f8372');
    for (const c of cells) {
      const [x, y] = c, big = c === main, h = big ? top : 5, X0 = x + (at(x - 1, y) ? 0 : m), X1 = x + 1 - (at(x + 1, y) ? 0 : m), Y0 = y + (at(x, y - 1) ? 0 : m), Y1 = y + 1 - (at(x, y + 1) ? 0 : m), rh = h + 11, my2 = (Y0 + Y1) / 2;
      if (big || !at(x + 1, y)) poly([[X1, Y0, 0], [X1, Y1, 0], [X1, Y1, h], [X1, Y0, h]], fc);
      if (big || !at(x, y + 1)) poly([[X0, Y1, 0], [X1, Y1, 0], [X1, Y1, h], [X0, Y1, h]], fc, ' style="filter:brightness(.75)"');
      if (!big || !spawner) { poly([[X0, Y0, h], [X1, Y0, h], [X1, Y1, h], [X0, Y1, h]], '#cfc3a8'); continue; }
      poly([[X0, Y0, h], [X1, Y0, h], [X1, my2, rh], [X0, my2, rh]], '#5a3a26'); poly([[X0, Y1, h], [X1, Y1, h], [X1, my2, rh], [X0, my2, rh]], '#7a4c30'); poly([[X1, Y0, h], [X1, Y1, h], [X1, my2, rh]], fc, ' style="filter:brightness(.9)"');
    }
    const r = spawner ? 4 : 7, [cx, cy] = pt(main[0] + .5, main[1] + .5, top + (spawner ? 15 : 8)).split(',').map(Number); y0 = Math.min(y0, cy - r * 1.6);
    s += `<polygon points="${cx},${cy - r * 1.6} ${cx + r},${cy} ${cx},${cy + r * 1.2} ${cx - r},${cy}" fill="${ec}" stroke="#2a1d14" stroke-width="1"/>`;
    // long shapes fill the frame; small ones are drawn up to about twice as large
    const k = Math.min(1.9, 108 / (x1 - x0 + 4), 92 / (y1 - y0 + 4));
    return `<svg class="flat" viewBox="0 0 120 100" aria-hidden="true"><g transform="translate(60 50) scale(${k.toFixed(2)}) translate(${(-(x0 + x1) / 2).toFixed(1)} ${(-(y0 + y1) / 2).toFixed(1)})">${s}</g></svg>`;
  }
  // pictures made from the 3D models, by model (the building, and the faction and element an event may have given it)
  const shots = new Map(), waiting = [], models = new Map();
  const modelKey = def => [def.base || def.id, def.faction, def.element].join('|');
  function preview(def, cls, own) { // own: one of your copies or one on offer, which shows its roll
    const k = modelKey(def), url = shots.get(k);
    if (!models.has(k)) models.set(k, def);
    const r = own ? rankOf(def) : -1;
    const box = `<span class="pv${cls ? ' ' + cls : ''}${r < 0 ? '' : ' rk rk' + r}" data-model="${esc(k)}" data-def="${esc(def.id)}">` + (url ? `<img alt="" src="${url}">` : flatPreview(def)) + (r < 0 ? '' : pips(r)) + '</span>';
    if (!url) { waiting.push(k); queueShots(); }
    return box;
  }
  let shooting = false;
  // make the pictures one at a time between frames, once the 3D module has loaded; then swap them into the page
  function queueShots() {
    const S = root.Screens3D; if (shooting || !S || !S.shot || S.failed || !waiting.length) return;
    shooting = true;
    const next = () => {
      const k = waiting.shift();
      if (k == null) { shooting = false; return; }
      if (!shots.has(k)) {
        const def = models.get(k);
        if (def && document.querySelector(`.pv[data-model="${CSS.escape(k)}"]`)) { const url = S.shot(def); if (url) { shots.set(k, url); fill(k, url); } }
      }
      (root.requestAnimationFrame || setTimeout)(next);
    };
    next();
  }
  function fill(k, url) { document.querySelectorAll(`.pv[data-model="${CSS.escape(k)}"]`).forEach(el => { const f = el.querySelector('svg.flat'); if (f) f.outerHTML = `<img alt="" src="${url}">`; }); }
  // building-models: a building's model has just loaded, so its picture can be made (screens3d.js)
  for (const ev of ['screens3d-ready', 'building-models']) root.addEventListener && root.addEventListener(ev, () => {
    // queue every preview already on the page
    document.querySelectorAll('.pv[data-model]').forEach(el => { if (!el.querySelector('img')) waiting.push(el.dataset.model); });
    queueShots();
  });

  // ---------- the roll mark (Evan, 2026-12-22: "a rarity indicator that tells you at a glance how close to the maximum rolls") ----------
  // One of your copies, or one on offer, shows how good its roll is: a frame in the roll's colour around its picture (class rk),
  // and pips, one lit for the worst roll up to all seven for the best, so the colour is never the only sign. Colours are in index.html
  // (--rk); ranks and names are RUN_CFG.rollRanks. Enemy buildings don't roll, so they show none.
  const rankOf = def => root.Run && Run.RUN_CFG.rollMax > 0 ? Run.rollRank(def.roll) : -1;
  const pips = (r, inline) => { const R = Run.RUN_CFG.rollRanks; return `<span class="rp${inline ? ' rk rk' + r : ''}" data-tip="${esc(R[r].name)} roll" role="img" aria-label="${esc(R[r].name)} roll">${R.map((x, i) => `<i${i <= r ? ' class="on"' : ''}></i>`).join('')}</span>`; };
  // the mark by itself, for rows without a picture
  const rollMark = def => { const r = rankOf(def); return r < 0 ? '' : pips(r, true); };
  // ---------- card text ----------
  const pct = x => Math.round(x * 100) + '%';
  function abilityHtml(def) { const s = short(def); return (s.a ? `<b>${esc(s.a)}:</b> ` : '') + esc(s.d); }
  // the unit a spawner sends, by name: "2× Pikeman"
  const unitName = u => `<b class="un">${u.n > 1 ? u.n + '× ' : ''}${esc(u.name)}</b>${u.kind === 'flying' ? '<span class="uf">flying</span>' : ''}`; // flying is said in words: it decides who can hit it
  // a spawner's unit: its name, damage type and armor, then health, damage, range and speed
  // roll: that copy's [health %, damage %]; each number takes the colour of its own roll
  function unitHtml(u, roll) {
    const by = (i, t) => roll && root.Run ? `<span class="rn${Run.statRank(roll[i])}">${t}</span>` : t;
    return `<div class="cu">${unitName(u)}${icon.dmg(u.dt)}${icon.armor(u.at)}</div>` +
      `<div class="cst">${icon.stat('hp', by(0, Math.round(u.hp)), 'Health')}${icon.stat('dmg', by(1, r1(u.dmg)) + '<small>/' + u.ivl + 's</small>', 'Damage per attack, every ' + u.ivl + ' seconds')}${icon.stat('range', u.rng, 'Range')}${icon.stat('speed', r1(u.spd), 'Speed')}</div>`;
  }
  // ---------- upgrade paths (Evan, 2026-12-19): at level 4 in battle you pick path A or B ----------
  // one path in its box: its letter, name and what it does; grows: whether later levels strengthen it
  function pathBox(def, p, on) {
    const x = def.paths && def.paths[p]; if (!x) return '';
    return `<div class="path${on ? ' on' : ''}"><div class="pn"><span class="pl">${p}</span><b>${esc(x.name)}</b></div>${esc(x.text)}${x.grow ? ` <span class="mute">Grows ${x.growTo ? 'until level ' + x.growTo : 'each level'}.</span>` : ''}</div>`;
  }
  // both paths side by side with "or" between them, so it's clear only one can be picked; or the one picked (picked: 'A' or 'B')
  function pathsHtml(def, picked) {
    if (!def.paths) return '';
    if (picked) return `<div class="paths">${pathBox(def, picked, true)}</div>`;
    return `<div class="paths"><div class="ph">Pick one at level ${CFG.pathLevel}</div><div class="pair">${pathBox(def, 'A')}<span class="or">or</span>${pathBox(def, 'B')}</div></div>`;
  }
  // the damage an aura adds at a level, coloured by its roll
  const auraDmg = (def, L) => `<span class="rn${def.roll && root.Run ? Math.min(5, Run.rollRank(def.roll)) : 2}">+${pct((CFG.supportDmg + CFG.supportStep * (L - 1)) * (def.supRoll || 1))}</span>`;
  // the full stat sheet: what the tile shows on hover and in the inspector
  function sheet(def, o = {}) {
    let h = `<div class="ih">${preview(def, 'big', o.own)}<div class="ihT"><b class="nm">${esc(def.name)}</b>${o.title || ''}<div class="cb">${badges(def, { foot: true })}</div></div></div>`;
    if (def.unit) h += unitHtml(o.spec || def.unit, def.roll); // the unit comes before what it does
    h += `<div class="ab">${abilityHtml(def)}</div>`;
    if (def.kind === 'aura') h += `<div class="stat">Touching spawners also deal ${auraDmg(def, 1)} damage (+${pct(CFG.supportStep * (def.supRoll || 1))} per level).</div>`;
    h += pathsHtml(def, o.path);
    if (o.extra) h += o.extra;
    return h;
  }
  // the compact card for lists that keep a card per building (upgrades, events): picture, name, badges, unit and ability
  function compact(def, o = {}) {
    return `<div class="cc">${preview(def, '', o.own)}<div class="ccT"><span class="nm">${esc(def.name)}</span>${o.title || ''}<div class="cb">${badges(def)}</div></div></div>` +
      `<div class="ab">${def.unit ? unitName(def.unit) + ' · ' : ''}${abilityHtml(def)}</div>`;
  }

  // ---------- the shelf: tiles in a grid, with an inspector under the chosen tile's row ----------
  // items: [{ def | icon+name (relics, tower), price, badge (small text on the tile), cls, quick (button on the tile),
  //   own (its roll shows), detail(): html for the inspector, actions(): [buttons for the inspector] }]
  // o: { sel (index or -1), onSel(i), label (accessible name), tut (data-tut on the grid), hostCls }
  const wide = () => root.matchMedia && root.matchMedia('(hover:hover) and (pointer:fine)').matches;
  function shelf(items, o = {}) {
    const grid = document.createElement('div'); grid.className = 'offer wares' + (o.hostCls ? ' ' + o.hostCls : '');
    grid.setAttribute('role', 'list'); if (o.label) grid.setAttribute('aria-label', o.label); if (o.tut) grid.dataset.tut = o.tut;
    const insp = document.createElement('div'); insp.className = 'insp'; insp.setAttribute('aria-live', 'polite');
    let sel = o.sel == null ? (items.length ? 0 : -1) : o.sel;
    const tiles = items.map((it, i) => {
      const t = document.createElement('div');
      t.className = 'card ware' + (it.def ? ' r-' + it.def.rarity : '') + (it.cls ? ' ' + it.cls : ''); t.setAttribute('role', 'listitem'); t.dataset.i = i;
      const name = it.def ? it.def.name : it.name;
      const b = document.createElement('button'); b.className = 'wt'; b.type = 'button';
      b.setAttribute('aria-label', name + (it.def ? ', ' + it.def.faction + ' ' + it.def.element + ' ' + (KIND[it.def.kind] || '') + (it.own && rankOf(it.def) >= 0 ? ', ' + Run.RUN_CFG.rollRanks[rankOf(it.def)].name + ' roll' : '') : '') + '. Show details');
      b.innerHTML = (it.def ? preview(it.def, '', it.own) : `<span class="pv">${it.icon || ''}</span>`) + `<span class="wn${name.split(' ').some(x => x.length > 10) ? ' long' : ''}">${esc(name)}</span>`;
      b.onclick = () => select(i, true);
      t.appendChild(b);
      if (it.def) t.insertAdjacentHTML('beforeend', `<div class="cb">${badges(it.def, { noRarity: true })}</div>`);
      const foot = document.createElement('div'); foot.className = 'wf';
      if (it.price != null) foot.insertAdjacentHTML('beforeend', `<span class="wp${it.poor ? ' poor' : ''}"><span class="coin crown" aria-hidden="true"></span>${it.price}</span>`);
      if (it.badge) foot.insertAdjacentHTML('beforeend', it.badge);
      if (it.quick) foot.appendChild(it.quick);
      if (foot.childNodes.length) t.appendChild(foot);
      // hover (mouse) shows the stat sheet beside the tile; leaving hides it
      t.addEventListener('pointerenter', e => { if (e.pointerType === 'mouse' && wide() && i !== sel) hover(t, it); });
      t.addEventListener('pointerleave', e => { if (e.pointerType === 'mouse') unhover(); });
      grid.appendChild(t); return t;
    });
    function place() {
      // the inspector goes after the last tile in the chosen tile's row, spanning the whole row
      if (sel < 0 || !tiles[sel]) { insp.remove(); return; }
      const cols = Math.max(1, (getComputedStyle(grid).gridTemplateColumns || '').split(' ').filter(Boolean).length || 1);
      const end = Math.min(tiles.length - 1, Math.floor(sel / cols) * cols + cols - 1);
      tiles[end].after(insp);
    }
    function draw() {
      tiles.forEach((t, i) => { t.classList.toggle('on', i === sel); t.querySelector('.wt').setAttribute('aria-pressed', String(i === sel)); });
      if (sel < 0) { insp.remove(); return; }
      const it = items[sel]; insp.innerHTML = '';
      insp.insertAdjacentHTML('beforeend', it.detail ? it.detail() : (it.def ? sheet(it.def, { own: it.own }) : ''));
      const acts = it.actions ? it.actions() : [];
      if (acts.length) { const a = document.createElement('div'); a.className = 'ia'; acts.forEach(x => a.appendChild(x)); insp.appendChild(a); }
      place();
    }
    function select(i, user) {
      sel = i; unhover(); draw();
      if (o.onSel) o.onSel(i);
      if (user && insp.isConnected && insp.scrollIntoView) { const r = insp.getBoundingClientRect(); if (r.bottom > (root.innerHeight || 800) - 80 || r.top < 60) insp.scrollIntoView({ behavior: 'smooth', block: 'nearest' }); }
    }
    draw();
    // re-place on resize (the column count changes)
    if (root.addEventListener) { const onR = () => { if (!grid.isConnected) { root.removeEventListener('resize', onR); return; } place(); }; root.addEventListener('resize', onR); }
    grid.select = i => select(i, true);
    grid.tiles = tiles;
    // run after the grid is in the page, so the column count is known
    grid.settle = () => place();
    return grid;
  }
  // the hover card (mouse only): the same stat sheet, floating beside the tile
  let hov = null;
  function hover(t, it) {
    if (!hov) { hov = document.createElement('div'); hov.id = 'cHover'; hov.className = 'insp float'; hov.setAttribute('aria-hidden', 'true'); document.body.appendChild(hov); }
    hov.innerHTML = it.detail ? it.detail() : (it.def ? sheet(it.def, { own: it.own }) : ''); hov.hidden = false;
    const r = t.getBoundingClientRect(), W = Math.min(340, innerWidth - 16), right = r.right + 8 + W < innerWidth;
    hov.style.width = W + 'px';
    hov.style.left = Math.max(8, right ? r.right + 8 : r.left - 8 - W) + 'px';
    const hh = hov.offsetHeight; hov.style.top = Math.max(8, Math.min(innerHeight - hh - 8, r.top)) + 'px';
  }
  function unhover() { if (hov) hov.hidden = true; }

  // ---------- tooltips ----------
  // Mouse: shows on hover. Touch: a tap on an icon shows it for a few seconds. Keyboard and controller: icons that are
  // buttons (the relics) show it on focus; screen readers get the same words from each icon's label.
  let tip = null, tipT = 0;
  // stay: true while the mouse or the keyboard is on it; otherwise (a tap) it goes after a while, longer for a longer text
  function showTip(el, stay) {
    const text = el.getAttribute('data-tip'); if (!text) return;
    if (!tip) { tip = document.createElement('div'); tip.id = 'cTip'; tip.setAttribute('role', 'tooltip'); document.body.appendChild(tip); }
    const c = text.indexOf(': '), lead = el.hasAttribute('data-tip-name') && c > 0 ? text.slice(0, c) : '';
    tip.innerHTML = lead ? `<b>${esc(lead)}</b><br>${esc(text.slice(c + 2).replace(/^./, ch => ch.toUpperCase()))}` : esc(text); tip.hidden = false;
    const r = el.getBoundingClientRect(), w = tip.offsetWidth, h = tip.offsetHeight;
    tip.style.left = Math.max(6, Math.min(innerWidth - w - 6, r.left + r.width / 2 - w / 2)) + 'px';
    tip.style.top = (r.top - h - 6 < 4 ? r.bottom + 6 : r.top - h - 6) + 'px';
    clearTimeout(tipT);
    if (!stay) tipT = setTimeout(hideTip, Math.max(2600, text.length * 70));
    else { const watch = () => { if (el.isConnected && (el.matches(':hover') || el === document.activeElement)) tipT = setTimeout(watch, 1000); else hideTip(); }; tipT = setTimeout(watch, 1000); } // the screen may redraw under it
  }
  function hideTip() { if (tip) tip.hidden = true; }
  if (root.document) {
    document.addEventListener('pointerover', e => { if (e.pointerType !== 'mouse') return; const el = e.target.closest && e.target.closest('[data-tip]'); if (el) showTip(el, true); });
    document.addEventListener('pointerout', e => { if (e.pointerType !== 'mouse') return; const el = e.target.closest && e.target.closest('[data-tip]'); if (el && !el.contains(e.relatedTarget)) hideTip(); });
    document.addEventListener('click', e => { const el = e.target.closest && e.target.closest('[data-tip]'); if (el && (el.tagName === 'BUTTON' || !el.closest('button'))) showTip(el); else if (!el) hideTip(); }, true);
    document.addEventListener('focusin', e => { if (e.target.matches && e.target.matches('button[data-tip]')) showTip(e.target, true); });
    document.addEventListener('focusout', e => { if (e.target.matches && e.target.matches('button[data-tip]')) hideTip(); });
    addEventListener('scroll', hideTip, { passive: true });
  }

  root.Cards = { SHORT, short, icon, badges, preview, rollMark, auraDmg, flatPreview, sheet, compact, shelf, abilityHtml, unitHtml, pathsHtml, cellsOf, GLY, FCOL, ECOL, RCOL, esc };
})(typeof window !== 'undefined' ? window : globalThis);
