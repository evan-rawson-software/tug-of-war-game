// Writes godot/data/game_data.json from src/data.js, so the Godot port always uses the browser demo's numbers.
// Run: node tools/export-godot-data.js   (CI runs it with --check and fails if the committed file is stale)
const fs = require('fs'), path = require('path');
const D = require('../src/data.js');
// functions (none in data.js today) are dropped; everything else is copied as is. JSON keeps doubles exact.
const out = {
  TYPE_TABLE: D.TYPE_TABLE, CFG: D.CFG, COOP_CFG: D.COOP_CFG, FACTIONS: D.FACTIONS, ELEMENTS: D.ELEMENTS,
  BONUS_INFO: D.BONUS_INFO, SUMMONS: D.SUMMONS, BUILDINGS: D.BUILDINGS, START_CELLS: D.START_CELLS, UNLOCK_ORDER: D.UNLOCK_ORDER,
};
const text = JSON.stringify(out, null, 1) + '\n';
const file = path.join(__dirname, '..', 'godot', 'data', 'game_data.json');
if (process.argv.includes('--check')) {
  const old = fs.existsSync(file) ? fs.readFileSync(file, 'utf8') : '';
  if (old !== text) { console.error('godot/data/game_data.json is out of date: run node tools/export-godot-data.js'); process.exit(1); }
  console.log('godot data up to date');
} else { fs.writeFileSync(file, text); console.log('wrote', path.relative(process.cwd(), file), text.length, 'bytes'); }
