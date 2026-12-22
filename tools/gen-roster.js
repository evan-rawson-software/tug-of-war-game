// Writes docs/building-roster.md from src/data.js, so the roster doc always matches the demo.
const path = require('path'), fs = require('fs');
const D = require('../src/data.js'), C = D.CFG;
let o = '# Building roster (generated from src/data.js)\n\nDo not edit by hand: run `node tools/gen-roster.js`. Every number is a placeholder chosen so the demo plays; none is a design decision. All ' + D.BUILDINGS.length + ' buildings are unreviewed first drafts (' + D.BUILDINGS.filter(b => b.kind === 'spawner').length + ' spawners and ' + D.BUILDINGS.filter(b => b.kind === 'aura').length + ' auras; the economy buildings were replaced by spawners on 2026-12-19, and the gold mine is the only income booster). Every building has two upgrade paths, picked at level ' + C.pathLevel + ' in battle (Evan approved the draft on 2026-12-19); their numbers are placeholders.\n\n';
o += '## Demo placeholders\n';
o += '- Round length ' + C.roundTime + ' seconds. Starting gold ' + C.startGold + '. Base income ' + C.baseIncome + ' in round 1, growing by ' + C.incomeGrowth + ' every round.\n';
o += '- Gold mine: +' + C.mineIncome + ' gold a round per level, up to level ' + C.mineMax + '; upgrade costs ' + C.mineBaseCost + ' then +' + C.mineStepCost + ' per level.\n';
o += '- Tower: ' + C.towerHp + ' life, ' + C.towerDmg + ' damage every ' + C.towerIvl + ' seconds, range ' + C.towerRng + '. Upgrade: +' + C.towerUpHp + ' life and +' + C.towerUpDmg + ' damage for the first level, each later level giving ' + C.towerUpDecay * 100 + '% of the one before; costs ' + C.towerUpCost + ' then +' + C.towerUpStep + ' per level, up to level ' + C.towerMax + '.\n';
o += '- Structure armor: Siege deals ' + C.structSiege * 100 + '% to towers, everything else ' + C.structOther * 100 + '%.\n';
o += '- Lane: ' + C.laneLen + ' long and ' + C.laneHalf * 2 + ' wide. Units have body size and cannot overlap on the same layer (ground or air).\n';
o += '- Grid: ' + C.gridW + ' by ' + C.gridH + '. The centre ' + C.gridStart + ' by ' + C.gridStart + ' is open at the start; ' + C.unlockPerRound + ' more tiles open each round in a fixed order.\n';
o += '- Building levels: no cap. Each level adds ' + C.upgradeStat * 100 + '% of base unit health and damage, plus a third of one unit\'s worth spread over the spawner\'s units; upgrades add no units. Level cost is ' + C.upBase * 100 + '% of base price, rising by ' + C.upStep * 100 + '% per level. Auras give affected units +10% health and damage per level.\n';
o += '- Upgrade paths: level ' + C.pathLevel + ' (or arriving at it) picks path A or B for the battle. After the pick each level also adds ' + C.pathGrow * 100 + '% of the path\'s number (placeholder); paths marked "does not grow" have no number to scale. Splash, chain and area effects stay within the ' + C.splashCap + '-enemy splash cap.\n';
o += '- Head starts (run layer): the run\'s upgrades make a pool building arrive one level higher in every battle; they stack on one building up to 2 levels.\n';
o += '- Copy cost: +' + C.copyStep * 100 + '% of base price for each copy already in the base. Selling refunds in full in the phase placed, ' + C.sellLater * 100 + '% later.\n';
o += '- You bring every building you own. Enemy in the demo: two random factions, a pool of 6, reaction delay 1 round, mistake rate 15%.\n\n';
o += '## Count bonuses and level-6 perks (demo numbers)\n';
for (const k in D.BONUS_INFO) o += '- ' + k + ', ' + D.BONUS_INFO[k][0] + ': ' + D.BONUS_INFO[k][1] + '. Level 6: ' + D.BONUS_INFO[k][2] + '.\n';
o += '\n';
for (const f of D.FACTIONS) {
  o += '## ' + f + '\n\n';
  for (const b of D.BUILDINGS.filter(x => x.faction === f)) {
    o += '**' + b.name + '** (' + b.element + ', ' + b.kind + ', ' + b.rarity + ', ' + b.cells.length + ' tile' + (b.cells.length > 1 ? 's' : '') + ', ' + b.cost + ' gold)\n';
    if (b.unit) { const u = b.unit; o += '- Unit: ' + u.n + ' x ' + u.name + ', ' + u.kind + ', ' + u.dt + ' damage, ' + u.at + ' armor. Health ' + u.hp + ', damage ' + u.dmg + ' every ' + u.ivl + 's, range ' + u.rng + ', speed ' + u.spd + '.\n'; }
    o += '- Ability: ' + b.text + '\n' + (b.kind === 'aura' ? '- Support: every spawner it touches deals ' + Math.round(D.CFG.supportDmg * 100) + '% more damage, and ' + Math.round(D.CFG.supportStep * 100) + '% more for each level. Supports on one spawner add up, to at most ' + Math.round(D.CFG.supportCap * 100) + '% more (placeholders).\n' : '');
    for (const p of ['A', 'B']) { const x = b.paths[p]; o += '- Path ' + p + ', ' + x.name + ': ' + x.text + (x.grow ? ' Grows ' + C.pathGrow * 100 + '% of ' + x.v + ' per level after ' + C.pathLevel + (x.growTo ? ', until level ' + x.growTo : '') + '.' : ' Does not grow.') + '\n'; }
    o += '\n';
  }
}
o += '## Summoned units\n';
for (const k in D.SUMMONS) { const u = D.SUMMONS[k]; o += '- ' + u.name + ': ' + u.kind + ', ' + u.dt + ' damage, ' + u.at + ' armor. Health ' + u.hp + ', damage ' + u.dmg + ' every ' + u.ivl + 's.\n'; }
fs.writeFileSync(path.join(__dirname, '..', 'docs', 'building-roster.md'), o);
console.log('wrote docs/building-roster.md');
