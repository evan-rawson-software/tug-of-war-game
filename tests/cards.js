// Checks the short card text in src/cards.js against the buildings in src/data.js:
// every building has a short ability line, and every number in it also appears in the full text it shortens (so a balance
// change in data.js that leaves cards.js behind fails here). Also the stat sheet's parts: the unit's name before its ability,
// no icon for spawners or unit types, no partner line, the two paths side by side, and the drawn footprint.  node tests/cards.js
const path = require('path');
const DATA = require(path.join(__dirname, '..', 'src', 'data.js'));
global.window = global; global.DATA = DATA;
require(path.join(__dirname, '..', 'src', 'cards.js'));
const C = global.Cards;
let bad = 0;
const fail = m => { bad++; console.error('FAIL ' + m); };
const nums = t => (String(t).match(/\d+(?:\.\d+)?/g) || []).filter(n => !['1', '2', '3'].includes(n));
DATA.BUILDINGS.forEach(b => {
  const s = C.SHORT[b.id];
  if (!s) return fail(b.id + ': no short text');
  if (!s.d) fail(b.id + ': missing ability line');
  if (s.d.length > 90) fail(b.id + ': ability line is ' + s.d.length + ' characters (keep it under 90)');
  nums(s.d).forEach(n => { if (!nums(b.text).includes(n)) fail(`${b.id}: ability number ${n} is not in the full text "${b.text}"`); });
  const sh = C.short(b);
  if (sh.d !== s.d) fail(b.id + ': short() did not return the table entry');
});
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
