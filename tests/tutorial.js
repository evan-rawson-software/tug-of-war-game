// Headless check of the new-player Guide (src/tutorial.js) in jsdom. Needs jsdom, like ui-smoke.js:
//   JSDOM_PATH=/path/to/node_modules/jsdom node tests/tutorial.js
// jsdom has no layout, so every element gets a fake box; this checks the logic (chapters, steps, Skip, saving, replay), not the look.
const path = require('path'), fs = require('fs');
const { JSDOM, ResourceLoader, VirtualConsole } = require(process.env.JSDOM_PATH || '/home/claude/scratch/node_modules/jsdom');
const SRC = path.join(__dirname, '..', 'src');
class Local extends ResourceLoader { fetch(url, o) { if (url.startsWith('http://game.test/')) { const f = path.join(SRC, url.slice(17).split('?')[0]); return Promise.resolve(fs.existsSync(f) ? fs.readFileSync(f) : Buffer.from('')); } return Promise.resolve(Buffer.from('')); } }
const sleep = ms => new Promise(r => setTimeout(r, ms));
let errors = [];
async function open(storage) {
  const vc = new VirtualConsole(); vc.on('jsdomError', e => { if (process.env.DBG) console.log(e.stack||e.message); if (!/Could not load script|Not implemented|getContext|lane3d/.test(e.message)) errors.push(e.message); });
  const dom = await JSDOM.fromFile(path.join(SRC, 'index.html'), { url: 'http://game.test/index.html', runScripts: 'dangerously', resources: new Local(), pretendToBeVisual: true, virtualConsole: vc,
    beforeParse(w) {
      w.Element.prototype.getBoundingClientRect = function () { return { left: 10, top: 100, right: 200, bottom: 150, width: 190, height: 50, x: 10, y: 100 }; };
      w.Element.prototype.scrollIntoView = function () {};
      w.HTMLCanvasElement.prototype.getContext = function () { return new Proxy({}, { get: (t, k) => k === 'measureText' ? () => ({ width: 10 }) : (typeof k === 'string' ? (t[k] !== undefined ? t[k] : () => {}) : undefined), set: (t, k, v) => { t[k] = v; return true; } }); };
      if (storage) for (const [k, v] of Object.entries(storage)) w.localStorage.setItem(k, v);
    } });
  await sleep(700);
  return dom.window;
}
const card = w => w.document.getElementById('tutCard');
const layerOn = w => { const l = w.document.getElementById('tutLayer'); return !!l && !l.hidden; };
const h = w => card(w) && card(w).querySelector('h3').textContent;
const click = (w, el) => el.dispatchEvent(new w.MouseEvent('click', { bubbles: true }));
let fails = 0; const ok = (c, m) => { console.log((c ? 'ok   ' : 'FAIL ') + m); if (!c) fails++; };
(async () => {
  let w = await open();
  ok(layerOn(w), 'guide shows on first visit to the title');
  ok(h(w) === 'Welcome to Tug of War', 'first step: ' + h(w));
  click(w, card(w).querySelector('.tutNext')); await sleep(50);
  ok(h(w) === 'This guide', 'Next moves on: ' + h(w));
  click(w, card(w).querySelector('.tutNext')); await sleep(50);
  ok(h(w) === 'Start a run', 'third step: ' + h(w));
  click(w, w.document.getElementById('btnNewRun')); await sleep(800);
  ok(w.document.body.dataset.tutScreen === 'draft', 'tapping New run starts a run on the draft');
  ok(layerOn(w) && card(w).querySelector('h3').textContent === 'Starting draft', 'draft chapter starts: ' + h(w));
  const seen = JSON.parse(w.localStorage.getItem('tow.tutorial')).seen;
  ok(seen.includes('welcome') && seen.includes('draft'), 'progress saved: ' + seen);
  click(w, card(w).querySelector('.tutNext')); await sleep(50);
  ok(h(w) === 'Free reroll', 'reroll step shown at the start draft: ' + h(w));
  click(w, card(w).querySelector('.tutNext')); await sleep(50);
  const take = w.document.querySelector('#runBody .offer .card .take');
  click(w, take); await sleep(800);
  ok(!layerOn(w) || h(w) !== 'Starting draft', 'taking a building ends the draft chapter');
  // pick the rest of the start draft
  for (let i = 0; i < 5 && w.document.body.dataset.tutScreen === 'draft'; i++) { click(w, w.document.querySelector('#runBody .offer .card .take')); await sleep(400); }
  ok(w.document.body.dataset.tutScreen === 'map', 'draft done, on the map');
  await sleep(500);
  ok(layerOn(w) && h(w) === 'Lives', 'map chapter starts: ' + h(w));
  // skip all
  click(w, card(w).querySelector('.tutSkip')); await sleep(400);
  ok(!layerOn(w), 'Skip hides the guide');
  ok(JSON.parse(w.localStorage.getItem('tow.tutorial')).done === true, 'Skip is remembered');
  ok(errors.length === 0, 'no page errors during the run' + (errors.length ? ': ' + errors.join(' | ') : ''));
  const store = { 'tow.tutorial': w.localStorage.getItem('tow.tutorial') };
  w.close();
  w = await open(store);
  ok(!layerOn(w), 'after Skip, a reload shows nothing');
  // replay from Settings
  click(w, w.document.getElementById('btnSettings')); await sleep(200);
  const rb = w.document.getElementById('tutReplay');
  ok(!!rb, 'Settings has Replay the tutorial');
  click(w, rb); await sleep(500);
  ok(w.document.getElementById('gaSettings').hidden, 'replay closes Settings');
  ok(layerOn(w) && h(w) === 'Welcome to Tug of War', 'replay starts the guide again: ' + h(w));
  console.log(fails ? fails + ' failed' : 'all passed');
  process.exit(fails ? 1 : 0);
})();
