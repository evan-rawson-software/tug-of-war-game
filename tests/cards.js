// Checks the short card text in src/cards.js against the buildings in src/data.js:
// every building has a short ability line, and every number on a card (short line, full text, both paths), a bonus, a relic
// or a boss rule is the one the rules use, so a balance change that leaves a text behind fails here. Also the stat sheet's parts: the unit's name before its ability,
// no icon for spawners or unit types, the two paths side by side, and the drawn footprint.  node tests/cards.js
const path = require('path');
const DATA = require(path.join(__dirname, '..', 'src', 'data.js'));
global.window = global; global.DATA = DATA;
require(path.join(__dirname, '..', 'src', 'cards.js'));
const C = global.Cards;
let bad = 0;
const fail = m => { bad++; console.error('FAIL ' + m); };
DATA.BUILDINGS.forEach(b => {
  const s = C.SHORT[b.id];
  if (!s) return fail(b.id + ': no short text');
  if (!s.d) fail(b.id + ': missing ability line');
  if (s.d.length > 90) fail(b.id + ': ability line is ' + s.d.length + ' characters (keep it under 90)');
  const sh = C.short(b);
  if (sh.d !== s.d) fail(b.id + ': short() did not return the table entry');
});
// ---- every number on a card against the rules ----
// The numbers here come from data.js and, where a rule keeps its number in the sim, from src/sim.js itself, never from the
// text. A text's numbers (and double, triple, third, half) must be exactly these, in any order.
const fs = require('fs'), G = DATA.CFG, simSrc = fs.readFileSync(path.join(__dirname, '..', 'src', 'sim.js'), 'utf8');
const sim = (what, re) => { const m = re.exec(simSrc); if (!m) { fail('the rule for ' + what + ' was not found in sim.js: update its pattern here'); return NaN; } return +m[1]; };
const WORD = { double: 2, triple: 3, third: 3, half: 50 }, pc = x => Math.round(x * 100);
const said = t => (String(t).match(/\d+(?:\.\d+)?|\b(?:double|triple|third|half)\b/gi) || []).map(n => WORD[n.toLowerCase()] || +n);
const order = l => l.slice().sort((a, b) => a - b).join(', ');
const agree = (where, text, want) => { if (order(said(text)) !== order(want)) fail(`${where}: the text says ${order(said(text)) || 'no number'}, the rules say ${order(want) || 'no number'}: "${text}"`); };
const cap = G.splashCap, chill = pc(1 - G.chillSlow), base = id => DATA.BUILDINGS.find(b => b.id === id), tr = id => base(id).unit.traits, au = id => base(id).aura;
const S = {
  mark: pc(sim('Mark', /markT > 0\) m \*= ([\d.]+)/) - 1), sunder: pc(sim('Sunder', /vulnT > 0\) m \*= ([\d.]+)/) - 1), sunderT: sim('Sunder\'s time', /T\.shred\) tgt\.vulnT = (\d+)/),
  weak: pc(1 - sim('Rune of Weakness', /att\.weakT > 0\) m \*= ([\d.]+)/)), weakT: sim('its time', /T\.weaken\) \{ tgt\.weakT = (\d+)/), burnT: sim('Burn\'s time', /T\.burn === true \? (\d+)/),
  pierce: pc(sim('Piercing shot', /T\.piercePct \|\| ([\d.]+)/)), pierceN: sim('Storm arrows', /t\.pierceN = (\d+)/), regen: pc(sim('Regrowth', /maxHp \* \(u\.traits\.regenRate \|\| ([\d.]+)/)),
  finAt: pc(sim('Finisher', /T\.execute && tgt\.hp < tgt\.maxHp \* ([\d.]+)/)), fin: sim('Finisher\'s damage', /T\.execute && [^{]*\{ m \*= (\d+)/),
  kill: pc(sim('Bloodlust', /att\.growth \+ ([\d.]+)\)/)), killMax: pc(sim('Bloodlust\'s cap', /growCap \|\| ([\d.]+)/)), harvest: pc(sim('Soul harvest', /hungerStep \|\| ([\d.]+)/)),
  ramp: pc(sim('Tempest', /T\.ramp\) m \*= 1 \+ ([\d.]+)/)), fling: sim('Flings goblins', /traits\.launch && u\.atk % (\d+)/), chainN: sim('Overcharge', /t\.chainN = (\d+)/),
  clapR: sim('Thunderclap', /T\.clap\) nearestN\(st, tside, tp, (\d+)/), avenge: sim('Avenger', /avengeT > 0\) m \*= (\d+)/), after: sim('Aftershock', /T\.aftershock && u\.nh % (\d+)/),
  dotT: sim('Bleed and Poison darts', /tgt\.dotT = (\d+)/), ashT: sim('Ash cloud', /e\.blindT = (\d+)/), mendN: sim('Mass mend', /massMend \? (\d+)/) - 1, riteT: sim('Dark rite', /a\.riteT = (\d+)/),
  solid: sim('Frozen solid', /T\.frozenSolid && u\.nh % (\d+)/), built: sim('Static shield', /staticShield && tgt\.ramp >= (\d+)/),
};
// building: [the short line, the full text, path A, path B]; one list for both texts when they say the same
const both = l => [l, l], v = (id, p) => base(id).paths[p].v;
const RULES = {
  h_fire: [...both([S.mark]), [cap], [v('h_fire', 'B')]],
  h_frost: [...both([G.challengeEvery, cap, G.challengeTime]), [cap, v('h_frost', 'A')], [pc(v('h_frost', 'B'))]],
  h_storm: [...both([tr('h_storm').charge]), [S.clapR, cap], []],
  h_earth: [...both([tr('h_earth').spears, G.spearsKnock]), [v('h_earth', 'A')], [1 + v('h_earth', 'B')]],
  h_shadow: [...both([]), [v('h_shadow', 'A')].filter(n => n !== 1), []], // Scouting: "one building"
  h_light: [...both([G.consEvery, pc(tr('h_light').consecrate), G.consTime]), [pc(v('h_light', 'A'))], [S.avenge, v('h_light', 'B')]],
  d_fire: [...both([cap]), [v('d_fire', 'A'), cap], [pc(v('d_fire', 'B'))]],
  d_frost: [...both([S.sunder, S.sunderT]), [cap - 1, pc(v('d_frost', 'A'))], [pc(v('d_frost', 'B'))]],
  d_storm: [[1, pc(au('d_storm').traits.chainPct)], [pc(au('d_storm').traits.chainPct)], [S.chainN, 1], [pc(v('d_storm', 'B'))]],
  d_earth: [[tr('d_earth').quake], [cap, tr('d_earth').quake], [S.after, cap, v('d_earth', 'A')], [pc(v('d_earth', 'B'))]],
  d_shadow: [...both([S.weak, S.weakT]), [pc(v('d_shadow', 'A'))], [cap - 1]],
  d_light: [...both([cap, G.breachEvery, tr('d_light').breach]), [v('d_light', 'A')], []],
  e_fire: [...both([S.burnT]), [], []],
  e_frost: [...both([]), [v('e_frost', 'A')], [1 + v('e_frost', 'B')]],
  e_storm: [...both([S.pierce]), [S.pierceN], [pc(v('e_storm', 'B'))]],
  e_earth: [...both([S.regen]), [S.regen, pc(v('e_earth', 'A'))], [pc(v('e_earth', 'B'))]],
  e_shadow: [...both([S.fin, S.finAt]), [v('e_shadow', 'A')], [pc(v('e_shadow', 'B')), S.dotT]],
  e_light: [...both([]), [pc(v('e_light', 'A'))], []],
  o_fire: [[cap, S.fling], [cap], [1 + v('o_fire', 'A')], [v('o_fire', 'B'), cap]],
  o_frost: [...both([G.howlEvery, pc(tr('o_frost').howl), G.howlTime]), [], [pc(v('o_frost', 'B'))]],
  o_storm: [...both([G.harpoonEvery, tr('o_storm').harpoon]), [1 + v('o_storm', 'A')], [v('o_storm', 'B')]],
  o_earth: [...both([S.kill, S.killMax]), [S.killMax, pc(v('o_earth', 'A'))], [pc(v('o_earth', 'B'))]],
  o_shadow: [...both([]), [pc(v('o_shadow', 'A'))], [pc(v('o_shadow', 'B')), S.dotT]],
  o_light: [...both([G.bristleEvery, G.bristleTime, pc(tr('o_light').bristle)]), [pc(v('o_light', 'A')), pc(tr('o_light').bristle)], []],
  u_fire: [...both([cap]), [pc(v('u_fire', 'A')), pc(v('u_fire', 'A'))], [cap, pc(v('u_fire', 'B')), S.ashT]],
  u_frost: [...both([]), [1 + v('u_frost', 'A')], [cap, v('u_frost', 'B')]],
  u_storm: [...both([pc(tr('u_storm').lifesteal)]), [pc(tr('u_storm').lifesteal), pc(v('u_storm', 'A'))], [v('u_storm', 'B')]],
  u_earth: [...both([cap]), [cap], [v('u_earth', 'B'), cap]],
  u_shadow: [...both([S.harvest]), [pc(v('u_shadow', 'A')), S.harvest], [pc(v('u_shadow', 'B'))]],
  u_light: [...both([]), [S.mendN, pc(v('u_light', 'A'))], [pc(v('u_light', 'B')), S.riteT]],
  de_fire: [...both([pc(au('de_fire').dmgMult - 1), pc(1 - au('de_fire').hpMult)]), [pc(au('de_fire').dmgMult - 1), pc(v('de_fire', 'A'))], [pc(v('de_fire', 'B'))]],
  de_frost: [...both([chill]), [S.solid, v('de_frost', 'A')], [pc(v('de_frost', 'B'))]],
  de_storm: [...both([cap, S.ramp]), [], [pc(v('de_storm', 'B')), S.built]],
  de_earth: [...both([]), [pc(v('de_earth', 'A'))], [1 + v('de_earth', 'B')]],
  de_shadow: [...both([pc(tr('de_shadow').hex), G.hexTime]), [], [pc(v('de_shadow', 'B'))]],
  de_light: [...both([pc(tr('de_light').firstMult - 1)]), [v('de_light', 'A')], []],
  b_fire: [...both([]), [v('b_fire', 'A')], [v('b_fire', 'B')]],
  b_frost: [...both([Math.round(1 / G.trampleSmall), G.trampleSlow]), [v('b_frost', 'A')], [pc(v('b_frost', 'B'))]],
  b_storm: [...both([pc(tr('b_storm').mob)]), [pc(tr('b_storm').mob), pc(v('b_storm', 'A'))], [pc(v('b_storm', 'B')), S.ashT]],
  b_earth: [...both([]), [cap, v('b_earth', 'A')], [pc(v('b_earth', 'B'))]],
  b_shadow: [...both([tr('b_shadow').pounce]), [v('b_shadow', 'A')], [tr('b_shadow').pounce + v('b_shadow', 'B')]],
  b_light: [...both([pc(au('b_light').pride)]), [pc(au('b_light').pride), pc(v('b_light', 'A'))], [pc(v('b_light', 'B'))]],
  a_fire: [...both([pc(G.meltAt), G.meltDmg]), [pc(v('a_fire', 'A'))], [v('a_fire', 'B'), cap]],
  a_frost: [...both([pc(G.lockStep), pc(G.lockStep * G.lockMax)]), [5, v('a_frost', 'A')], [pc(v('a_frost', 'B'))]],
  a_storm: [[1, cap, pc(tr('a_storm').relay)], [cap, pc(tr('a_storm').relay)], [pc(v('a_storm', 'A')), pc(tr('a_storm').relay)], [4, v('a_storm', 'B')]],
  a_earth: [...both([]), [pc(v('a_earth', 'A'))], [cap, v('a_earth', 'B')]],
  a_shadow: [...both([]), [pc(v('a_shadow', 'A'))], [v('a_shadow', 'B')]],
  a_light: [...both([pc(au('a_light').traits.charged)]), [v('a_light', 'A')], [pc(v('a_light', 'B'))]],
};
DATA.BUILDINGS.forEach(b => {
  const r = RULES[b.id]; if (!r) return fail(b.id + ': add its numbers to RULES');
  agree(b.id + ' short line', C.SHORT[b.id].d, r[0]); agree(b.id + ' full text', b.text, r[1]);
  agree(b.id + ' path A', b.paths.A.text, r[2]); agree(b.id + ' path B', b.paths.B.text, r[3]);
});
// ---- the faction and element bonuses, the relics and the boss rules ----
const BONUS = {
  Humans: [[pc(1 - G.discipline)], [pc(G.veteran)]], Elves: [[pc(G.swiftness - 1)], [3, 2]], Dwarves: [[pc(1 - G.masterCraft)], [2]], Orcs: [[1], [G.warDrumsEvery]],
  Undead: [[pc(G.reanimChance)], [G.colossusDeaths]], Demons: [[pc(1 - G.terror)], [G.hellgateEvery]], Fire: [[pc(G.wildfirePct), cap - 1], []], Frost: [[chill], [G.shatterStacks, 2]],
  Storm: [[pc(G.chainChance), 2], [G.thunderEvery]], Earth: [[pc(G.stoneskin)], []], Shadow: [[pc(G.evasion)], [2]], Light: [[], []],
  Beastkin: [[pc(G.openStep), pc(G.openCap)], [G.stampedeEvery, G.stampedeTime]], Automata: [[pc(G.assembly)], []],
};
Object.keys(DATA.BONUS_INFO).forEach(k => { agree(k + ' bonus', DATA.BONUS_INFO[k][1], BONUS[k][0]); agree(k + ' bonus at 6', DATA.BONUS_INFO[k][2], BONUS[k][1]); });
const Run = require(path.join(__dirname, '..', 'src', 'run.js')), RELICS = { r_lattice: [G.latticeReach], r_pennant: [pc(G.pennantStep)], r_lone: [G.loneN, G.loneEvery], r_stakes: [G.stakesTiles] };
Run.RELICS.filter(r => r.rule).forEach(r => { agree(r.name, r.text(), RELICS[r.id] || []); agree(r.name + ' label', r.short, RELICS[r.id] || []); });
const BOSS = { swarm: [G.swarmN, pc(G.swarmHp)], laststand: [pc(G.lastStandAt), G.lastStandDmg] };
Run.BOSS_RULES.forEach(r => agree(r.name, r.text(), BOSS[r.id] || []));
// ---- the Godot version shows the same words: it reads them from game_data.json, which must be up to date ----
const godot = JSON.parse(fs.readFileSync(path.join(__dirname, '..', 'godot', 'data', 'game_data.json'), 'utf8')), same = (a, b) => JSON.stringify(a) === JSON.stringify(b);
if (!same(godot.CARD_TEXT, C.SHORT) || !same(godot.BUILDINGS, DATA.BUILDINGS)) fail('the Godot cards are out of date: run node tools/export-godot-data.js');
const echoes = JSON.parse(fs.readFileSync(path.join(__dirname, '..', 'godot', 'data', 'training_echoes.json'), 'utf8')), sha = require('crypto').createHash('sha256').update(fs.readFileSync(path.join(__dirname, '..', 'godot', 'data', 'game_data.json'))).digest('hex');
if (echoes.gameDataSha256 !== sha) fail('the Godot game would drop its training Echoes: run node tools/export-godot-echoes.js after export-godot-data.js');
// ---- the stat sheet ----
DATA.BUILDINGS.forEach(b => {
  // the data may keep or lose the partner fields, and the cards must not mind either way
  const bare = Object.assign({}, b); delete bare.adj; delete bare.adjText; delete bare.auraAdj;
  if (C.sheet(b) !== C.sheet(bare) || C.compact(b) !== C.compact(bare)) fail(b.id + ': the card changes with the partner fields');
  const h = C.sheet(b), text = h.replace(/<[^>]*>/g, ' ');
  if (/partner/i.test(h)) fail(b.id + ': the card still speaks of partners');
  if (/Spawner:|(Melee|Ranged|Caster|Siege|Flying): /.test(h)) fail(b.id + ': an icon for the spawner or the unit type');
  if (/\d×\d/.test(text)) fail(b.id + ': the size is written out');
  if (!/class="ci ft"/.test(h)) fail(b.id + ': no drawn footprint');
  if (b.unit) { const u = h.indexOf('class="un"'), a = h.indexOf('class="ab"'); if (u < 0 || a < 0 || u > a) fail(b.id + ': the unit\'s name does not come before its ability'); }
  if ((h.match(/class="path"/g) || []).length !== 2 || !/class="pair".*class="or">or</.test(h)) fail(b.id + ': the two paths are not side by side');
  if ((C.sheet(b, { path: 'A' }).match(/class="path on"/g) || []).length !== 1) fail(b.id + ': a picked path shows alone');
});
// ---- the footprint's tiles ----
const tiles = (def, turned) => C.cellsOf(def, turned).map(String).sort().join(' ');
const L = '0,0 0,1 1,1';
if (tiles({ w: 2, h: 3 }) !== '0,0 0,1 0,2 1,0 1,1 1,2') fail('a building with no shape fills its rectangle');
if (tiles({ w: 1, h: 2 }, true) !== '0,0 1,0') fail('a turned 1 by 2 lies flat');
[{ cells: [[0, 0], [0, 1], [1, 1]] }, { cells: ['0,0', '0,1', '1,1'] }, { shape: [{ x: 0, y: 0 }, { x: 0, y: 1 }, { x: 1, y: 1 }] }, { shape: ['X.', 'XX'] }]
  .forEach(d => { if (tiles(Object.assign({ w: 2, h: 2 }, d)) !== L) fail('footprint not read from ' + JSON.stringify(d)); });
if (tiles({ cells: [[0, 0], [0, 1], [1, 1]] }, true) !== '0,0 0,1 1,0') fail('a turned L');
Object.keys(C.SHORT).forEach(id => { if (!DATA.BUILDINGS.find(b => b.id === id)) fail('short text for unknown building ' + id); });
console.log(bad ? bad + ' card text problem(s)' : 'cards ok: ' + DATA.BUILDINGS.length + ' buildings have short text that matches data.js');
process.exit(bad ? 1 : 0);
