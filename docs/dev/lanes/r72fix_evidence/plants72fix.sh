#!/usr/bin/env bash
# r72fix plants72fix.sh WORKTREE SCRATCH (lane r72fix: r72's plants72.sh, the §5 block's new helpers given, S68's
# plant read in the default macro's #else arm, the deny and a non-stream site; review r454 F1): the pffind.c rows S6033 (re-aimed), S6074 (new), S68 and S6073 (anchors kept) planted
# IN PLACE in WORKTREE (borrowtree refuses on the Mac: /var is a link to /private/var, r71fix_report.md), each built
# into build/plant-ID, the planted file restored after each build (and on exit). For each row: its SAB_REACH on the
# planted and on the clean build, and, for the landwalk rows, tests/codegen/run_landmark_walk.sh's §5 block (extracted
# into SCRATCH/sec5.sh with its own WORKDIR, so no codegen script runs on the Mac) on both builds. Output: plants.mac.txt.
set -u
W=${1:?WORKTREE}; S=${2:?SCRATCH}; F=$W/memfn/src/pffind.c; cp "$F" "$S/pffind.c.orig"
trap 'cp "$S/pffind.c.orig" "$F"' EXIT
mkdir -p "$S/tmp" "$S/sec5w"
{ cat <<EOF
set -u; export LC_ALL=C
PCREC=\${1:?PCREC}; WORKDIR=$S/sec5w; pass=0; fail=0
ok()  { pass=\$((pass + 1)); }
bad() { echo "FAIL: \$1"; fail=\$((fail + 1)); }
comp() { local out="\$1"; shift; "\$PCREC" --features all -p rx -o - "\$@" > "\$out" 2>/dev/null; }
TIMEOUT_BIN=timeout; CC=\${CC:-gcc-16}
EOF
  sed -n '/^# ---- §5 THE ROTATED WALK/,/^EOF$/p' "$W/tests/codegen/run_landmark_walk.sh"
  echo 'echo "sec5 pass=$pass fail=$fail"'; } > "$S/sec5.sh"
reach() {   # reach ROW PCREC LABEL
  ( . "$1"; PCREC=$2; REACH_TMP=$(mktemp -d "$S/tmp/reach.XXXXXX")
    out=$(eval "$SAB_REACH" 2>/dev/null); case "$out" in *"$SAB_REACH_EXPECT"*) r=printed ;; *) r=silent ;; esac
    echo "${SAB_ID%%-*} $3 REACH $r" )
}
echo "clean: $(bash "$S/sec5.sh" "$W/build/pcrec" | tail -1)"
for s in S6033 S6074 S68 S6073; do
  row=$(ls "$W"/tests/mech/sabotages/${s}_*.sh)
  ( . "$row"; [ "$SAB_FILE" = memfn/src/pffind.c ] || { echo "$s not pffind.c"; exit 1; }
    python3 -I -c 'import sys; f, a, b, n = sys.argv[1:]; s = open(f).read(); assert s.count(a) == int(n), (f, s.count(a)); open(f, "w").write(s.replace(a, b))' \
      "$F" "$SAB_BEFORE" "$SAB_AFTER" "$SAB_COUNT" ) || { echo "$s plant failed"; continue; }
  timeout 900 make -C "$W" CC=gcc-16 BUILD_DIR=build/plant-$s -j8 build/plant-$s/pcrec > "$S/plant-$s.build.log" 2>&1 ||
    echo "$s build failed"
  cp "$S/pffind.c.orig" "$F"
  P=$W/build/plant-$s/pcrec
  if grep -q '^SAB_REACH=' "$row"; then reach "$row" "$P" plant; reach "$row" "$W/build/pcrec" clean; fi
  case $s in S6033|S6074|S68|S6073) echo "$s plant: $(bash "$S/sec5.sh" "$P" | sed -n '1p;$p' | paste -sd' ' -)" ;; esac
  case $s in S68|S6073) echo "$s plant: builds $([ -x "$P" ] && echo yes || echo NO); its own detector is test-codegen, not run on the Mac" ;; esac
  case $s in S68) for a in "" --memfn=no-walk-rotated; do
        n=$("$P" --features all -p rx $a -o - --pattern '\p{Lowercase}+\p{Uppercase}' | grep -c '_next_pos(');
        echo "S68 plant: walk witness ${a:-default}: $n line(s) call _next_pos"; done
      echo "S68 plant: non-stream pf witness: $("$P" --features all -p rx -o - --pattern '\d[a-z]+\d' | grep -c '_next_pos(') line(s) call _next_pos" ;; esac
done
cmp "$S/pffind.c.orig" "$F" && echo "pffind.c restored"
echo PLANTS-DONE
