// The Muster screen: the splash, the loading screen and the start prompt, in one overlay over the title screen.
// 1. Splash: the Rope Crest and the title come in (about 1.4 s). A tap or key skips it.
// 2. Loading: a bar with real progress. Each step is weighted by its download size (compressed KB, measured 2026-12-18),
//    and a step counts as done when the browser reports it finished, or when the game says it is ready.
// 3. Ready: "Tap to enter the battlefield", as plain pulsing text. That tap is also the first tap the browser needs before music may play.
// Calm effects (the accessibility setting, or the device's reduce-motion setting) turn off every fade, slide and pulse.
// Add ?skipintro to the address to go straight to the title screen (the click-through tests use it).
// The spec for the Godot port is docs/splash-and-loading.md.
(function () {
  'use strict';
  const T0 = performance.now();
  const skip = /[?&](skipintro|s3test)\b/.test(location.search);
  const calm = (() => {
    let c = !!(window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches);
    try { const a = JSON.parse(localStorage.getItem('tow.access.v1') || '{}'); if (typeof a.calm === 'boolean') c = a.calm; } catch (e) { /* no storage */ }
    return c;
  })();
  // the Text size setting (access.js), read here so the splash is the right size from its first frame
  const textScale = (() => { try { return { large: 1.15, xlarge: 1.3 }[JSON.parse(localStorage.getItem('tow.access.v1') || '{}').text] || 1; } catch (e) { return 1; } })();

  // ---------- what loads, and how much of the bar each part is worth ----------
  // file name -> [weight, step]. Weights are compressed KB; "scene" is building the title's 3D scene and drawing it once.
  const PARTS = {
    'fonts': [42, 0],
    'data.js': [6, 1], 'sim.js': [14, 1], 'run.js': [10, 1], 'access.js': [3, 1], 'echoes-training.js': [25, 1], 'echo.js': [4, 1],
    'ui.js': [14, 1], 'run-ui.js': [12, 1], 'audio.js': [9, 1], 'music.js': [4, 1], 'tutorial-steps.js': [4, 1], 'tutorial.js': [4, 1], 'chronicle.js': [8, 1], 'gamepad.js': [9, 1], 'coop.js': [4, 1], 'net.js': [3, 1],
    'three.module.min.js': [132, 2], 'RoundedBoxGeometry.js': [1, 2], 'BufferGeometryUtils.js': [6, 2],
    'units3d.js': [23, 3], 'lane3d.js': [25, 3], 'screens3d.js': [24, 3],
    'scene': [40, 4],
  };
  const STEPS = ['Unrolling the map', 'Drafting the rules', 'Raising the banners', 'Carving the armies', 'Lighting the camp'];
  const TIPS = [
    'Tap any unit in battle to see its stats.',
    'A splash hits at most three enemies, the main target included.',
    'Each level makes a building\u2019s units stronger. At level 4 you pick one of two upgrade paths.',
    'A head start makes a building arrive a level higher in every battle, up to two levels.',
    'From round {ot}, overtime makes every unit on both sides hit harder each round.', // {ot}: DATA.CFG.overtimeFrom, once data.js has run
    'A tower upgrade raises its maximum life and damage, but does not heal it.',
    'Scout a camp on the map to see its tower\u2019s life and how many kinds of building it brings.',
    'Your starting draft has one free reroll.',
    'Relics come from elites, shops and the mid-run boss on floor 6, who also pays a Gold building.',
    'Shops buy buildings too. Selling is the only way to remove one.',
    'Tap Turn to rotate a building before you place it.',
  ];
  const TOTAL = Object.values(PARTS).reduce((s, p) => s + p[0], 0);
  const done = new Set();
  const TIP_MS = 12000; // each tip stays this long (Evan, 2026-12-22: "the tips change too quickly")
  let phase = 'splash', target = 0, shown = 0, finished = false, el = null, tipAt = 0, tipI = Math.floor(Math.random() * TIPS.length);

  const Boot = window.Boot = {
    get phase() { return phase; }, get progress() { return target; }, calm, parts: PARTS, tips: TIPS,
    timings: {}, // ms since the page began loading, for each step (shown with ?loadtimes)
    mark(name) {
      if (!PARTS[name] || done.has(name)) return;
      done.add(name); Boot.timings[name] = Math.round(performance.now());
      target = [...done].reduce((s, k) => s + PARTS[k][0], 0) / TOTAL;
    },
  };
  if (skip) { phase = 'gone'; return; }

  // ---------- look: matches the 3D screens' oak, parchment and brass ----------
  const css = `
html.booting,html.booting body{overflow:hidden}
#muster{position:fixed;inset:0;z-index:1000;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:18px;padding:24px 18px calc(24px + env(safe-area-inset-bottom));
  background:radial-gradient(ellipse at 50% 38%,#3a2c22 0%,#201a17 55%,#0d0a0b 100%);color:#EDE6D6;text-align:center;cursor:pointer;user-select:none;-webkit-user-select:none;-webkit-tap-highlight-color:transparent;transition:opacity .35s}
#muster.out{opacity:0;pointer-events:none}
#muster .crest{width:min(260px,62vw);height:auto;filter:drop-shadow(0 6px 10px #000a)}
#muster h1{margin:0;font-family:Cinzel,Georgia,"Times New Roman",serif;font-weight:800;font-size:clamp(38px,11vw,64px);letter-spacing:.04em;line-height:1.05;color:#f8dc93;text-shadow:0 3px 0 #3a2208,0 0 30px #00000099,0 0 2px #000}
#muster .slot{width:min(360px,100%);display:grid;align-items:center}#muster .slot>*{grid-area:1/1;min-width:0}
#muster .load{display:flex;flex-direction:column;gap:8px}
#muster .bar{height:16px;border-radius:9px;background:#1a1210;border:2px solid #b8913f;box-shadow:inset 0 2px 4px #000c;overflow:hidden}
#muster .fill{height:100%;width:0;background:linear-gradient(#f7dc94,#d9a441 55%,#9c7224);box-shadow:0 0 8px #f0cf8580}
#muster .step{font-family:"Alegreya Sans",system-ui,sans-serif;font-size:calc(14px*var(--mT,1));color:#f1e4c4;display:flex;justify-content:space-between;gap:8px;text-shadow:0 1px 2px #000}
/* every tip sits in the same grid cell and only one is visible, so the box is always as tall as the longest one */
#muster .tip{width:min(360px,100%);display:grid;font-family:"Alegreya Sans",system-ui,sans-serif;font-size:calc(14px*var(--mT,1));line-height:1.35;color:#3a2a1c;background:var(--parch,#e2cfa3) center/256px,#e2cfa3;border:3px solid #8c6a2c;border-radius:10px;box-shadow:0 6px 16px #000a;padding:9px 12px}
#muster .tip>span{grid-area:1/1;align-self:center;visibility:hidden}#muster .tip>span.on{visibility:visible}
#muster .tip i{font-style:normal}#muster .tip b{color:#7a4a12;margin-right:4px}
#muster .go{padding:6px 4px;background:none;border:0;border-radius:6px;cursor:pointer;font-family:Cinzel,Georgia,serif;font-weight:700;font-size:calc(18px*var(--mT,1));line-height:1.3;letter-spacing:.03em;color:#f8dc93;text-shadow:0 2px 0 #3a2208,0 0 10px #000}
#muster .go:focus{outline:none}#muster.kbd .go:focus{outline:2px solid #fff;outline-offset:3px}
#muster[data-phase=splash] .slot,#muster[data-phase=splash] .tip{visibility:hidden}
#muster[data-phase=splash] .tip>span{visibility:hidden}
#muster[data-phase=ready] .load{visibility:hidden}
#muster:not([data-phase=ready]) .go{visibility:hidden}
#muster .times{position:absolute;left:8px;top:8px;font:11px/1.3 ui-monospace,monospace;color:#cdbf9f;text-align:left;white-space:pre;pointer-events:none}
#muster:not(.calm) .crest{animation:mIn .9s ease-out both}
#muster h1{visibility:hidden}#muster.f h1{visibility:visible}
#muster.f:not(.calm) h1{animation:mIn .8s ease-out both}
#muster:not(.calm)[data-phase=ready] .go{animation:mPulse 2s ease-in-out infinite}
#muster.skip *{animation:none!important}
#muster.calm{transition:none}
@keyframes mIn{from{opacity:0;transform:translateY(14px) scale(.96)}to{opacity:1;transform:none}}
@keyframes mPulse{0%,100%{opacity:1}50%{opacity:.45}}
@media (max-height:460px){#muster{gap:8px;padding-top:12px;padding-bottom:12px}#muster .crest{width:150px}#muster h1{font-size:40px}}
@media (min-width:900px) and (min-height:700px){#muster{gap:22px}#muster .slot,#muster .tip{width:420px}}
`;
  const st = document.createElement('style'); st.id = 'musterCss'; st.textContent = css; document.head.appendChild(st);
  document.documentElement.classList.add('booting');

  // the Rope Crest: your blue banner and the enemy's red one, pulling on one gold rope with a knot in the middle
  const CREST = `<svg class="crest" viewBox="0 0 260 132" aria-hidden="true">
<defs><linearGradient id="mRope" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f7dc94"/><stop offset=".55" stop-color="#d9a441"/><stop offset="1" stop-color="#8a6420"/></linearGradient>
<linearGradient id="mBrass" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f0cf85"/><stop offset="1" stop-color="#8c6a2c"/></linearGradient></defs>
<circle cx="130" cy="70" r="54" fill="#2b2019" stroke="url(#mBrass)" stroke-width="5"/>
<circle cx="130" cy="70" r="45" fill="none" stroke="#8c6a2c" stroke-width="1.5" stroke-dasharray="3 5"/>
<path d="M30 16 L30 120" stroke="#5a4030" stroke-width="5" stroke-linecap="round"/><path d="M230 16 L230 120" stroke="#5a4030" stroke-width="5" stroke-linecap="round"/>
<path d="M32 18 L72 24 L62 38 L72 52 L32 46Z" fill="#3d6fd6" stroke="#263f7d" stroke-width="2.5" stroke-linejoin="round"/>
<path d="M228 18 L188 24 L198 38 L188 52 L228 46Z" fill="#cc4538" stroke="#7c2a22" stroke-width="2.5" stroke-linejoin="round"/>
<path d="M30 82 C70 74,100 88,130 80 C160 72,190 88,230 82" fill="none" stroke="#3a2208" stroke-width="11" stroke-linecap="round"/>
<path d="M30 82 C70 74,100 88,130 80 C160 72,190 88,230 82" fill="none" stroke="url(#mRope)" stroke-width="7" stroke-linecap="round"/>
<path d="M30 82 C70 74,100 88,130 80 C160 72,190 88,230 82" fill="none" stroke="#6b4a16" stroke-width="7" stroke-dasharray="2 6" stroke-linecap="round" opacity=".55"/>
<circle cx="130" cy="80" r="11" fill="url(#mRope)" stroke="#3a2208" stroke-width="3"/>
<path d="M123 76 Q130 86 137 76 M123 84 Q130 74 137 84" fill="none" stroke="#6b4a16" stroke-width="2"/>
<circle cx="30" cy="16" r="5" fill="url(#mBrass)"/><circle cx="230" cy="16" r="5" fill="url(#mBrass)"/>
</svg>`;

  function build() {
    if (el || finished) return;
    el = document.createElement('div'); el.id = 'muster'; el.dataset.phase = phase; el.style.setProperty('--mT', textScale); if (calm) el.classList.add('calm');
    el.setAttribute('role', 'dialog'); el.setAttribute('aria-modal', 'true'); el.setAttribute('aria-label', 'Tug of War is loading');
    el.innerHTML = CREST + '<h1>Tug of War</h1>' +
      '<div class="slot"><div class="load"><div class="bar" role="progressbar" aria-label="Loading" aria-valuemin="0" aria-valuemax="100" aria-valuenow="0"><div class="fill"></div></div>' +
      '<div class="step"><span class="sname" aria-live="polite"></span><span class="pct">0%</span></div></div>' +
      '<button class="go" type="button" data-pad-default>Tap to enter the battlefield</button></div>' +
      '<div class="tip">' + TIPS.map(t => '<span><b>Tip</b><i>' + t.replace('{ot}', 8) + '</i></span>').join('') + '</div>' +
      (/[?&]loadtimes\b/.test(location.search) ? '<div class="times"></div>' : '');
    document.body.insertBefore(el, document.body.firstChild);
    el.addEventListener('click', onTap);
    showTip(); addEventListener('resize', () => { if (el) { el.querySelector('.tip').style.minHeight = ''; holdTip(); } });
    requestAnimationFrame(frame);
  }
  // the tip box keeps the height it first showed at, so it doesn't shrink when the web font arrives
  function holdTip() { const t = el.querySelector('.tip'); t.style.minHeight = t.offsetHeight + 'px'; }
  // the overlay goes in as soon as <body> exists, before the rest of the page is drawn
  if (document.body) build();
  else new MutationObserver((l, o) => { if (document.body) { o.disconnect(); build(); } }).observe(document.documentElement, { childList: true });

  function overtimeFrom() { try { return window.DATA.CFG.overtimeFrom || 8; } catch (e) { return 8; } }
  function showTip() {
    if (!el) return; tipAt = performance.now();
    const all = el.querySelectorAll('.tip>span'), i = tipI++ % all.length;
    all.forEach((t, k) => t.classList.toggle('on', k === i));
    if (TIPS[i].includes('{ot}')) all[i].querySelector('i').textContent = TIPS[i].replace('{ot}', overtimeFrom());
  }
  function stepName() {
    for (let s = 0; s < STEPS.length; s++) for (const k in PARTS) if (PARTS[k][1] === s && !done.has(k)) return STEPS[s];
    return STEPS[STEPS.length - 1];
  }

  // ---------- phases ----------
  const SPLASH_MS = calm ? 900 : 1400;
  let last = 0, splashT = 0; // the splash runs from its first drawn frame, not from when this script ran
  function frame() {
    if (!el || phase === 'gone') return;
    const now = performance.now(), dt = last ? Math.min(250, now - last) : 16; last = now;
    if (!el.classList.contains('f') && (done.has('fonts') || now - T0 > 1500)) el.classList.add('f');
    if (!splashT) splashT = now;
    if (phase === 'splash' && now - splashT >= SPLASH_MS) setPhase(finished ? 'ready' : 'loading');
    if (phase === 'loading' && finished && shown >= .999) setPhase('ready');
    // the bar eases toward what has really finished (by time, so a slow frame rate can't hold it back); it never runs ahead
    shown = calm ? target : shown + (target - shown) * (1 - Math.exp(-dt / (finished ? 70 : 160)));
    if (target - shown < .002) shown = target;
    const pct = Math.round(shown * 100);
    el.querySelector('.fill').style.width = (shown * 100).toFixed(1) + '%';
    el.querySelector('.pct').textContent = pct + '%';
    el.querySelector('.bar').setAttribute('aria-valuenow', pct);
    const sn = el.querySelector('.sname'), name = finished ? 'Ready' : stepName() + '\u2026'; if (sn.textContent !== name) sn.textContent = name;
    if (phase === 'splash') tipAt = now; else if (now - tipAt > TIP_MS) showTip(); // a tip's time runs only while it can be read
    const tm = el.querySelector('.times'); if (tm) tm.textContent = Object.entries(Boot.timings).map(([k, v]) => typeof v === 'number' ? (v / 1000).toFixed(2) + 's ' + k : k + ': ' + v).join('\n');
    pollPad(); // every phase, so a press held from loading doesn't count as a new one
    requestAnimationFrame(frame);
  }
  function setPhase(p) {
    if (phase === p) return; if (phase === 'splash') holdTip(); phase = p; if (el) el.dataset.phase = p;
    if (p === 'ready') { Boot.timings.ready = Math.round(performance.now()); const b = el.querySelector('.go'); try { b.focus({ preventScroll: true }); } catch (e) { b.focus(); } dispatchEvent(new Event('boot-ready')); }
  }
  function onTap(e) {
    if (e) e.preventDefault();
    if (phase === 'splash') { el.classList.add('skip'); setPhase(finished ? 'ready' : 'loading'); return; }
    if (phase === 'ready') close();
  }
  function close() {
    if (phase === 'gone') return; phase = 'gone';
    document.documentElement.classList.remove('booting');
    Boot.timings.started = Math.round(performance.now());
    const gone = () => { if (el && el.parentNode) el.parentNode.removeChild(el); el = null; };
    if (calm) gone(); else { el.classList.add('out'); setTimeout(gone, 380); }
    removeEventListener('keydown', onKey, true);
    const first = document.querySelector('#screenTitle:not([hidden]) .menu .btn:not([hidden])'); if (first) try { first.focus({ preventScroll: true }); } catch (e) { /* ignore */ }
    dispatchEvent(new Event('boot-done'));
  }
  function onKey(e) {
    if (phase === 'gone' || !el) return;
    el.classList.add('kbd');
    if (e.key === 'Tab') { e.preventDefault(); return; } // keep focus on the overlay while it shows
    if (e.ctrlKey || e.metaKey || e.altKey || /^(Shift|Control|Alt|Meta|F\d+)$/.test(e.key)) return;
    e.preventDefault(); e.stopPropagation(); onTap(null);
  }
  addEventListener('keydown', onKey, true);
  // a controller: any face button, a bumper or Start skips the splash, and starts once the game is ready
  // (gamepad.js also sees this screen as a dialog and presses its focused button; both lead to the same close)
  let padHeld = true;
  function pollPad() {
    let pads = []; try { pads = navigator.getGamepads ? [...navigator.getGamepads()].filter(Boolean) : []; } catch (e) { /* not allowed here */ }
    const down = pads.some(p => p.buttons.slice(0, 10).some(b => b && b.pressed));
    if (down && !padHeld && phase !== 'loading') onTap(null);
    padHeld = down;
  }

  // ---------- watching what loads ----------
  const finish = why => {
    if (finished) return; finished = true; Boot.timings.loaded = Math.round(performance.now()); Boot.timings.how = why;
    for (const k in PARTS) Boot.mark(k);
  };
  const byFile = url => { const f = String(url).split('?')[0].split('/').pop(); return PARTS[f] ? f : /\.woff2$/.test(f) ? 'font' : null; };
  let fontsSeen = 0;
  try {
    new PerformanceObserver(list => {
      for (const e of list.getEntries()) {
        const k = byFile(e.name); if (!k) continue;
        if (k === 'font') { if (++fontsSeen >= 2) Boot.mark('fonts'); } else Boot.mark(k);
      }
    }).observe({ type: 'resource', buffered: true });
  } catch (e) { /* older browsers: the milestones below still move the bar */ }
  addEventListener('DOMContentLoaded', () => {
    for (const k in PARTS) if (PARTS[k][1] === 1) Boot.mark(k); // every plain script has run by now
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(() => { if (document.fonts.check('700 20px Cinzel')) Boot.mark('fonts'); });
  });
  addEventListener('lane3d-ready', () => ['three.module.min.js', 'RoundedBoxGeometry.js', 'units3d.js', 'lane3d.js'].forEach(Boot.mark));
  // the title's 3D scene is up once its section is marked s3on; draw two frames so the first one has been shown
  function waitScene() {
    ['three.module.min.js', 'RoundedBoxGeometry.js', 'BufferGeometryUtils.js', 'units3d.js', 'screens3d.js'].forEach(Boot.mark);
    const t0 = performance.now();
    (function check() {
      if (finished) return;
      const on = document.querySelector('#app > section.s3on');
      if (on) return requestAnimationFrame(() => requestAnimationFrame(() => { Boot.mark('scene'); finish('3d'); }));
      if ((window.Screens3D && window.Screens3D.failed) || performance.now() - t0 > 1500) return finish('flat'); // no 3D on this device: the flat screens are ready
      requestAnimationFrame(check);
    })();
  }
  if (window.Screens3D) waitScene(); else addEventListener('screens3d-ready', waitScene);
  addEventListener('lane3d-failed', () => setTimeout(() => finish('3d failed'), 300));
  // never trap the player: if the 3D never arrives (offline, blocked), the flat screens work
  setTimeout(() => finish('timeout'), 25000);
  addEventListener('load', () => setTimeout(() => finish('page loaded, no 3D'), 8000));
})();
