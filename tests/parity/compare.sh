#!/bin/sh
# Plays the same scripted battles under the browser demo's rules and the Godot port and checks they match round for round.
# Usage: tests/parity/compare.sh [first seed] [count]   (GODOT=path/to/godot, default: godot on PATH)
set -e
cd "$(dirname "$0")/../.."
GODOT=${GODOT:-godot}
FIRST=${1:-1}; COUNT=${2:-40}
T=$(mktemp -d)
node tools/export-godot-data.js --check
node tests/parity/trace.js "$FIRST" "$COUNT" > $T/parity-js.txt
"$GODOT" --headless --path . -s godot/tests/parity_trace.gd -- "$FIRST" "$COUNT" 2>$T/parity-godot-err.txt | grep -E '^[0-9]+ ' > $T/parity-godot.txt || true
if diff -q $T/parity-js.txt $T/parity-godot.txt >/dev/null; then
  echo "parity: $COUNT battles match ($(wc -l < $T/parity-js.txt) rounds checked)"; grep 'godot sim' $T/parity-godot-err.txt || true
else
  echo "parity: MISMATCH"; diff $T/parity-js.txt $T/parity-godot.txt | head -5; tail -20 $T/parity-godot-err.txt; exit 1
fi
