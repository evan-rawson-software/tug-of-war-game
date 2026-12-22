// The new-player guided tutorial (the Guide).
// Reads its chapters from tutorial-steps.js (window.TUTORIAL_STEPS), which is plain data so it can be ported.
// A chapter starts the first time its screen shows. Each step highlights one thing with a short note.
// Skip ends the whole guide; it is remembered in localStorage and can be replayed from Settings.
// It only points at things and listens for taps: it never changes the game or blocks a tap.
(function () {
  'use strict';
  const DATA = window.TUTORIAL_STEPS;
  if (!DATA) return;
  const KEY = 'tow.tutorial';
  const params = new URLSearchParams(location.search);
  // automated tests and sims drive the page with a webdriver: keep the guide out of their way unless asked for
  const forced = params.get('tutorial');
  const enabled = forced === 'on' || forced === 'reset' || (forced !== 'off' && !navigator.webdriver);

  // ---------- saved progress ----------
  function load() {
    try { const s = JSON.parse(localStorage.getItem(KEY) || 'null'); if (s && s.v === DATA.version) return s; } catch (e) { /* private mode */ }
    return { v: DATA.version, done: false, seen: [] };
  }
  let state = load();
  if (forced === 'reset') state = { v: DATA.version, done: false, seen: [] };
  function save() { try { localStorage.setItem(KEY, JSON.stringify(state)); } catch (e) { /* ignore */ } }

  // ---------- finding things on screen ----------
  function visible(el) {
    if (!el || !el.isConnected) return false;
    if (el.closest('[hidden]')) return false;
    const r = el.getBoundingClientRect();
    if (r.width < 2 || r.height < 2) return false;
    const cs = getComputedStyle(el);
    return cs.visibility !== 'hidden' && cs.display !== 'none' && cs.opacity !== '0';
  }
  function find(sel) {
    if (!sel) return null;
    const list = Array.isArray(sel) ? sel : [sel];
    for (const s of list) {
      const named = DATA.anchors && DATA.anchors[s];
      const sels = named ? named : [s];
      for (const q of sels) {
        let els; try { els = document.querySelectorAll(q); } catch (e) { continue; }
        for (const el of els) if (visible(el) && !el.closest('#tutLayer')) return el;
      }
    }
    return null;
  }
  const onScreen = sel => !!find(sel);
  // for `until`: in the page at all (not hidden), even if kept off screen, like the flat grid behind the 3D board
  function present(sel) {
    for (const s of [].concat(sel)) for (const q of (DATA.anchors && DATA.anchors[s]) || [s]) {
      let els; try { els = document.querySelectorAll(q); } catch (e) { continue; }
      for (const el of els) if (!el.closest('[hidden]')) return true;
    }
    return false;
  }

  // ---------- the layer: a dimmed spotlight and a note card ----------
  const css = `
#tutLayer{position:fixed;inset:0;z-index:70;pointer-events:none}
#tutLayer[hidden]{display:none}
#tutSpot{position:fixed;border-radius:10px;box-shadow:0 0 0 2px #F0CF85,0 0 0 9999px rgba(6,5,9,.62),0 0 22px 6px rgba(217,164,65,.55);transition:all .22s ease;pointer-events:none}
#tutSpot.none{box-shadow:0 0 0 9999px rgba(6,5,9,.55);left:50%!important;top:40%!important;width:0!important;height:0!important}
#tutSpot.off{display:none}
#tutSpot.pulse{animation:tutPulse 1.4s ease-in-out infinite}
@keyframes tutPulse{50%{box-shadow:0 0 0 3px #F0CF85,0 0 0 9999px rgba(6,5,9,.62),0 0 30px 10px rgba(217,164,65,.75)}}
#tutCard{position:fixed;left:10px;right:10px;max-width:420px;margin:0 auto;pointer-events:auto;padding:12px 14px 10px;color:#EDE6D6;background:linear-gradient(180deg,#2A2630,#1A1820);border:2px solid #8A6A2E;border-radius:10px;box-shadow:inset 0 1px 0 rgba(255,220,150,.12),0 0 0 1px #000,0 10px 30px rgba(0,0,0,.7);font:14px/1.4 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;transition:top .22s ease}
#tutCard h3{font-family:Cinzel,Georgia,"Times New Roman",serif;color:#D9A441;font-size:17px;margin:0 0 4px;letter-spacing:.03em}
#tutCard p{margin:0}
#tutCard .tutDo{margin-top:6px;color:#F0CF85;font-size:13px;font-weight:600}
#tutCard .tutRow{display:flex;gap:8px;align-items:center;margin-top:10px}
#tutCard .tutCount{flex:1;font-size:12px;color:#A9A294}
#tutCard button{min-height:40px;padding:6px 12px;border-radius:6px;font:inherit;cursor:pointer;color:#EDE6D6;background:#26232C;border:1px solid #6B6474}
#tutCard button.tutNext{background:#D9A441;border:2px solid #F0CF85;color:#1C1A21;font-weight:700;min-width:76px}
#tutCard button.tutSkip{background:transparent;border-color:#5B5360;color:#A9A294}
@media (prefers-reduced-motion:reduce){#tutSpot,#tutCard{transition:none}#tutSpot.pulse{animation:none}}
`;
  let layer, spot, card;
  function build() {
    if (layer) return;
    const st = document.createElement('style'); st.textContent = css; document.head.appendChild(st);
    layer = document.createElement('div'); layer.id = 'tutLayer'; layer.hidden = true;
    layer.innerHTML = '<div id="tutSpot"></div><div id="tutCard" role="dialog" aria-live="polite" aria-labelledby="tutH"></div>';
    document.body.appendChild(layer);
    spot = layer.querySelector('#tutSpot'); card = layer.querySelector('#tutCard');
  }

  // ---------- running a chapter ----------
  let ch = null, si = 0, target = null, shownAt = 0, scrolledFor = null;
  const steps = () => ch.steps.filter(s => !s.when || onScreen(s.when));

  function startChapter(c) {
    ch = c; si = 0; scrolledFor = null;
    if (!state.seen.includes(c.id)) { state.seen.push(c.id); save(); }
    build(); layer.hidden = false; showStep();
  }
  function endChapter() { ch = null; target = null; if (layer) layer.hidden = true; }
  function step() { return ch && ch.steps[si]; }

  function showStep() {
    const s = step();
    if (!s) { endChapter(); return; }
    // a step whose condition isn't met (say, an upgrade offer that isn't there) is passed over
    if (s.when && !onScreen(s.when)) { si++; showStep(); return; }
    shownAt = Date.now(); scrolledFor = null;
    const total = ch.steps.length, last = si === total - 1;
    const doLine = s.doText || (s.advance === 'tap' ? 'Tap the highlighted part to go on.' : '');
    card.innerHTML = `<h3 id="tutH"></h3><p></p>${doLine ? '<div class="tutDo"></div>' : ''}<div class="tutRow"><span class="tutCount"></span><button type="button" class="tutSkip" data-pad="back">Skip tutorial</button><button type="button" class="tutNext" data-pad="main"></button></div>`;
    card.querySelector('h3').textContent = s.title || ch.title || 'Guide';
    card.querySelector('p').textContent = s.text;
    if (doLine) card.querySelector('.tutDo').textContent = doLine;
    card.querySelector('.tutCount').textContent = total > 1 ? (si + 1) + ' of ' + total : '';
    const next = card.querySelector('.tutNext');
    next.textContent = last ? (ch.doneLabel || 'Got it') : 'Next';
    next.onclick = () => advance();
    card.querySelector('.tutSkip').onclick = skipAll;
    // controllers (gamepad.js): keep focus on the card, except when the step asks for a tap on the game
    // read-and-Next steps keep the controller in the card; tap-this steps let it reach the game part (role=dialog alone would trap it)
    card.setAttribute('data-pad-layer', s.advance === 'tap' || s.until ? 'off' : '');
    place();
    next.focus({ preventScroll: true });
  }
  function advance() { if (!ch) return; si++; showStep(); }
  function skipAll() { state.done = true; save(); endChapter(); }

  function place() {
    const s = step(); if (!s || !layer || layer.hidden) return;
    target = find(s.target);
    if (target && scrolledFor !== s) { // once a step: a screen that redraws itself keeps its place
      scrolledFor = s;
      const r = target.getBoundingClientRect();
      if (r.top < 60 || r.bottom > innerHeight - 140) target.scrollIntoView({ block: 'center', behavior: 'smooth' });
    }
    const H = innerHeight, cardH = card.offsetHeight || 140;
    if (target) {
      const r = target.getBoundingClientRect(), pad = 6;
      spot.className = s.advance === 'tap' || s.until ? 'pulse' : '';
      Object.assign(spot.style, { left: (r.left - pad) + 'px', top: (r.top - pad) + 'px', width: (r.width + pad * 2) + 'px', height: (r.height + pad * 2) + 'px' });
      // the card goes on the side with more room, so it never covers what it points at
      const below = H - r.bottom, above = r.top;
      let top;
      if (below >= cardH + 18) top = r.bottom + 14;
      else if (above >= cardH + 18) top = r.top - cardH - 14;
      else top = below > above ? H - cardH - 10 : 10;
      card.style.top = Math.max(8, Math.min(H - cardH - 8, top)) + 'px';
    } else {
      // a step about the screen as a whole dims it; when the thing a step points at has just gone (a reroll, a take), don't
      spot.className = s.target ? 'off' : 'none';
      card.style.top = Math.max(8, (H - cardH) / 2) + 'px';
    }
  }

  // a tap on the highlighted thing moves a "tap" step on; the tap still reaches the game
  document.addEventListener('click', e => {
    const s = step();
    if (!s || s.advance !== 'tap' || !target) return;
    if (target.contains(e.target)) setTimeout(() => { if (step() === s) advance(); }, 60); // unless the tap already led to the next chapter
  }, true);

  // ---------- watching the screens ----------
  // a chapter counts as run if it has been seen, or one it replaced has (`was`: a player who met the old starting draft)
  const ran = id => state.seen.includes(id) || ((DATA.chapters.find(c => c.id === id) || {}).was || []).some(x => state.seen.includes(x));
  function tick() {
    if (!enabled) return;
    if (document.documentElement.classList.contains('booting')) return; // wait until the Muster screen (boot.js) has gone
    if (ch) {
      // the player moved on: this chapter ends, the next screen's chapter can start
      if (!onScreen(ch.screen)) { endChapter(); }
      else {
        const s = step();
        if (s && s.until && present(s.until) && Date.now() - shownAt > 300) advance();
        else if (s && s.when && !onScreen(s.when)) advance(); // what it points at is gone (a used reroll): don't dim the whole screen for it
        else place();
        return;
      }
    }
    if (state.done) return;
    for (const c of DATA.chapters) {
      if (state.seen.includes(c.id)) continue;
      if (c.after && c.after.some(id => !ran(id))) continue;
      if (onScreen(c.screen) && (!c.also || onScreen(c.also))) { startChapter(c); return; }
    }
    if (DATA.chapters.every(c => state.seen.includes(c.id))) { state.done = true; save(); }
  }
  function loop() { tick(); setTimeout(loop, 250); }
  addEventListener('resize', () => place());
  addEventListener('scroll', () => place(), true);

  // ---------- replay, from Settings ----------
  function replay() {
    state = { v: DATA.version, done: false, seen: [] }; save();
    endChapter();
    const set = document.getElementById('gaSettings'); if (set) set.hidden = true;
    tick();
  }
  // the Settings menu is built by audio.js the first time it opens: add a Guide section to it then
  function addReplay() {
    const box = document.querySelector('#gaSettings .gaBox');
    if (!box || box.querySelector('#tutReplay')) return;
    const sec = document.createElement('div'); sec.className = 'gaSec'; sec.textContent = 'Guide';
    const b = document.createElement('button'); b.type = 'button'; b.id = 'tutReplay'; b.className = 'gaBtn'; b.textContent = 'Replay the tutorial';
    b.onclick = replay;
    const note = document.createElement('p'); note.className = 'gaNote'; note.textContent = 'Shows each screen\'s guide again the next time you reach it.';
    const done = box.querySelector('#gaDone');
    [sec, b, note].forEach(n => done ? box.insertBefore(n, done) : box.appendChild(n));
  }
  new MutationObserver(() => { try { addReplay(); } catch (e) { /* page closing */ } }).observe(document.body, { childList: true });

  window.Tutorial = { replay, skip: skipAll, state: () => JSON.parse(JSON.stringify(state)), active: () => !!ch, enabled };
  if (document.readyState === 'loading') addEventListener('DOMContentLoaded', loop); else loop();
})();
