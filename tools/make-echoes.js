// Makes src/echoes-training.js: training Echoes recorded by the test bot, for the web demo before Echoes are shared.
// Run it again whenever the rules change (tests/echoes.js fails when the file no longer replays).
// Usage: node tools/make-echoes.js [runs]
const fs = require('fs'), path = require('path');
const Echo = require('../src/echo.js'); const { playRun } = require('./echo-bot.js');
const RUNS = +process.argv[2] || 150, PER_FLOOR = 8; // placeholders: bot runs played, Echoes kept per floor

// made-up names for the training Echoes (Claude made these up)
const NAMES = ['Ashen Pilgrim', 'Bramble Knight', 'Copper Warden', 'Dusk Tinker', 'Ember Widow', 'Fallow King', 'Gloam Rider', 'Hollow Bard',
  'Iron Abbess', 'Juniper Hex', 'Kestrel Duke', 'Lantern Monk', 'Moss Baron', 'Nettle Queen', 'Oakheart', 'Pale Ferryman', 'Quill Marshal',
  'Rook of Embers', 'Saltmarsh Witch', 'Thistle Captain', 'Umber Sage', 'Vesper Lark', 'Wicker Prince', 'Yew Sentinel', 'Zephyr Smith'];

const all = [];
for (let s = 1; s <= RUNS; s++) playRun(500000 + s, { training: true, at: 0, name: () => NAMES[s % NAMES.length], onEcho: rec => all.push(rec) });
// per floor, keep Echoes spread across the strength range, so most strengths find a match
const keep = [];
const floors = [...new Set(all.map(e => e.floor))].sort((a, b) => a - b);
for (const f of floors) {
  const c = all.filter(e => e.floor === f).sort((a, b) => a.strength - b.strength || (a.id < b.id ? -1 : 1));
  if (c.length <= PER_FLOOR) { keep.push(...c); continue; }
  for (let i = 0; i < PER_FLOOR; i++) keep.push(c[Math.round(i * (c.length - 1) / (PER_FLOOR - 1))]);
}
const bad = keep.map(e => [e.id, Echo.check(e)]).filter(x => !x[1].ok);
if (bad.length) throw new Error('training Echoes that do not replay: ' + bad.map(x => x[0] + ' ' + x[1].why).join(', '));
const out = '// Training Echoes made by the test bot (tools/make-echoes.js). Generated file: do not edit by hand.\n' +
  '// Rules version ' + Echo.rulesVersion() + ', ' + keep.length + ' Echoes from ' + RUNS + ' bot runs.\n' +
  '(function (root) {\n  const E = ' + JSON.stringify(keep) + ';\n' +
  "  if (typeof module !== 'undefined' && module.exports) module.exports = E; else root.ECHOES_TRAINING = E;\n" +
  "})(typeof window !== 'undefined' ? window : globalThis);\n";
fs.writeFileSync(path.join(__dirname, '..', 'src', 'echoes-training.js'), out);
console.log(`kept ${keep.length} of ${all.length} Echoes (${(out.length / 1024).toFixed(0)} KB); per floor:`,
  floors.map(f => f + ':' + keep.filter(e => e.floor === f).length).join(' '));
