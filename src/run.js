// Tug of War demo: the run layer (map, offers, rewards, shop, events, upgrade node, lives, crowns, enemies per node).
// No DOM in this file. Every number in RUN_CFG is a placeholder, not a design decision (see docs/run-layer.md).
(function (root) {
  const inNode = typeof module !== 'undefined' && module.exports;
  const D = inNode ? require('./data.js') : root.DATA;
  const Game = inNode ? require('./sim.js') : root.Game;
  const Bag = inNode ? require('./bag.js') : root.Bag;
  const { FACTIONS, ELEMENTS, BUILDINGS, BONUS_INFO } = D;
  const BASE = {}; BUILDINGS.forEach(b => { BASE[b.id] = b; });

  // placeholder: chance a map road runs straight on to the next floor rather than splitting or joining (was 0.3, then 0.6;
  // fewer roads was the owner's ask after the 3D map landed, and again after the tenth playtest: "Fewer crossings"). Kept out of RUN_CFG because it only shapes the map, not battles, so the
  // Echoes' rules version doesn't change with it.
  const MAP_STRAIGHT = 0.85;
  const RUN_CFG = {
    // ---- decided (docs/design-decisions.md) ----
    lives: 3, offerSize: 3, // no loadout limit: the whole deck comes to every battle (Evan, 2026-12-21: "No limit")
    // ---- placeholders ----
    // map: one entry per floor, bottom to top. 'battle' floors hold battles/elites, 'other' floors hold shop/event/upgrade,
    // 'mixed' floors hold either; 'midboss', 'camp' and 'boss' floors hold that one stop. 6 battle floors (8 since Evan's "2 more") + the mid-run boss
    // + the boss + 0..2 mixed battles = 8 to 10 battles on every path; two more battle floors in act two make it 10 to 12.
    // Two acts (Evan, 2026-12-19: "Both"): the mid-run boss stands alone on floor 7 (index 6), and a rest site ('camp') floor of its
    // own sits right below the final boss and, since 2026-12-21, right below the mid-run boss too (Evan: "add a rest site before the mid
    // run boss and make it so that there is a path that has at least 3 rest sites"). The rest of the plan is a placeholder.
    floorPlan: ['battle', 'battle', 'other', 'battle', 'mixed', 'camp', 'midboss', 'other', 'battle', 'battle', 'mixed', 'battle', 'other', 'battle', 'battle', 'camp', 'boss'], // Evan, 2026-12-19 ("2 more"): two more battle floors in act two, 10 to 12 battles a path
    sideCamps: 1,                                     // placeholder: 'other' floors of act two where one stop is a rest site, so the paths through it have a third
    widthMin: 3, widthMax: 4,                         // placeholder: nodes per floor
    eliteFrom: 3, eliteChance: 0.25,                  // placeholder: first floor that can hold an elite, chance per battle node
    mixedBattleChance: 0.5,                           // placeholder: chance a node on a mixed floor is a battle
    otherWeights: { shop: 4, event: 3, upgrade: 3 },  // placeholder: non-battle node mix
    // enemies (pool sizes 4 / 6 / 8 are decided; the floors where they change and the dials are placeholders)
    // Difficulty eases the ramp's edges (Evan, 2026-12-19: "Ease the ramp"): later enemies still arrive upgraded (late startLevel 2),
    // but mid-run enemies stay at level 1 longer (mid toFloor 10, was 7), the first floors' enemy plays looser (early ai 5 / 0.5, was
    // 3 / 0.35) and so does the late one (ai 2 / 0.2, was 1 / 0.15). All numbers are placeholders (balance pass 3 sims).
    stages: [                                         // placeholder: normal battles by floor
      { toFloor: 3, tier: 'early', poolSize: 4, ai: { delay: 5, mistake: 0.5 }, startLevel: 1 },
      { toFloor: 10, tier: 'mid', poolSize: 6, ai: { delay: 2, mistake: 0.25 }, startLevel: 1 },
      { toFloor: 99, tier: 'late', poolSize: 6, ai: { delay: 2, mistake: 0.2 }, startLevel: 1 },   // Evan, 2026-12-19: "Level 1 start" (was 2)
      // startLevel: the level enemy buildings arrive at (owner's decision after the eighth playtest; the levels are placeholders; elites use their floor's level)
    ],
    elite: { tier: 'elite', poolSize: 8, ai: { delay: 1, mistake: 0.05 }, extraSteps: 2, maxElements: 4 }, // placeholder dials and advantage bonus; elites use few elements (owner's decision after the seventh playtest), 4 is a placeholder
    boss: { tier: 'boss', poolSize: 8, ai: { delay: 1, mistake: 0 }, extraSteps: 3, startLevel: 1 }, // placeholder dials and advantage bonus; Evan, 2026-12-19: "Level 1 start" (was 2)
    // the mid-run boss (Evan, 2026-12-19: "Both"). Its strength is a demo choice: its own pool size, dials, tower bonus and few
    // elements, arriving at its floor's stage level (mid). Its prize: crowns like an elite, a pick of relics (eliteRelicChoices),
    // then a pick of goldChoices Gold buildings you don't own (fewer if fewer are left). All placeholders.
    // Eased with the ramp (Evan, 2026-12-19: "Ease the ramp"; balance pass 3, placeholders): a pool of 4 (was 8; like any pool under 6
    // it may now be one faction), no extra tower steps (was 2) and a looser AI (3 / 0.3, was 1 / 0.05), so it is no longer a cliff in
    // the middle of the run. (A pool of 5 was tried: a one-faction mid-run boss can only fill 4, so 5 would show the wrong size.)
    midboss: { tier: 'mid-boss', poolSize: 4, ai: { delay: 3, mistake: 0.3 }, extraSteps: 0, maxElements: 4, crowns: 30, goldChoices: 3 },
    // owner's decision after the ninth playtest ("Strongest spawner"): the enemy's strongest spawner gains 1 level every 2 floors.
    // peakFrom is a placeholder: the first floor (0-based, camp floors not counted) where it gains its first level.
    // It starts levelling later (Evan, 2026-12-19: "Ease the ramp"): the boss's own floor is 14. Balance pass 4 (2026-12-22) moved peakFrom
    // from 14 to 13 (it was 10 once), so the strongest spawner of the last battle before the boss is one level up too. Placeholder.
    peakEvery: 2, peakFrom: 13,
    // enemy advantage per floor climbed (times floor index, plus extraSteps for elites/boss)
    // no extra enemy gold or income (owner's decision after the seventh playtest); tower bonus numbers are placeholders
    advTowerHp: 100, advTowerDmg: 0.5,               // placeholders, eased with the ramp (Evan, 2026-12-19: "Ease the ramp"; were 150 and 1)
    // crowns
    // the starting shop (Evan, 2026-12-21: "I don't like the idea of a starting draft, lets do a starting shop instead"): a run opens
    // with startCrowns to spend on startStock buildings, with startRerolls free rerolls. "Spend it or lose it": crowns left over
    // are gone when the run begins. The three numbers are placeholders.
    startCrowns: 160, startStock: 8, startRerolls: 1,
    winCrowns: 25, eliteCrowns: 30, lossCrowns: 10,   // placeholder amounts: normal win, extra on elite win, on a loss (owner's decision: losses pay a little)
    skipValue: 15,                                    // placeholder: crowns for skipping a 1 of 3
    rerollBase: 10, rerollStep: 5,                    // placeholder: first reroll of an offer, added per later reroll
    // offers: rarity weights (Bronze / Silver / Gold)
    weights: { Bronze: 6, Silver: 3, Gold: 1 },       // placeholder: the starting shop, normal wins, shops
    eliteWeights: { Bronze: 1, Silver: 3, Gold: 3 },  // placeholder: elite wins (rarer buildings)
    // stat rolls (Evan, 2026-12-21: "some variance in the stats of buildings, rolled each time they are presented as rewards"): every
    // building on offer rolls up to rollMax percent either way (Evan: "Up to 40%"), in steps of rollStep. A spawner rolls its units' health and damage
    // apart; an aura rolls two numbers too, and the damage it adds changes by their average, so a perfect roll is as rare on every building.
    // The price stays the same. 0 turns rolls off. The step is a placeholder.
    rollMax: 40, rollStep: 5,
    // how good a copy's roll is (Evan, 2026-12-22: "how close to the maximum rolls each building is ... color coding"), worst to best. `at` is
    // the least share of the way from the worst roll (0) to the best (1). His colours and his 99%; the names and the other marks are Claude's.
    // How often each turns up: 12%, 24%, 27%, 21%, 12%, 3%, and 1 in 289.
    rollRanks: [{ name: 'Cracked', at: 0 }, { name: 'Dull', at: 0.25 }, { name: 'Fair', at: 0.42 }, { name: 'Fine', at: 0.58 }, { name: 'Choice', at: 0.75 }, { name: 'Masterful', at: 0.9 }, { name: 'Flawless', at: 0.99 }],
    // shop
    shopBuildings: 3, shopRelics: 2,                  // placeholder: items per shop
    price: { Bronze: 40, Silver: 60, Gold: 90 },      // placeholder: building prices
    relicPrice: 80,                                   // placeholder
    eliteRelicChoices: 3,                             // an elite win offers this many relics and you take 1 (owner's decision after the tenth playtest, "Pick of three")
    firstShopCheap: 20,                               // owner's decision after the ninth playtest ("Cheaper first market"): a player who lost both first fights (20 crowns) can buy one
    // owner's decision after the eighth playtest ("2 cheap buildings and a cheap relic"): the first market has 2 cheap Bronze buildings and 1 cheap relic.
    firstShopDeals: 2, firstShopRelic: 40,            // placeholder: the cheap relic's price
    firstShopOneDeal: false,                          // owner's decision ("All three"): every deal can be bought; true would make taking one return the others to full price
    sellPct: 0.5,                                     // placeholder: buy-back is this share of the building's shop price
    minPool: 1,                                       // owner's decision: you can sell down to 1 building, never the last
    towerPrice: 50, towerPriceStep: 25,               // placeholder: tower upgrade price, + step per tower upgrade bought
    towerHp: 400, towerDmg: 5,                        // placeholder: permanent tower starting life / damage per purchase
    // events
    eventUpgradeChance: 0.5,                          // placeholder: share of events that are upgrade events (else tag change)
    // head starts (Evan, 2026-12-19, "Head start"): the run's upgrades (Tempering Anvil, upgrade events, reward picks) make a pool
    // building arrive headStep levels higher in every battle for the rest of the run (headStep is a placeholder). Picking the same
    // building again stacks, up to headMax levels in all (Evan, 2026-12-19: "Cap at 2 levels").
    headStep: 1, headStack: true, headMax: 2,
    // the rest sites (Evan, 2026-12-19: "Both"; the camp before each boss and the one on the way): one of a life back (up to `lives`), a free head start (as at the
    // Tempering Anvil, up to headMax), or a market. campLife is a placeholder.
    campLife: 1,
  };

  // ---- names Claude made up (listed in docs/run-layer.md) ----
  const NAMES = {
    currency: 'Crowns', startShop: 'The Quartermaster', shop: "Wayfarer's Market", upgradeNode: 'Tempering Anvil', boss: 'The Ashen Warlord',
    midboss: 'The Iron Regent', camp: 'Vigil Fire', // the mid-run boss and the rest sites (Claude made these up, 2026-12-19)
    retagEvents: ['Banner of Many Colours', "The Turncoat's Oath"],
    upgradeEvents: ['The Wandering Smith', 'Shrine of Tempering'],
    bands: {
      Humans: ['Border Militia', 'Crown Levy'], Dwarves: ['Deepdelve Clan', 'Ironbeard Hold'], Elves: ['Glade Wardens', 'Moonshade Hunters'],
      Orcs: ['Bloodtusk Raiders', 'Skullcrag Horde'], Undead: ['Restless Barrow', 'Ashen Host'], Demons: ['Brimstone Cult', 'Pit Legion'],
      Beastkin: ['Thornhide Pack', 'Moonrun Herd'], Automata: ['Rustwake Column', 'Brasswork Legion'],
    },
    elites: {
      Humans: 'Order of the Silver Lance', Dwarves: "Runelord's Vanguard", Elves: "Thornqueen's Court",
      Orcs: "Warchief Gorrak's Champions", Undead: "Lich-Captain's Guard", Demons: "Archfiend's Chosen",
      Beastkin: "Greatmane's Hunt", Automata: "The Overseer's Guard",
    },
  };
  const RELIC_NAMES = {
    Humans: 'Lion Banner', Dwarves: 'Anvil Sigil', Elves: 'Silverleaf Circlet', Orcs: 'Bloodtusk Totem', Undead: 'Gravebound Phylactery', Demons: 'Infernal Brand',
    Beastkin: 'Primal Fang', Automata: 'Clockwork Heart',
    Fire: 'Ember Heart', Frost: 'Rime Shard', Storm: 'Thunder Horn', Earth: 'Stone Idol', Shadow: 'Veil Mask', Light: 'Dawn Prism',
  };
  const RELICS = FACTIONS.concat(ELEMENTS).map(tag => ({ id: 'r_' + tag.toLowerCase(), tag, name: RELIC_NAMES[tag] }));
  // rule relics (owner's decision after the ninth playtest, "Build all five"): each changes a rule instead of adding to a count.
  // Claude made up the names. The numbers in their text come from data.js (loneN, loneEvery), which are placeholders.
  const RULE_RELICS = [
    { id: 'r_lattice', rule: 'lattice', name: 'Lattice Compass', short: 'Auras reach 2 tiles', text: () => 'aura buildings reach every building within ' + D.CFG.latticeReach + ' tiles, not only the ones touching them.' },
    // Surveyor's Stakes replaced Kinship Rune, which only widened the partner mechanic (Evan, 2026-12-21: "Surveyor's Stakes")
    { id: 'r_stakes', rule: 'stakes', name: "Surveyor's Stakes", short: '+' + D.CFG.stakesTiles + ' tiles from the start', text: () => 'your base opens every battle with ' + D.CFG.stakesTiles + ' more tiles.' },
    // Mixed Ranks Pennant replaced Ferryman's Coin (Evan, 2026-12-18, after the tenth playtest: "Replace it", then "Mixed Ranks Pennant")
    { id: 'r_pennant', rule: 'pennant', name: 'Mixed Ranks Pennant', short: '+' + Math.round(D.CFG.pennantStep * 100) + '% dmg per spawner kind', text: () => 'your units deal +' + Math.round(D.CFG.pennantStep * 100) + '% damage for each kind of spawner you have placed (melee, ranged, caster, siege, flying).' },
    // Skyhook Charm replaced Pathfinder's Chalk (Evan, 2026-12-18, after the tenth playtest: "Replace it", then "Skyhook")
    { id: 'r_skyhook', rule: 'skyhook', name: 'Skyhook Charm', short: 'Melee hits flyers', text: () => 'your melee units can hit flying units.' },
    { id: 'r_lone', rule: 'lone', name: 'Lone Banner', short: '+' + D.CFG.loneN + ' unit every ' + D.CFG.loneEvery + ' rounds', text: () => 'a spawner with no copies in your base spawns ' + D.CFG.loneN + ' extra unit' + (D.CFG.loneN === 1 ? '' : 's') + ' every ' + D.CFG.loneEvery + ' rounds.' },
  ];
  RULE_RELICS.forEach(r => RELICS.push(r));
  const RELIC = {}; RELICS.forEach(r => { RELIC[r.id] = r; });

  // ---- rng: state is a number on the run, so the run stays JSON ----
  function rnd(run) {
    let a = run.rng | 0; a = a + 0x6D2B79F5 | 0; run.rng = a;
    let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t;
    return ((t ^ t >>> 14) >>> 0) / 4294967296;
  }
  const ri = (run, n) => Math.floor(rnd(run) * n);
  function shuffle(run, a) { a = a.slice(); for (let i = a.length - 1; i > 0; i--) { const j = ri(run, i + 1); const t = a[i]; a[i] = a[j]; a[j] = t; } return a; }
  function pickWeighted(run, items, w) {
    const tot = items.reduce((s, x) => s + w(x), 0); if (tot <= 0) return items[ri(run, items.length)];
    let r = rnd(run) * tot; for (const x of items) { r -= w(x); if (r < 0) return x; } return items[items.length - 1];
  }
  function drawWeighted(run, items, n, w) { const left = items.slice(), out = []; while (out.length < n && left.length) { const x = pickWeighted(run, left, w); out.push(x); left.splice(left.indexOf(x), 1); } return out; }
  const log = (run, s) => { run.log.push(s); if (run.log.length > 60) run.log.shift(); };

  // ---- pool and variants ----
  const entry = (run, key) => run.pool.find(e => e.key === key) || null;
  // pool buildings a head start can go to: all of them while head starts stack (RUN_CFG.headStack), else those without one
  const upgradable = run => run.pool.filter(e => RUN_CFG.headStack ? headOf(e) + RUN_CFG.headStep <= RUN_CFG.headMax : !e.head).map(e => e.key);
  // every entry is one copy, with its own head start, tags and stat roll; the same building can be owned more than once.
  // It needs a place in the inventory: the one in `layout` (see bag.js), else the snuggest free one, else null.
  function addToPool(run, id, roll, layout) {
    const b = BASE[id]; if (!b) return null;
    const at = Bag.makePlace(run, id, layout); if (!at) return null;
    const e = { key: 'k' + (run.nextKey++), id, head: 0, faction: b.faction, element: b.element, at };
    if (hasRoll(roll)) e.roll = roll.slice();
    run.pool.push(e); return e;
  }
  // ---- stat rolls: percent, whole steps of RUN_CFG.rollStep; [health, damage] for a spawner; an aura's two are averaged ----
  const hasRoll = roll => Array.isArray(roll) && roll.some(x => x !== 0);
  // a copy's place between the worst roll (0) and the best (1), and the rank it earns (0 red to 6 holographic); no roll is an average one
  const rollScore = roll => { const m = RUN_CFG.rollMax; return hasRoll(roll) && m > 0 ? (roll[0] + roll[1] + 2 * m) / (4 * m) : 0.5; };
  const rankAt = score => { let k = 0; RUN_CFG.rollRanks.forEach((r, i) => { if (score >= r.at - 1e-9) k = i; }); return k; };
  const rollRank = roll => rankAt(rollScore(roll));
  // the rank of one number on the card by its own roll; the top rank belongs to a whole copy, so one perfect number shows as orange
  const statRank = x => Math.min(RUN_CFG.rollRanks.length - 2, rankAt(RUN_CFG.rollMax > 0 ? (x + RUN_CFG.rollMax) / (2 * RUN_CFG.rollMax) : 0.5));
  function rollFor(run) {
    const n = RUN_CFG.rollMax > 0 ? Math.floor(RUN_CFG.rollMax / RUN_CFG.rollStep) : 0; if (!n) return null;
    const one = () => (ri(run, 2 * n + 1) - n) * RUN_CFG.rollStep;
    return [one(), one()];
  }
  const rollAll = (run, ids) => ids.map(() => rollFor(run));
  function applyRoll(d, roll) {
    if (d.unit) d.unit = Object.assign({}, d.unit, { hp: d.unit.hp * (100 + roll[0]) / 100, dmg: d.unit.dmg * (100 + roll[1]) / 100 });
    else d.supRoll = (200 + roll[0] + roll[1]) / 200;
    d.roll = roll.slice();
  }
  // a roll read back from a battle id: null when it isn't one this building could have rolled
  function readRoll(text) {
    const parts = String(text).split('_'), roll = parts.map(Number);
    return roll.length === 2 && roll.every((x, i) => Number.isInteger(x) && String(x) === parts[i] && Math.abs(x) <= RUN_CFG.rollMax && x % RUN_CFG.rollStep === 0) ? roll : null;
  }
  // the building definition used in battle; retagged and rolled entries get their own registered variant
  // ("base#-#Faction#Element", then "#health_damage" for a roll). `copy` (2, 3, ...) tells apart copies in one battle that are otherwise
  // the same ("#copy" at the end), since each copy is placed once.
  // (Old saves may still carry the removed run upgrades A and B as e.up: they are ignored.)
  function defFor(e, copy) {
    const base = BASE[e.id]; if (!base) return null;
    const rolled = hasRoll(e.roll), nth = copy > 1 ? copy : 0;
    if (e.faction === base.faction && e.element === base.element && !rolled && !nth) return base;
    const id = [base.id, '-', e.faction, e.element].concat(rolled || nth ? [rolled ? e.roll.join('_') : ''] : [], nth ? [nth] : []).join('#');
    if (Game.DEF[id]) return Game.DEF[id];
    const d = Object.assign({}, base, { id, base: base.id, faction: e.faction, element: e.element });
    if (rolled) applyRoll(d, e.roll);
    Game.DEF[id] = d; return d;
  }
  // a building on offer, as it would be with the roll it is offered with
  const offerDef = (id, roll) => defFor({ id, faction: BASE[id].faction, element: BASE[id].element, roll });
  // the battle definitions of the copies brought, each one its own
  function battleDefs(entries) {
    const seen = {};
    return entries.map(e => { const id = defFor(e).id; seen[id] = (seen[id] || 0) + 1; return defFor(e, seen[id]); });
  }
  // the definition behind a battle id, registering a run variant ("base#-#Faction#Element") if this page has not seen it yet.
  // An id from before head starts ("base#A#..." or "#B#") stands for the same building with no upgrade.
  function defForId(id) {
    if (Game.DEF[id]) return Game.DEF[id];
    const [base, up, faction, element, roll, copy] = String(id).split('#');
    if (!BASE[base] || !FACTIONS.includes(faction) || !ELEMENTS.includes(element) || (up !== '-' && up !== 'A' && up !== 'B')) return null;
    const r = roll ? readRoll(roll) : null, n = copy ? Number(copy) : 0; if ((roll && !r) || (copy && !(Number.isInteger(n) && n >= 2 && n <= 99))) return null;
    const d = defFor({ id: base, faction, element, roll: r }, n);
    if (d && d.id !== id) Game.DEF[id] = d;
    return d;
  }
  // a pool building's head start in levels, and what it means in words
  const headOf = e => (e && e.head) || 0;
  function describeHeadStart(e, extra) {
    const n = headOf(e) + (extra || 0); if (!n) return 'Arrives at level 1.';
    const L = 1 + n;
    return 'Arrives at level ' + L + ' in every battle' + (L >= D.CFG.pathLevel ? ', and asks for its path (A or B) when you place it.' : '.');
  }
  function describeRelic(id) {
    const r = RELIC[id]; if (!r) return '';
    if (r.rule) return r.name + ': ' + r.text();
    return r.name + ': counts as one more ' + r.tag + ' building for the ' + BONUS_INFO[r.tag][0] + ' bonus.';
  }
  const priceOf = id => RUN_CFG.price[BASE[id].rarity];
  function sellValue(run, key) { const e = entry(run, key); return e ? Math.floor(priceOf(e.id) * RUN_CFG.sellPct) : 0; }

  // ---- map ----
  function nodeType(run, kind, f) {
    const battle = () => (f >= RUN_CFG.eliteFrom && rnd(run) < RUN_CFG.eliteChance) ? 'elite' : 'battle';
    const other = () => { const w = RUN_CFG.otherWeights; return pickWeighted(run, Object.keys(w), k => w[k]); };
    if (kind === 'boss' || kind === 'midboss' || kind === 'camp') return kind;
    if (kind === 'battle') return battle();
    if (kind === 'other') return other();
    return rnd(run) < RUN_CFG.mixedBattleChance ? battle() : other();
  }
  // more forks (Evan, 2026-12-19, after critic pass 11: "More forks"): on every path, of any two roads in a row at least one leaves
  // a stop with a choice of two ways on. Where a stop has one road and the stop it leads to has one too, the first stop (or else the
  // second) gets a second road to the neighbouring stop on the next floor, never one that crosses another road. Roads into a single
  // stop (the boss, the mid-run boss and the camp) are left out: nothing can fork there.
  // Judged by the floor, not the stop: a rest site in a row of other stops is no single stop.
  const SINGLE = { boss: 1, midboss: 1, camp: 1 };
  const isSingle = n => !!(n && SINGLE[RUN_CFG.floorPlan[n.floor]]);
  const isFight = n => !!n && (n.type === 'battle' || n.type === 'elite' || n.type === 'midboss' || n.type === 'boss');
  // a stop reached by a single road that also leaves by a single road, unless that second road goes into a single stop
  const gapAt = (byId, n) => { if (n.next.length !== 1) return null; const m = byId[n.next[0]]; return m.next.length === 1 && !isSingle(byId[m.next[0]]) ? m : null; };
  function ensureForks(floors) {
    const byId = {}; floors.forEach(r => r.forEach(n => { byId[n.id] = n; }));
    const crosses = (A, B, i, k) => A.some((a, i2) => i2 !== i && a.next.some(id => { const k2 = B.indexOf(byId[id]); return (i - i2) * (k - k2) < 0; }));
    const addFork = (f, n) => { // a second road out of n, to the stop beside the one it reaches
      const A = floors[f], B = floors[f + 1]; if (!B || B.length < 2) return false;
      const i = A.indexOf(n), k = B.indexOf(byId[n.next[0]]);
      for (const k2 of [k + 1, k - 1]) if (k2 >= 0 && k2 < B.length && !crosses(A, B, i, k2)) { n.next.push(B[k2].id); n.next.sort((x, y) => B.indexOf(byId[x]) - B.indexOf(byId[y])); return true; }
      return false;
    };
    for (let f = 0; f < floors.length - 2; f++) for (const n of floors[f]) {
      const m = gapAt(byId, n); if (!m) continue;
      if (!addFork(f, n)) addFork(f + 1, m);
    }
  }
  function makeMap(run) {
    const floors = []; let id = 0;
    RUN_CFG.floorPlan.forEach((kind, f) => {
      const w = SINGLE[kind] ? 1 : RUN_CFG.widthMin + ri(run, RUN_CFG.widthMax - RUN_CFG.widthMin + 1), row = [];
      for (let c = 0; c < w; c++) row.push({ id: id++, floor: f, col: c, type: nodeType(run, kind, f), next: [] });
      floors.push(row);
    });
    sideCamps(run, floors);
    // edges: a monotone staircase between neighbouring floors, so no two paths cross and every node has a way in and out.
    // Some layouts can't give every path its forks (a row can fork at most once fewer than the next row is wide), so the
    // roads are drawn again, up to 400 times (with more splits after 20; in 5,000 test maps all found one), until every path has them; failing that, the layout with the fewest gaps is kept.
    let best = null;
    for (let tries = 0; tries < 400; tries++) {
      floors.forEach(r => r.forEach(n => { n.next = []; }));
      layRoads(run, floors, tries < 20 ? MAP_STRAIGHT : 0.5); ensureForks(floors);
      const gaps = forkGaps(floors);
      if (!best || gaps < best.gaps) best = { gaps, next: floors.map(r => r.map(n => n.next.slice())) };
      if (!gaps) break;
    }
    floors.forEach((r, f) => r.forEach((n, c) => { n.next = best.next[f][c]; }));
    for (const row of floors) for (const n of row) if (isFight(n)) n.enemy = makeEnemy(run, n);
    // the mid-run boss's rule: one of the boss rules, never the final boss's (Evan: "its own boss rule"). Picked from its own
    // enemy seed like the boss's, so no new random draw.
    const flat = floors.flat(), boss = flat.find(n => n.type === 'boss'), others = BOSS_RULES.filter(r => !boss || r.id !== boss.enemy.rule);
    for (const n of flat) if (n.type === 'midboss' && others.length) n.enemy.rule = others[n.enemy.seed % others.length].id;
    return { floors };
  }
  // a third rest site (Evan, 2026-12-21): both bosses have one right below them on every path; one stop on a non-battle floor
  // between them becomes a rest site too, so the paths through it have three. Every stop can be reached, so there always is one.
  function sideCamps(run, floors) {
    const plan = RUN_CFG.floorPlan, from = plan.indexOf('midboss');
    const free = plan.map((k, f) => f).filter(f => f > from && plan[f] === 'other');
    for (const f of shuffle(run, free).slice(0, RUN_CFG.sideCamps)) floors[f][ri(run, floors[f].length)].type = 'camp';
  }
  // stops reached by a single road that also leave by a single road (two roads in a row with no choice), roads into single stops aside
  function forkGaps(floors) {
    const byId = {}; floors.forEach(r => r.forEach(n => { byId[n.id] = n; })); let g = 0;
    for (let f = 0; f < floors.length - 2; f++) for (const n of floors[f]) if (gapAt(byId, n)) g++;
    return g;
  }
  function layRoads(run, floors, straight) {
    for (let f = 0; f < floors.length - 1; f++) {
      const A = floors[f], B = floors[f + 1]; let i = 0, j = 0;
      const link = () => { if (!A[i].next.includes(B[j].id)) A[i].next.push(B[j].id); };
      link();
      while (i < A.length - 1 || j < B.length - 1) {
        if (i === A.length - 1) j++; else if (j === B.length - 1) i++;
        // owner's ask after the 3D map landed: fewer roads between stops. Mostly side-by-side lanes (MAP_STRAIGHT), and a stop
        // that already has two roads out moves on rather than taking a third, unless it's the last on its floor.
        else { const r = rnd(run); if (A[i].next.length >= 2 || r < straight) { i++; j++; } else if (r < (1 + straight) / 2) i++; else j++; }
        link();
      }
    }
  }
  // boss rules (owner's decision after the ninth playtest: "A few rules", then "Swarm Lord and Last Stand"). One is rolled per run,
  // from the boss's seed, and shown on the map from the start. Claude made up the names.
  const BOSS_RULES = [
    { id: 'swarm', name: 'Swarm Lord', text: () => 'its spawners send ' + D.CFG.swarmN + ' extra unit' + (D.CFG.swarmN === 1 ? '' : 's') + ', each with ' + Math.round(D.CFG.swarmHp * 100) + '% health.' },
    { id: 'laststand', name: 'Last Stand', text: () => 'once its tower drops below ' + Math.round(D.CFG.lastStandAt * 100) + '% life, its units deal ' + (D.CFG.lastStandDmg === 2 ? 'double' : D.CFG.lastStandDmg + 'x') + ' damage.' },
  ];
  const bossRule = id => BOSS_RULES.find(r => r.id === id) || null;
  // a spawner's strength at level 1: units per spawn times each unit's health-damage rate (used to find the enemy's strongest spawner)
  const spawnerPower = d => d.unit.n * Math.sqrt(d.unit.hp * d.unit.dmg / d.unit.ivl);
  // the floor number an enemy's strength is worked out from: camp floors don't count, so the camp floors put in below the bosses
  // leave every enemy as strong as before (its tower bonus steps, strongest-spawner level and stage all use this number)
  const climb = f => f - RUN_CFG.floorPlan.slice(0, f).filter(k => k === 'camp').length;
  function makeEnemy(run, node) {
    const f = climb(node.floor), C = RUN_CFG;
    const st = node.type === 'boss' ? C.boss : node.type === 'midboss' ? C.midboss : node.type === 'elite' ? C.elite : C.stages.find(s => f <= s.toFloor);
    const size = st.poolSize, nf = size >= 6 ? 2 : (rnd(run) < 0.5 ? 1 : 2);
    const factions = shuffle(run, FACTIONS).slice(0, nf);
    let cands = shuffle(run, BUILDINGS.filter(b => factions.includes(b.faction)));
    if (st.maxElements) { // keep the enemy to a few elements so its scout stays short; prefer sets with plenty of spawners
      let best = null, bv = -1;
      for (let t = 0; t < 12; t++) {
        const els = shuffle(run, ELEMENTS).slice(0, st.maxElements), c = cands.filter(b => els.includes(b.element));
        const sp = c.filter(b => b.kind === 'spawner').length, other = c.length - sp;
        const v = Math.min(c.length, size) * 10 + Math.min(sp, 6) * 3 - Math.max(0, other - 2) * 5;
        if (v > bv) { bv = v; best = c; }
      }
      cands = best;
    }
    const pool = []; let aura = 0;
    for (const b of cands) {
      if (pool.length >= size) break;
      if (b.kind === 'aura') { if (aura >= 1) continue; aura++; }
      pool.push(b.id);
    }
    for (const b of cands) if (pool.length < size && !pool.includes(b.id)) pool.push(b.id);
    const spawners = pool.filter(id => BASE[id].kind === 'spawner');
    const melee = spawners.find(id => BASE[id].unit.kind === 'melee') || spawners[0];
    const second = spawners.find(id => id !== melee) || melee;
    const steps = f + (st.extraSteps || 0);
    const startLevel = st.startLevel || C.stages.find(s => f <= s.toFloor).startLevel || 1;
    const peakLv = f >= C.peakFrom ? 1 + Math.floor((f - C.peakFrom) / C.peakEvery) : 0;
    const peakId = spawners.slice().sort((a, b) => spawnerPower(BASE[b]) - spawnerPower(BASE[a]) || (a < b ? -1 : 1))[0];
    const name = node.type === 'boss' ? NAMES.boss : node.type === 'midboss' ? NAMES.midboss : node.type === 'elite' ? NAMES.elites[factions[0]] : NAMES.bands[factions[0]][ri(run, 2)];
    const seed = 1 + ri(run, 1e9);
    return {
      name, factions: factions.slice().sort((a, b) => FACTIONS.indexOf(a) - FACTIONS.indexOf(b)),
      elements: ELEMENTS.filter(el => pool.some(id => BASE[id].element === el)),
      pool, opening: [melee, second], seed, poolSize: size, modifier: null, tier: st.tier,
      rule: node.type === 'boss' ? BOSS_RULES[seed % BOSS_RULES.length].id : null, // the mid-run boss's rule is set by makeMap
      ai: Object.assign({}, st.ai),
      adv: { towerHp: C.advTowerHp * steps, towerDmg: C.advTowerDmg * steps, startLevel,
        peak: peakLv && peakId ? { id: peakId, level: startLevel + peakLv } : null },
    };
  }
  function node(run, id) { for (const row of run.map.floors) for (const n of row) if (n.id === id) return n; return null; }
  function reachable(run) {
    if (run.phase === 'over') return [];
    if (run.at == null) return run.map.floors[0].map(n => n.id);
    const n = node(run, run.at); return n ? n.next.slice() : [];
  }

  // ---- offers ----
  function buildingCands(run, kind) {
    return BUILDINGS.filter(b => (kind !== 'loss' || b.rarity === 'Bronze') && (kind !== 'midboss' || b.rarity === 'Gold'));
  }
  function drawBuildings(run, kind, avoid, count) {
    const w = kind === 'elite' || kind === 'midboss' ? RUN_CFG.eliteWeights : RUN_CFG.weights, n = count || (kind === 'midboss' ? RUN_CFG.midboss.goldChoices : RUN_CFG.offerSize);
    let c = buildingCands(run, kind);
    if (avoid && c.length - avoid.length >= n) c = c.filter(b => !avoid.includes(b.id));
    return drawWeighted(run, c, n, b => w[b.rarity]).map(b => b.id);
  }
  function drawUpgrades(run, avoid) {
    let c = upgradable(run);
    if (avoid && c.length - avoid.length >= RUN_CFG.offerSize) c = c.filter(k => !avoid.includes(k));
    return shuffle(run, c).slice(0, RUN_CFG.offerSize);
  }
  // a loss reward always offers one building that beats the armour that beat you (Evan, 2026-12-19, after critic pass 11:
  // "Keep it blind", chosen over showing floor 1's enemy before the run begins). The armour is worn by the units of the enemy building that dealt
  // the most damage, as the battle report names it (beatArmor); a battle nobody fought (a reload) goes by what most of the enemy's units wear;
  // the counter is a Bronze building whose units' damage type does the most against it (Heavy has no double, so any 1x type counts).
  function mainArmor(enemy) {
    const w = {}; for (const id of (enemy && enemy.pool) || []) { const u = BASE[id] && BASE[id].unit; if (u) w[u.at] = (w[u.at] || 0) + u.n; }
    let best = null; for (const a in w) if (!best || w[a] > w[best]) best = a; return best;
  }
  // side: the enemy's side of the battle that was lost; copies of a building count as one
  function beatArmor(side) {
    const by = {}, at = {};
    for (const b of (side && side.placed) || []) if (b.def.unit) { by[b.def.name] = (by[b.def.name] || 0) + b.dmgDone; at[b.def.name] = b.def.unit.at; }
    let best = null; for (const k in by) if (by[k] > 0 && (!best || by[k] > by[best])) best = k; return best && at[best];
  }
  function counters(armor) { const m = Math.max(...Object.keys(D.TYPE_TABLE).map(t => D.TYPE_TABLE[t][armor])); return b => b.unit && D.TYPE_TABLE[b.unit.dt][armor] === m; }
  function ensureCounter(run, o) {
    if (!o.counterArmor) return;
    const ok = counters(o.counterArmor);
    if (o.buildings.some(id => ok(BASE[id]))) { o.counterId = o.buildings.find(id => ok(BASE[id])); return; }
    const c = buildingCands(run, o.kind).filter(b => ok(b) && !o.buildings.includes(b.id));
    if (!c.length) { o.counterId = null; return; }
    const pick = c[Math.floor(rnd(run) * c.length)].id;
    const at = o.buildings.length ? Math.floor(rnd(run) * o.buildings.length) : 0;
    o.buildings[at] = pick; o.rolls[at] = rollFor(run);
    o.counterId = pick;
  }
  function makeOffer(run, kind) {
    const buildings = drawBuildings(run, kind);
    return {
      kind, buildings, rolls: rollAll(run, buildings), upgrades: kind === 'win' ? drawUpgrades(run) : [],
      rerolls: { buildings: 0, upgrades: 0 }, rerollCost: { buildings: RUN_CFG.rerollBase, upgrades: RUN_CFG.rerollBase },
      skipValue: RUN_CFG.skipValue, canSkip: true,
    };
  }
  // a building on offer that has no free place in the inventory as it lies now: moving things about, or selling, may make one
  const offered = run => (run.phase === 'reward' && run.offer && !(run.offer.relics && run.offer.relics.length) && run.offer.buildings) || [];
  const needsRoom = run => offered(run).some(id => !Bag.spot(run, id));
  function afterOffer(run) { run.offer = null; run.phase = 'map'; }
  function pick(run, what, i, layout) {
    const o = run.offer; if (!o || run.phase !== 'reward') return false;
    if (what === 'relic') { // the elite's (and the mid-run boss's) relic pick comes first, and the offer stays open for its building
      const id = o.relics && o.relics[i]; if (!id || run.relics.includes(id)) return false;
      run.relics.push(id); o.gained = Object.assign({}, o.gained, { relic: id }); o.relics = null;
      log(run, 'Took the relic ' + RELIC[id].name + '.'); return true;
    }
    if (o.relics && o.relics.length) return false;
    if (what === 'building') {
      const id = o.buildings[i]; if (!id) return false;
      const e = addToPool(run, id, o.rolls && o.rolls[i], layout && typeof layout === 'object' ? layout : null); if (!e) return false;
      log(run, 'Added ' + BASE[id].name + ' to your deck.');
    } else if (what === 'upgrade') { // a head start (the old third argument, a version A or B, is ignored)
      if (o.kind !== 'win') return false;
      const e = entry(run, o.upgrades[i]); if (!e || !headStart(run, e)) return false;
    } else return false;
    afterOffer(run); return true;
  }
  function skip(run) {
    const o = run.offer; if (!o || !o.canSkip || run.phase !== 'reward' || (o.relics && o.relics.length)) return false;
    gain(run, o.skipValue); log(run, 'Skipped the reward for ' + o.skipValue + ' ' + NAMES.currency + '.');
    afterOffer(run); return true;
  }
  function reroll(run, which) {
    const o = run.offer; if (!o || run.phase !== 'reward') return false;
    if (which !== 'buildings' && which !== 'upgrades') return false;
    if (which === 'upgrades' && (o.kind !== 'win' || upgradable(run).length <= o.upgrades.length)) return false; // nothing new to show
    if (which === 'buildings' && buildingCands(run, o.kind).length <= o.buildings.length) return false;
    const c = o.rerollCost[which]; if (c == null || run.crowns < c) return false;
    run.crowns -= c;
    if (which === 'buildings') { o.buildings = drawBuildings(run, o.kind, o.buildings, o.buildings.length); o.rolls = rollAll(run, o.buildings); ensureCounter(run, o); } else o.upgrades = drawUpgrades(run, o.upgrades);
    o.rerolls[which]++; o.rerollCost[which] = RUN_CFG.rerollBase + RUN_CFG.rerollStep * o.rerolls[which];
    return true;
  }
  function gain(run, n) { run.crowns += n; run.stats.crownsEarned += n; }

  // ---- travel, battles ----
  function travel(run, id) {
    if (run.phase !== 'map' || !reachable(run).includes(id)) return false;
    const n = node(run, id); run.at = id; run.visited.push(id);
    if (isFight(n)) run.phase = 'loadout';
    else if (n.type === 'camp') run.phase = 'camp';
    else if (n.type === 'shop') { run.shop = makeShop(run); run.phase = 'shop'; }
    else if (n.type === 'event') { run.event = makeEvent(run); run.phase = 'event'; }
    else run.phase = 'upgrade';
    return true;
  }
  function tagBonus(run) { const t = {}; for (const id of run.relics) { const r = RELIC[id]; if (r && r.tag) t[r.tag] = (t[r.tag] || 0) + 1; } return t; }
  function relicRules(run) { const t = {}; for (const id of run.relics) { const r = RELIC[id]; if (r && r.rule) t[r.rule] = 1; } return t; }
  // a saved run may hold, or be offered, a relic that has since left the game: drop it quietly
  function dropLostRelics(run) {
    run.relics = (run.relics || []).filter(id => RELIC[id]);
    if (run.offer && run.offer.relics) { run.offer.relics = run.offer.relics.filter(id => RELIC[id]); if (!run.offer.relics.length) run.offer.relics = null; }
    if (run.shop && run.shop.items) run.shop.items = run.shop.items.filter(it => it.kind !== 'relic' || RELIC[it.id]);
    return run;
  }
  function battleSetup(run, keys) {
    if (run.phase !== 'loadout' || !Array.isArray(keys) || !keys.length) return null;
    if (new Set(keys).size !== keys.length) return null;
    const entries = keys.map(k => entry(run, k)); if (entries.some(e => !e)) return null;
    const n = node(run, run.at); if (!n || !n.enemy) return null;
    const en = n.enemy;
    run.inBattle = n.id; // owner's decision: a battle started and not finished (page reload) counts as a loss
    const defs = battleDefs(entries);
    const s = {
      playerIds: defs.map(d => d.id),
      enemy: { name: en.name, factions: en.factions.slice(), elements: en.elements.slice(), pool: en.pool.slice(), opening: en.opening.slice(), seed: en.seed, tier: en.tier },
      opts: {
        ai: Object.assign({}, en.ai),
        player: { tagBonus: tagBonus(run), rules: relicRules(run), towerHp: run.tower.hp, towerDmg: run.tower.dmg, head: headStarts(entries, defs) },
        enemy: Object.assign({}, en.adv, en.rule ? { rules: { [en.rule]: true } } : {}),
      },
    };
    // an Echo on this node (src/echo.js matched it): you fight another player's recorded bases instead of the AI.
    // It has none of the AI's floor bonuses; its tower and tag relics are the ones that player really had.
    const ec = n.echo;
    if (ec && ec.playerIds.every(defForId)) {
      s.enemy = { name: ec.name, factions: ec.factions.slice(), elements: ec.elements.slice(), pool: ec.playerIds.slice(), opening: [], seed: en.seed, tier: en.tier, echo: ec.id };
      s.opts.enemy = { tagBonus: Object.assign({}, ec.tagBonus), rules: Object.assign({}, ec.rules || {}), towerHp: ec.tower.hp, towerDmg: ec.tower.dmg };
      s.opts.echo = { id: ec.id, name: ec.name, playerIds: ec.playerIds.slice(), tagBonus: Object.assign({}, ec.tagBonus), tower: Object.assign({}, ec.tower), rounds: ec.rounds };
    }
    return s;
  }
  // the head starts of the buildings brought: { battle id: levels } (only the ones that have one)
  function headStarts(entries, defs) { const h = {}; entries.forEach((e, i) => { if (headOf(e)) h[defs[i].id] = headOf(e); }); return h; }
  // a saved run whose battle was started but never finished (the page was reloaded or closed mid-battle):
  // the owner's decision is that this counts as a loss, like leaving
  function settleReload(run) {
    if (run.inBattle == null || run.phase !== 'loadout' || run.inBattle !== run.at) { run.inBattle = null; return false; }
    log(run, 'The page was reloaded during a battle, so it counts as a loss.');
    return finishBattle(run, false);
  }
  // side: the enemy's side when the battle ended (st.sides[1]), for the loss reward; null when there was no battle to read
  function finishBattle(run, won, side) {
    if (run.phase !== 'loadout') return false;
    const n = node(run, run.at); if (!n || !n.enemy) return false;
    won = !!won; run.inBattle = null;
    if (won) run.battles.won++; else run.battles.lost++;
    const foe = n.echo ? n.echo.name : n.enemy.name;
    if (n.echo) { run.echoesMet = run.echoesMet || []; if (!run.echoesMet.includes(n.echo.id)) run.echoesMet.push(n.echo.id); }
    if (n.type === 'boss') {
      run.result = won ? 'won' : 'lost'; run.phase = 'over'; run.offer = null;
      log(run, won ? 'Defeated ' + foe + '. The run is won.' : 'Fell to ' + foe + '. The run is over.');
      return true;
    }
    if (n.type === 'midboss' && won) run.stats.midbossWon = (run.stats.midbossWon || 0) + 1;
    if (won) {
      const elite = n.type === 'elite', mid = n.type === 'midboss';
      const c = RUN_CFG.winCrowns + (elite ? RUN_CFG.eliteCrowns : mid ? RUN_CFG.midboss.crowns : 0);
      gain(run, c);
      // an elite win offers relics to pick 1 from (owner's decision after the tenth playtest, "Pick of three"); it is taken before the building.
      // The mid-run boss pays the same relic pick, then a pick of Gold buildings (its prize, Evan: "a relic plus a Gold building").
      const relics = elite || mid ? shuffle(run, RELICS.filter(r => !run.relics.includes(r.id))).slice(0, RUN_CFG.eliteRelicChoices).map(r => r.id) : [];
      run.offer = makeOffer(run, mid ? 'midboss' : elite ? 'elite' : 'win'); run.offer.gained = { crowns: c, relic: null };
      if (relics.length) run.offer.relics = relics;
      log(run, 'Beat ' + foe + (mid ? ', the mid-run boss' : '') + ' (+' + c + ' ' + NAMES.currency + ').');
    } else {
      run.lives = Math.max(0, run.lives - 1);
      if (RUN_CFG.lossCrowns) gain(run, RUN_CFG.lossCrowns);
      log(run, 'Lost a life to ' + foe + (RUN_CFG.lossCrowns ? ' (+' + RUN_CFG.lossCrowns + ' ' + NAMES.currency + ')' : '') + '.');
      if (run.lives <= 0) { run.result = 'lost'; run.phase = 'over'; run.offer = null; log(run, 'No lives left. The run is over.'); return true; }
      run.offer = makeOffer(run, 'loss'); run.offer.gained = { crowns: RUN_CFG.lossCrowns, relic: null };
      run.offer.counterArmor = beatArmor(side) || mainArmor(n.enemy); ensureCounter(run, run.offer);
    }
    run.phase = 'reward'; return true;
  }

  // ---- shop ----
  const towerPrice = run => RUN_CFG.towerPrice + RUN_CFG.towerPriceStep * run.tower.bought;
  function makeShop(run) {
    const first = !run.shopsSeen; run.shopsSeen = (run.shopsSeen || 0) + 1;
    const deals = first ? RUN_CFG.firstShopDeals : 0; // the first market's deals (owner's decision): cheap Bronze buildings and one cheap relic
    const items = drawBuildings(run, 'shop', null, RUN_CFG.shopBuildings - deals).map(id => ({ kind: 'building', id, price: priceOf(id), sold: false }));
    if (deals) items.unshift(...drawBuildings(run, 'loss', items.map(x => x.id), deals).filter(id => !items.some(x => x.id === id)).map(id => ({ kind: 'building', id, price: RUN_CFG.firstShopCheap, sold: false, cheap: true })));
    for (const it of items) it.roll = rollFor(run);
    // the first market's cheap relic is always a rule relic (owner's decision after the tenth playtest's relic pass, "Market relic")
    const free = RELICS.filter(r => !run.relics.includes(r.id)), rule = first ? shuffle(run, free.filter(r => r.rule))[0] : null;
    (rule ? [rule].concat(shuffle(run, free.filter(r => r !== rule))) : shuffle(run, free)).slice(0, RUN_CFG.shopRelics).forEach((r, k) => items.push(first && k === 0
      ? { kind: 'relic', id: r.id, price: RUN_CFG.firstShopRelic, sold: false, cheap: true } : { kind: 'relic', id: r.id, price: RUN_CFG.relicPrice, sold: false }));
    items.push({ kind: 'tower', id: 'hp', amount: RUN_CFG.towerHp, price: towerPrice(run), sold: false });
    items.push({ kind: 'tower', id: 'dmg', amount: RUN_CFG.towerDmg, price: towerPrice(run), sold: false });
    if (Bag.roomLeft(run)) items.push({ kind: 'room', id: 'room', amount: Bag.roomLeft(run), price: Bag.roomPrice(run), left: Bag.CFG.perShop, sold: false });
    return { items };
  }
  // ---- the starting shop (Evan, 2026-12-21): buildings only, at the usual prices. You need at least one spawner to fight, so a
  // buy that would leave you without one and unable to afford one, or without room for one, is refused, and a reroll always leaves one you can afford. ----
  const isSpawner = id => BASE[id].kind === 'spawner';
  const SPAWNERS = D.BUILDINGS.filter(b => b.kind === 'spawner').map(b => b.id);
  const hasSpawner = run => run.pool.some(e => isSpawner(e.id));
  const spawnerFor = (run, crowns, but) => run.shop.items.some(it => it !== but && !it.sold && isSpawner(it.id) && it.price <= crowns);
  function stockStart(run) { // fills the unsold places with new buildings, never ones on offer before the reroll or already bought
    const items = run.shop.items, free = items.filter(it => !it.sold), was = free.map(it => it.id).filter(Boolean);
    const put = (it, id) => { it.id = id; it.price = priceOf(id); it.roll = rollFor(run); };
    drawBuildings(run, 'start', was.length ? was : null, free.length).forEach((id, k) => put(free[k], id));
    if (!hasSpawner(run) && !spawnerFor(run, run.crowns)) {
      const c = buildingCands(run, 'start').filter(b => isSpawner(b.id) && priceOf(b.id) <= run.crowns);
      if (c.length) put(free[ri(run, free.length)], c[ri(run, c.length)].id);
    }
  }
  function openStartShop(run) {
    run.phase = 'start-shop'; run.offer = null; run.crowns = RUN_CFG.startCrowns;
    run.shop = { start: true, rerolls: RUN_CFG.startRerolls, items: [] };
    for (let k = 0; k < RUN_CFG.startStock; k++) run.shop.items.push({ kind: 'building', id: null, price: 0, sold: false });
    stockStart(run);
  }
  // why a ware can't be bought right now: 'sold', 'crowns', 'spawner' (the starting shop only, see above), 'room' (no free place in
  // the inventory as it lies now; a buy that sends a layout with a place for it still goes through), or null when it can
  function buyBlock(run, i) {
    const it = run.shop && run.shop.items[i]; if (!it || it.sold) return 'sold';
    if (run.crowns < it.price) return 'crowns';
    if (run.shop.start && !isSpawner(it.id) && !hasSpawner(run) && (!spawnerFor(run, run.crowns - it.price, it) || !Bag.leavesRoom(run, it.id, SPAWNERS))) return 'spawner';
    if (it.kind === 'building' && !Bag.spot(run, it.id)) return 'room';
    return null;
  }
  const canStart = run => run.phase === 'start-shop' && hasSpawner(run);
  function shopReroll(run) {
    if (run.phase !== 'start-shop' || !run.shop.rerolls || run.shop.items.every(it => it.sold)) return false;
    run.shop.rerolls--; stockStart(run); return true;
  }
  // a save made during the old starting draft opens the starting shop instead
  // (and one made before the grid inventory gets a place for every building)
  function upgradeSave(run) {
    const old = run.phase === 'start-pick';
    if (old) { run.pool = []; openStartShop(run); }
    Bag.settle(run); return old;
  }

  function shopBuy(run, i, layout) {
    if ((run.phase !== 'shop' && run.phase !== 'start-shop') || !run.shop) return false;
    const why = buyBlock(run, i); if (why && !(why === 'room' && layout)) return false;
    const it = run.shop.items[i];
    if (it.kind === 'building') { if (!addToPool(run, it.id, it.roll, layout)) return false; log(run, 'Bought ' + BASE[it.id].name + '.'); }
    else if (it.kind === 'relic') { if (run.relics.includes(it.id)) return false; run.relics.push(it.id); log(run, 'Bought the relic ' + RELIC[it.id].name + '.'); }
    else if (it.kind === 'tower') { run.tower[it.id] += it.amount; run.tower.bought++; log(run, 'Strengthened your tower (+' + it.amount + (it.id === 'hp' ? ' life' : ' damage') + ').'); }
    else if (it.kind === 'room') { // more inventory: it stays for sale at a higher price, perShop times at one market or until the whole grid is open
      const n = Bag.grow(run, it.amount); run.bag.bought = (run.bag.bought || 0) + 1; run.crowns -= it.price;
      log(run, 'Bought room for ' + n + ' more tiles in your inventory.');
      it.amount = Bag.roomLeft(run); it.left--; it.sold = !it.amount || it.left <= 0; if (!it.sold) it.price = Bag.roomPrice(run);
      return true;
    } else return false;
    run.crowns -= it.price; it.sold = true;
    for (const x of run.shop.items) if (x.kind === 'tower' && !x.sold) x.price = towerPrice(run);
    if (it.cheap && RUN_CFG.firstShopOneDeal) for (const x of run.shop.items) if (x.cheap && !x.sold) { x.cheap = false; x.dealGone = true; x.price = x.kind === 'relic' ? RUN_CFG.relicPrice : priceOf(x.id); }
    return true;
  }
  // selling: any time between battles once the run has begun (a full inventory means selling or skipping, and the sims count on it),
  // but not while a battle is being set up. With a key: is this one for sale? Your last unit building is not.
  const canSell = (run, key) => run.pool.length > RUN_CFG.minPool && !['start-shop', 'loadout', 'over'].includes(run.phase) &&
    (key == null || !isSpawner(entry(run, key).id) || run.pool.some(e => e.key !== key && isSpawner(e.id)));
  // the player moved things about in the inventory (bag.js layout), at any time between battles
  const arrange = (run, layout) => run.phase !== 'over' && Bag.arrange(run, layout);
  function shopSell(run, key) {
    const e = entry(run, key); if (!e || !canSell(run, key)) return false;
    const v = sellValue(run, key); gain(run, v);
    run.pool = run.pool.filter(x => x !== e);
    if (run.offer) run.offer.upgrades = run.offer.upgrades.filter(k => k !== key); // it can't get the head start any more
    if (run.event && run.event.keys) run.event.keys = run.event.keys.filter(k => k !== key);
    log(run, 'Sold ' + BASE[e.id].name + ' for ' + v + ' ' + NAMES.currency + '.');
    return true;
  }

  // ---- head starts: the run's upgrades (reward picks, upgrade events, the Tempering Anvil) ----
  function headStart(run, e, where) {
    if (!e || !upgradable(run).includes(e.key)) return false;
    e.head = headOf(e) + RUN_CFG.headStep;
    log(run, BASE[e.id].name + ' gets a head start' + (where ? ' at the ' + where : '') + ': it arrives at level ' + (1 + e.head) + ' in every battle.');
    return true;
  }
  // ---- events and the upgrade node ----
  function makeEvent(run) {
    const ups = upgradable(run);
    if (ups.length && rnd(run) < RUN_CFG.eventUpgradeChance) {
      return { kind: 'upgrade', title: NAMES.upgradeEvents[ri(run, NAMES.upgradeEvents.length)],
        text: 'A travelling smith offers to temper one building for free: it arrives one level higher in every battle for the rest of the run.', keys: ups };
    }
    return { kind: 'retag', title: NAMES.retagEvents[ri(run, NAMES.retagEvents.length)],
      text: 'Choose one building in your deck and change either its faction or its element to a tag you choose.', keys: run.pool.map(e => e.key), tags: FACTIONS.concat(ELEMENTS) };
  }
  function eventChoose(run, choice) {
    const ev = run.event; if (run.phase !== 'event' || !ev || !choice) return false;
    const e = entry(run, choice.key); if (!e) return false;
    if (ev.kind === 'retag') {
      const tag = choice.tag, isF = FACTIONS.includes(tag), isE = ELEMENTS.includes(tag);
      if (!isF && !isE) return false;
      if ((isF && e.faction === tag) || (isE && e.element === tag)) return false;
      const was = isF ? e.faction : e.element;
      if (isF) e.faction = tag; else e.element = tag;
      log(run, BASE[e.id].name + ' is now ' + tag + ' instead of ' + was + '.');
    } else if (ev.kind === 'upgrade') {
      if (!ev.keys.includes(e.key) || !headStart(run, e)) return false;
    } else return false;
    run.event = null; run.phase = 'map'; return true;
  }
  function upgradeNode(run, key) {
    if (run.phase !== 'upgrade') return false;
    const e = entry(run, key); if (!e || !upgradable(run).includes(key) || !headStart(run, e, NAMES.upgradeNode)) return false;
    run.phase = 'map'; return true;
  }
  // ---- a rest site (Evan, 2026-12-19: "Both"): choose one of a life back, a free head start, or a market ----
  // what can be chosen right now: a life only while one is missing, a head start only while a pool building can take one
  const campOptions = run => ({ life: run.lives < RUN_CFG.lives, head: upgradable(run).length > 0, shop: true });
  function campChoose(run, choice, key) {
    if (run.phase !== 'camp') return false;
    if (choice === 'life') {
      if (run.lives >= RUN_CFG.lives) return false;
      run.lives = Math.min(RUN_CFG.lives, run.lives + RUN_CFG.campLife);
      log(run, 'Rested at the ' + NAMES.camp + ': a life back (' + run.lives + ' of ' + RUN_CFG.lives + ').');
    } else if (choice === 'head') {
      if (!headStart(run, entry(run, key), NAMES.camp)) return false;
    } else if (choice === 'shop') { // a market like a shop stop; leaving it goes back to the map
      run.shop = makeShop(run); run.shop.camp = true; run.phase = 'shop';
      log(run, 'Traded at the ' + NAMES.camp + '.'); return true;
    } else return false;
    run.phase = 'map'; return true;
  }
  function leave(run) {
    if (run.phase === 'start-shop') { // the run begins: crowns you didn't spend are lost (Evan: "Spend it or lose it")
      if (!canStart(run)) return false;
      if (run.crowns) log(run, 'Lost ' + run.crowns + ' unspent ' + NAMES.currency + '.');
      run.crowns = 0; run.shop = null; run.phase = 'map'; return true;
    }
    if (run.phase !== 'shop' && run.phase !== 'event' && run.phase !== 'upgrade' && run.phase !== 'camp') return false;
    run.shop = null; run.event = null; run.phase = 'map'; return true;
  }

  // ---- new run ----
  function newRun(seed) {
    seed = (seed == null ? Math.floor(Math.random() * 1e9) : seed) >>> 0;
    const run = {
      v: 1, seed, rng: seed ^ 0x5bd1e995, phase: 'start-shop', lives: RUN_CFG.lives, crowns: RUN_CFG.startCrowns,
      pool: [], bag: { open: Bag.startOpen() }, nextKey: 1, relics: [], tower: { hp: 0, dmg: 0, bought: 0 },
      map: null, at: null, visited: [], offer: null, shop: null, event: null,
      battles: { won: 0, lost: 0 }, result: null, log: [], stats: { crownsEarned: 0 },
    };
    run.map = makeMap(run);
    openStartShop(run);
    return run;
  }

  const Run = {
    RUN_CFG, NAMES, RELICS, BOSS_RULES, bossRule, newRun, pick, skip, reroll, reachable, node, travel, battleSetup, finishBattle, beatArmor, settleReload,
    shopBuy, shopSell, sellValue, shopReroll, buyBlock, canStart, upgradeSave, eventChoose, upgradeNode, campChoose, campOptions, isFight, leave, defFor, describeRelic, describeHeadStart, headOf,
    battleDefs, hasRoll, rollScore, rollRank, statRank, offerDef, needsRoom, canSell, arrange, upgradable, entry, tagBonus, relicRules, dropLostRelics, RULE_RELICS, defForId, makeEnemy, towerPrice,
  };
  if (inNode) module.exports = Run; else root.Run = Run;
})(typeof window !== 'undefined' ? window : globalThis);
