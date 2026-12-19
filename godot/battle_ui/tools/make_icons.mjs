// Writes the battle screen's icon badges as SVG files (godot/battle_ui/icons/), from the same glyphs as the browser
// demo's cards (src/cards.js GLY) and the badge styles in docs/cards.md: faction badges filled in the faction colour
// with a white glyph, element badges dark with the glyph in the element colour, brass badges for kind, role, damage
// type, armor and stats. Plus the gold coin. Godot imports them as textures; RichTextLabel shows them with [img].
// Also writes data/card_text.json: the cards' short ability and partner lines (cards.js SHORT).
// Run from the repo root:  node godot/battle_ui/tools/make_icons.mjs   (then let Godot import them)
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { createRequire } from 'node:module';
const here = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(here, '../../..');
const require = createRequire(import.meta.url);
globalThis.DATA = require(path.join(root, 'src/data.js'));
// cards.js is a browser script that sets root.Cards; run it against a bare root
const src = fs.readFileSync(path.join(root, 'src/cards.js'), 'utf8');
const box = { DATA: globalThis.DATA, document: undefined, matchMedia: null };
new Function('window', 'globalThis', 'self', src.replace(/\(typeof window !== 'undefined' \? window : globalThis\)\s*\);?\s*$/, '(window);'))(box, box, box);
const C = box.Cards;
if (!C) throw new Error('could not read src/cards.js');
const out = path.join(root, 'godot/battle_ui/icons');
fs.mkdirSync(out, { recursive: true });
const S = 96; // rasterised size (viewBox 24)
const svg = (inner) => `<svg xmlns="http://www.w3.org/2000/svg" width="${S}" height="${S}" viewBox="0 0 24 24">${inner}</svg>\n`;
const glyph = (d, col, w = 2.2, s = 0.62) => `<g transform="translate(12 12) scale(${s}) translate(-12 -12)"><path d="${d}" fill="none" stroke="${col}" stroke-width="${w / s * 0.62 * 1.6}" stroke-linecap="round" stroke-linejoin="round"/></g>`;
const disc = (fill, rim) => `<circle cx="12" cy="12" r="11" fill="${fill}" stroke="${rim}" stroke-width="1.2"/><circle cx="12" cy="12" r="9.6" fill="none" stroke="#ffffff" stroke-opacity=".18" stroke-width=".8"/>`;
const write = (name, body) => fs.writeFileSync(path.join(out, name + '.svg'), svg(body));
const BRASS = '<defs><radialGradient id="b" cx=".38" cy=".32" r=".8"><stop offset="0" stop-color="#f3d38a"/><stop offset=".6" stop-color="#c9932f"/><stop offset="1" stop-color="#7a5418"/></radialGradient></defs>';
for (const [f, col] of Object.entries(C.FCOL)) write('f_' + f, disc(col, '#1a1418') + glyph(C.GLY[f], '#ffffff'));
for (const [e, col] of Object.entries(C.ECOL)) write('e_' + e, disc('#231d28', '#0e0b10') + glyph(C.GLY[e], col));
for (const k of ['spawner', 'aura', 'melee', 'ranged', 'caster', 'siege', 'flying', 'Slashing', 'Piercing', 'Magic', 'Siege', 'Unarmored', 'Light', 'Medium', 'Heavy', 'partner'])
  write('k_' + k, BRASS + disc('url(#b)', '#3a2810') + glyph(C.GLY[k], '#2a1c10'));
// bare glyphs for stat rows (dark ink for parchment, no disc)
for (const k of ['hp', 'dmg', 'range', 'speed', 'count'])
  write('s_' + k, glyph(C.GLY[k], '#4a2e18', 2.2, 0.95));
// and light ones for dark panels
for (const k of ['hp', 'dmg', 'range', 'speed', 'count'])
  write('sl_' + k, glyph(C.GLY[k], '#efe4c8', 2.2, 0.95));
// the gold coin: a rim, a face with a soft highlight and a small crown
write('coin', '<defs><radialGradient id="c" cx=".35" cy=".3" r=".85"><stop offset="0" stop-color="#fff1b8"/><stop offset=".45" stop-color="#f0c24e"/><stop offset="1" stop-color="#9a6614"/></radialGradient></defs>' +
  '<circle cx="12" cy="12" r="11" fill="#5a3a0c"/><circle cx="12" cy="12" r="10" fill="url(#c)"/><circle cx="12" cy="12" r="7.2" fill="none" stroke="#a8721c" stroke-width="1.1"/>' +
  '<path d="M7.6 14.6l-.8-5 3 2.2L12 8l2.2 3.8 3-2.2-.8 5z" fill="#a8721c"/>');
// rarity gems
for (const [r, col] of Object.entries(C.RCOL)) write('r_' + r, `<path d="M12 2l8 7-8 13-8-13z" fill="${col}" stroke="#1a1418" stroke-width="1.2"/><path d="M4 9h16M12 2l-3 7 3 13 3-13z" fill="none" stroke="#ffffff" stroke-opacity=".45" stroke-width=".8"/>`);
// the short card lines (ability and partner), for the shelf and the info panel
fs.writeFileSync(path.join(root, 'godot/battle_ui/data/card_text.json'), JSON.stringify({ SHORT: C.SHORT, RCOL: C.RCOL }));
console.log('wrote icons to ' + out + ' and data/card_text.json');
