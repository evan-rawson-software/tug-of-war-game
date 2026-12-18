// Battle sounds and the Settings menu.
// Every battle sound is made here in code with the Web Audio API: no sound files, so nothing to license or credit.
// The music (music.js) plays through the same graph, on its own bus, so Master volume and sound-off cover it too.
// lane3d.js calls GameAudio.attack() on the frame a unit's blow lands (the same moment its attack animation strikes)
// and GameAudio.frame() once per frame with the battle clock, which times the arrow and catapult-stone impacts.
// Sound starts only after the player's first tap or key press, as phone browsers require.
(function () {
  'use strict';
  const SR = 24000; // sample rate of the made sounds; plenty for short effects and cheap to build on a phone

  // ---------- making the sounds ----------
  function rng(seed) { return () => { seed |= 0; seed = seed + 0x6D2B79F5 | 0; let t = Math.imul(seed ^ seed >>> 15, 1 | seed); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
  const TAU = Math.PI * 2;
  const buf = sec => new Float32Array(Math.ceil(sec * SR));
  function noise(n, r) { const x = new Float32Array(n); for (let i = 0; i < n; i++) x[i] = r() * 2 - 1; return x; }
  function lp(x, fc) { const a = 1 - Math.exp(-TAU * fc / SR); let y = 0; for (let i = 0; i < x.length; i++) { y += a * (x[i] - y); x[i] = y; } return x; }
  function hp(x, fc) { const a = 1 - Math.exp(-TAU * fc / SR); let y = 0; for (let i = 0; i < x.length; i++) { y += a * (x[i] - y); x[i] -= y; } return x; }
  // band-pass with a centre that can sweep from f0 to f1 over the sound (RBJ biquad, 0 dB peak)
  function bp(x, f0, q, f1 = f0) {
    let x1 = 0, x2 = 0, y1 = 0, y2 = 0; const n = x.length;
    for (let i = 0; i < n; i++) {
      const f = f0 * Math.pow(f1 / f0, i / n), w = TAU * Math.min(f, SR * 0.45) / SR, al = Math.sin(w) / (2 * q), cw = Math.cos(w), a0 = 1 + al;
      const y = (al * x[i] - al * x2 + 2 * cw * y1 - (1 - al) * y2) / a0;
      x2 = x1; x1 = x[i]; y2 = y1; y1 = y; x[i] = y;
    }
    return x;
  }
  function mixIn(dst, src, gain = 1, at = 0) { const o = Math.round(at * SR); for (let i = 0; i < src.length && i + o < dst.length; i++) dst[i + o] += src[i] * gain; return dst; }
  function env(x, fn) { for (let i = 0; i < x.length; i++) x[i] *= fn(i / SR); return x; }
  function clip(x, k) { const d = Math.tanh(k); for (let i = 0; i < x.length; i++) x[i] = Math.tanh(x[i] * k) / d; return x; }
  function finish(x, peak) {
    let m = 0; for (let i = 0; i < x.length; i++) m = Math.max(m, Math.abs(x[i]));
    const g = m > 0 ? peak / m : 0, fade = Math.min(x.length, Math.round(0.006 * SR));
    for (let i = 0; i < x.length; i++) x[i] *= g;
    for (let i = 0; i < fade; i++) x[x.length - 1 - i] *= i / fade; // no click at the end
    x[0] *= 0.5;
    return x;
  }
  const att = (t, a) => (t < a ? t / a : 1); // a short fade-in, a seconds long
  // a sum of sine partials, each [ratio, amp, decay per second]
  function partials(x, f0, P, r, start = 0) {
    for (const [ratio, amp, dec] of P) {
      const f = f0 * ratio * (1 + (r() - 0.5) * 0.012), ph = r() * TAU, a = amp * (0.8 + r() * 0.4);
      for (let i = Math.round(start * SR); i < x.length; i++) { const t = i / SR - start; x[i] += a * Math.sin(TAU * f * t + ph) * Math.exp(-dec * t) * att(t, 0.002); }
    }
    return x;
  }
  // a sine whose pitch follows fn(t)
  function sweep(x, fn, ampFn, start = 0) {
    let ph = 0;
    for (let i = Math.round(start * SR); i < x.length; i++) { const t = i / SR - start; ph += TAU * fn(t) / SR; x[i] += Math.sin(ph) * ampFn(t); }
    return x;
  }
  // short bursts of filtered noise scattered in time: gravel, debris, crackle
  function grains(x, r, count, from, to, fLo, fHi, len, amp, fall) {
    for (let k = 0; k < count; k++) {
      const at = from + (to - from) * Math.pow(r(), fall), n = Math.round(len * (0.5 + r()) * SR);
      const g = bp(noise(n, r), fLo + (fHi - fLo) * r(), 2.5); env(g, t => Math.exp(-t * 4 / len));
      mixIn(x, g, amp * (1 - (at - from) / (to - from + 1e-6) * 0.7) * (0.5 + r() * 0.5), at);
    }
    return x;
  }

  const MAKE = {
    // soldier: a sword ringing off a shield
    sword(r) {
      const x = buf(0.4);
      partials(x, 1250 + r() * 350, [[1, 1, 20], [1.003, 0.6, 22], [1.47, 0.7, 26], [2.09, 0.55, 30], [2.76, 0.45, 36], [3.9, 0.3, 44], [5.3, 0.2, 55]], r);
      mixIn(x, env(hp(noise(Math.round(0.012 * SR), r), 2500), t => Math.exp(-t * 350)), 2.2);
      mixIn(x, env(lp(noise(Math.round(0.06 * SR), r), 900), t => Math.exp(-t * 70)), 1.6);
      return finish(x, 0.9);
    },
    // brute: a heavy club landing
    club(r) {
      const x = buf(0.5);
      sweep(x, t => 45 + 115 * Math.exp(-t * 18), t => Math.exp(-t * 9) * att(t, 0.003));
      mixIn(x, env(lp(noise(x.length, r), 520), t => Math.exp(-t * 20) * att(t, 0.002)), 2.6);
      mixIn(x, env(bp(noise(Math.round(0.1 * SR), r), 1700, 1.2), t => Math.exp(-t * 45)), 0.9);
      return finish(clip(x, 1.6), 0.95);
    },
    // archer: the bowstring twang as the arrow leaves
    twang(r) {
      const x = buf(0.34), f = 165 + r() * 45, N = Math.round(SR / f), line = lp(noise(N, r), 3500);
      let p = 0;
      for (let i = 0; i < x.length; i++) { const j = p % N, k = (p + 1) % N; const v = line[j]; line[j] = (line[j] + line[k]) * 0.5 * 0.993; x[i] = v * att(i / SR, 0.001); p++; }
      mixIn(x, env(bp(noise(Math.round(0.16 * SR), r), 700, 1.4, 2600), t => Math.sin(Math.PI * Math.min(1, t / 0.16)) * 0.5), 0.5, 0.01);
      return finish(hp(x, 70), 0.8);
    },
    // the arrow striking home
    arrowHit(r) {
      const x = buf(0.16);
      sweep(x, t => 300 - 120 * t, t => Math.exp(-t * 55) * att(t, 0.001));
      mixIn(x, env(bp(noise(x.length, r), 1300, 2), t => Math.exp(-t * 70)), 1.4);
      mixIn(x, env(hp(noise(Math.round(0.01 * SR), r), 3000), t => Math.exp(-t * 400)), 0.8);
      return finish(x, 0.75);
    },
    // flyer: a talon slash, then a beat of the wings pulling away
    claw(r) {
      const x = buf(0.42);
      for (const at of [0, 0.03 + r() * 0.015]) mixIn(x, env(bp(noise(Math.round(0.05 * SR), r), 3200 + r() * 900, 2.5), t => Math.exp(-t * 60) * att(t, 0.001)), at ? 2 : 2.8, at);
      mixIn(x, env(bp(noise(Math.round(0.3 * SR), r), 450, 0.9, 1400), t => Math.sin(Math.PI * Math.min(1, t / 0.3)) ** 2), 0.55, 0.07);
      mixIn(x, env(lp(noise(Math.round(0.07 * SR), r), 320), t => Math.exp(-t * 40) * att(t, 0.01)), 1.4, 0.2);
      return finish(x, 0.8);
    },
    // siege: the catapult arm thumping against its stop, with a wooden creak
    launch(r) {
      const x = buf(0.45);
      mixIn(x, env(bp(noise(Math.round(0.2 * SR), r), 330, 4), t => Math.exp(-t * 28) * att(t, 0.001)), 3);
      sweep(x, t => 150 - 40 * t, t => Math.exp(-t * 24) * att(t, 0.002) * 0.8);
      mixIn(x, env(hp(noise(Math.round(0.02 * SR), r), 2500), t => Math.exp(-t * 200)), 0.7);
      const cr = buf(0.32); let ph = 0;
      for (let i = 0; i < cr.length; i++) { const t = i / SR; ph += (85 + 25 * Math.sin(t * 23 + r() * 0.2) + (r() - 0.5) * 30) / SR; cr[i] = ((ph % 1) * 2 - 1) * Math.sin(Math.PI * t / 0.32) * (0.6 + 0.4 * Math.sin(t * 70)); }
      mixIn(x, bp(cr, 950, 3), 0.5, 0.06);
      return finish(x, 0.85);
    },
    // the catapult stone landing: a boom and scattering rubble
    crash(r) {
      const x = buf(0.8);
      sweep(x, t => 38 + 75 * Math.exp(-t * 14), t => Math.exp(-t * 6) * att(t, 0.003));
      mixIn(x, env(lp(noise(x.length, r), 850), t => Math.exp(-t * 7) * att(t, 0.003)), 2.4);
      grains(x, r, 14, 0.03, 0.55, 1600, 4200, 0.018, 0.5, 1.6);
      return finish(clip(x, 1.8), 0.95);
    },
    // casters sound like their element
    fire(r) {
      const x = buf(0.55);
      mixIn(x, env(lp(noise(x.length, r), 1300), t => att(t, 0.012) * Math.exp(-t * 6)), 1.6);
      mixIn(x, env(lp(noise(Math.round(0.08 * SR), r), 260), t => Math.exp(-t * 40) * att(t, 0.003)), 3);
      mixIn(x, env(bp(noise(x.length, r), 380, 0.7), t => att(t, 0.02) * Math.exp(-t * 5)), 1.4);
      for (let k = 0; k < 28; k++) { const i = Math.round((0.02 + r() * 0.45) * SR), a = (r() * 2 - 1) * 0.9 * Math.exp(-i / SR * 4); for (let j = 0; j < 3 && i + j < x.length; j++) x[i + j] += a * (1 - j / 3); }
      return finish(x, 0.8);
    },
    frost(r) {
      const x = buf(0.62), f = 1.0 + (r() - 0.5) * 0.06;
      [2093, 2637, 3136, 4186].forEach((hz, k) => partials(x, hz * f, [[1, 0.5, 8 + k * 2]], r, k * 0.03));
      env(x, t => 0.75 + 0.25 * Math.sin(t * TAU * 17));
      mixIn(x, env(hp(noise(Math.round(0.3 * SR), r), 4500), t => Math.exp(-t * 14)), 0.5);
      mixIn(x, env(hp(noise(Math.round(0.008 * SR), r), 3000), t => Math.exp(-t * 500)), 1.4);
      return finish(x, 0.72);
    },
    storm(r) {
      const x = buf(0.32); let f = 120, ph = 0, next = 0;
      for (let i = 0; i < x.length; i++) { const t = i / SR; if (t >= next) { f = 60 + r() * 340; next = t + 0.006 + r() * 0.014; } ph += f / SR; x[i] = ((ph % 1) < 0.5 ? 1 : -1) * Math.exp(-t * 9) * att(t, 0.001) * 0.55; }
      const c = hp(noise(x.length, r), 2200); let on = 1;
      for (let i = 0; i < c.length; i++) { if (i % 96 === 0) on = r() < 0.55 ? 1 : 0; c[i] *= on * Math.exp(-i / SR * 12); }
      mixIn(x, c, 0.9);
      return finish(lp(clip(x, 1.4), 5200), 0.78);
    },
    earth(r) {
      const x = buf(0.55);
      sweep(x, t => 40 + 35 * Math.exp(-t * 12), t => Math.exp(-t * 9) * att(t, 0.004));
      grains(x, r, 30, 0.0, 0.38, 500, 1500, 0.02, 0.55, 1.4);
      return finish(clip(x, 1.3), 0.9);
    },
    shadow(r) {
      const x = buf(0.5);
      for (const hz of [110, 113.4, 55.2]) { let ph = r(); for (let i = 0; i < x.length; i++) { ph += hz / SR; x[i] += ((ph % 1) * 2 - 1) * 0.4; } }
      // a low growl that opens and closes
      let y = 0; for (let i = 0; i < x.length; i++) { const t = i / SR, fc = 250 + 1300 * Math.exp(-((t - 0.07) ** 2) / 0.004), a = 1 - Math.exp(-TAU * fc / SR); y += a * (x[i] - y); x[i] = y; }
      env(x, t => att(t, 0.03) * Math.exp(-t * 7));
      mixIn(x, env(bp(noise(x.length, r), 1500, 1), t => att(t, 0.05) * Math.exp(-t * 8)), 0.35);
      return finish(x, 0.75);
    },
    light(r) {
      const x = buf(0.6), f = 880 + r() * 110;
      partials(x, f, [[1, 1, 6], [2.0, 0.5, 9], [3.0, 0.3, 12], [4.2, 0.2, 16]], r);
      sweep(x, t => 1500 + 9000 * t, t => (t < 0.16 ? Math.sin(Math.PI * t / 0.16) * 0.25 : 0));
      return finish(x, 0.68);
    },
    // a caster with no element: a plain magic bolt
    arcane(r) {
      const x = buf(0.36);
      sweep(x, t => (950 - 630 * Math.min(1, t / 0.3)) * (1 + 0.04 * Math.sin(t * TAU * 30)), t => Math.exp(-t * 9) * att(t, 0.005));
      sweep(x, t => 2 * (950 - 630 * Math.min(1, t / 0.3)), t => Math.exp(-t * 12) * att(t, 0.005) * 0.3);
      return finish(x, 0.75);
    },
  };
  const VARIANTS = 3;
  // how loud each sound sits in the mix, and how many of it may play at once
  // LOUD is a target loudness over each sound's first 0.15 s, so a ringing sword and a booming crash sit level
  const LOUD = { sword: 0.05, club: 0.085, twang: 0.045, arrowHit: 0.04, claw: 0.055, launch: 0.055, crash: 0.1, fire: 0.06, frost: 0.05, storm: 0.055, earth: 0.07, shadow: 0.055, light: 0.05, arcane: 0.055 };
  const LOUD_ALL = 2.5; // lifts every target together: the master and battle sliders then scale it down
  const MIX = {};
  const CAP = { launch: 2, crash: 2 };
  // a sound counts against the limits only for its first BUSY seconds: the loud part; quiet tails may overlap
  const MAX_VOICES = 8, MIN_GAP = 0.045, BUSY = 0.22;
  const ELEMENT = { Fire: 'fire', Frost: 'frost', Storm: 'storm', Earth: 'earth', Shadow: 'shadow', Light: 'light' };
  const FLIGHT = { archer: 0.22, siege: 0.5 }; // battle seconds from release to impact, as drawn in units3d.js

  // ---------- settings, kept between visits ----------
  const MUSIC_MIX = 0.5; // music sits about 6 dB under the battle sounds at equal slider settings
  const KEY = 'tow.audio.v1';
  const set = { master: 80, sfx: 80, music: 60, muted: false };
  try { Object.assign(set, JSON.parse(localStorage.getItem(KEY) || '{}')); } catch (e) { /* private mode: defaults */ }
  const save = () => { try { localStorage.setItem(KEY, JSON.stringify(set)); } catch (e) { /* ignore */ } };
  const level = v => Math.pow(Math.max(0, Math.min(100, v)) / 100, 1.7); // slider to gain, so the middle sounds like the middle

  // ---------- the audio graph ----------
  let ctx = null, master = null, sfxBus = null, musicBus = null, meter = null, meterBuf = null, bank = null, built = false, unlocked = false;
  const voices = [], lastAt = {}, stats = { played: {}, dropped: 0 };
  function applyLevels() {
    if (!ctx) return;
    const t = ctx.currentTime;
    master.gain.setTargetAtTime(set.muted ? 0 : level(set.master), t, 0.02);
    sfxBus.gain.setTargetAtTime(level(set.sfx), t, 0.02);
    musicBus.gain.setTargetAtTime(level(set.music) * MUSIC_MIX, t, 0.02);
    if (window.GameMusic) window.GameMusic.levels();
  }
  function build() {
    const AC = window.AudioContext || window.webkitAudioContext; if (!AC) return false;
    ctx = new AC();
    const comp = ctx.createDynamicsCompressor(); // a safety net so a big fight never clips
    comp.threshold.value = -14; comp.knee.value = 6; comp.ratio.value = 12; comp.attack.value = 0.003; comp.release.value = 0.25;
    master = ctx.createGain(); sfxBus = ctx.createGain(); musicBus = ctx.createGain();
    sfxBus.connect(master); musicBus.connect(master); master.connect(comp); comp.connect(ctx.destination);
    meter = ctx.createAnalyser(); meter.fftSize = 1024; meterBuf = new Float32Array(meter.fftSize); comp.connect(meter);
    applyLevels();
    return true;
  }
  function loudness(d) { const n = Math.min(d.length, Math.round(0.15 * SR)); let e = 0, pk = 0; for (let i = 0; i < d.length; i++) { if (i < n) e += d[i] * d[i]; pk = Math.max(pk, Math.abs(d[i])); } return [Math.sqrt(e / n), pk]; }
  function mixFor(name, d) { const [rms, pk] = loudness(d); return Math.min(LOUD_ALL * LOUD[name] / Math.max(rms, 1e-4), 0.95 / Math.max(pk, 1e-4)); }
  // builds the sounds a few at a time, so the first tap never stutters
  function makeBank() {
    bank = {};
    const names = Object.keys(MAKE);
    (function next() {
      const name = names.shift(); if (!name) { built = true; return; }
      bank[name] = Array.from({ length: VARIANTS }, (_, v) => {
        const d = MAKE[name](rng((v + 1) * 7919)); if (v === 0) MIX[name] = mixFor(name, d);
        const b = ctx.createBuffer(1, d.length, SR); b.getChannelData(0).set(d); return b;
      });
      setTimeout(next, 0);
    })();
  }
  function unlock() {
    if (!ctx && !build()) return;
    if (ctx.state !== 'running') ctx.resume();
    if (!unlocked) {
      unlocked = true;
      const s = ctx.createBufferSource(); s.buffer = ctx.createBuffer(1, 1, SR); s.connect(ctx.destination); s.start(0); // wakes iPhone audio
      setTimeout(() => { if (!bank) makeBank(); }, 0);
      for (const fn of onUnlock.splice(0)) { try { fn(); } catch (e) { /* one listener failing must not stop sound */ } }
    }
  }
  const onUnlock = [];
  for (const ev of ['pointerdown', 'touchend', 'keydown']) window.addEventListener(ev, unlock, { capture: true, passive: true });
  document.addEventListener('visibilitychange', () => { if (!ctx) return; if (document.hidden) ctx.suspend(); else if (unlocked) ctx.resume(); });

  // plays one sound; pan -1 (left) to 1 (right), vol 0..1; quietly drops it when too many are playing
  function play(name, pan = 0, vol = 1) {
    if (!ctx || !bank || ctx.state !== 'running' || set.muted || !bank[name]) return false;
    const now = ctx.currentTime;
    for (let i = voices.length - 1; i >= 0; i--) if (voices[i].end <= now) voices.splice(i, 1);
    // when it's busy, the fights you can see come first
    if (voices.length >= (vol < 1 ? MAX_VOICES / 2 : MAX_VOICES)) { stats.dropped++; return false; }
    let same = 0; for (const v of voices) if (v.n === name) same++;
    if (same >= (CAP[name] || 3) || now - (lastAt[name] ?? -9) < MIN_GAP) { stats.dropped++; return false; }
    const b = bank[name][Math.floor(Math.random() * VARIANTS)], rate = 0.93 + Math.random() * 0.14;
    const src = ctx.createBufferSource(); src.buffer = b; src.playbackRate.value = rate;
    const g = ctx.createGain(); g.gain.value = MIX[name] * vol * (0.82 + Math.random() * 0.18) / (1 + 0.18 * voices.length);
    src.connect(g);
    let tail = g;
    if (ctx.createStereoPanner) { const p = ctx.createStereoPanner(); p.pan.value = Math.max(-0.8, Math.min(0.8, pan)); g.connect(p); tail = p; }
    tail.connect(sfxBus);
    src.onended = () => { src.disconnect(); g.disconnect(); if (tail !== g) tail.disconnect(); };
    src.start(now);
    voices.push({ n: name, end: now + Math.min(BUSY, b.duration) / rate }); lastAt[name] = now; stats.played[name] = (stats.played[name] || 0) + 1;
    return true;
  }

  // where a point sits on screen (a projected vector, x and y -1..1) decides its pan and how loud it is
  function place(ndc) {
    if (!ndc) return [0, 1];
    const off = Math.abs(ndc.x) > 1.05 || Math.abs(ndc.y) > 1.05 || ndc.z > 1;
    return [ndc.x * 0.75, off ? 0.35 : 1];
  }
  let clock = 0;
  const pending = [];
  function soundFor(type, u) {
    if (type === 'caster') return ELEMENT[u && u.se] || 'arcane';
    return { soldier: 'sword', brute: 'club', archer: 'twang', flyer: 'claw', siege: 'launch' }[type] || 'sword';
  }
  window.GameAudio = {
    // a unit's blow lands now (or its arrow or stone leaves now); ndc and tgNdc are projected screen positions
    attack(type, u, ndc, tgNdc) {
      if (!bank || set.muted) return;
      const [pan, vol] = place(ndc);
      play(soundFor(type, u), pan, vol);
      if (FLIGHT[type]) { const [p2, v2] = place(tgNdc || ndc); pending.push({ due: clock + FLIGHT[type], name: type === 'archer' ? 'arrowHit' : 'crash', pan: p2, vol: v2 }); }
    },
    // the battle clock, once per frame; a clock that goes back means a new battle
    frame(c) {
      if (c < clock - 1e-3) pending.length = 0;
      clock = c;
      for (let i = pending.length - 1; i >= 0; i--) { const s = pending[i]; if (s.due <= c) { pending.splice(i, 1); if (c - s.due < 0.3) play(s.name, s.pan, s.vol); } }
      if (pending.length > 64) pending.splice(0, pending.length - 64);
    },
    play, stats, voices, sounds: Object.keys(MAKE), settings: set, openSettings, unlock,
    // for music.js: the audio context and the bus music plays into (made on first use), and a call once sound is allowed
    musicOut() { if (!ctx && !build()) return null; return { ctx, bus: musicBus }; },
    whenUnlocked(fn) { if (unlocked) fn(); else onUnlock.push(fn); },
    get unlocked() { return unlocked; },
    // the loudest sample leaving the speakers over the last few hundredths of a second (0..1, 1 is the clipping point)
    peak() { if (!meter) return 0; meter.getFloatTimeDomainData(meterBuf); let m = 0; for (const v of meterBuf) m = Math.max(m, Math.abs(v)); return m; },
    // true once sound is on and every sound is built
    get ready() { return !!(built && ctx && ctx.state === 'running'); },
    _make: MAKE, _rng: rng, _mixFor: mixFor, SR,
  };

  // ---------- the Settings menu ----------
  const GEAR = '<svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true"><path fill="#D9A441" d="M10.3 2h3.4l.5 2.6c.7.2 1.4.5 2 .8l2.2-1.5 2.4 2.4-1.5 2.2c.3.6.6 1.3.8 2l2.6.5v3.4l-2.6.5c-.2.7-.5 1.4-.8 2l1.5 2.2-2.4 2.4-2.2-1.5c-.6.3-1.3.6-2 .8l-.5 2.6h-3.4l-.5-2.6c-.7-.2-1.4-.5-2-.8l-2.2 1.5-2.4-2.4 1.5-2.2c-.3-.6-.6-1.3-.8-2L2 13.7v-3.4l2.6-.5c.2-.7.5-1.4.8-2L3.9 5.6l2.4-2.4 2.2 1.5c.6-.3 1.3-.6 2-.8z"/><circle cx="12" cy="12" r="3.3" fill="#1C1A21"/></svg>';
  const CSS = `
#gaSettings{position:fixed;inset:0;z-index:80;display:flex;align-items:center;justify-content:center;padding:16px;background:rgba(6,5,9,.72)}
#gaSettings .gaBox{width:100%;max-width:420px;padding:16px 16px 14px;display:flex;flex-direction:column;gap:12px;color:#EDE6D6;background:linear-gradient(180deg,#2A2630,#1A1820);border:2px solid #8A6A2E;border-radius:10px;box-shadow:inset 0 1px 0 rgba(255,220,150,.12),inset 0 0 0 1px rgba(0,0,0,.6),0 0 0 1px #000,0 10px 30px rgba(0,0,0,.7)}
#gaSettings .gaBox:focus{outline:none}
#startBarSettings{margin-right:auto}
#gaSettings h2{font-family:Cinzel,Georgia,"Times New Roman",serif;color:#D9A441;font-size:22px;text-align:center;margin:0;letter-spacing:.04em}
#gaSettings .gaSec{font-family:Cinzel,Georgia,serif;font-size:13px;letter-spacing:.08em;text-transform:uppercase;color:#A9A294;border-bottom:1px solid #3A3440;padding-bottom:4px}
#gaSettings .gaRow{display:grid;grid-template-columns:1fr auto;gap:2px 10px;align-items:center}
#gaSettings .gaRow b{font-weight:600}
#gaSettings .gaRow output{font-variant-numeric:tabular-nums;color:#D9A441;font-weight:700;min-width:3ch;text-align:right}
#gaSettings input[type=range]{grid-column:1/-1;width:100%;height:36px;margin:0;accent-color:#D9A441;background:transparent}
#gaSettings input[type=range]:disabled{opacity:.4}
#gaSettings .gaBtn{min-height:44px;padding:8px 12px;border-radius:6px;font:inherit;cursor:pointer;color:#EDE6D6;background:#26232C;border:1px solid #6B6474}
#gaSettings .gaBtn[aria-pressed=true]{border-color:#D9A441;color:#D9A441;background:#2A2620}
#gaSettings .gaDone{background:#D9A441;border:2px solid #F0CF85;color:#1C1A21;font-weight:700}
#gaSettings .gaNote{font-size:12px;color:#A9A294;margin:0}
#gaSettings .gaBox{max-height:calc(100vh - 32px);overflow-y:auto}
#gaCreditList{font-size:13px;line-height:1.4;color:#CFC7B6;display:flex;flex-direction:column;gap:8px}
#gaCreditList p{margin:0}
#gaCreditList a{color:#D9A441}
.gaGear{display:inline-flex;align-items:center;justify-content:center;min-width:44px;min-height:44px;padding:0 10px}
`;
  let modal = null, lastFocus = null;
  function el(html) { const d = document.createElement('div'); d.innerHTML = html.trim(); return d.firstChild; }
  function openSettings() {
    unlock();
    if (!modal) {
      modal = el(`<div id="gaSettings" role="dialog" aria-modal="true" aria-labelledby="gaH" hidden><div class="gaBox" tabindex="-1">
        <h2 id="gaH">Settings</h2>
        <div class="gaSec">Sound</div>
        <label class="gaRow"><b>Master volume</b><output id="gaMasterV"></output><input type="range" id="gaMaster" min="0" max="100" step="1"></label>
        <label class="gaRow"><b>Music</b><output id="gaMusicV"></output><input type="range" id="gaMusic" min="0" max="100" step="1"></label>
        <label class="gaRow"><b>Battle sounds</b><output id="gaSfxV"></output><input type="range" id="gaSfx" min="0" max="100" step="1"></label>
        <button type="button" class="gaBtn" id="gaMute" aria-pressed="false"></button>
        <p class="gaNote">Let go of the Master or Battle sounds slider to hear a sample.</p>
        <button type="button" class="gaBtn" id="gaCredits">Music credits</button>
        <div id="gaCreditList" hidden></div>
        <button type="button" class="gaBtn gaDone" id="gaDone">Done</button>
      </div></div>`);
      document.body.appendChild(modal);
      const $ = id => modal.querySelector('#' + id);
      const sample = () => { if (!bank) return; const n = ['sword', 'club', 'twang', 'claw', 'fire', 'launch']; play(n[Math.floor(Math.random() * n.length)], 0, 1); };
      for (const [id, k] of [['gaMaster', 'master'], ['gaMusic', 'music'], ['gaSfx', 'sfx']]) {
        const s = $(id);
        s.addEventListener('input', () => { set[k] = +s.value; $(id + 'V').textContent = s.value; applyLevels(); save(); });
        if (k !== 'music') s.addEventListener('change', sample); // the music is already playing: no sample needed
      }
      $('gaCredits').addEventListener('click', () => {
        const box = $('gaCreditList'), open = box.hidden;
        if (open && window.GameMusic) box.innerHTML = window.GameMusic.creditsHtml();
        box.hidden = !open; $('gaCredits').setAttribute('aria-expanded', String(open));
        $('gaCredits').textContent = open ? 'Hide music credits' : 'Music credits';
      });
      $('gaCredits').hidden = !window.GameMusic;
      $('gaMute').addEventListener('click', () => { set.muted = !set.muted; applyLevels(); save(); sync(); if (!set.muted) sample(); });
      $('gaDone').addEventListener('click', closeSettings);
      modal.addEventListener('click', e => { if (e.target === modal) closeSettings(); });
      modal.addEventListener('keydown', e => { if (e.key === 'Escape') closeSettings(); });
    }
    sync();
    lastFocus = document.activeElement;
    modal.hidden = false;
    modal.querySelector('.gaBox').focus({ preventScroll: true });
  }
  function closeSettings() { if (!modal) return; modal.hidden = true; if (lastFocus && lastFocus.focus) lastFocus.focus({ preventScroll: true }); }
  function sync() {
    if (!modal) return;
    const $ = id => modal.querySelector('#' + id);
    $('gaMaster').value = set.master; $('gaMasterV').textContent = set.master;
    $('gaSfx').value = set.sfx; $('gaSfxV').textContent = set.sfx;
    $('gaMusic').value = set.music; $('gaMusicV').textContent = set.music;
    $('gaMaster').disabled = $('gaSfx').disabled = $('gaMusic').disabled = set.muted;
    $('gaMute').textContent = set.muted ? 'Sound is off: tap to turn it on' : 'Turn all sound off';
    $('gaMute').setAttribute('aria-pressed', String(set.muted));
    document.querySelectorAll('.gaGear').forEach(b => b.setAttribute('aria-label', set.muted ? 'Settings (sound is off)' : 'Settings'));
  }

  // the ways in: a Settings button on the title screen, and a gear on the run bar and the battle bars
  function addButtons() {
    if (!document.getElementById('gaCss')) { const s = document.createElement('style'); s.id = 'gaCss'; s.textContent = CSS; document.head.appendChild(s); }
    const menu = document.querySelector('#screenTitle .menu');
    if (menu && !document.getElementById('btnSettings')) { const b = el('<button class="btn" id="btnSettings" type="button">Settings</button>'); b.onclick = openSettings; menu.appendChild(b); }
    const hudMenu = document.getElementById('hudMenu');
    if (hudMenu && !document.getElementById('hudSettings')) { const b = el(`<button class="hudI gaGear" id="hudSettings" type="button" aria-label="Settings">${GEAR}</button>`); b.onclick = openSettings; hudMenu.after(b); }
    for (const bar of ['combatBar', 'startBar']) {
      const quit = document.querySelector(`#${bar} .in > button`);
      if (quit && !document.getElementById(bar + 'Settings')) { const b = el(`<button class="btn gaGear" id="${bar}Settings" type="button" aria-label="Settings">${GEAR}</button>`); b.onclick = openSettings; quit.after(b); }
    }
    sync();
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', addButtons); else addButtons();
})();
