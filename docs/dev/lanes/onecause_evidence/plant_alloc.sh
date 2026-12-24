#!/usr/bin/env bash
# plant_alloc.sh OUTDIR ROW.. -- K235 evidence: each sabotage row planted in its own copy of HEAD and judged by
# tests/core/alloc_check.c alone (the detector behind the `resource` arm), for a tree whose `resource` suite is red
# for another reason. alloc_check forks a child per core, so it is held to three. `clean` is the unplanted control. One line a row: rc 0 = undetected.
set -u
W="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../../.." && pwd)"
OUT="$(mktemp -d "$1/plants.XXXXXX")" || exit 1; shift
mkdir "$OUT/clean" && git -C "$W" archive HEAD | tar -x -C "$OUT/clean" || exit 1
build() { nice make -C "$1" -j3 BUILD_DIR=build-alloc CFLAGS="-O1 -g -include $1/tests/core/alloc_inject.h" build-alloc/libpcrec.a > "$1.build" 2>&1; }
judge() { # TREE NAME
    gcc -O1 -g -std=gnu11 -I"$1/lib" -I"$1/src" -o "$1/ac" "$1/tests/core/alloc_check.c" "$1/build-alloc/libpcrec.a" \
        -Wl,--wrap=pcrec_arena_alloc -Wl,--wrap=pcrec_arena_free -Wl,--wrap=pcrec_build_dfa >> "$1.build" 2>&1 || { echo "$2 BUILD-FAILED"; return; }
    (cd "$1" && nice taskset -c 0-2 timeout 1500 ./ac > "$1.out" 2>&1); local rc=$?
    echo "$2 rc=$rc fails=$(grep -c '^FAIL' "$1.out") first: $(grep -m1 '^FAIL' "$1.out" | cut -c1-200)"
}
for row in "$@"; do
    [ "$row" = clean ] && { build "$OUT/clean"; judge "$OUT/clean" clean; continue; }
    t="$OUT/$row"; mkdir "$t" && git -C "$W" archive HEAD | tar -x -C "$t" || exit 1
    ( SAB_FILE2=""; . "$W"/tests/mech/sabotages/"$row"_*.sh
      printf %s "$SAB_BEFORE" > "$t.b"; printf %s "$SAB_AFTER" > "$t.a"
      python3 -I "$W/tests/mech/lib/replace.py" "$t/$SAB_FILE" "$t.b" "$t.a" "$SAB_COUNT" || exit 1
      [ -z "$SAB_FILE2" ] && exit 0
      printf %s "$SAB_BEFORE2" > "$t.b"; printf %s "$SAB_AFTER2" > "$t.a"
      python3 -I "$W/tests/mech/lib/replace.py" "$t/$SAB_FILE2" "$t.b" "$t.a" "$SAB_COUNT2" ) > "$t.plant" 2>&1 || { echo "$row PLANT-FAILED"; continue; }
    build "$t"; judge "$t" "$row"
done
