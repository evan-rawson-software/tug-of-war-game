#!/bin/sh
# Plays the same scripted battles under the browser demo's rules and the Godot port and checks they match round for round.
# Usage: tests/parity/compare.sh [first seed] [count]   (GODOT=path/to/godot, default: godot on PATH)
set -e
cd "$(dirname "$0")/../.."
GODOT=${GODOT:-godot}
FIRST=${1:-1}; COUNT=${2:-40}
node tools/export-godot-data.js --check
node tests/parity/trace.js "$FIRST" "$COUNT" > /tmp/parity-js.txt
"$GODOT" --headless --path . -s godot/tests/parity_trace.gd -- "$FIRST" "$COUNT" 2>/tmp/parity-godot-err.txt | grep -E '^[0-9]+ ' > /tmp/parity-godot.txt || true
if diff -q /tmp/parity-js.txt /tmp/parity-godot.txt >/dev/null; then
  echo "parity: $COUNT battles match ($(wc -l < /tmp/parity-js.txt) rounds checked)"; grep 'godot sim' /tmp/parity-godot-err.txt || true
else
  echo "parity: MISMATCH"; diff /tmp/parity-js.txt /tmp/parity-godot.txt | head -5; tail -20 /tmp/parity-godot-err.txt; exit 1
fi
