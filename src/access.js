// Accessibility options: the Accessibility section of the Settings menu, and the one place the rest of the game asks
// how to draw for this player. The spec (for the Godot port too) is docs/accessibility.md.
// Nothing here touches the rules: the same battle plays out with every option.
(function () {
  'use strict';
  const KEY = 'tow.access.v1';
  const reduceOS = !!(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches);
  const set = { colors: 'standard', text: 'normal', bars: 'normal', speed: 'normal', calm: reduceOS };
  try { Object.assign(set, JSON.parse(localStorage.getItem(KEY) || '{}')); } catch (e) { /* private mode: defaults */ }
  const save = () => { try { localStorage.setItem(KEY, JSON.stringify(set)); } catch (e) { /* ignore */ } };

  // ---------- what each choice means ----------
  // team colours: [your side, the enemy]. "safe" is blue against orange (Okabe-Ito), apart for every common kind of
  // colour blindness, and the health bars match the side instead of green against yellow
  const PALETTE = {
    standard: { you: '#4F7FE0', foe: '#D9552E', youEdge: '#9DBBF5', foeEdge: '#F5A48A', hp: ['#6FD08C', '#E8B84A'],
      hpGrad: [['#b4efbf', '#6FD08C', '#2f7a46'], ['#ffe39a', '#E8B84A', '#a8601d']],
      cloth: [{ main: '#3d6fd6', trim: '#263f7d' }, { main: '#cc4538', trim: '#7c2a22' }] },
    safe: { you: '#3A8DDE', foe: '#E69F00', youEdge: '#A9D3F5', foeEdge: '#FFD27A', hp: ['#56B4E9', '#F0A500'],
      hpGrad: [['#c4e6fa', '#56B4E9', '#1f6c9c'], ['#ffe0a0', '#F0A500', '#94600a']],
      cloth: [{ main: '#2f7fd8', trim: '#18467e' }, { main: '#e39400', trim: '#7d5200' }] },
  };
  const TEXT = { normal: 1, large: 1.15, xlarge: 1.3 };
  const BARS = { normal: 1, large: 1.7 };
  const SPEED = { normal: 1, slower: 0.75, slowest: 0.5 };
  const pick = (map, k) => map[k] != null ? k : Object.keys(map)[0];

  const A = window.GameAccess = {
    settings: set,
    get palette() { return PALETTE[pick(PALETTE, set.colors)]; },
    // a health bar's fill for a side (0 yours, 1 the enemy), and how much bigger bars are drawn
    hpColor(side) { return this.palette.hp[side ? 1 : 0]; },
    get barScale() { return BARS[pick(BARS, set.bars)]; },
    get textScale() { return TEXT[pick(TEXT, set.text)]; },
    // battle time runs at this rate (the Speed ×4 button multiplies on top)
    get speed() { return SPEED[pick(SPEED, set.speed)]; },
    // true: no hit flashes, no pop-in overshoot, no pulsing, and any shake is skipped (multiply shakes by motion)
    get calm() { return !!set.calm; },
    get motion() { return set.calm ? 0 : 1; },
    font(px) { return Math.round(px * this.textScale) + 'px'; },
    apply,
  };

  // ---------- applying a change ----------
  let lastColors = null;
  function apply() {
    const root = document.documentElement, p = A.palette;
    root.style.setProperty('--you', p.you); root.style.setProperty('--foe', p.foe);
    root.classList.toggle('a11yCalm', A.calm);
    root.classList.toggle('a11yBars', A.barScale > 1);
    scaleText();
    if (lastColors !== set.colors) { lastColors = set.colors; window.dispatchEvent(new CustomEvent('access-change', { detail: { colors: true } })); }
    else window.dispatchEvent(new CustomEvent('access-change', { detail: {} }));
  }

  // text size: every px font size in the page's own style sheets and inline styles is scaled from its original
  const baseRule = new WeakMap(), baseEl = new WeakMap();
  function scaleRules(list, s) {
    for (const r of list) {
      if (r.cssRules && !r.style) { scaleRules(r.cssRules, s); continue; }
      if (!r.style) continue;
      let base = baseRule.get(r);
      if (base === undefined) { const m = /^([\d.]+)px$/.exec(r.style.fontSize || ''); base = m ? +m[1] : null; baseRule.set(r, base); }
      if (base) r.style.fontSize = Math.round(base * s * 10) / 10 + 'px';
    }
  }
  function scaleEl(el, s) {
    let base = baseEl.get(el);
    if (base === undefined) { const m = /^([\d.]+)px$/.exec(el.style.fontSize || ''); base = m ? +m[1] : null; baseEl.set(el, base); }
    if (base) el.style.fontSize = Math.round(base * s * 10) / 10 + 'px';
  }
  let scaling = false;
  function scaleText(nodes) {
    const s = A.textScale; scaling = true;
    try {
      if (!nodes) for (const sh of document.styleSheets) { try { scaleRules(sh.cssRules, s); } catch (e) { /* another origin's sheet */ } }
      for (const n of nodes || [document.body]) {
        if (!n || n.nodeType !== 1) continue;
        if (n.style && n.style.fontSize) scaleEl(n, s);
        n.querySelectorAll('[style*="font-size"]').forEach(el => scaleEl(el, s));
      }
    } finally { scaling = false; }
  }

  // ---------- the Accessibility section, added to the Settings menu when it opens ----------
  const ROWS = [
    { k: 'colors', label: 'Team colours', opts: [['standard', 'Standard'], ['safe', 'Colourblind-safe']], note: 'Colourblind-safe makes your side blue and the enemy orange, health bars included.' },
    { k: 'text', label: 'Text size', opts: [['normal', 'Normal'], ['large', 'Large'], ['xlarge', 'Extra large']] },
    { k: 'bars', label: 'Health bars', opts: [['normal', 'Normal'], ['large', 'Large']] },
    { k: 'speed', label: 'Battle speed', opts: [['normal', 'Normal'], ['slower', 'Slower'], ['slowest', 'Slowest']], note: 'Slower gives you more time to watch. The Speed button still speeds it up.' },
    { k: 'calm', label: 'Calm effects', opts: [[false, 'Off'], [true, 'On']], note: 'No hit flashes, pulsing or shaking.' },
  ];
  const CSS = `
#gaSettings .gaBox{max-height:calc(100vh - 32px);max-height:calc(100dvh - 32px);overflow-y:auto;overscroll-behavior:contain}
#gaSettings .axRow{display:flex;flex-direction:column;gap:5px}
#gaSettings .axRow>b{font-weight:600}
#gaSettings .axSeg{display:flex;gap:6px}
#gaSettings .axSeg .gaBtn{flex:1 1 0;min-width:0;padding:8px 6px}
html.a11yCalm *,html.a11yCalm *::before,html.a11yCalm *::after{animation:none!important;transition:none!important}
html.a11yBars .bar.hp{height:26px;border-radius:13px}html.a11yBars .bar.hp>i{border-radius:11px}html.a11yBars .bar.hp>span{font-size:13px}
`;
  function addCss() {
    if (document.getElementById('axCss')) return;
    const s = document.createElement('style'); s.id = 'axCss'; s.textContent = CSS; document.head.appendChild(s);
  }
  function addSection(modal) {
    if (modal.querySelector('#axSec')) return;
    const done = modal.querySelector('#gaDone'); if (!done) return;
    const box = document.createElement('div'); box.id = 'axSec'; box.style.cssText = 'display:flex;flex-direction:column;gap:12px';
    box.innerHTML = '<div class="gaSec">Accessibility</div>' + ROWS.map(r =>
      `<div class="axRow" role="group" aria-label="${r.label}"><b>${r.label}</b><div class="axSeg">` +
      r.opts.map(([v, t]) => `<button type="button" class="gaBtn" data-k="${r.k}" data-v="${v}" aria-pressed="false">${t}</button>`).join('') +
      `</div>${r.note ? `<p class="gaNote">${r.note}</p>` : ''}</div>`).join('');
    done.before(box);
    box.addEventListener('click', e => {
      const b = e.target.closest('button[data-k]'); if (!b) return;
      const k = b.dataset.k, v = k === 'calm' ? b.dataset.v === 'true' : b.dataset.v;
      if (set[k] === v) return;
      set[k] = v; save(); apply(); sync(modal);
    });
    sync(modal);
  }
  function sync(modal) {
    modal.querySelectorAll('#axSec button[data-k]').forEach(b => {
      const cur = String(set[b.dataset.k]); b.setAttribute('aria-pressed', String(cur === b.dataset.v));
    });
  }

  // the Settings menu is built by audio.js the first time it opens; watch for it, and for anything new to scale
  function start() {
    addCss(); apply();
    new MutationObserver(muts => {
      if (scaling) return;
      const added = [];
      for (const m of muts) for (const n of m.addedNodes) {
        if (n.nodeType !== 1) continue;
        if (n.tagName === 'STYLE' || n.tagName === 'LINK') { scaleText(); continue; }
        added.push(n);
        const modal = n.id === 'gaSettings' ? n : null;
        if (modal) addSection(modal);
      }
      if (added.length && A.textScale !== 1) scaleText(added);
    }).observe(document.documentElement, { childList: true, subtree: true });
    const m = document.getElementById('gaSettings'); if (m) addSection(m);
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start); else start();
})();
