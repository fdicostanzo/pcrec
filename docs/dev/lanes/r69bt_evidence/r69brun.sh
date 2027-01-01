#!/usr/bin/env bash
# r69brun.sh STEP M OUT N_SHA O_SHA CC J CPU [RUN]: the steps of R-69 VERSION 2's two jobs (build, timing; lane r69bt), one per call.
# It is r69zero's r69zrun.sh (ZSHA 4cf7165ee) with ONLY these changes (`diff r69zrun.sh r69brun.sh`): the list is timed69b.tsv (fresh69b.tsv's
# judged rows plus the seen rows of both earlier lists, mklist69b.py), the reader is verdict69b.py, this file's name in the manifest,
# the pieces listing covers the FRESH rows only (the seen rows are never judged), and main's R-3 (b), (c): the so step pads right
# before the search functions in gcc's .s (place69b.py) and the new step `place` proves the four offsets and prints the crossings.
# The prep (r69ztime_prep.py), the texts (texts69z.py, short = 65,536 pieces), the driver (r69z_drv.c) and the timer are r69zero's, unchanged.
# The rest of this header is r69zrun.sh's:
# r69zrun.sh STEP M OUT N_SHA O_SHA CC J CPU [RUN]: the steps of R-69's SECOND population's two jobs (106 build, 113 timing; lane r69zero),
# one per call. It is r69job's r69run.sh (TOOLS_SHA 0571e192b) with ONLY these changes (`diff r69run.sh r69zrun.sh`): the list is
# fresh69z.tsv, the prep is r69ztime_prep.py (texts69z), the driver is r69z_drv.c (short = 65,536 pieces, R-14), the reader is verdict69z.py,
# and the `pre` step (unit P) is gone (the rule, Z4); main's R-14 adds the step `pieces` (below) and its two files to the
# manifest, and the verdict prints its named rows. The rest of this header is r69run.sh's:
# r69run.sh STEP M OUT N_SHA O_SHA CC J CPU [RUN]: the steps of R-69's three jobs (lane r69job), one per call. Everything is an argument:
# the jobs hold every pin as a literal and pass it here (r444 TIMING-3: nothing from $0's place or the environment decides).
# The job has already written OUT/in (the frozen rule, list, reader, texts script, R-67's census list, the C67 list) and
# OUT/tools (this file, r69time_prep.py, jumps69.py, R-67's ptime.py, r69build's objcheck + stoppath, u2time's lib/bundle/drv),
# each checked against its pin. M = the repository (its scripts/borrowtree lends the source); OUT = the run dir.
#   build     O, O2 (O built again), tO (O with -DPCREC_CAND_TRACE, the made texts' COVERSET), N: each `make all` in a BORROWED
#             copy (D230, scripts/borrowtree --ref SHA) into OUT/b{O,O2,tO,N} (BUILD_DIR outside the copy; the copy goes after)
#   bundle    r69time_prep.py bundle (texts of O O2 N, natural texts checked against texts69.sha256, made texts)
#   census    r69time_prep.py census (the rule's "Before the timing": FINDING lines, the list never changes) -> OUT/findings.txt
#   pre       unit P: the object check (§4.2), the stop-path listing (§4.3, gcc -O2 and -O3), the jump listing (§4.4) -> OUT/pre/
#   so        the placements: each arm x 4 code placements (16-byte steps) built CC -O2 -shared into OUT/so; R-67's manifest.txt
#   place     (r69bt) the placement proof and the crossing listing -> OUT/place.txt
#   manifest  OUT/artifacts.sha256: the sha256 of EVERY file the timing reads (in/, the timer, the driver, so/, bundle/t, bundle/b,
#             texts.tsv, c/, findings.txt, manifest.*), then OUT/build.done naming its sha256 and its counts. The LAST build step.
#   --- main's ruling (BINDING, 2027-01-01): ALL building is in the build job, before 20:00; the timed job only MEASURES ---
#   (the timed job checks OUT/build.done and every line of artifacts.sha256 ITSELF, in its own text, before it runs this file)
#   time      r67time_ptime.py --check, then the timing on core CPU -> RUN/times.out (RUN: the timed job's own dir)
#   verdict   verdict69.py --selftest, then verdict69.py RUN/times.out OUT/in/fresh69.tsv -> RUN/verdict.txt, last line printed
# Each step prints one `r69 STEP COMPLETE ...` line (the jobs' expect lines count them) or exits non-zero.
set -u
[ $# = 8 ] || [ $# = 9 ] || { echo "usage: r69run.sh STEP M OUT N_SHA O_SHA CC J CPU [RUN]" >&2; exit 2; }
STEP=$1 M=$2 OUT=$3 N_SHA=$4 O_SHA=$5 CC=$6 J=$7 CPU=$8 RUN=${9:-$3}
T=$OUT/tools IN=$OUT/in
LANE=${OUT#*/scratch/}; LANE=${LANE%%/*}   # borrowtree's lane = OUT's folder under the temp root's scratch/ (r69time on Linux)
case "$OUT" in */scratch/?*/?*) ;; *) echo "r69run: OUT must lie under a scratch/LANE/ folder: $OUT" >&2; exit 2 ;; esac
case $STEP in time|verdict) export TMPDIR=$RUN/tmp ;; *) export TMPDIR=$OUT/tmp ;; esac   # the timed job writes nothing in OUT
mkdir -p "$TMPDIR" || exit 1
if command -v sha256sum >/dev/null 2>&1; then S256=(sha256sum); else S256=(shasum -a 256); fi   # both write `HASH  PATH`
s256f() { "${S256[@]}" "$@"; }
say() { echo "== r69 $STEP $(date +%H:%M:%S) $*"; }
prepenv() { export OUT LIST="$IN/timed69b.tsv" TOOLS="$T" IN REPO="$M" CC J PO="$OUT/bO/pcrec" PO2="$OUT/bO2/pcrec" PN="$OUT/bN/pcrec" PTRACE="$OUT/btO/pcrec"; }
case $STEP in
build)
  for x in O:$O_SHA:bO: O:$O_SHA:bO2: O:$O_SHA:btO:-O2\ -g\ -DPCREC_CAND_TRACE N:$N_SHA:bN:; do
    IFS=: read -r arm sha dir fl <<< "$x"
    [ -x "$OUT/$dir/pcrec" ] && { say "$dir there already"; continue; }
    say "$dir: borrowtree --ref $sha, make all${fl:+ CFLAGS=$fl}"
    "$M/scripts/borrowtree" --lane "$LANE" --ref "$sha" --paths ':!docs/dev' --paths ':!studies' -- \
      make -s -j"$J" CC="$CC" BUILD_DIR="$OUT/$dir" ${fl:+"CFLAGS=$fl"} all > "$OUT/build-$dir.log" 2>&1 || { tail -20 "$OUT/build-$dir.log"; exit 1; }
    [ -x "$OUT/$dir/pcrec" ] || { echo "no $OUT/$dir/pcrec"; exit 1; }
    echo "$dir $sha" >> "$OUT/builds.txt"
  done
  PERF=; [ "$(uname -s)" = Linux ] && PERF=-DLM_PERF   # the driver: u2time's, built as R-67's job built it
  $CC -O2 -w $PERF -o "$OUT/drv" "$T/r69z_drv.c" -ldl || exit 1
  echo "r69 build COMPLETE trees 4 O=$O_SHA N=$N_SHA" ;;
bundle)
  prepenv
  python3 -I -B "$T/r69ztime_prep.py" bundle > "$OUT/bundle.log" 2>&1 || { tail -20 "$OUT/bundle.log"; exit 1; }
  tail -3 "$OUT/bundle.log"
  n=$(cut -f1 "$OUT/texts.tsv" | wc -l | tr -d ' ')
  echo "r69 bundle COMPLETE rows $n" ;;
census)
  prepenv
  python3 -I -B "$T/r69ztime_prep.py" census > "$OUT/census.log" 2>&1 || { tail -20 "$OUT/census.log"; exit 1; }
  grep '^FINDING' "$OUT/census.log" "$OUT/bundle.log" | sed 's/^[^:]*://' > "$OUT/findings.txt"
  tail -1 "$OUT/census.log"
  echo "r69 census COMPLETE findings $(wc -l < "$OUT/findings.txt" | tr -d ' ') (to main; none changes the list: $OUT/findings.txt)" ;;
so)
  mkdir -p "$OUT/so" || exit 1
  # r69bt (main's R-3 (b)): the padding goes RIGHT BEFORE the search functions in gcc's own .s (place69b.py pad), not at the top of
  # the file, where a later `.p2align 6` in N's assembly took it up again; the `place` step PROVES the four offsets before any cycle
  mkso() { # ID ARM: the arm's text compiled once to .s (CC -O2 -fPIC), then x 4 placements (16-byte steps) assembled -shared
    $CC -O2 -w -fPIC -S -I "$OUT/c/$2" -o "$OUT/so/$1.$2.s" "$OUT/c/$2/$1.c" || { echo "build failed $1 $2 .s"; return 1; }
    for z in 0 16 32 48; do
      python3 -I -B "$T/place69b.py" pad $z "$OUT/so/$1.$2.s" "$OUT/so/$1.$2.$z.s" || { echo "pad failed $1 $2 $z"; return 1; }
      $CC -O2 -w -shared -fPIC -o "$OUT/so/$1.$2.$z.so" "$OUT/so/$1.$2.$z.s" || { echo "build failed $1 $2 $z"; return 1; }
    done; }
  export -f mkso; export CC OUT T
  cut -f1 "$OUT/texts.tsv" | while read -r i; do for a in O O2 N; do echo "$i $a"; done; done | xargs -P "$J" -L1 bash -c 'mkso $0 $1' || exit 1
  # R-8 (1) of R-67, kept: the commit timed and the sha256 of every generated text timed, one manifest, hashed
  { echo "N_SHA $N_SHA"; echo "O_SHA $O_SHA"; cat "$OUT/builds.txt"
    (cd "$OUT/c" && find O O2 N -name '*.[ch]' | LC_ALL=C sort | xargs "${S256[@]}"); } > "$OUT/manifest.txt" || exit 1
  echo "R69TIME TIMES N=$N_SHA O=$O_SHA texts=$(($(wc -l < "$OUT/manifest.txt") - 6)) manifest-sha256=$(s256f < "$OUT/manifest.txt" | cut -d' ' -f1)" > "$OUT/manifest.line"
  cat "$OUT/manifest.line"
  echo "r69 so COMPLETE objects $(find "$OUT/so" -name '*.so' | wc -l | tr -d ' ')" ;;
place)
  # r69bt (main's R-3 (b), (c)): the PROOF, before any cycle, that every row and arm's search functions (and so the loop head in
  # them) take all four offsets, and the crossing cells per arm PRINTED; a FAIL stops the build (no manifest, so no timing)
  cut -f1 "$OUT/texts.tsv" | xargs python3 -I -B "$T/place69b.py" prove "$OUT/so" > "$OUT/place.txt" || { grep -c FAIL "$OUT/place.txt"; tail -3 "$OUT/place.txt"; exit 1; }
  tail -2 "$OUT/place.txt"
  echo "r69 place COMPLETE $(tail -1 "$OUT/place.txt")" ;;
pieces)
  # main's R-14: a LISTING, no cycles. Per row and arm (placement 0), misses a call on short at 32,768 pieces (texts69z.py --pieces
  # 32768, built here) and at 65,536 (the timed short, bundle/t/short); a row whose two figures are more than 5 % apart in any arm
  # is NAMED "may be partly learnt" beside the verdict. No row is dropped, no mark changes. Only the driver's units, matches, hash,
  # flags and misses fields are kept (cycles, instructions, taken branches and ns are dropped before anything is written).
  mkdir -p "$OUT/pieces" || exit 1
  python3 -I -B "$IN/texts69z.py" --pieces 32768 "$M" "$OUT/pieces/t32768" > "$OUT/pieces/t32768.sha256" || exit 1
  TS=; command -v taskset >/dev/null 2>&1 && TS="taskset -c $CPU"
  printf 'id\tarm\tK\tcalls\tmatches\thash\tflags\tmisses_a_call\n' > "$OUT/pieces.tsv"
  # r69bt: the FRESH rows only (timed69b.tsv column 14); the seen rows are printed, never judged, so they need no listing
  awk -F'\t' 'NR == FNR { if ($14 == "fresh") f[$1]; next } ($1 in f) { print $1 }' "$IN/timed69b.tsv" "$OUT/texts.tsv" > "$OUT/pieces/rows.txt" || exit 1
  while read -r i; do for a in O O2 N; do
    for K in 32768 65536; do
      f="$OUT/pieces/t32768/short"; [ $K = 65536 ] && f="$OUT/bundle/t/short"
      $TS "$OUT/drv" "$OUT/so/$i.$a.0.so" 3 300000 "$f" < /dev/null | awk -F'\t' -v i="$i" -v a="$a" -v K="$K" 'BEGIN { OFS = "\t" } { print i, a, K, $2, $3, $4, $6, $10 }'
    done; done; done < "$OUT/pieces/rows.txt" >> "$OUT/pieces.tsv" || exit 1
  awk -F'\t' 'NR > 1 { m[$1 FS $2 FS $3] = $8 + 0; r[$1]; a[$2] } END {
      for (i in r) { why = ""
        for (x in a) { u = m[i FS x FS 32768]; v = m[i FS x FS 65536]
          if (v <= 0) why = why " " x ":no-figure"; else if (u / v < 0.95 || u / v > 1.05) why = why sprintf(" %s:%.3f", x, u / v) }
        if (why != "") print "may be partly learnt: " i " (misses a call at 32768 / 65536:" why ")" } }' "$OUT/pieces.tsv" | LC_ALL=C sort > "$OUT/pieces_learnt.txt"
  n=$(($(wc -l < "$OUT/pieces.tsv") - 1))
  echo "r69 pieces COMPLETE lines $n named $(wc -l < "$OUT/pieces_learnt.txt" | tr -d ' ') (a listing; $OUT/pieces_learnt.txt)"
  [ "$n" = $(($(wc -l < "$OUT/pieces/rows.txt") * 6)) ] ;;
manifest)
  [ -e "$OUT/build.done" ] && { echo "r69run: $OUT/build.done is there already: a new build takes a new OUT"; exit 1; }
  nso=$(find "$OUT/so" -name '*.so' | wc -l | tr -d ' '); nrow=$(wc -l < "$OUT/texts.tsv" | tr -d ' ')
  [ "$nso" = $((nrow * 12)) ] || { echo "r69run: $nso objects, not 12 x $nrow"; exit 1; }
  (cd "$OUT" && { find in bundle/t bundle/b c -type f; find so -type f -name '*.so'
                  printf '%s\n' tools/r67time_ptime.py tools/r69brun.sh tools/place69b.py drv texts.tsv findings.txt manifest.txt manifest.line pieces.tsv pieces_learnt.txt place.txt; } |
   LC_ALL=C sort -u | xargs "${S256[@]}") > "$OUT/artifacts.sha256" || exit 1
  n=$(wc -l < "$OUT/artifacts.sha256" | tr -d ' '); h=$(s256f < "$OUT/artifacts.sha256" | cut -d' ' -f1)
  echo "artifacts $n sha256 $h objects $nso rows $nrow N=$N_SHA O=$O_SHA" > "$OUT/build.done"
  echo "r69 manifest COMPLETE files $n objects $nso rows $nrow artifacts.sha256 $h" ;;
time)
  mkdir -p "$RUN" || exit 1
  python3 -I -B "$T/r67time_ptime.py" x "$OUT/so" "$OUT/bundle" "$OUT/texts.tsv" "$OUT/drv" "$CPU" 300000 --check || exit 1
  python3 -I -B "$T/r67time_ptime.py" "$RUN/times.out" "$OUT/so" "$OUT/bundle" "$OUT/texts.tsv" "$OUT/drv" "$CPU" 300000 > "$RUN/ptime.log" 2>&1 || { tail -5 "$RUN/ptime.log"; exit 1; }
  tail -1 "$RUN/ptime.log"
  echo "r69 time COMPLETE lines $(wc -l < "$RUN/times.out" | tr -d ' ')" ;;
verdict)
  python3 -I -B "$IN/verdict69b.py" --selftest > "$RUN/selftest.txt" || { cat "$RUN/selftest.txt"; exit 1; }
  { cat "$OUT/manifest.line"; echo "census findings (to main; none changes the list): $(wc -l < "$OUT/findings.txt" | tr -d ' ')"; cat "$OUT/findings.txt"
    echo "the placements (main's R-3 (c); place.txt, proved before any cycle):"; tail -2 "$OUT/place.txt"
    echo "rows named by the pieces listing (main's R-14; no row dropped, no mark changed): $(wc -l < "$OUT/pieces_learnt.txt" | tr -d ' ')"; cat "$OUT/pieces_learnt.txt"
    python3 -I -B "$IN/verdict69b.py" "$RUN/times.out" "$IN/timed69b.tsv"; } > "$RUN/verdict.txt" || exit 1
  tail -n 3 "$RUN/verdict.txt" ;;   # r69bt: the two class lines (R-2), then the combined line, the job's last line   # the outcome, the job's last line: VERDICT c=HOLDS|FAILS|VOID (or FAILS both / VOID ..)
*) echo "r69run: no step $STEP" >&2; exit 2 ;;
esac
