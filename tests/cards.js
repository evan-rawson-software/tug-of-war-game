// Checks the short card text in src/cards.js against the buildings in src/data.js:
// every building has a short ability line, and every number in a short line also appears in the full
// text it shortens (so a balance change in data.js that leaves cards.js behind fails here).  node tests/cards.js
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
Object.keys(C.SHORT).forEach(id => { if (!DATA.BUILDINGS.find(b => b.id === id)) fail('short text for unknown building ' + id); });
console.log(bad ? bad + ' card text problem(s)' : 'cards ok: ' + DATA.BUILDINGS.length + ' buildings have short text that matches data.js');
process.exit(bad ? 1 : 0);
