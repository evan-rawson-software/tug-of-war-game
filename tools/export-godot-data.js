// Writes godot/data/game_data.json from src/data.js (and the cards' short text from src/cards.js), so the Godot port always uses the browser demo's numbers.
// Run: node tools/export-godot-data.js   (CI runs it with --check and fails if the committed file is stale)
const fs = require('fs'), path = require('path');
const D = require('../src/data.js');
const R = require('../src/run.js'), B = require('../src/bag.js');
// the cards' short ability lines (src/cards.js SHORT), so both versions show the same words and numbers
global.DATA = D; require('../src/cards.js');
// relic and boss rule texts are functions in run.js (they read numbers from data.js): export their text as it reads today
const txt = list => list.map(r => Object.assign({}, r, typeof r.text === 'function' ? { text: r.text() } : {}));
// MAP_STRAIGHT only shapes the map and is not exported by run.js, so read it from the source
const mapStraight = +(/const MAP_STRAIGHT = ([0-9.]+)/.exec(fs.readFileSync(path.join(__dirname, '..', 'src', 'run.js'), 'utf8')) || [])[1];
if (!(mapStraight > 0)) throw new Error('MAP_STRAIGHT not found in src/run.js');
// functions (none in data.js today) are dropped; everything else is copied as is. JSON keeps doubles exact.
const out = {
  TYPE_TABLE: D.TYPE_TABLE, CFG: D.CFG, COOP_CFG: D.COOP_CFG, FACTIONS: D.FACTIONS, ELEMENTS: D.ELEMENTS,
  BONUS_INFO: D.BONUS_INFO, SUMMONS: D.SUMMONS, BUILDINGS: D.BUILDINGS, START_CELLS: D.START_CELLS, UNLOCK_ORDER: D.UNLOCK_ORDER,
  CARD_TEXT: global.Cards.SHORT,
  RUN: { RUN_CFG: R.RUN_CFG, NAMES: R.NAMES, RELICS: txt(R.RELICS), BOSS_RULES: txt(R.BOSS_RULES), MAP_STRAIGHT: mapStraight, BAG: B.CFG },
};
const text = JSON.stringify(out, null, 1) + '\n';
const file = path.join(__dirname, '..', 'godot', 'data', 'game_data.json');
if (process.argv.includes('--check')) {
  const old = fs.existsSync(file) ? fs.readFileSync(file, 'utf8') : '';
  if (old !== text) { console.error('godot/data/game_data.json is out of date: run node tools/export-godot-data.js'); process.exit(1); }
  console.log('godot data up to date');
} else { fs.writeFileSync(file, text); console.log('wrote', path.relative(process.cwd(), file), text.length, 'bytes'); }
