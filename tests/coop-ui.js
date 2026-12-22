// Headless test of co-op through the real pages: 2, 3 and 4 browser windows (jsdom) in one process, joined by a
// stand-in for PeerJS that passes messages between them. It plays whole runs through the screens: the room code,
// the starting shops, voting on the map, loadouts and ready-up, battles streamed from the host, a player leaving,
// and the host closing the room. Fails on any uncaught error or console.error.
// Needs jsdom, like ui-smoke.js:  JSDOM_PATH=/home/claude/scratch/node_modules/jsdom node tests/coop-ui.js
const fs = require('fs'), path = require('path');
const { JSDOM, VirtualConsole } = require(process.env.JSDOM_PATH || '/home/claude/scratch/node_modules/jsdom');
const SRC = path.join(__dirname, '..', 'src');
const errors = [];
const sleep = ms => new Promise(r => setTimeout(r, ms));
function check(cond, msg) { if (!cond) throw new Error('check failed: ' + msg); }

// ---- a stand-in for PeerJS: peers by id in one registry, connections pass strings with a small delay ----
const registry = new Map();
class Emitter { constructor() { this.h = {}; } on(e, f) { (this.h[e] = this.h[e] || []).push(f); } emit(e, ...a) { (this.h[e] || []).slice().forEach(f => f(...a)); } }
class Conn extends Emitter {
  constructor() { super(); this.open = false; }
  send(d) { if (!this.open) return; const o = this.other; check(typeof d === 'string', 'messages are strings'); setTimeout(() => { if (o.open) o.emit('data', d); }, 2); }
  close() { if (!this.open) return; this.open = false; this.other.open = false; const o = this.other; setTimeout(() => { this.emit('close'); o.emit('close'); }, 2); }
}
class FakePeer extends Emitter {
  constructor(id) {
    super(); this.id = id || 'anon-' + Math.random().toString(36).slice(2); this.dead = false; this.conns = [];
    setTimeout(() => { if (registry.has(this.id)) return this.emit('error', { type: 'unavailable-id' }); registry.set(this.id, this); this.emit('open', this.id); }, 5);
  }
  connect(id) {
    const a = new Conn(), b = new Conn(); a.other = b; b.other = a; this.conns.push(a);
    setTimeout(() => {
      const t = registry.get(id); if (!t || t.dead) return this.emit('error', { type: 'peer-unavailable' });
      t.conns.push(b); t.emit('connection', b);
      setTimeout(() => { a.open = b.open = true; a.emit('open'); b.emit('open'); }, 3);
    }, 5);
    return a;
  }
  destroy() { this.dead = true; if (registry.get(this.id) === this) registry.delete(this.id); this.conns.forEach(c => c.close()); }
}

function inlineHtml() {
  return fs.readFileSync(path.join(SRC, 'index.html'), 'utf8')
    .replace(/<script src="([^"]+)"><\/script>/g, (m, f) => '<script>' + fs.readFileSync(path.join(SRC, f), 'utf8').replace(/<\/script>/g, '<\\/script>') + '</script>');
}
const HTML = inlineHtml();
function boot(seed, tag) {
  const vc = new VirtualConsole();
  vc.on('error', (...a) => errors.push(tag + ' console.error: ' + a.join(' ')));
  vc.on('jsdomError', e => errors.push(tag + ' uncaught: ' + (e.stack || e.message)));
  const dom = new JSDOM(HTML, {
    url: 'https://tug-of-war.test/', runScripts: 'dangerously', pretendToBeVisual: true, virtualConsole: vc,
    beforeParse(w) {
      const ctx = new Proxy({}, { get: (t, k) => k in t ? t[k] : (k === 'measureText' ? () => ({ width: 10 }) : () => {}), set: (t, k, v) => { t[k] = v; return true; } });
      w.HTMLCanvasElement.prototype.getContext = () => ctx;
      w.HTMLCanvasElement.prototype.toDataURL = () => 'data:image/png;base64,';
      w.scrollTo = () => {};
      let a = seed >>> 0; w.Math.random = () => { a = (a + 0x6D2B79F5) | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
      Object.defineProperty(w, 'innerHeight', { value: 844 }); Object.defineProperty(w, 'innerWidth', { value: 390 });
      w.Peer = FakePeer;
    },
  });
  const w = dom.window, d = w.document, $ = id => d.getElementById(id);
  return { dom, w, d, $, tag, shown: id => !$(id).hidden, R: () => w.__run, click(e, what) { check(e, tag + ': ' + (what || 'element') + ' exists'); check(!e.disabled, tag + ': enabled: ' + e.textContent); e.click(); } };
}
async function until(cond, what, ms = 8000) { for (let t = 0; t < ms; t += 20) { if (cond()) return; await sleep(20); } throw new Error('timed out waiting for ' + what); }
function type(P, id, v) { const i = P.$(id); i.value = v; i.dispatchEvent(new P.w.Event('input')); }

// one step on whatever screen this player sees; returns true when it did something
function step(P) {
  const run = P.R(); if (!run || !run.coop) return false;
  const c = run.coop, $ = P.$;
  if (P.shown('screenRun') && !$('runBody').querySelector('.banner')) return false;
  if (P.shown('screenRun') && run.phase === 'reward') { const m = !$('runModal').hidden && [...$('runModalBox').querySelectorAll('button')].find(x => /^Skip/.test(x.textContent)); if (m) { m.click(); return true; } const t = $('runBody').querySelector('.take') || $('btnSkip'); if (t && !t.disabled) { t.click(); return true; } }
  if (P.shown('screenRun') && run.phase === 'start-shop') { // each player's own starting shop: buy what fits, then begin
    const i = run.shop.items.findIndex((it, k) => !P.w.Run.buyBlock(run, k)), b = $('btnBeginRun');
    if (i >= 0) { P.d.querySelectorAll('#runBody .startWares .wt')[i].click(); P.d.querySelector('#runBody .startWares button[data-shop]').click(); return true; }
    if (b && !b.disabled) { b.click(); return true; }
    return false;
  }
  if (P.shown('screenRun') && ['shop', 'event', 'upgrade'].includes(run.phase) && c.phase === 'prep') { const b = $('btnLeaveNode'); if (b) { b.click(); return true; } }
  if (P.shown('screenMap') && (c.phase === 'prep' || c.phase === 'vote') && c.votes[c.me] == null && run.phase === 'map') {
    const reach = P.w.Run.reachable(run); if (!reach.length) return false;
    const id = reach[(c.me + c.battle) % reach.length];
    P.d.querySelector(`#mapField .node[data-node="${id}"]`).click();
    const b = $('btnTravel'); check(/Vote/.test(b.textContent), P.tag + ': the map offers a vote, not travel'); b.click(); return true;
  }
  if (P.shown('screenLoadout') && c.phase === 'loadout' && !c.ready[c.me]) {
    if ($('btnStart').disabled) P.d.querySelector('#cards .card .pick').click();
    $('btnStart').click(); return true;
  }
  return false;
}

async function play(n, opts) {
  registry.clear(); errors.length = 0;
  const names = ['Ana', 'Ben', 'Cy', 'Dee'].slice(0, n);
  const P = names.map((nm, i) => boot(1000 * n + i * 17 + 1, nm));
  const H = P[0];
  // the host opens a room
  H.click(H.$('btnCoop'), 'Co-op button'); check(H.shown('screenCoop'), 'co-op screen');
  type(H, 'coopName', 'Ana'); H.click(H.$('btnHost'), 'Host button');
  await until(() => /^[A-Z]{4}$/.test(H.$('coopCodeShow').textContent), 'a room code');
  const code = H.$('coopCodeShow').textContent;
  check(H.$('btnCoopStart').disabled, 'start waits for a second player');
  // the others join with the code (one with a wrong code first)
  for (let i = 1; i < n; i++) {
    const C = P[i]; C.click(C.$('btnCoop')); type(C, 'coopName', names[i]);
    if (i === 1) {
      type(C, 'coopCode', 'ZZZZ'); C.click(C.$('btnJoin'));
      await until(() => /No room with that code/.test(C.$('coopBox').textContent), 'a wrong code is refused');
    }
    type(C, 'coopCode', code.toLowerCase()); C.click(C.$('btnJoin'));
    await until(() => C.$('coopBox').querySelectorAll('.coopPl:not(.empty)').length === i + 1, names[i] + ' sees the room');
  }
  await until(() => H.$('coopBox').querySelectorAll('.coopPl:not(.empty)').length === n && /Start the run/.test(H.$('btnCoopStart').textContent), 'host sees everyone');
  check(H.$('coopBox').textContent.includes(names[n - 1]), 'host lists the names');
  H.click(H.$('btnCoopStart'), 'Start the run');
  await until(() => P.every(p => p.R() && p.R().coop && p.shown('screenRun')), 'everyone in the run');
  P.forEach((p, i) => { check(p.R().coop.me === i && p.R().coop.n === n, p.tag + ' has the right seat'); check(!p.$('coopStrip').hidden && p.$('coopStrip').querySelectorAll('.p').length === n, p.tag + ' sees the team strip'); });
  { // the Colourblind-safe team colours swap the player colours on that device only
    const p = P[n - 1], ring = () => p.$('coopStrip').querySelector('.p .ring').style.color.replace(/\s/g, '');
    const before = ring(); p.w.GameAccess.settings.colors = 'safe'; p.w.dispatchEvent(new p.w.CustomEvent('access-change', { detail: { colors: true } }));
    check(ring() !== before && /240,228,66|f0e442/i.test(ring()), p.tag + ' sees the colourblind-safe player colours');
    check(p.$('btnCoopBack') == null || p.$('btnCoopBack').dataset.pad === 'back', 'back button answers a controller');
    p.w.GameAccess.settings.colors = 'standard'; p.w.dispatchEvent(new p.w.CustomEvent('access-change', { detail: { colors: true } }));
  }

  { // everyone shops on their own: their own wares, crowns, reroll and deck
    check(P.every(p => p.R().phase === 'start-shop' && p.R().crowns === 160 && p.d.querySelectorAll('#runBody .startWares .card').length === 8), 'each player has a starting shop');
    const ids = p => p.R().shop.items.map(x => x.id).join(), A = P[n - 1], was = P.map(ids);
    check(was[0] !== was[n - 1], 'the stocks differ');
    A.click(A.$('btnRerollB'), 'Free reroll'); await until(() => ids(A) !== was[n - 1] && !A.$('btnRerollB'), 'the reroll arrives');
    check(P.slice(0, -1).every((p, i) => ids(p) === was[i] && p.$('btnRerollB')), 'only that shop is rerolled');
    const i = A.R().shop.items.findIndex((it, k) => A.w.Game.DEF[it.id].kind === 'spawner' && !A.w.Run.buyBlock(A.R(), k));
    A.d.querySelectorAll('#runBody .startWares .wt')[i].click(); A.click(A.d.querySelector('#runBody .startWares button[data-shop]'), 'Buy');
    await until(() => A.R().pool.length === 1 && A.R().crowns < 160 && A.d.querySelector('#runBody .bag .bp'), 'the purchase arrives');
    check(P.slice(0, -1).every(p => p.R().pool.length === 0 && p.R().crowns === 160 && p.$('btnBeginRun').disabled), 'nobody else paid for it');
    { // moving it about reaches the host, and only that player's grid changes
      const v = A.w.__runUi.bag(), k = A.R().pool[0].key, was = A.R().pool[0].at + ''; v.box.focus(); v.choose(k); v.pad('press'); check(v.held, 'lifted'); for (let j = 0; j < 9 && v.held; j++) { v.pad(j < 2 ? 'right' : 'down'); if (j > 0) v.pad('press'); }
      if (v.held) v.pad('back'); else await until(() => A.R().pool[0].at + '' !== was, 'the move comes back from the host');
      check(A.d.querySelectorAll('#runBody .bag .bp').length === 1, 'and the screen was not drawn again'); }
    A.click(A.$('btnBeginRun')); check(/^Lose \d+ crowns\?$/.test(A.$('btnBeginRun').textContent) && A.R().phase === 'start-shop', 'the warning shows in co-op');
    A.click(A.$('btnBeginRun')); await until(() => A.R().phase === 'map' && A.R().crowns === 0, 'that player begins');
    check(H.R().phase === 'start-shop', 'the host still shops');
  }
  const outcomes = opts.outcomes, log = [];
  let battles = 0, left = null;
  while (battles < outcomes.length) {
    const live = P.filter(p => p !== left);
    if (H.R().coop.phase === 'over') break;
    // a player leaves after the second battle (when asked)
    if (opts.leave && battles === 2 && !left) {
      const L = P[opts.leave]; L.click(L.$('hudMenu'), 'menu'); L.click(L.$('btnCoopLeave'), 'Leave the room'); left = L;
      check(L.shown('screenTitle'), 'the leaver is back at the title');
      await until(() => H.R().coop.away[opts.leave], 'host sees the player leave');
      continue;
    }
    if (live.some(step)) { await sleep(25); continue; }
    // a battle: everyone gets the battle screen
    if (H.R().coop.phase === 'battle' || H.shown('screenBattle')) {
      await until(() => live.every(p => p.shown('screenBattle') && p.w.__demo.st), 'everyone on the battle screen');
      const hs = H.w.__demo.st;
      check(hs.players === n && hs.sides.length === 2 * n, 'the host battle has one base a player');
      if (n > 1) check(hs.laneHalf > H.w.DATA.CFG.laneHalf, 'the co-op lane is wider');
      if (battles === 0) {
        // each player places a building on their own grid; the host's battle gets every one
        for (const p of live) {
          const side = p.w.__demo.st.sides[2 * p.R().coop.me], cards = [...p.d.querySelectorAll('#menu .bc')];
          const k0 = side.loadout.findIndex((d, k) => d.kind === 'spawner' && !cards[k].classList.contains('poor')); // a spawner, so units come
          const card = cards[k0 >= 0 ? k0 : cards.findIndex(b => !b.classList.contains('poor'))]; check(card, p.tag + ' can afford a building');
          if (card.getAttribute('aria-pressed') !== 'true') card.click();
          const mine = () => p.w.__demo.st.sides[2 * p.R().coop.me].placed.length;
          for (let k = 0; k < 40 && !mine(); k++) { const cell = p.d.querySelectorAll('#grid button.cell')[k]; if (cell) cell.click(); }
          check(mine() === 1, p.tag + ' placed a building');
        }
        await until(() => live.every(p => hs.sides[2 * p.R().coop.me].placed.length === 1), 'the host has everyone\'s buildings');
        await until(() => live.every(p => p.w.__demo.st.sides[2 * p.R().coop.me].placed.length === 1), 'each player sees their building');
        // ready-up: the round starts only when everyone is ready
        for (const p of live.slice(0, -1)) p.click(p.$('btnRound'), 'ready');
        await sleep(80); check(hs.phase === 'build', 'the round waits for the last player');
        live[live.length - 1].click(live[live.length - 1].$('btnRound'), 'ready');
        await until(() => hs.phase === 'combat', 'the round starts');
        await until(() => live.slice(1).every(p => p.w.__demo.st.phase === 'combat' && p.w.__demo.st.units.length > 0), 'the others see the units', 12000);
        const spawns = live.slice(1).filter(p => hs.sides[2 * p.R().coop.me].placed.some(b => b.def.kind === 'spawner'));
        await until(() => spawns.every(p => p.w.__demo.st.units.some(u => u.side === 0 && u.owner === 2 * p.R().coop.me)), 'players with a spawner see their own units', 12000);
        const mine = spawns.map(p => p.w.__demo.st.units.filter(u => u.side === 0 && u.owner === 2 * p.R().coop.me).length);
        check(spawns.length > 0, 'at least one player has a spawner');
        log.push('streamed units ' + live.map(p => p.w.__demo.st.units.length).join('/'));
        check(mine.every(k => k > 0), 'each player sees their own units');
      } else {
        for (const p of live) p.click(p.$('btnRound'), 'ready');
        await until(() => hs.phase === 'combat', 'the round starts');
      }
      const win = outcomes[battles] === 'win';
      hs.sides[win ? 1 : 0].towerHp = 0; H.w.Game.tick(hs, 0.05);
      await until(() => live.every(p => p.shown('screenReport') && p.$('btnContinue')), 'everyone sees the report', 10000);
      check(live.every(p => /Your team/.test(p.$('report').textContent)), 'the report has the team table');
      battles++;
      for (const p of live) p.click(p.$('btnContinue'), 'Continue');
      await until(() => H.R().coop.battles.won + H.R().coop.battles.lost === battles, 'the result counts');
      log.push((win ? 'won' : 'lost') + ' (lives ' + H.R().lives + ')');
      continue;
    }
    await sleep(40);
  }
  if (opts.end === 'host-leaves') {
    const C = P.find(p => p !== H && p !== left);
    H.click(H.$('hudMenu')); H.click(H.$('btnCoopLeave'), 'Close the room');
    await until(() => C.shown('screenTitle') && /closed the room/.test(C.$('titleNote').textContent), 'the others learn the room closed');
    log.push('host closed the room');
  } else {
    await until(() => P.filter(p => p !== left).every(p => p.R() && p.R().phase === 'over' && p.shown('screenRun')), 'the run ends for everyone', 15000);
    log.push('run ' + H.R().coop.result);
  }
  // shared state: same lives and tower everywhere
  check(errors.length === 0, 'no errors:\n' + errors.join('\n'));
  console.log(n + ' players: ' + log.join(', '));
  P.forEach(p => p.w.close());
}

(async () => {
  await play(2, { outcomes: ['win', 'lose', 'win'], end: 'host-leaves' });
  await play(3, { outcomes: ['win', 'win', 'lose', 'win'], leave: 2, end: 'host-leaves' });
  await play(4, { outcomes: ['lose', 'lose', 'lose'] });
  console.log('coop-ui: all checks passed');
  process.exit(0);
})().catch(e => { console.error(e.stack || e); if (errors.length) console.error(errors.slice(0, 5).join('\n')); process.exit(1); });
