// Controller support for the browser demo: gamepads (Xbox, PlayStation, Switch Pro, Steam Deck's built-in controls)
// and the keyboard arrows. The full control scheme, with the names the Godot port reuses, is in docs/controls.md.
//
// How it works: the D-pad or left stick moves focus between whatever buttons are visible on the top layer (an open
// dialog, else the screen), A presses the focused one, and the other buttons look for a button tagged with a role.
// Screens tag buttons with data-pad="back|main|prev|next|alt|info|speed|view|menu"; untagged screens still work
// through the fallbacks in ROLE below. Scenes drawn in 3D can add pickable spots with Pad.addTargets().
// A button can carry two hint texts: data-pad-text="..." replaces its text while a controller is in use.
(function () {
  'use strict';
  const D = document;

  // ---------- the control scheme ----------
  // standard Gamepad API button indices (Steam Deck, Xbox and most pads report this layout)
  const B = { A: 0, B: 1, X: 2, Y: 3, LB: 4, RB: 5, LT: 6, RT: 7, VIEW: 8, MENU: 9, LS: 10, RS: 11, UP: 12, DOWN: 13, LEFT: 14, RIGHT: 15 };
  const ACTION = { A: 'press', B: 'back', X: 'info', Y: 'alt', LB: 'prev', RB: 'next', LT: 'view', RT: 'speed', VIEW: 'settings', MENU: 'main', UP: 'up', DOWN: 'down', LEFT: 'left', RIGHT: 'right' };
  const DEAD = 0.5, FIRST = 380, REPEAT = 110, SCROLL = 1100; // stick deadzone, ms to first repeat, ms between repeats, px/s for the right stick

  // button glyphs by controller family ('kb' shows none)
  const GLYPH = {
    xbox: { press: 'A', back: 'B', info: 'X', alt: 'Y', prev: 'LB', next: 'RB', view: 'LT', speed: 'RT', main: '☰', settings: '⧉' },
    ps: { press: '✕', back: '○', info: '□', alt: '△', prev: 'L1', next: 'R1', view: 'L2', speed: 'R2', main: 'OPT', settings: 'SHR' },
    nin: { press: 'B', back: 'A', info: 'Y', alt: 'X', prev: 'L', next: 'R', view: 'ZL', speed: 'ZR', main: '+', settings: '−' },
  };
  const familyOf = id => /054c|playstation|dualsense|dualshock|wireless controller/i.test(id) ? 'ps' : /057e|nintendo|pro controller|joy-con/i.test(id) ? 'nin' : 'xbox';

  // fallbacks for screens that don't tag their buttons: [selector, or a test on the button's label]
  const words = b => [b.getAttribute('aria-label') || '', [...b.childNodes].filter(n => !(n.classList && n.classList.contains('padG'))).map(n => n.textContent).join('')].map(t => t.trim());
  const ROLE = {
    back: [b => words(b).some(t => /^(✕|×|close|cancel|cancel placing|deselect|done|not now)$|^back( to the title)?$/i.test(t)), '#btnLeaveNode'],
    main: ['.dock .btn.gold', '#runBar .btn.gold', '#mapSheet .btn.gold', '.btn.gold'],
    alt: [b => words(b).some(t => /\b(turn|reroll)\b/i.test(t))],
    prev: [], next: [], info: [],
    speed: ['#btnFast'], view: ['#btnView'], settings: ['.gaGear', '#btnSettings'],
  };
  const TABS = '[data-pad-tabs], [role=tablist], [role=group], .filters, #menu';
  const FOCUSABLE = 'button:not(:disabled), a[href], input:not([type=hidden]):not(:disabled), select:not(:disabled), summary, [tabindex]:not([tabindex="-1"]), [data-pad-focus]';
  const LAYERS = '[data-pad-layer], [role=dialog], [aria-modal=true], #runModal, #modal';

  // ---------- state ----------
  let mode = 'pointer', family = 'xbox', virt = null, lastRect = null, lastScreen = '', dirty = true, badgeAt = 0;
  const held = {}, handlers = {}, providers = [];
  let look = null;

  // ---------- geometry and visibility ----------
  const rectOf = el => el.getBoundingClientRect();
  function shown(el) {
    if (!el || !el.isConnected || el.closest('[hidden], [inert], [aria-hidden=true]')) return false;
    const r = rectOf(el); if (r.width <= 0 || r.height <= 0) return false;
    const cs = getComputedStyle(el); if (cs.visibility === 'hidden' || cs.display === 'none') return false;
    // kept only for screen readers: inside a box clipped down to a pixel (the flat build grid under the 3D board)
    for (let e = el.parentElement; e && e !== D.body; e = e.parentElement) { const q = rectOf(e); if ((q.width <= 2 || q.height <= 2) && getComputedStyle(e).overflow !== 'visible') return false; }
    return true;
  }
  function zOf(el) { let z = 0; for (let e = el; e && e !== D.body; e = e.parentElement) { const v = parseInt(getComputedStyle(e).zIndex, 10); if (!isNaN(v)) z = Math.max(z, v); } return z; }
  // the layer that owns input: the topmost open dialog, else the whole page
  function layer() {
    let top = null, tz = -Infinity;
    D.querySelectorAll(LAYERS).forEach(l => { if (l.dataset.padLayer === 'off' || !shown(l)) return; const z = zOf(l); if (z >= tz) { top = l; tz = z; } });
    return top || D.body;
  }
  // a pickable thing: a DOM element, or a spot in a 3D scene from a provider
  function items(root) {
    const out = [];
    root.querySelectorAll(FOCUSABLE).forEach(el => { if (shown(el)) out.push({ el, r: rectOf(el) }); });
    if (root === D.body) for (const p of providers) { let list = []; try { list = p() || []; } catch (e) { list = []; } for (const t of list) if (t && t.rect) out.push({ v: t, r: t.rect }); }
    return out;
  }
  const centre = r => ({ x: r.left + r.width / 2, y: r.top + r.height / 2 });
  function curItem(root) {
    if (virt) { const it = items(root).find(i => i.v && i.v.id === virt.id); if (it) { virt = it.v; return it; } virt = null; }
    const a = D.activeElement;
    if (a && a !== D.body && root.contains(a) && a.matches(FOCUSABLE) && shown(a)) return { el: a, r: rectOf(a) };
    return null;
  }
  // the best item in a direction: in that half-plane, close along the way and closer still across it
  function pick(from, dir, list) {
    const c = centre(from), best = { s: Infinity, it: null };
    for (const it of list) {
      const r = it.r, d = centre(r);
      let along, across, overlap;
      if (dir === 'left' || dir === 'right') {
        along = dir === 'right' ? r.left - (from.left + from.width) : from.left - (r.left + r.width);
        if ((dir === 'right' ? d.x <= c.x + 1 : d.x >= c.x - 1)) continue;
        overlap = Math.min(r.bottom, from.bottom) - Math.max(r.top, from.top); across = Math.abs(d.y - c.y);
      } else {
        along = dir === 'down' ? r.top - (from.top + from.height) : from.top - (r.top + r.height);
        if ((dir === 'down' ? d.y <= c.y + 1 : d.y >= c.y - 1)) continue;
        overlap = Math.min(r.right, from.right) - Math.max(r.left, from.left); across = Math.abs(d.x - c.x);
      }
      const s = Math.max(0, along) + (overlap > 0 ? 0 : across * 2) + across * 0.1;
      if (s < best.s) { best.s = s; best.it = it; }
    }
    return best.it;
  }

  // ---------- focus ----------
  function focusItem(it) {
    if (!it) return;
    if (it.v) { virt = it.v; if (D.activeElement && D.activeElement !== D.body) D.activeElement.blur(); try { it.v.focus && it.v.focus(); } catch (e) {} }
    else { virt = null; it.el.focus({ preventScroll: true }); try { it.el.scrollIntoView({ block: 'nearest', inline: 'nearest' }); } catch (e) {} }
    lastRect = it.r; ring();
  }
  function defaultItem(root, list) {
    const pref = root.querySelector('[data-pad-default]');
    if (pref && shown(pref) && pref.matches(FOCUSABLE)) return { el: pref, r: rectOf(pref) };
    const main = roleButton('main', root); if (main) return { el: main, r: rectOf(main) };
    let best = null; for (const it of list) if (!best || it.r.top < best.r.top - 4 || (Math.abs(it.r.top - best.r.top) <= 4 && it.r.left < best.r.left)) best = it;
    return best;
  }
  // which screen is up: changes when a section, the top layer or a dialog opens or closes
  function screenKey(root) { let k = root === D.body ? 'page' : (root.id || root.className); D.querySelectorAll('#app > section, body > section').forEach(s => { if (!s.hidden) k += '|' + s.id; }); return k; }
  // keeps something focused while a controller is in use, and moves focus into a dialog when one opens
  function ensureFocus() {
    const root = layer(), key = screenKey(root);
    if (curItem(root) && key === lastScreen) return;
    const list = items(root); if (!list.length) { lastScreen = key; return; }
    const keep = curItem(root);
    let it = keep;
    if (!it) it = key === lastScreen && lastRect ? nearest(lastRect, list) : defaultItem(root, list);
    lastScreen = key; if (it && it !== keep) focusItem(it); else if (it) { lastRect = it.r; ring(); }
  }
  function nearest(r0, list) { const c = centre(r0); let b = null, bd = Infinity; for (const it of list) { const d = centre(it.r), q = (d.x - c.x) ** 2 + (d.y - c.y) ** 2; if (q < bd) { bd = q; b = it; } } return b; }
  function move(dir) {
    const root = layer(), list = items(root), cur = curItem(root);
    if (!cur) return ensureFocusNow(root, list);
    const a = cur.el;
    if (a && a.matches('input[type=range]') && (dir === 'left' || dir === 'right')) return nudge(a, dir === 'right' ? 1 : -1);
    const next = pick(cur.r, dir, list.filter(i => i.el !== a && !(i.v && virt && i.v.id === virt.id)));
    if (next) focusItem(next); else bump(cur);
  }
  function ensureFocusNow(root, list) { const it = defaultItem(root, list); if (it) focusItem(it); }
  function nudge(input, sign) {
    const step = Math.max(+input.step || 1, ((+input.max || 100) - (+input.min || 0)) / 20);
    const v = Math.min(+input.max || 100, Math.max(+input.min || 0, +input.value + sign * step));
    if (v === +input.value) return;
    input.value = v; input.dispatchEvent(new Event('input', { bubbles: true }));
    clearTimeout(input._padChange); input._padChange = setTimeout(() => input.dispatchEvent(new Event('change', { bubbles: true })), 350);
  }
  // a small shake when there's nothing further that way
  function bump(it) { const el = it.el; if (!el || !el.animate) return; try { el.animate([{ transform: 'translateX(0)' }, { transform: 'translateX(3px)' }, { transform: 'translateX(0)' }], { duration: 120 }); } catch (e) {} }

  // ---------- roles ----------
  function roleButton(role, root) {
    root = root || layer();
    const ok = el => shown(el) && el.matches(FOCUSABLE);
    const tagged = [...root.querySelectorAll(`[data-pad~="${role}"]`)].filter(ok);
    if (tagged.length) return tagged[tagged.length - 1];
    for (const f of ROLE[role] || []) {
      const all = [...root.querySelectorAll(typeof f === 'string' ? f : 'button')].filter(ok);
      const hit = typeof f === 'string' ? all : all.filter(f);
      if (hit.length) return role === 'back' ? hit[0] : hit[hit.length - 1];
    }
    return null;
  }
  // screens often redraw on a click; when the pressed button is replaced, focus its stand-in (same id) or the nearest thing
  function press(el) {
    if (!el) return false;
    const r = rectOf(el), id = el.id;
    el.focus({ preventScroll: true }); el.click(); dirty = true;
    if (!el.isConnected && mode !== 'pointer') {
      const root = layer(), twin = id && D.getElementById(id);
      const it = twin && root.contains(twin) && shown(twin) && twin.matches(FOCUSABLE) ? { el: twin, r: rectOf(twin) } : nearest(r, items(root));
      lastRect = r; if (it) focusItem(it);
    }
    return true;
  }
  // LB / RB: the previous or next tab in the tab row nearest the focus (pressing it, as tabs do)
  function tab(dir) {
    const root = layer(), rows = [...root.querySelectorAll(TABS)].filter(shown);
    if (!rows.length) return false;
    const a = D.activeElement, own = rows.find(r => r.contains(a));
    const row = own || rows[0];
    const btns = [...row.querySelectorAll('button:not(:disabled)')].filter(shown);
    if (!btns.length) return false;
    let i = own ? btns.indexOf(a) : -1;
    if (i < 0) i = btns.findIndex(b => b.getAttribute('aria-pressed') === 'true' || b.getAttribute('aria-selected') === 'true');
    const n = i < 0 ? btns[dir > 0 ? 0 : btns.length - 1] : btns[(i + dir + btns.length) % btns.length];
    press(n); if (n.isConnected) focusItem({ el: n, r: rectOf(n) }); return true;
  }
  function act(action) {
    if (handlers[action]) for (const h of handlers[action]) { try { if (h() === true) return; } catch (e) { console.warn('pad handler', e); } }
    const root = layer();
    switch (action) {
      case 'up': case 'down': case 'left': case 'right': return move(action);
      case 'press': {
        if (virt) { try { virt.press(); } catch (e) { console.warn('pad pick', e); } dirty = true; return; }
        const cur = curItem(root); if (!cur) return ensureFocusNow(root, items(root));
        const el = cur.el;
        if (el.matches('summary, button, a[href], [data-pad-focus], [tabindex]')) { el.click(); dirty = true; }
        else if (el.matches('input[type=checkbox], input[type=radio]')) el.click();
        return;
      }
      case 'back': { if (D.activeElement && D.activeElement.matches('input[type=range]')) D.activeElement.dispatchEvent(new Event('change', { bubbles: true })); return press(roleButton('back', root)); }
      case 'prev': return press(roleButton('prev', root)) || tab(-1);
      case 'next': return press(roleButton('next', root)) || tab(1);
      case 'settings': {
        const open = D.getElementById('gaSettings');
        if (open && shown(open)) return press(D.getElementById('gaDone'));
        if (press(roleButton('settings', root))) return;
        if (window.GameAudio && GameAudio.openSettings) GameAudio.openSettings();
        return;
      }
      default: return press(roleButton(action, root));
    }
  }

  // ---------- look: the right stick ----------
  function scrollBy(dx, dy) {
    if (look && look(dx, dy) === true) return;
    // 3D screens: the full-screen map pans along the road; the build board and other stages turn sideways and the page scrolls up and down
    const S3D = window.Screens3D;
    if (S3D && S3D.look) {
      const map = D.getElementById('s3Map');
      if (map && shown(map) && S3D.look(map, dx * 0.4, dy * 0.4)) return;
      if (Math.abs(dx) > Math.abs(dy) * 1.5) { for (const h of D.querySelectorAll('.s3host.on')) if (shown(h) && S3D.look(h, dx * 0.2, 0)) return; }
    }
    let el = D.activeElement && D.activeElement !== D.body ? D.activeElement : layer();
    for (; el && el !== D.body && el !== D.documentElement; el = el.parentElement) {
      const cs = getComputedStyle(el);
      if (/(auto|scroll)/.test(cs.overflowY + cs.overflowX) && (el.scrollHeight > el.clientHeight + 2 || el.scrollWidth > el.clientWidth + 2)) { el.scrollBy(dx, dy); return; }
    }
    window.scrollBy(dx, dy);
  }

  // ---------- modes, focus ring, glyphs ----------
  function setMode(m) {
    if (m === mode) return;
    mode = m; dirty = true;
    D.body.classList.toggle('pad-on', m !== 'pointer');
    D.body.classList.toggle('pad-kb', m === 'kb');
    D.body.dataset.padFamily = m === 'pad' ? family : '';
    swapTexts(); badges(true); ring();
    if (m !== 'pointer') ensureFocus();
  }
  let ringEl = null;
  function ring() {
    if (!ringEl) { ringEl = D.createElement('div'); ringEl.id = 'padRing'; ringEl.setAttribute('aria-hidden', 'true'); D.body.appendChild(ringEl); }
    const r = mode !== 'pointer' && virt ? virt.rect : null;
    ringEl.hidden = !r;
    if (r) Object.assign(ringEl.style, { left: r.left - 4 + 'px', top: r.top - 4 + 'px', width: r.width + 8 + 'px', height: r.height + 8 + 'px' });
    const lbl = D.getElementById('padRingLabel');
    if (lbl) lbl.textContent = r && virt.label ? virt.label : '';
  }
  function swapTexts() {
    D.querySelectorAll('[data-pad-text]').forEach(el => {
      el.querySelectorAll('.padG').forEach(g => g.remove());
      if (el.dataset.padTouch == null) el.dataset.padTouch = el.textContent;
      const want = mode === 'pointer' ? el.dataset.padTouch : el.dataset.padText;
      if (el.textContent !== want) el.textContent = want;
    });
  }
  // glyph badges on the buttons a controller button reaches directly
  function badges(force) {
    const now = performance.now();
    if (!force && (!dirty || now - badgeAt < 200)) return;
    dirty = false; badgeAt = now;
    const want = new Map(); // host element -> glyph text
    if (mode === 'pad') {
      const root = layer(), g = GLYPH[family];
      for (const role of ['back', 'main', 'alt', 'info', 'speed', 'view', 'settings', 'prev', 'next']) { const el = roleButton(role, root); if (el && !want.has(el)) want.set(el, g[role]); }
      // the bumpers label the tab row they switch
      const row = !roleButton('prev', root) && [...root.querySelectorAll(TABS)].filter(shown)[0];
      if (row) want.set(row, g.prev + ' / ' + g.next);
    }
    D.querySelectorAll('.padG').forEach(s => { const host = s.parentElement; if (want.get(host) === s.textContent) want.delete(host); else s.remove(); });
    want.forEach((text, host) => {
      const s = D.createElement('span'); s.className = 'padG' + (host.matches(TABS) ? ' padTab' : ''); s.textContent = text; s.setAttribute('aria-hidden', 'true'); host.prepend(s);
    });
  }
  let toastT = 0;
  function toast(text) {
    let t = D.getElementById('padToast');
    if (!t) { t = D.createElement('div'); t.id = 'padToast'; t.setAttribute('role', 'status'); D.body.appendChild(t); }
    t.textContent = text; t.hidden = false; clearTimeout(toastT); toastT = setTimeout(() => { t.hidden = true; }, 2200);
  }

  // ---------- reading the pads ----------
  function down(name, now) {
    const h = held[name];
    if (!h) { held[name] = { t: now, n: 0 }; return true; }
    const wait = h.n === 0 ? FIRST : REPEAT;
    if (['up', 'down', 'left', 'right'].includes(name) && now - h.t >= wait) { h.t = now; h.n++; return true; }
    return false;
  }
  let lastT = 0;
  function poll(now) {
    const dt = Math.min(0.05, (now - lastT) / 1000 || 0); lastT = now;
    const pads = navigator.getGamepads ? [...navigator.getGamepads()].filter(Boolean) : [];
    const on = {}; let rx = 0, ry = 0, any = false;
    for (const gp of pads) {
      const b = i => gp.buttons[i] && (gp.buttons[i].pressed || gp.buttons[i].value > 0.6);
      for (const k in B) if (b(B[k])) { const a = ACTION[k]; if (a) { on[a] = gp; any = true; } }
      const ax = gp.axes || [];
      if (ax[0] < -DEAD) on.left = gp; if (ax[0] > DEAD) on.right = gp; if (ax[1] < -DEAD) on.up = gp; if (ax[1] > DEAD) on.down = gp;
      if (Math.abs(ax[0]) > DEAD || Math.abs(ax[1]) > DEAD) any = true;
      const sx = Math.abs(ax[2]) > 0.2 ? ax[2] : 0, sy = Math.abs(ax[3]) > 0.2 ? ax[3] : 0;
      if (sx || sy) { rx += sx; ry += sy; any = true; }
    }
    if (any) {
      const gp = Object.values(on)[0] || pads[0];
      if (gp) { const f = familyOf(gp.id || ''); if (f !== family) { family = f; dirty = true; if (mode === 'pad') D.body.dataset.padFamily = f; } }
      if (mode !== 'pad') setMode('pad');
    }
    for (const a in held) if (!on[a]) delete held[a];
    // a screen that reads the pad itself (the Muster loading screen, or anything tagged data-pad-off) owns it while it shows;
    // buttons held then stay ignored until they're let go, so the press that closes it doesn't also press what's behind it
    const owner = D.querySelector('#muster, [data-pad-off]');
    if (owner) { for (const a in on) held[a] = held[a] || { t: Infinity, n: 1 }; }
    else {
      for (const a in on) if (down(a, now)) act(a);
      if (rx || ry) scrollBy(rx * SCROLL * dt, ry * SCROLL * dt);
      if (mode !== 'pointer') { ensureFocus(); if (virt) ring(); }
    }
    badges(false);
    requestAnimationFrame(poll);
  }

  // ---------- keyboard and pointer ----------
  const KEYS = { ArrowUp: 'up', ArrowDown: 'down', ArrowLeft: 'left', ArrowRight: 'right', Escape: 'back' };
  D.addEventListener('keydown', e => {
    const a = KEYS[e.key]; if (!a || e.altKey || e.ctrlKey || e.metaKey) return;
    const t = e.target;
    if (t && t.matches && t.matches('input:not([type=range]):not([type=checkbox]):not([type=radio]), textarea, select, [contenteditable=""], [contenteditable=true]')) return;
    if (t && t.matches && t.matches('input[type=range]') && (a === 'left' || a === 'right')) return; // the browser moves the slider
    if (a === 'back' && D.getElementById('gaSettings') && shown(D.getElementById('gaSettings'))) return; // Settings closes itself
    e.preventDefault(); if (mode === 'pointer') { setMode('kb'); if (a !== 'back') return; } act(a);
  });
  D.addEventListener('keydown', e => { if (e.key === 'Tab' && mode === 'pointer') setMode('kb'); });
  for (const ev of ['pointerdown', 'mousemove', 'touchstart', 'wheel']) {
    window.addEventListener(ev, e => {
      if (ev === 'mousemove' && Math.abs(e.movementX || 0) + Math.abs(e.movementY || 0) < 3) return;
      if (mode !== 'pointer') { setMode('pointer'); virt = null; ring(); }
    }, { passive: true, capture: true });
  }
  window.addEventListener('gamepadconnected', e => { family = familyOf(e.gamepad.id || ''); toast('Controller connected'); });
  window.addEventListener('gamepaddisconnected', () => { toast('Controller disconnected'); if (!navigator.getGamepads || ![...navigator.getGamepads()].some(Boolean)) setMode('pointer'); });
  const ours = n => n.nodeType === 1 && (n.classList.contains('padG') || n.id === 'padRing' || n.id === 'padToast');
  new MutationObserver(muts => {
    if (!muts.some(m => !(m.type === 'childList' && [...m.addedNodes, ...m.removedNodes].every(ours)))) return;
    dirty = true; if (mode !== 'pointer') swapTextsSoon();
  }).observe(D.documentElement, { subtree: true, childList: true, attributes: true, attributeFilter: ['hidden', 'disabled', 'class', 'aria-pressed'] });
  let swapT = 0; function swapTextsSoon() { if (swapT) return; swapT = setTimeout(() => { swapT = 0; swapTexts(); }, 0); }

  // ---------- look ----------
  const CSS = `
body.pad-on{cursor:none}
body.pad-on :focus{outline:3px solid #F0CF85!important;outline-offset:2px;box-shadow:0 0 0 6px rgba(217,164,65,.35),0 0 18px rgba(217,164,65,.55)!important}
body.pad-on :focus{scroll-margin:84px 12px 120px}
body:not(.pad-on) :focus:not(:focus-visible){outline:none}
#padRing{position:fixed;z-index:9000;pointer-events:none;border:3px solid #F0CF85;border-radius:10px;box-shadow:0 0 0 4px rgba(217,164,65,.35),0 0 18px rgba(217,164,65,.6)}
.padG{display:none}
body.pad-on:not(.pad-kb) .padG{display:inline-flex;align-items:center;justify-content:center;min-width:22px;height:22px;padding:0 5px;margin-right:6px;border-radius:11px;background:#0E0D11;border:1px solid #8A7A5A;color:#F0CF85;font:700 11px/1 system-ui,sans-serif;letter-spacing:0;vertical-align:middle;flex:0 0 auto;text-transform:none}
body.pad-on:not(.pad-kb) .padTab{border-radius:6px;align-self:center;margin-right:4px;color:#A9A294}
#padToast{position:fixed;left:50%;top:70px;transform:translateX(-50%);z-index:9500;padding:8px 14px;border-radius:8px;background:rgba(12,11,16,.92);border:1px solid #8A6A2E;color:#EDE6D6;font:600 13px system-ui,sans-serif;pointer-events:none}
`;
  function boot() {
    if (!D.getElementById('padCss')) { const s = D.createElement('style'); s.id = 'padCss'; s.textContent = CSS; D.head.appendChild(s); }
    requestAnimationFrame(poll);
  }
  if (D.readyState === 'loading') D.addEventListener('DOMContentLoaded', boot); else boot();

  // ---------- 3D screens: things picked inside the scene join the D-pad navigation ----------
  // the run map's camps and the build board's tiles (a placed building is picked through its tiles)
  const SCENES = { s3Map: () => true, s3Board: p => typeof p === 'string' && p[0] === 'c' };
  providers.push(() => {
    const S3D = window.Screens3D; if (!S3D || !S3D.targets) return [];
    const out = [];
    for (const id in SCENES) { const h = D.getElementById(id); if (h && h.classList.contains('on') && shown(h)) out.push(...S3D.targets(h, SCENES[id])); }
    return out;
  });

  // ---------- for the screens ----------
  window.Pad = {
    // add a handler for an action ('info', 'alt', 'press', 'back', ...); return true from it to stop the default
    on(action, fn) { (handlers[action] = handlers[action] || []).push(fn); return () => { handlers[action] = handlers[action].filter(f => f !== fn); }; },
    // pickable spots inside a canvas: fn returns [{ id, rect:{left,top,width,height,right,bottom}, label, press() }] in screen pixels
    addTargets(fn) { providers.push(fn); return () => { const i = providers.indexOf(fn); if (i >= 0) providers.splice(i, 1); }; },
    // the right stick: fn(dx, dy) in pixels; return true when it used them (turning a 3D camera, panning a map)
    setLook(fn) { look = fn; },
    get mode() { return mode; }, get family() { return family; },
    focus(el) { if (el) focusItem({ el, r: rectOf(el) }); },
    refresh() { dirty = true; },
    _act: act, _setMode: setMode, _layer: layer, _role: roleButton, _GLYPH: GLYPH, _ACTION: ACTION,
  };
})();
