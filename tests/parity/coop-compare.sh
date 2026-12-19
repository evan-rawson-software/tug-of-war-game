#!/bin/sh
# Plays the same scripted co-op runs (2, 3 and 4 players) through the browser demo's co-op layer and the Godot port and
# checks every step matches (the co-op state and every player's view, hashed after each action).
# Usage: tests/parity/coop-compare.sh [first seed] [count]   (GODOT=path/to/godot, default: godot on PATH; JOBS=4 Godot processes)
set -e
cd "$(dirname "$0")/../.."
GODOT=${GODOT:-godot}
FIRST=${1:-1}; COUNT=${2:-100}; JOBS=${JOBS:-4}
T=$(mktemp -d)
node tools/export-godot-data.js --check
node tests/parity/coop-trace.js "$FIRST" "$COUNT" > $T/js.txt &
# split the seeds between JOBS Godot processes, then put their lines back in seed order
PER=$(( (COUNT + JOBS - 1) / JOBS )); i=0; S=$FIRST; END=$((FIRST + COUNT))
while [ $S -lt $END ]; do
  N=$PER; [ $((S + N)) -gt $END ] && N=$((END - S))
  "$GODOT" --headless --path . -s godot/tests/coop_parity_trace.gd -- "$S" "$N" 2>$T/err$i.txt | grep -E '^[0-9]+ ' > $T/godot$i.txt &
  S=$((S + N)); i=$((i + 1))
done
wait
k=0; : > $T/godot.txt; while [ $k -lt $i ]; do cat $T/godot$k.txt >> $T/godot.txt; k=$((k + 1)); done
if diff -q $T/js.txt $T/godot.txt >/dev/null; then echo "coop parity: $COUNT co-op runs match ($(grep -c -v -E ' (map|end) ' $T/js.txt) steps checked)"
else echo "coop parity: MISMATCH"; diff $T/js.txt $T/godot.txt | head -5; cat $T/err*.txt | tail -20; exit 1; fi
