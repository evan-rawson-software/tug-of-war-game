// Headless test of src/gamepad.js on a small made-up page: a fake gamepad presses buttons and the test checks focus,
// presses, back, bumpers, sliders, dialogs, scene targets and glyphs. Layout is faked from data-r="left,top,width,height".
// Needs jsdom (not a repo dependency), as tests/ui-smoke.js does:
//   JSDOM_PATH=/home/claude/scratch/node_modules/jsdom node tests/gamepad.js
const fs = require('fs'), path = require('path');
const { JSDOM, VirtualConsole } = require(process.env.JSDOM_PATH || '/home/claude/scratch/node_modules/jsdom');

const PAGE = `<!DOCTYPE html><html><head></head><body>
<div id="app"><section id="screenA">
  <div class="filters" role="group" data-r="10,10,200,30"><button id="f1" data-r="10,10,60,30" aria-pressed="true">All</button><button id="f2" data-r="80,10,60,30" aria-pressed="false">Humans</button><button id="f3" data-r="150,10,60,30" aria-pressed="false">Elves</button></div>
  <button id="c1" data-r="10,60,100,80">Card 1</button><button id="c2" data-r="120,60,100,80">Card 2</button>
  <button id="c3" data-r="10,150,100,80">Card 3</button><button id="c4" data-r="120,150,100,80" disabled>Card 4</button>
  <button id="turn" data-r="230,150,60,30">⟳ Turn</button>
  <button id="x" data-r="300,150,40,30" aria-label="Deselect">✕</button>
  <p id="tip" data-r="10,240,200,20" data-pad-text="Press A on a card">Tap a card</p>
  <div class="dock"><button id="quit" data-r="10,300,60,40">Quit</button><button id="go" class="btn gold" data-r="250,300,90,40">Start battle</button></div>
  <canvas id="cv" data-r="0,400,300,200"></canvas>
</section></div>
<div id="dlg" role="dialog" hidden data-r="0,0,400,400"><input type="range" id="vol" min="0" max="100" step="1" value="50" data-r="20,20,200,30"><button id="done" data-r="20,80,100,40">Done</button></div>
</body></html>`;

const errors = [], log = [];
const vc = new VirtualConsole();
vc.on('error', (...a) => errors.push('console.error: ' + a.join(' ')));
vc.on('warn', (...a) => errors.push('console.warn: ' + a.join(' ')));
vc.on('jsdomError', e => errors.push('uncaught: ' + (e.stack || e.message)));
const pad = { id: 'Xbox 360 Controller (XInput STANDARD GAMEPAD)', mapping: 'standard', buttons: Array.from({ length: 17 }, () => ({ pressed: false, value: 0 })), axes: [0, 0, 0, 0] };
const dom = new JSDOM(PAGE, {
  url: 'https://tug-of-war.test/', runScripts: 'dangerously', pretendToBeVisual: true, virtualConsole: vc,
  beforeParse(w) {
    w.Element.prototype.getBoundingClientRect = function () {
      const v = (this.getAttribute('data-r') || '0,0,0,0').split(',').map(Number);
      return { left: v[0], top: v[1], width: v[2], height: v[3], right: v[0] + v[2], bottom: v[1] + v[3], x: v[0], y: v[1] };
    };
    w.Element.prototype.scrollIntoView = function () {};
    w.scrollBy = (x, y) => log.push('scroll ' + Math.round(x) + ',' + Math.round(y));
    Object.defineProperty(w.navigator, 'getGamepads', { value: () => [pad] });
  },
});
const w = dom.window, d = w.document;
w.eval(fs.readFileSync(path.join(__dirname, '..', 'src', 'gamepad.js'), 'utf8'));
for (const id of ['c1', 'c2', 'c3', 'turn', 'x', 'quit', 'go', 'done', 'f1', 'f2', 'f3']) d.getElementById(id).addEventListener('click', () => log.push('click ' + id));
d.querySelectorAll('.filters button').forEach(b => b.addEventListener('click', () => d.querySelectorAll('.filters button').forEach(o => o.setAttribute('aria-pressed', String(o === b)))));
d.getElementById('done').addEventListener('click', () => { d.getElementById('dlg').hidden = true; });
d.getElementById('vol').addEventListener('change', () => log.push('change vol ' + d.getElementById('vol').value));

const sleep = ms => new Promise(r => setTimeout(r, ms));
const frames = n => new Promise(r => { let k = 0; const f = () => (++k >= n ? r() : w.requestAnimationFrame(f)); w.requestAnimationFrame(f); });
const IDX = { A: 0, B: 1, X: 2, Y: 3, LB: 4, RB: 5, LT: 6, RT: 7, VIEW: 8, MENU: 9, UP: 12, DOWN: 13, LEFT: 14, RIGHT: 15 };
async function tap(name) { pad.buttons[IDX[name]].pressed = true; await frames(2); pad.buttons[IDX[name]].pressed = false; await frames(2); }
const focus = () => (d.activeElement && d.activeElement.id) || '(none)';
function check(c, msg) { if (!c) throw new Error('check failed: ' + msg + ' | focus ' + focus() + ' | log ' + log.slice(-6).join('; ')); }
const last = () => log[log.length - 1];

(async () => {
  await frames(3);
  check(w.Pad && w.Pad.mode === 'pointer', 'starts in pointer mode');
  // first input switches to controller mode and focuses the main button
  await tap('DOWN');
  check(w.Pad.mode === 'pad' && d.body.classList.contains('pad-on'), 'controller mode on');
  check(focus() === 'go', 'default focus is the main action');
  check(d.getElementById('tip').textContent === 'Press A on a card', 'hint text swaps to the controller wording');
  // glyph badges: Start on the main button, B on the close button, Y on Turn, bumpers on the tab row
  await frames(14);
  const g = id => { const s = d.querySelector('#' + id + ' > .padG'); return s && s.textContent; };
  check(g('go') === '☰' && g('x') === 'B' && g('turn') === 'Y', 'glyph badges ' + [g('go'), g('x'), g('turn')]);
  check(d.querySelector('.filters > .padG.padTab').textContent === 'LB / RB', 'bumper badge on the tab row');
  // D-pad moves spatially, skipping disabled buttons
  await tap('LEFT'); check(focus() === 'quit', 'left from Start reaches Quit');
  await tap('UP'); check(focus() === 'c3', 'up from Quit reaches Card 3 (not the hint text)');
  await tap('UP'); check(focus() === 'c1', 'up to Card 1');
  await tap('RIGHT'); check(focus() === 'c2', 'right to Card 2');
  await tap('DOWN'); check(focus() === 'turn' || focus() === 'c3', 'down from Card 2 skips the disabled Card 4');
  await tap('UP'); await tap('UP'); check(focus() === 'f2' || focus() === 'f1' || focus() === 'f3', 'up to the filters');
  // A presses
  await tap('UP'); d.getElementById('c1').focus(); await tap('A'); check(last() === 'click c1', 'A presses the focused button');
  // B, Y, Start
  await tap('B'); check(last() === 'click x', 'B presses the close button');
  await tap('Y'); check(last() === 'click turn', 'Y presses Turn');
  await tap('MENU'); check(last() === 'click go', 'Start presses the main action');
  // the starting shop: Y uses the free reroll (tagged alt, so it wins over the label fallback); once it's gone Y does nothing there
  const rr = d.createElement('button'); rr.id = 'btnRerollB'; rr.dataset.r = '230,60,100,30'; rr.dataset.pad = 'alt'; rr.textContent = 'Free reroll';
  rr.onclick = () => { log.push('click reroll'); rr.remove(); }; d.getElementById('turn').hidden = true; d.getElementById('screenA').appendChild(rr);
  await tap('Y'); check(last() === 'click reroll' && !rr.isConnected, 'Y presses Free reroll');
  { const n0 = log.length; await tap('Y'); check(log.length === n0, 'no reroll left: Y does nothing'); } d.getElementById('turn').hidden = false;
  // bumpers switch tabs in the filter row
  await tap('RB'); check(last() === 'click f2' && d.getElementById('f2').getAttribute('aria-pressed') === 'true', 'RB picks the next filter');
  await tap('RB'); check(last() === 'click f3', 'RB again');
  await tap('RB'); check(last() === 'click f1', 'RB wraps round');
  await tap('LB'); check(last() === 'click f3', 'LB goes back');
  // holding a direction repeats
  // a dialog marked data-pad-layer="off" lets the pad reach the page behind it
  const dl = d.createElement('div'); dl.setAttribute('role', 'dialog'); dl.dataset.padLayer = 'off'; dl.dataset.r = '0,0,100,100'; dl.innerHTML = '<button id="dlb" data-r="10,10,40,20">Next</button>'; d.body.appendChild(dl);
  check(w.Pad._layer() === d.body, 'a data-pad-layer=off dialog is not a layer'); dl.dataset.padLayer = ''; check(w.Pad._layer() === dl, 'without off it is'); dl.remove();
  // a screen that reads the pad itself (the Muster loading screen) owns it: no presses get through, even the one that closes it
  const mu = d.createElement('div'); mu.id = 'muster'; mu.dataset.r = '0,0,400,400'; d.body.appendChild(mu);
  d.getElementById('c1').focus(); const before = log.length;
  await tap('A'); check(log.length === before, 'A does nothing while the Muster screen shows');
  pad.buttons[IDX.A].pressed = true; await frames(2); mu.remove(); await frames(3);
  check(log.length === before, 'the press that closes it is not passed on');
  pad.buttons[IDX.A].pressed = false; await frames(2); d.getElementById('c1').focus(); await tap('A'); check(last() === 'click c1', 'A works again once it is let go');
  // a tab row that redraws itself on every click (as the Chronicle's does): focus follows the new tab button
  const tl = d.createElement('div'); tl.setAttribute('role', 'tablist'); tl.dataset.r = '300,10,140,30'; d.body.appendChild(tl);
  let curTab = 'a';
  const drawTabs = () => { tl.innerHTML = ''; [['a', 300], ['b', 370]].forEach(([k, x]) => { const b = d.createElement('button'); b.id = 'tab-' + k; b.dataset.r = x + ',10,60,30'; b.setAttribute('aria-selected', String(curTab === k)); b.onclick = () => { curTab = k; drawTabs(); }; tl.appendChild(b); }); };
  drawTabs(); d.getElementById('tab-a').focus(); await tap('RB');
  check(curTab === 'b' && focus() === 'tab-b', 'RB on a redrawn tab row lands on the new tab: ' + focus());
  await tap('A'); check(focus() === 'tab-b', 'A on a button that redraws keeps focus on its stand-in: ' + focus());
  tl.remove();
  d.getElementById('c1').focus(); pad.buttons[IDX.RIGHT].pressed = true; await sleep(60); check(focus() === 'c2', 'first move on hold');
  pad.buttons[IDX.RIGHT].pressed = false; await frames(2);
  // the left stick moves too
  pad.axes[1] = 0.9; await frames(2); pad.axes[1] = 0; await frames(2); check(focus() === 'turn' || focus() === 'c3' || focus() === 'x', 'stick down moves focus: ' + focus());
  // a dialog takes the focus and keeps it; the slider moves with left and right; B or Done closes it
  d.getElementById('dlg').hidden = false; await frames(3);
  check(focus() === 'done' || focus() === 'vol', 'focus moves into the open dialog');
  d.getElementById('vol').focus(); await tap('RIGHT'); check(d.getElementById('vol').value === '55', 'right moves the slider by a twentieth: ' + d.getElementById('vol').value);
  await tap('LEFT'); await tap('LEFT'); check(d.getElementById('vol').value === '45', 'left moves it back');
  await tap('DOWN'); check(focus() === 'done', 'down to Done');
  await tap('UP'); await tap('UP'); check(focus() === 'vol', 'focus stays inside the dialog');
  await tap('B'); check(d.getElementById('dlg').hidden, 'B presses Done and closes the dialog');
  await sleep(400); check(log.some(l => l.startsWith('change vol')), 'slider sends change after moving');
  await frames(3); check(d.getElementById('dlg').contains(d.activeElement) === false && focus() !== '(none)', 'focus comes back to the page: ' + focus());
  // scene targets: a spot inside the canvas can be focused and picked
  let picked = null;
  w.Pad.addTargets(() => [{ id: 'node1', label: 'Battle', rect: { left: 140, top: 480, width: 30, height: 30, right: 170, bottom: 510 }, press: () => { picked = 'node1'; } }]);
  d.getElementById('go').focus(); await tap('DOWN');
  check(!d.getElementById('padRing').hidden, 'ring shows on a scene target');
  await tap('A'); check(picked === 'node1', 'A picks the scene target');
  await tap('UP'); check(d.getElementById('padRing').hidden && focus() !== '(none)', 'leaving the target hides the ring: ' + focus());
  // handlers can take an action first
  let info = 0; w.Pad.on('info', () => { info++; return true; }); await tap('X'); check(info === 1, 'X goes to the screen\'s handler');
  // the right stick scrolls
  pad.axes[3] = 1; await frames(3); pad.axes[3] = 0; check(log.some(l => l.startsWith('scroll 0,')), 'right stick scrolls');
  // PlayStation glyphs
  pad.id = 'DualSense Wireless Controller (STANDARD GAMEPAD Vendor: 054c Product: 0ce6)'; await tap('DOWN'); await frames(14);
  check(d.querySelector('#go > .padG').textContent === 'OPT', 'PlayStation glyphs: ' + d.querySelector('#go > .padG').textContent);
  // touching the screen goes back to touch mode: rings, glyphs and controller wording go away
  d.dispatchEvent(new w.Event('pointerdown', { bubbles: true })); w.dispatchEvent(new w.Event('pointerdown')); await frames(14);
  check(w.Pad.mode === 'pointer' && !d.body.classList.contains('pad-on'), 'back to pointer mode');
  check(d.getElementById('tip').textContent === 'Tap a card', 'hint text back to touch wording');
  check(!d.querySelector('.padG'), 'glyphs removed');
  // the keyboard arrows work too, with no glyphs
  d.dispatchEvent(new w.KeyboardEvent('keydown', { key: 'ArrowDown', bubbles: true })); await frames(3);
  check(w.Pad.mode === 'kb' && focus() !== '(none)', 'arrow key turns on keyboard focus');
  if (errors.length) throw new Error(errors.join('\n'));
  console.log('gamepad: all checks passed');
  process.exit(0);
})().catch(e => { console.error(e.message); if (errors.length) console.error(errors.join('\n')); process.exit(1); });
