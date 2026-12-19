// Art set switch: which set of Blender unit models the battles draw, Warband (assets/units/v2/, the default) or Classic
// (assets/units/), kept for testing the new art against the old. The spec (for the Godot port too) is docs/art-sets.md.
// The choice is saved in localStorage 'tow.art'; ?art=classic or ?art=warband in the page's address overrides it and
// saves it. The Settings menu gets a small Debug section with a two-button row (Unit art: Warband | Classic), added the
// way access.js adds its Accessibility section: watching for the menu, which audio.js builds the first time it opens.
// A change takes effect at once: unit-models.js hears the 'art-change' event, drops the loaded models and loads the
// other set's as units are drawn (a page without the battle's models just reads the setting when they start).
// Nothing here touches the rules: the same battle plays out with either set.
(function () {
  'use strict';
  const KEY = 'tow.art', SETS = ['warband', 'classic'];
  const ok = v => SETS.includes(v);
  let cur = 'warband';
  try {
    const q = new URLSearchParams(location.search).get('art');
    if (ok(q)) { cur = q; localStorage.setItem(KEY, q); }
    else { const s = localStorage.getItem(KEY); if (ok(s)) cur = s; }
  } catch (e) { /* private mode: the default, or the address's choice for this visit */ const q = new URLSearchParams(location.search).get('art'); if (ok(q)) cur = q; }

  const A = window.GameArt = {
    SETS,
    get set() { return cur; },
    // switches the set: saved, then announced to the battle's models (window 'art-change', detail { set })
    choose(v) {
      if (!ok(v) || v === cur) return;
      cur = v;
      try { localStorage.setItem(KEY, v); } catch (e) { /* not saved: this visit only */ }
      window.dispatchEvent(new CustomEvent('art-change', { detail: { set: v } }));
      document.querySelectorAll('#artSec button[data-art]').forEach(sync);
    },
  };

  // ---------- the Debug section of the Settings menu ----------
  const sync = b => b.setAttribute('aria-pressed', String(b.dataset.art === cur));
  function addSection(modal) {
    if (modal.querySelector('#artSec')) return;
    const done = modal.querySelector('#gaDone'); if (!done) return;
    const box = document.createElement('div'); box.id = 'artSec'; box.style.cssText = 'display:flex;flex-direction:column;gap:12px';
    // the row classes are access.js's (axRow, axSeg), styled by its style sheet
    box.innerHTML = '<div class="gaSec">Debug</div>' +
      '<div class="axRow" role="group" aria-label="Unit art"><b>Unit art</b><div class="axSeg">' +
      '<button type="button" class="gaBtn" data-art="warband" aria-pressed="false">Warband</button>' +
      '<button type="button" class="gaBtn" data-art="classic" aria-pressed="false">Classic</button>' +
      '</div><p class="gaNote">Which unit models the battles draw: the new Warband set or the Classic one. Warband units still being made show their Classic model.</p></div>';
    done.before(box);
    box.addEventListener('click', e => { const b = e.target.closest('button[data-art]'); if (b) A.choose(b.dataset.art); });
    box.querySelectorAll('button[data-art]').forEach(sync);
  }
  function start() {
    new MutationObserver(muts => {
      for (const m of muts) for (const n of m.addedNodes) if (n.nodeType === 1 && n.id === 'gaSettings') addSection(n);
    }).observe(document.body || document.documentElement, { childList: true, subtree: true });
    const m = document.getElementById('gaSettings'); if (m) addSection(m);
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start); else start();
})();
