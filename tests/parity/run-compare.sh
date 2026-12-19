#!/bin/sh
# Plays the same scripted runs through the browser demo's run layer and the Godot port and checks every step matches.
# Usage: tests/parity/run-compare.sh [first seed] [count]   (GODOT=path/to/godot, default: godot on PATH)
set -e
cd "$(dirname "$0")/../.."
GODOT=${GODOT:-godot}
FIRST=${1:-1}; COUNT=${2:-100}
T=$(mktemp -d)
node tools/export-godot-data.js --check
node tests/parity/run-trace.js "$FIRST" "$COUNT" > $T/js.txt
"$GODOT" --headless --path . -s godot/tests/run_parity_trace.gd -- "$FIRST" "$COUNT" 2>$T/err.txt | grep -E '^[0-9]+ ' > $T/godot.txt || true
if diff -q $T/js.txt $T/godot.txt >/dev/null; then echo "run parity: $COUNT runs match ($(wc -l < $T/js.txt) steps checked)"
else echo "run parity: MISMATCH"; diff $T/js.txt $T/godot.txt | head -5; tail -20 $T/err.txt; exit 1; fi
