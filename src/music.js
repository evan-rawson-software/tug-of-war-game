// Music: a track for each screen, crossfading as you move between them.
// The tracks are in src/music/ (credits below and in docs/credits.md). They play through audio.js, on its music bus,
// so the Master volume, the Music slider and sound-off all apply. Nothing plays until the player's first tap or key press.
// This file only watches which screen is showing: it changes nothing in the game.
(function () {
  'use strict';
  const BASE = 'music/';
  const SOURCE = 'https://github.com/tannerhelland/free-music';
  const LICENCE = ['CC BY 4.0', 'https://creativecommons.org/licenses/by/4.0/'];
  // every track: its file, the composer's title, and where it plays
  const TRACKS = {
    menu: { file: 'menu.mp3', title: 'Find You', where: 'Title screen' },
    map: { file: 'map.mp3', title: 'The Forest Awakes', where: 'Run map and picking buildings for a battle' },
    camp: { file: 'camp.mp3', title: 'Home', where: 'Markets, events, rewards and upgrades' },
    'battle-1': { file: 'battle-1.mp3', title: "Cyaron's Gate", where: 'Battles' },
    'battle-2': { file: 'battle-2.mp3', title: 'Dark Knight', where: 'Battles' },
    boss: { file: 'boss.mp3', title: 'March of the Zargansk', where: 'Boss battle' },
    victory: { file: 'victory.mp3', title: 'Find You (march remix)', where: 'Battle won' },
    defeat: { file: 'defeat.mp3', title: 'Hidden Tears', where: 'Battle lost' },
  };
  for (const k in TRACKS) Object.assign(TRACKS[k], { author: 'Tanner Helland', source: SOURCE, licence: LICENCE });
  // each scene is a playlist; once means play it through one time and then stay quiet
  const SCENES = {
    title: { list: ['menu'] },
    map: { list: ['map'] },
    camp: { list: ['camp'] },
    battle: { list: ['battle-1', 'battle-2'], shuffleStart: true },
    boss: { list: ['boss'] },
    victory: { list: ['victory'], once: true },
    defeat: { list: ['defeat'], once: true },
  };
  const FADE = 1.6, GAP = 1.2; // seconds: crossfade between scenes; pause before a playlist moves on or repeats
  const SILENT = 'data:audio/wav;base64,UklGRiQAAABXQVZFZm10IBAAAAABAAEAQB8AAEAfAAABAAgAZGF0YQAAAAA=';

  const A = () => window.GameAudio;
  let out = null, decks = null, cur = 0, scene = null, step = 0, nextTimer = 0, primed = false;

  // two players that take turns, so one can fade out while the other fades in
  // (phones let a page play sound only from players it started during a tap, so both are started on the first tap)
  function makeDecks() {
    // a page opened straight from disk (file://) can't route its music through Web Audio, so it uses plain player volume
    const o = location.protocol === 'file:' ? null : A() && A().musicOut();
    decks = [0, 1].map(() => {
      const el = new Audio(); el.preload = 'none'; el.setAttribute('playsinline', '');
      const d = { el, key: null, gain: null };
      if (o) { const src = o.ctx.createMediaElementSource(el); d.gain = o.ctx.createGain(); d.gain.gain.value = 0; src.connect(d.gain); d.gain.connect(o.bus); }
      el.addEventListener('ended', () => onEnded(d));
      return d;
    });
    out = o;
  }
  function setVol(d, v, secs) {
    if (d.gain) {
      const g = d.gain.gain, t = out.ctx.currentTime;
      g.cancelScheduledValues(t); g.setValueAtTime(g.value, t);
      if (secs > 0) g.linearRampToValueAtTime(v, t + secs); else g.setValueAtTime(v, t);
    } else { // no Web Audio: use the player's own volume, no fade
      const s = A() ? A().settings : { master: 80, music: 60, muted: false };
      d.el.volume = v * (s.muted ? 0 : Math.pow(s.master / 100, 1.7) * Math.pow(s.music / 100, 1.7) * 0.5);
    }
  }
  function quiet() { const s = A() && A().settings; return !s || s.muted || s.music <= 0 || s.master <= 0; }

  function startTrack(key) {
    clearTimeout(nextTimer);
    const old = decks[cur], d = decks[1 - cur];
    if (old.key === key && !old.el.paused) return; // already playing it
    setVol(old, 0, FADE);
    const oldEl = old.el; setTimeout(() => { if (decks[cur] !== old) oldEl.pause(); }, FADE * 1000 + 50);
    cur = 1 - cur;
    d.key = key; d.el.src = BASE + TRACKS[key].file; d.el.currentTime = 0;
    setVol(d, 0, 0);
    if (quiet()) return; // the track is chosen; levels() starts it when the music is turned up
    const p = d.el.play(); if (p && p.catch) p.catch(() => {});
    setVol(d, 1, FADE);
  }
  function stopAll(secs) {
    clearTimeout(nextTimer);
    for (const d of decks) { setVol(d, 0, secs); const el = d.el; setTimeout(() => { if (!(decks[cur] === d && d.key)) el.pause(); }, secs * 1000 + 50); }
    decks[cur].key = null;
  }
  function onEnded(d) {
    if (d !== decks[cur] || !scene) return;
    const sc = SCENES[scene];
    if (sc.once) { d.key = null; return; }
    step++;
    nextTimer = setTimeout(() => { if (scene && SCENES[scene] === sc) startTrack(sc.list[step % sc.list.length]); }, GAP * 1000);
  }

  function play(name) {
    if (name === scene) return;
    scene = name;
    if (!decks || !primed) return; // starts on the first tap
    if (!name) { stopAll(FADE); return; }
    const sc = SCENES[name];
    step = sc.shuffleStart ? Math.floor(Math.random() * sc.list.length) : 0;
    startTrack(sc.list[step % sc.list.length]);
  }

  // ---------- which screen is showing ----------
  let testMode = false;
  document.addEventListener('click', e => {
    const b = e.target.closest && e.target.closest('button'); if (!b) return;
    if (b.id === 'btnTest') testMode = true;
    else if (b.id === 'btnNewRun' || b.id === 'btnContinueRun' || b.id === 'btnCoop') testMode = false;
  }, true);
  function bossBattle() {
    if (testMode) return false;
    try {
      const run = window.__run || JSON.parse(localStorage.getItem('tugofwar.run.v1') || 'null'); // the run being played (a co-op run is never saved)
      if (!run || !run.map || run.at == null) return false;
      for (const row of run.map.floors) for (const n of row) if (n.id === run.at) return n.type === 'boss';
    } catch (e) { /* no save: not a boss */ }
    return false;
  }
  let lastId = null, lastScene = null;
  function sceneNow() {
    const vis = [...document.querySelectorAll('#app > section')].find(s => !s.hidden), id = vis && vis.id;
    if (id === lastId && id !== 'screenReport') return lastScene; // same screen: nothing to work out again
    lastId = id;
    return (lastScene = sceneFor(id));
  }
  function sceneFor(id) {
    switch (id) {
      case 'screenTitle': return 'title';
      case 'screenLoadout': return 'title';
      case 'screenMap': return testMode ? 'title' : 'map';
      case 'screenRun': return 'camp';
      case 'screenBattle': return bossBattle() ? 'boss' : 'battle';
      case 'screenReport': {
        const h = document.querySelector('#report .result h2');
        return h && /victory/i.test(h.textContent) ? 'victory' : 'defeat';
      }
      default: return scene;
    }
  }
  let pendingCheck = 0;
  function check() { cancelAnimationFrame(pendingCheck); pendingCheck = requestAnimationFrame(() => play(sceneNow())); }
  function watch() {
    const app = document.getElementById('app'); if (!app) return;
    new MutationObserver(check).observe(app, { subtree: true, attributes: true, attributeFilter: ['hidden'] });
    const report = document.getElementById('report'); // the result is written in before the report screen shows
    if (report) new MutationObserver(check).observe(report, { childList: true });
    play(sceneNow());
  }

  // ---------- starting, pausing ----------
  function prime() {
    if (primed) return;
    makeDecks();
    for (const d of decks) { d.el.src = SILENT; const p = d.el.play(); if (p && p.catch) p.catch(() => {}); }
    primed = true;
    const s = scene; scene = null; play(s || sceneNow());
  }
  if (A()) A().whenUnlocked(prime);
  document.addEventListener('visibilitychange', () => {
    if (!decks || !primed) return;
    const d = decks[cur];
    if (document.hidden) { for (const x of decks) x.el.pause(); }
    else if (d.key && !quiet() && !(d.el.ended)) { const p = d.el.play(); if (p && p.catch) p.catch(() => {}); setVol(d, 1, 0.3); }
  });

  const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  window.GameMusic = {
    tracks: TRACKS, scenes: SCENES,
    get scene() { return scene; },
    get playing() { return decks ? decks[cur].key : null; },
    get decks() { return decks; },
    // audio.js calls this when a slider or sound-off changes: pause while silent, so nothing streams for nothing
    levels() {
      if (!decks) return;
      const d = decks[cur];
      if (quiet()) { for (const x of decks) x.el.pause(); if (!d.gain) setVol(d, 1, 0); return; }
      if (d.key && d.el.paused && !d.el.ended) { const p = d.el.play(); if (p && p.catch) p.catch(() => {}); setVol(d, 1, 0.3); }
      else if (!d.gain) setVol(d, 1, 0);
      else if (!d.key && scene && !SCENES[scene].once) { const s = scene; scene = null; play(s); }
    },
    creditsHtml() {
      const seen = new Set(), rows = [];
      for (const t of Object.values(TRACKS)) {
        if (seen.has(t.title)) continue; seen.add(t.title);
        rows.push(`<p><b>${esc(t.title)}</b> by ${esc(t.author)}<br>${esc(t.where)}</p>`);
      }
      return rows.join('') + `<p>All music by Tanner Helland, from <a href="${SOURCE}" target="_blank" rel="noopener">github.com/tannerhelland/free-music</a>, under <a href="${LICENCE[1]}" target="_blank" rel="noopener">${LICENCE[0]}</a>. Changes: silence trimmed, loudness levelled, re-encoded as smaller MP3 files.</p>`;
    },
  };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', watch); else watch();
})();
