#!/usr/bin/env bash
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
prepenv() { export OUT LIST="$IN/fresh69.tsv" TOOLS="$T" IN REPO="$M" CC J PO="$OUT/bO/pcrec" PO2="$OUT/bO2/pcrec" PN="$OUT/bN/pcrec" PTRACE="$OUT/btO/pcrec"; }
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
  $CC -O2 -w $PERF -o "$OUT/drv" "$T/u2time_drv.c" -ldl || exit 1
  echo "r69 build COMPLETE trees 4 O=$O_SHA N=$N_SHA" ;;
bundle)
  prepenv
  python3 -I -B "$T/r69time_prep.py" bundle > "$OUT/bundle.log" 2>&1 || { tail -20 "$OUT/bundle.log"; exit 1; }
  tail -3 "$OUT/bundle.log"
  n=$(cut -f1 "$OUT/texts.tsv" | wc -l | tr -d ' ')
  echo "r69 bundle COMPLETE rows $n" ;;
census)
  prepenv
  python3 -I -B "$T/r69time_prep.py" census > "$OUT/census.log" 2>&1 || { tail -20 "$OUT/census.log"; exit 1; }
  grep '^FINDING' "$OUT/census.log" "$OUT/bundle.log" | sed 's/^[^:]*://' > "$OUT/findings.txt"
  tail -1 "$OUT/census.log"
  echo "r69 census COMPLETE findings $(wc -l < "$OUT/findings.txt" | tr -d ' ') (to main; none changes the list: $OUT/findings.txt)" ;;
pre)
  P=$OUT/pre; mkdir -p "$P" || exit 1
  # the draw with its header line (the rule's column list; objcheck69.py reads columns by name, fresh69.tsv has none)
  { printf 'id\tsrc\tcmps\tpattern_esc\targs\tstratum\tfreq\tshare\td\tw\tbits\n'; cat "$IN/fresh69.tsv"; } > "$P/fresh69h.tsv"
  say "objcheck (§4.2): the 606 and the draw, legs gcc=$CC clang=clang, -O2 -O3"
  OBJ_LEGS="gcc=$CC clang=clang" TEXT_GCC=$CC bash "$T/objcheck_cmd.sh" -j "$J" "$P/objcheck" "$OUT/bN/pcrec" "$OUT/bO/pcrec" \
    "$IN/u2time_pop.tsv,$P/fresh69h.tsv" > "$P/objcheck.txt" 2>&1; orc=$?
  tail -1 "$P/objcheck.txt"
  # the stop-path listing (§4.3): the draw's c rows holding _WL( in N's timed text (OUT/c/N), then the 606's WL rows
  # (N's default text with --emit-main, as r69build's Mac row and r69d3's prototype read them)
  awk -F'\t' '$6 ~ /^c[1-4]$/ {print $1}' "$IN/fresh69.tsv" | while read -r i; do grep -q '_WL(' "$OUT/c/N/$i.c" 2>/dev/null && echo "$i"; done > "$P/draw_wl.txt"
  mkdir -p "$P/e606" "$P/ec67"
  python3 -I -B - "$OUT/bN/pcrec" "$IN/u2time_pop.tsv" "$P/e606" "$IN/c67losers.tsv" "$P/ec67" "$J" <<'EOF' || exit 1
import csv, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
pc, pop, o6, c67, oc, j = sys.argv[1:7]
un = lambda s: s.encode('latin-1').decode('unicode_escape').encode('latin-1')
def rows(p, conv):
    return [(u['id'], conv(u['args']), u['pattern_esc']) for u in csv.DictReader(open(p, encoding='latin-1'), delimiter='\t', quoting=3)]
A6 = lambda a: [] if a in ('', '-') else [x.replace('_', ' ') for x in a.split()]   # u2time_pop.tsv's args
AC = lambda a: [] if a in ('', '-') else a.split()                                     # c67losers.tsv's args
def emit(x):
    i, a, p, d = x
    f = os.path.join(d, i + '.c')
    r = subprocess.run([pc, '-p', 'rx', '--features', 'all', '--emit-main', *a, '-o', f, '--pattern', un(p)], capture_output=True, timeout=120)
    return i, d, r.returncode == 0 and b'_WL(' in open(f, 'rb').read()
X = [(i, a, p, o6) for i, a, p in rows(pop, A6)] + [(i, a, p, oc) for i, a, p in rows(c67, AC)]
with ThreadPoolExecutor(int(j)) as ex:
    R = list(ex.map(emit, X))
for d, name in ((o6, '606_wl.txt'), (oc, 'c67_wl.txt')):
    open(os.path.join(os.path.dirname(d), name), 'w').write(''.join(i + '\n' for i, dd, wl in R if dd == d and wl))
print('emitted', len(R), 'WL rows: 606', sum(1 for _, d, w in R if d == o6 and w), 'c67', sum(1 for _, d, w in R if d == oc and w))
EOF
  for lv in -O2 -O3; do
    say "stoppath $lv: draw $(wc -l < "$P/draw_wl.txt" | tr -d ' ') WL rows, 606 $(wc -l < "$P/606_wl.txt" | tr -d ' ') WL rows"
    python3 -I -B "$T/stoppath.py" compile "$CC" "$lv" "$OUT/c/N" "$P/sp_draw$lv" $(cat "$P/draw_wl.txt") > "$P/stoppath_draw$lv.txt" || exit 1
    python3 -I -B "$T/stoppath.py" compile "$CC" "$lv" "$P/e606" "$P/sp_606$lv" $(cat "$P/606_wl.txt") > "$P/stoppath_606$lv.txt" || exit 1
  done
  say "jumps (§4.4): the draw's WL rows (-O2 listings above) and the C67 rows holding WL ($(wc -l < "$P/c67_wl.txt" | tr -d ' ') of 118)"
  python3 -I -B "$T/stoppath.py" compile "$CC" -O2 "$P/ec67" "$P/sp_c67-O2" $(cat "$P/c67_wl.txt") > "$P/stoppath_c67-O2.txt" || exit 1
  python3 -I -B "$T/jumps69.py" read "$P/sp_draw-O2" $(cat "$P/draw_wl.txt") > "$P/jumps_draw.txt" || exit 1
  python3 -I -B "$T/jumps69.py" read "$P/sp_c67-O2" $(cat "$P/c67_wl.txt") > "$P/jumps_c67.txt" || exit 1
  { for f in stoppath_draw-O2 stoppath_draw-O3 stoppath_606-O2 stoppath_606-O3 stoppath_c67-O2; do
      printf '%s ' "$f"; awk '{n[$2]++} END {printf "KEPT %d MERGED %d UNREAD %d NOBOUND %d other %d\n", n["KEPT"], n["MERGED"], n["UNREAD"], n["NOBOUND"], NR-n["KEPT"]-n["MERGED"]-n["UNREAD"]-n["NOBOUND"]}' "$P/$f.txt"; done
    tail -1 "$P/jumps_draw.txt" | sed 's/^/jumps_draw /'; tail -1 "$P/jumps_c67.txt" | sed 's/^/jumps_c67 /'
    # the C67 rows apart by covchoice's loser mark (c67losers.tsv column 3): rows with a forward j<cc> inside a byte loop
    awk -F'\t' 'NR == FNR { if (FNR > 1) L[$1] = $3; next } / loop [0-9]+ head / { split($0, f, " "); n[f[1]] = n[f[1]] + ($0 !~ / fwd 0$/) } END {
      for (i in n) { t[L[i]]++; if (n[i]) w[L[i]]++ } printf "jumps_c67 by mark: losers %d rows, %d with a forward jump; others %d rows, %d with one\n", t["y"], w["y"], t["n"], w["n"] }' \
      "$IN/c67losers.tsv" "$P/jumps_c67.txt"; } > "$P/listings.txt"
  cat "$P/listings.txt"
  echo "r69 pre COMPLETE objcheck rc $orc listings $(wc -l < "$P/listings.txt" | tr -d ' ') (listings block nothing; $P/)"
  [ "$orc" = 0 ] ;;   # a failing object check is the step's red: a finding to main before the run (the rule, D6)
so)
  mkdir -p "$OUT/so" || exit 1
  mkso() { # ID ARM: the arm's text x 4 placements (16-byte steps; functions sit on 16-byte lines) -- R-67's job's, unchanged
    for z in 0 16 32 48; do
      { printf '__asm__(".text\\n.p2align 6\\n.skip %d,0x90\\n");\n' $z; cat "$OUT/c/$2/$1.c"; } > "$OUT/so/$1.$2.$z.c"
      $CC -O2 -w -shared -fPIC -I "$OUT/c/$2" -o "$OUT/so/$1.$2.$z.so" "$OUT/so/$1.$2.$z.c" || { echo "build failed $1 $2 $z"; return 1; }
    done; }
  export -f mkso; export CC OUT
  cut -f1 "$OUT/texts.tsv" | while read -r i; do for a in O O2 N; do echo "$i $a"; done; done | xargs -P "$J" -L1 bash -c 'mkso $0 $1' || exit 1
  # R-8 (1) of R-67, kept: the commit timed and the sha256 of every generated text timed, one manifest, hashed
  { echo "N_SHA $N_SHA"; echo "O_SHA $O_SHA"; cat "$OUT/builds.txt"
    (cd "$OUT/c" && find O O2 N -name '*.[ch]' | LC_ALL=C sort | xargs "${S256[@]}"); } > "$OUT/manifest.txt" || exit 1
  echo "R69TIME TIMES N=$N_SHA O=$O_SHA texts=$(($(wc -l < "$OUT/manifest.txt") - 6)) manifest-sha256=$(s256f < "$OUT/manifest.txt" | cut -d' ' -f1)" > "$OUT/manifest.line"
  cat "$OUT/manifest.line"
  echo "r69 so COMPLETE objects $(find "$OUT/so" -name '*.so' | wc -l | tr -d ' ')" ;;
manifest)
  [ -e "$OUT/build.done" ] && { echo "r69run: $OUT/build.done is there already: a new build takes a new OUT"; exit 1; }
  nso=$(find "$OUT/so" -name '*.so' | wc -l | tr -d ' '); nrow=$(wc -l < "$OUT/texts.tsv" | tr -d ' ')
  [ "$nso" = $((nrow * 12)) ] || { echo "r69run: $nso objects, not 12 x $nrow"; exit 1; }
  (cd "$OUT" && { find in bundle/t bundle/b c -type f; find so -type f -name '*.so'
                  printf '%s\n' tools/r67time_ptime.py tools/r69run.sh drv texts.tsv findings.txt manifest.txt manifest.line; } |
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
  python3 -I -B "$IN/verdict69.py" --selftest > "$RUN/selftest.txt" || { cat "$RUN/selftest.txt"; exit 1; }
  { cat "$OUT/manifest.line"; echo "census findings (to main; none changes the list): $(wc -l < "$OUT/findings.txt" | tr -d ' ')"; cat "$OUT/findings.txt"
    python3 -I -B "$IN/verdict69.py" "$RUN/times.out" "$IN/fresh69.tsv"; } > "$RUN/verdict.txt" || exit 1
  tail -n 1 "$RUN/verdict.txt" ;;   # the outcome, the job's last line: VERDICT c=HOLDS|FAILS|VOID (or FAILS both / VOID ..)
*) echo "r69run: no step $STEP" >&2; exit 2 ;;
esac
