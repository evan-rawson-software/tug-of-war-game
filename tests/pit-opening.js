const D = require('../src/data.js'); const G = require('../src/sim.js');
function firstSpot(side, def) { for (let t = 0; t < G.turns(def); t++) for (let y = 0; y < G.CFG.gridH; y++) for (let x = 0; x < G.CFG.gridW; x++) if (G.canPlace(side, def, x, y, t)) return [x, y, t]; return null; }
function buy(st, id) { const side = st.sides[0], def = G.DEF[id]; if (side.gold < def.cost) return false; const s = firstSpot(side, def); return s ? !!G.place(st, 0, id, s[0], s[1], s[2]) : false; }
const ids = ['o_fire', 'o_light', 'd_light', 'de_fire', 'd_frost', 'h_storm'];
const order = ['o_fire', 'h_storm', 'o_light', 'de_fire', 'o_fire', 'o_light', 'o_fire', 'o_fire', 'o_light', 'o_fire'];
let res = [];
for (let seed = 100; seed < 112; seed++) {
  const st = G.newBattle(ids, G.rollEnemy(seed)); let i = 0;
  while (st.phase !== 'over' && st.round < 40) {
    while (i < order.length && buy(st, order[i])) i++;
    if (i >= order.length) { for (const b of st.sides[0].placed) G.upgrade(st, 0, b.uid, G.bestPath(st, 0, b)); } // the 4th level picks its path
    G.startRound(st); while (st.phase === 'combat') G.tick(st, 0.05);
  }
  const p = st.sides[0], tot = p.placed.reduce((a, b) => a + b.dmgDone, 0), pit = p.placed.filter(b => b.def.id === 'o_fire').reduce((a, b) => a + b.dmgDone, 0);
  res.push((st.winner === 0 ? 'W' : 'L') + st.round + ' pit ' + Math.round(100 * pit / Math.max(1, tot)) + '% vs ' + st.enemy.factions.join('+'));
}
console.log(res.join('\n'));
