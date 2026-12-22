// Writes godot/data/game_data.json from the old src/ files. Only until src/ goes: from then on the JSON is the source.
// Run: node tools/export-godot-data.js
const fs = require('fs'), path = require('path');
const D = require('../src/data.js');
const R = require('../src/run.js'), B = require('../src/bag.js');
global.DATA = D; require('../src/cards.js');
const txt = list => list.map(r => Object.assign({}, r, typeof r.text === 'function' ? { text: r.text() } : {}));
const mapStraight = +(/const MAP_STRAIGHT = ([0-9.]+)/.exec(fs.readFileSync(path.join(__dirname, '..', 'src', 'run.js'), 'utf8')) || [])[1];
if (!(mapStraight > 0)) throw new Error('MAP_STRAIGHT not found in src/run.js');
const building = b => { const { id, name, faction, element, kind, rarity, cost, shape, w, h, cells, unit, aura, text, paths, ...rest } = b, c = global.Cards.SHORT[id];
  if (Object.keys(rest).length) throw new Error('new building fields ' + Object.keys(rest));
  return Object.assign({ id, name, faction, element, kind, rarity, cost, shape }, unit ? { unit } : {}, aura ? { aura } : {}, { card: { name: c.a, text: c.d }, text, paths }); };
const out = {
  CFG: D.CFG, COOP_CFG: D.COOP_CFG, TYPE_TABLE: D.TYPE_TABLE, FACTIONS: D.FACTIONS, ELEMENTS: D.ELEMENTS, BONUS_INFO: D.BONUS_INFO,
  BUILDINGS: D.BUILDINGS.map(building), SUMMONS: D.SUMMONS,
  RUN: { RUN_CFG: R.RUN_CFG, BAG: B.CFG, RELICS: txt(R.RELICS), BOSS_RULES: txt(R.BOSS_RULES), NAMES: R.NAMES, MAP_STRAIGHT: mapStraight },
};
// one line for whatever fits on one, so a building or a number is easy to find and a change shows as one line
const flat = v => Array.isArray(v) ? '[' + v.map(flat).join(', ') + ']' : v && typeof v === 'object' ? '{' + Object.keys(v).filter(k => v[k] !== undefined).map(k => JSON.stringify(k) + ': ' + flat(v[k])).join(', ') + '}' : JSON.stringify(v);
function lay(v, pad, before) {
  const s = flat(v); if (!v || typeof v !== 'object' || pad && pad.length + before + s.length <= 210) return s;
  const p = pad + ' ', L = Array.isArray(v) ? v.map(x => p + lay(x, p, 0)) : Object.keys(v).filter(k => v[k] !== undefined).map(k => p + JSON.stringify(k) + ': ' + lay(v[k], p, k.length + 4));
  return (Array.isArray(v) ? '[' : '{') + '\n' + L.join(',\n') + '\n' + pad + (Array.isArray(v) ? ']' : '}');
}
const text = lay(out, '', 0) + '\n';
if (JSON.stringify(JSON.parse(text)) !== JSON.stringify(out)) throw new Error('layout');
const file = path.join(__dirname, '..', 'godot', 'data', 'game_data.json');
if (process.argv.includes('--check')) { if (fs.readFileSync(file, 'utf8') !== text) { console.error('game_data.json is out of date'); process.exit(1); } process.exit(0); }
fs.writeFileSync(file, text); console.log('wrote', text.split('\n').length, 'lines');
