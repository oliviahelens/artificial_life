#!/bin/sh
# Phase 1 threshold study: every language, seeds 11-20, 16,384 programs, 16,000 epochs, scored under 9 versions of the copy test.
# sh scripts/grid.sh OUT.jsonl [jobs]. Rerun to continue: finished runs are skipped.
cd "$(dirname "$0")/.." || exit 1
out=$1; touch "$out"; bin=$(mktemp); cc -O3 -march=native -w -o "$bin" tools/grid.c $(pkg-config --cflags --libs libbrotlienc) -lm || exit 1
for s in $(seq 11 20); do for l in langs/*.lang; do n=$(basename "$l" .lang); grep -q "\"lang\":\"$n\",\"seed\":$s," "$out" || echo "$l $s"; done; done |
  xargs -P "${2:-4}" -L1 sh -c '"$0" "$2" "$3" 14 16000 >> "$1"' "$bin" "$out"
rm -f "$bin"
