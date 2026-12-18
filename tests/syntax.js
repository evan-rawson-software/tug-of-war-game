// Syntax check for every script the page loads: one stray brace stops a whole file, and the page with it
// (tenth playtest: an extra "}" in ui.js left every title button dead). Run: node tests/syntax.js
const fs = require('fs'), path = require('path'), { execFileSync } = require('child_process');
const dir = path.join(__dirname, '..', 'src'); let bad = 0;
for (const f of fs.readdirSync(dir).filter(f => f.endsWith('.js'))) {
  try { execFileSync(process.execPath, ['--check', path.join(dir, f)], { stdio: 'pipe' }); }
  catch (e) { bad++; console.error('syntax error in src/' + f + '\n' + String(e.stderr || e.message).split('\n').slice(0, 4).join('\n')); }
}
if (bad) { console.error(bad + ' file(s) with syntax errors'); process.exit(1); }
console.log('all src/*.js files parse');
