#!/usr/bin/env bash
# 3xx-kit-r68a: R-68 (a)'s TIMING by docs/dev/lanes/r68time_rule.md rev 3.1 (FROZEN by the kit manager at 8243307c3, sha256
# 92f16d39...): the hop declined at k <= 2 (W, the U1a build's own text) against the hop (H, the same build with
# --memfn=no-skip-floor) and H again (H2, a second build tree: the null), over the FROZEN population (48 judged k = 2 movers M in
# four strata, 24 judged k >= 3 nulls N), the fixed point \b(\w\w)\b (groups on the DFA by the harness build, and without), the
# corpus report's 7 moved patterns; 4 code placements (16-byte steps) x 35 rounds a placement, each round a new process and the
# median of 5 samples of >= 1 ms (loopmend's driver), the first arm rotating, ONE core. The rows, placements, rounds, texts and
# marks are the rule's: none is an option here. Owner kit (lane r68a). TIMING: a quiet-gated window, not before 01:00.
# LEGS (a leg = box, compiler, -O level): on the x86 box x86-gcc-O2 and x86-clang-O2 (deciding), x86-gcc-O3 and x86-clang-O3
#   (no-only vetoes); on the Mac mac-gcc-O2 (gcc-16) and mac-clang-O2 (Apple clang), no-only vetoes, run by the Mac suite lock.
#   R68A_LEGS picks a subset; the default is the box's own legs. The FACT's verdict reads both boxes' run dirs:
#   `python3 -I -B tests/memfn/timing/r68a_ana.py verdict X86DIR MACDIR` (on one box alone the other's legs print UNREAD).
# EXPECTED WALL: printed by --dry-run from the counts below and T_PROG (per program, measured on the Mac smoke); with the rule's
#   population a leg is 234 programs x 4 placements x 35 rounds = 32,760 processes, about 3,460 s at T_PROG 0.10 s, plus builds
#   (~10 min, once a box) and the census (~3 min a leg); four x86 legs ~4.1 h, at most twice that if every leg runs VOID once
#   more (the rule's one re-run). est and cap below (K37: every step is bounded: make by timeout 1800, every compile, census and
#   driver call by its python timeout=, the timing by ptime's per-process timeout=600 and the box queue's cap).
# BUILD STEPS (its own detached worktree $WTR/r68a-U at U_SHA; removed by nobody: scripts/wtprune):
#   1. inputs: the rule, the population, moved.tsv at RULE_SHA, sha256 checked, the rule's FROZEN line checked; R-67's frozen list
#      (fresh3.tsv at R67_SHA); u2time_bundle.py (blob 782e6176f1fd), u2time_lib.py by blob at TOOLS_SHA. A mismatch STOPS the job.
#   2. make BUILD_DIR=$OUT/bU, $OUT/bU2 (the U1a build again: H2), $OUT/tU (-DPCREC_CAND_TRACE: COVERSET for the made texts)
#   3. r68a_prep.py rows, texts (checked against r68a_texts.sha256 at U_SHA), bundle (H W H2 Wd o; the made texts, (a)'s near)
#   4. manifest (R-8's form): U_SHA and the sha256 of every timed text c/{H,W,H2}/*.[ch]; its hash on the `R68A TIMES` line
#   5. r68a_census.py drops (bench pattern or search text on the box; R-67's list), then per leg: census (an N row whose texts
#      differ STOPS the run before any timing: `VERDICT a FACT STOP census <row>`), placements, sizes, the answer pass (RED stops
#      the run), r68a_ptime.py, r68a_ana.py leg (VOID, or INCOMPLETE by rounds/multiplexing/an unparsed line: the leg is run ONCE
#      more, whole, into a new file; the first is not pooled; VOID again goes to main)
#   6. r68a_ana.py verdict -> verdict.txt, result.tsv, slower.tsv, over110.tsv, report.txt
# OUTPUT: $PCREC_TMPDIR/scratch/r68a/run-<box>-<U_SHA9>/. The job's LAST LINE is `VERDICT a FACT LAND | STOP <why>`; every verdict
#   ends 0 (verdicts, not failures); a broken step ends 1.
# SET BEFORE THE RUN: U_SHA below = the kit branch's hand-back tip (lane/memfn-r68a): the last commit that moves a timed byte.
# ENV: R68A_REPO (repo root; default the Linux box's), R68A_LEGS, R68A_OUT, R68A_WTR (worktree root), R68A_CPU (default 6), R68A_J,
#   R68A_UTREE (a source tree already at U_SHA: the Mac, where the job makes no worktree), R68A_NOT_BEFORE.
#   --smoke (the Mac only): R68A_SMOKE_ROWS rows a stratum (default 2), 3 rounds, 1 placement, the Mac legs; `SMOKE VERDICT` lines.
set -u
U_SHA=1a43b27d2c8dac0eb3435b2a6006176920e255f6    # lane/memfn-r68a: SET AT HAND-BACK to the tip that holds the fact, the deny and this job
RULE_SHA=8243307c3ffb947344a569da2cddad65a3d4f469 # the rule's freeze commit (R-1)
R67_SHA=c36d60fafa92a56b2b6304539d86b31ceba95fb1  # R-67's frozen list
TOOLS_SHA=6ca3c31b9592bc85ed631db3aa9f740842a88394 # origin/lane/u2time-x86: u2time_bundle.py (blob 782e6176f1fd), u2time_lib.py
RULE_H=92f16d395e78d94c8071b0798353191c1fe3c790f64a4ab452f2d3843a4f8f2c
POP_H=a4c30fca19c9be406ead27bdff659b9b62d57f7319825d0b007d3d6b82c33cb2
ROWS_H=7b4178bb69accbc48e09ffd7aba5780e4734bdfd5787b1b7b054f4dddc7e6738   # tail -n +2 of the population (R-8, R-10)
MOVED_H=8f5334e030b25a940cbcbd55826357b4e98a0e9ef490575ac74a8d40f8e742ab  # r68rev3_evidence/census/moved.tsv at RULE_SHA
ROUNDS=35 LAYS=0,16,32,48 T_PROG=0.10   # T_PROG: the Mac smoke, 132 programs of 10 texts in 12-13 s (2026-12-30)
E=docs/dev/lanes/r68rev3_evidence
MODE=${1:-}
case "$(uname -s)" in Darwin) BOX=mac; DEFLEGS="mac-gcc-O2 mac-clang-O2"; BCC=gcc-16; M=${R68A_REPO:-/Users/claude/pcrec} ;;
  *) BOX=x86; DEFLEGS="x86-gcc-O2 x86-clang-O2 x86-gcc-O3 x86-clang-O3"; BCC=gcc; M=${R68A_REPO:-/home/pcrec/projects/pcrec} ;; esac
LEGS=${R68A_LEGS:-$DEFLEGS}
if [ "$MODE" = --smoke ]; then
  [ "$BOX" = mac ] || { echo "--smoke is the Mac's" >&2; exit 1; }
  ROUNDS=3 LAYS=0; export R68A_SMOKE_ROWS=${R68A_SMOKE_ROWS:-2}; U_SHA=$(cat "${R68A_UTREE:-}/.r68a_sha" 2>/dev/null || git -C "${R68A_UTREE:-$M}" rev-parse HEAD); SMK=--smoke
else SMK=; fi
: "${PCREC_TMPDIR:=/var/tmp/pcrec-$(id -un)}"; export PCREC_TMPDIR
OUT=${R68A_OUT:-${PCREC_TMPDIR}/scratch/r68a/run-$BOX-${U_SHA:0:9}}; export TMPDIR=$OUT/tmp
WTR=${R68A_WTR:-$M/worktrees}; CPU=${R68A_CPU:-6}; J=${R68A_J:-16}
. "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/../../lib/timeout_bin.sh"
leg_cc() { case $1 in x86-gcc-*) echo gcc ;; x86-clang-*) echo clang ;; mac-gcc-*) echo gcc-16 ;; mac-clang-*) echo clang ;; esac; }
leg_o() { echo "${1##*-O}"; }
NL=$(echo $LEGS | wc -w | tr -d ' ')
est() { # wall: programs a leg x placements x rounds x T_PROG, + builds 600 s + census 180 s a leg
  nl=$(echo "$LAYS" | tr ',' ' ' | wc -w | tr -d ' ')
  if [ -n "${R68A_SMOKE_ROWS:-}" ]; then nr=$((6 * R68A_SMOKE_ROWS)); else nr=72; fi
  progs=$(( (nr + 2) * 3 + 6 * 2 )); [ -n "${R68A_SMOKE_ROWS:-}" ] && progs=$(( (nr + 2) * 3 + 2 ))
  awk -v p=$progs -v l=$nl -v r=$ROUNDS -v t=$T_PROG -v n=$NL 'BEGIN{leg=p*l*r*t+180; printf "%d %d %d %d\n", p, p*l*r, leg, leg*n+600}'; }
case "$MODE" in
  --dry-run)
    for c in $RULE_SHA $R67_SHA $TOOLS_SHA $U_SHA; do git -C "$M" cat-file -e "$c^{commit}" 2>/dev/null || { echo "no commit $c in $M: git -C $M fetch origin first" >&2; exit 1; }; done
    for t in clang objdump python3 make git; do command -v $t >/dev/null 2>&1 || { echo "no $t on this box" >&2; exit 1; }; done
    for lg in $LEGS; do c=$(leg_cc $lg); [ -n "$c" ] || { echo "unknown leg $lg" >&2; exit 1; }; command -v $c >/dev/null 2>&1 || { echo "no $c for $lg" >&2; exit 1; }
      case $lg in x86-*) [ "$BOX" = x86 ] || { echo "$lg is the x86 box's" >&2; exit 1; } ;; mac-*) [ "$BOX" = mac ] || { echo "$lg is the Mac's" >&2; exit 1; } ;; esac; done
    if [ "$BOX" = x86 ]; then
      command -v taskset >/dev/null 2>&1 || { echo "no taskset" >&2; exit 1; }
      gcc --version | head -1 | grep -q ' 15\.2' || { echo "gcc is not 15.2: $(gcc --version | head -1)" >&2; exit 1; }
      clang --version | head -1 | grep -q 'version 21\.' || { echo "clang is not 21: $(clang --version | head -1)" >&2; exit 1; }
    fi
    rule=$(git -C "$M" show "$RULE_SHA:docs/dev/lanes/r68time_rule.md") || exit 1
    [ "$(printf '%s\n' "$rule" | shasum -a 256 | cut -d' ' -f1)" = $RULE_H ] || { echo "rule sha256 differs" >&2; exit 1; }
    printf '%s\n' "$rule" | grep -q '^STATUS: FROZEN ' || { echo "the rule is not FROZEN" >&2; exit 1; }
    [ "$(git -C "$M" show "$RULE_SHA:$E/r68a_pop.tsv" | shasum -a 256 | cut -d' ' -f1)" = $POP_H ] || { echo "population sha256 differs" >&2; exit 1; }
    [ "$(git -C "$M" show "$RULE_SHA:$E/r68a_pop.tsv" | tail -n +2 | shasum -a 256 | cut -d' ' -f1)" = $ROWS_H ] || { echo "population rows sha256 differs" >&2; exit 1; }
    [ "$(git -C "$M" show "$RULE_SHA:$E/census/moved.tsv" | shasum -a 256 | cut -d' ' -f1)" = $MOVED_H ] || { echo "moved.tsv sha256 differs" >&2; exit 1; }
    [ "$(git -C "$M" rev-parse "$TOOLS_SHA:tests/memfn/timing/u2time_bundle.py" | cut -c1-12)" = 782e6176f1fd ] || { echo "u2time_bundle.py blob is not 782e6176f1fd" >&2; exit 1; }
    git -C "$M" show "$U_SHA:memfn/src/options.def" | grep -q '^MF_OPT("skip-floor"' || { echo "U_SHA holds no skip-floor deny row" >&2; exit 1; }
    for f in r68a_prep.py r68a_census.py r68a_ptime.py r68a_ana.py r68a_texts.sha256; do git -C "$M" cat-file -e "$U_SHA:tests/memfn/timing/$f" 2>/dev/null || { echo "no tests/memfn/timing/$f at U_SHA" >&2; exit 1; }; done
    [ -e "$OUT/verdict.txt" ] && { echo "$OUT/verdict.txt is there already" >&2; exit 1; }
    d=$WTR/r68a-U; if [ -z "${R68A_UTREE:-}" ] && [ -e "$d" ] && [ "$(git -C "$d" rev-parse HEAD 2>/dev/null)" != "$(git -C "$M" rev-parse "$U_SHA")" ]; then echo "$d exists at another commit: scripts/wtprune it first" >&2; exit 1; fi
    mkdir -p "${PCREC_TMPDIR}/scratch" && dd=$(mktemp -d "${PCREC_TMPDIR}/scratch/r68a-dry.XXXXXX") || exit 1
    for f in r68a_census.py r68a_ana.py; do git -C "$M" show "$U_SHA:tests/memfn/timing/$f" > "$dd/$f" || exit 1
      TMPDIR=$dd "$TIMEOUT_BIN" 600 python3 -I -B "$dd/$f" --selftest > "$dd/$f.selftest" 2>&1 || { tail -5 "$dd/$f.selftest" >&2; exit 1; }; done
    bash -n "${BASH_SOURCE[0]}" || exit 1
    set -- $(est)
    echo "would make $([ -n "${R68A_UTREE:-}" ] && echo "nothing (R68A_UTREE=$R68A_UTREE)" || echo "the worktree $WTR/r68a-U at $U_SHA (detached)"), build U, U2, trace-U, then in $OUT:"
    echo "  rows: the frozen population (96; judged 48 M + 24 N), the fixed point x2, the corpus report (6 patterns + fp_n); legs: $LEGS"
    echo "  a leg: $1 programs x $(echo $LAYS | tr ',' ' ' | wc -w | tr -d ' ') placements x $ROUNDS rounds = $2 processes on core $CPU; selftests: $(tail -1 "$dd/r68a_census.py.selftest"); $(tail -1 "$dd/r68a_ana.py.selftest")"
    echo "  WALL ESTIMATE: $(awk -v s=$3 'BEGIN{printf "%.0f min", s/60}') a leg (T_PROG $T_PROG s a program, the Mac smoke's measure), $(awk -v s=$4 'BEGIN{printf "%.1f h", s/3600}') for $NL legs with the builds; at most twice the legs' part if every leg runs VOID once more"
    if [ "$(date +%H)" = 00 ]; then nb=$(date '+%Y-%m-%dT01:00'); else nb=$(date -v+1d '+%Y-%m-%dT01:00' 2>/dev/null || date -d tomorrow '+%Y-%m-%dT01:00'); fi
    echo "boxqueue: not-before ${R68A_NOT_BEFORE:-$nb}"
    echo "boxqueue: cap $(( $4 * 2 + 1800 ))"; echo "boxqueue: patience none"; echo "boxqueue: est $4"; echo "boxqueue: idle-ok"
    echo "boxqueue: expect verdict=1 lines=^VERDICT "
    exit 0 ;;
  --ready) l=$(cut -d. -f1 /proc/loadavg 2>/dev/null || echo 0); if [ "$l" -ge 2 ]; then echo "box not quiet: load $l"; exit 75; fi
    if [ ! -x "$M/scripts/loadshame" ] || "$M/scripts/loadshame" --present >/dev/null 2>&1; then exit 0; fi; echo "box not quiet (loadshame --present names a loader)"; exit 75 ;;
  ''|--smoke) ;;
  *) echo "usage: $0 [--dry-run|--ready|--smoke]" >&2; exit 2 ;;
esac
[ -e "$OUT/verdict.txt" ] && { echo "STOP: $OUT/verdict.txt is there already: give a new R68A_OUT"; exit 1; }
mkdir -p "$OUT" "$TMPDIR" "$OUT/in" "$OUT/tools" || exit 1
step() { echo "== r68a step $1 $(date +%H:%M:%S)"; }
step inputs
git -C "$M" show "$RULE_SHA:docs/dev/lanes/r68time_rule.md" > "$OUT/in/r68time_rule.md" || exit 1
git -C "$M" show "$RULE_SHA:$E/r68a_pop.tsv" > "$OUT/in/r68a_pop.tsv" || exit 1
git -C "$M" show "$RULE_SHA:$E/census/moved.tsv" > "$OUT/in/moved.tsv" || exit 1
git -C "$M" show "$R67_SHA:docs/dev/lanes/r67list_evidence/fresh3.tsv" > "$OUT/in/fresh3.tsv" || exit 1
[ "$(shasum -a 256 < "$OUT/in/r68time_rule.md" | cut -d' ' -f1)" = $RULE_H ] || { echo "STOP: rule sha256 differs"; exit 1; }
grep -q '^STATUS: FROZEN ' "$OUT/in/r68time_rule.md" || { echo "STOP: the rule is not FROZEN"; exit 1; }
[ "$(shasum -a 256 < "$OUT/in/r68a_pop.tsv" | cut -d' ' -f1)" = $POP_H ] || { echo "STOP: population sha256 differs"; exit 1; }
[ "$(tail -n +2 "$OUT/in/r68a_pop.tsv" | shasum -a 256 | cut -d' ' -f1)" = $ROWS_H ] || { echo "STOP: population rows sha256 differs"; exit 1; }
[ "$(shasum -a 256 < "$OUT/in/moved.tsv" | cut -d' ' -f1)" = $MOVED_H ] || { echo "STOP: moved.tsv sha256 differs"; exit 1; }
for f in u2time_bundle.py u2time_lib.py; do git -C "$M" cat-file blob "$TOOLS_SHA:tests/memfn/timing/$f" > "$OUT/tools/$f" || exit 1; done
[ "$(git -C "$M" rev-parse "$TOOLS_SHA:tests/memfn/timing/u2time_bundle.py" | cut -c1-12)" = 782e6176f1fd ] || { echo "STOP: u2time_bundle.py blob differs"; exit 1; }
git -C "$M" show "$RULE_SHA:docs/dev/lanes/loopmend_evidence/bundle/drv.c" > "$OUT/tools/drv.c" || exit 1
step worktree
if [ -n "${R68A_UTREE:-}" ]; then WU=$R68A_UTREE
else WU=$WTR/r68a-U; if [ ! -e "$WU" ]; then git -C "$M" worktree add -q --detach "$WU" "$U_SHA" || exit 1; fi; fi
[ "$(git -C "$WU" rev-parse HEAD 2>/dev/null || cat "$WU/.r68a_sha")" = "$(git -C "$M" rev-parse "$U_SHA")" ] || { echo "STOP: $WU is not at $U_SHA"; exit 1; }
HERE=$WU/tests/memfn/timing   # the tools are the timed commit's own
step build
mk() { "$TIMEOUT_BIN" 1800 make -s -C "$WU" -j"$J" CC="$BCC" BUILD_DIR="$1" ${2:+CFLAGS="$2"} all > "$OUT/build-$(basename "$1").log" 2>&1 || { tail -20 "$OUT/build-$(basename "$1").log"; exit 1; }; }
mk "$OUT/bU"; mk "$OUT/bU2"; mk "$OUT/tU" "-O2 -g -DPCREC_CAND_TRACE"
export OUT TOOLS="$OUT/tools" REPO="$M" J POP="$OUT/in/r68a_pop.tsv" MOVED="$OUT/in/moved.tsv" FRESH3="$OUT/in/fresh3.tsv"
export PU="$OUT/bU/pcrec" PU2="$OUT/bU2/pcrec" HU="$OUT/bU/pcrec-harness" HU2="$OUT/bU2/pcrec-harness" PTRACE="$OUT/tU/pcrec" CC=$BCC
step rows
python3 -I -B "$HERE/r68a_prep.py" rows || exit 1
step texts
mkdir -p "$OUT/bundle/t"
"$TIMEOUT_BIN" 600 python3 -I -B "$HERE/r68a_prep.py" texts "$M" "$OUT/bundle/t" | grep -v '^#' > "$OUT/texts.sha256" || exit 1
cmp -s "$OUT/texts.sha256" "$HERE/r68a_texts.sha256" || { echo "STOP: the natural texts differ from r68a_texts.sha256"; diff "$OUT/texts.sha256" "$HERE/r68a_texts.sha256"; exit 1; }
echo "natural texts: $(wc -l < "$OUT/texts.sha256" | tr -d ' '), equal r68a_texts.sha256"
step bundle
python3 -I -B "$HERE/r68a_prep.py" bundle > "$OUT/bundle.log" 2>&1 || { tail -20 "$OUT/bundle.log"; exit 1; }; tail -2 "$OUT/bundle.log"
step manifest   # R-8's form: the commit timed and the sha256 of every generated text timed, one manifest file, hashed
{ echo "U_SHA $(git -C "$M" rev-parse "$U_SHA")"; (cd "$OUT/c" && find H W H2 -name '*.[ch]' | LC_ALL=C sort | xargs shasum -a 256); } > "$OUT/manifest.txt" || exit 1
echo "R68A TIMES U=$(git -C "$M" rev-parse "$U_SHA") texts=$(($(wc -l < "$OUT/manifest.txt") - 1)) manifest-sha256=$(shasum -a 256 < "$OUT/manifest.txt" | cut -d' ' -f1)" | tee "$OUT/manifest.line"
step drops
"$TIMEOUT_BIN" 3600 python3 -I -B "$HERE/r68a_census.py" drops > "$OUT/drops.log" 2>&1 || { tail -5 "$OUT/drops.log"; exit 1; }; tail -1 "$OUT/drops.log"
printf 'key\tvalue\nrounds\t%s\nplacements\t%s\n' $ROUNDS $LAYS > "$OUT/params.tsv"
printf 'leg\trole\tcompiler\tunit\ttimes\tjudged\tcensus\n' > "$OUT/legs.tsv"
DRVF=; [ "$BOX" = x86 ] && DRVF="-DLM_PERF -ldl"
mkso() { # LEG CC OLEV ID ARM: the arm's text x the placements (16-byte steps)
  for z in $(echo "$LAYS" | tr ',' ' '); do
    { printf '__asm__(".text\\n.p2align 6\\n.skip %d,0x90\\n");\n' $z; cat "$OUT/c/$5/$4.c"; } > "$OUT/so/$1/$4.$5.$z.c"
    "$TIMEOUT_BIN" 600 "$2" -O"$3" -w -shared -fPIC -I "$OUT/c/$5" -o "$OUT/so/$1/$4.$5.$z.so" "$OUT/so/$1/$4.$5.$z.c" || { echo "build failed $1 $4 $5 $z"; return 1; }
  done; }
export -f mkso; export LAYS TIMEOUT_BIN; export R68A_PLACEMENTS=$(echo $LAYS | tr ',' ' ' | wc -w | tr -d ' ')
for lg in $LEGS; do
  cc=$(leg_cc $lg); ol=$(leg_o $lg); unit=$([ "$BOX" = x86 ] && echo cy || echo ns); role=$(case $lg in x86-*-O2) echo decide ;; *) echo veto ;; esac)
  step "census $lg"
  python3 -I -B "$HERE/r68a_census.py" leg $lg $cc $ol > "$OUT/census-$lg.log" 2>&1; rc=$?
  tail -1 "$OUT/census-$lg.log" > "$OUT/census-$lg.line"; cat "$OUT/census-$lg.line"
  if [ $rc = 3 ]; then { cat "$OUT/manifest.line"; grep '^FAILURE' "$OUT/census-$lg.log"; r=$(grep -m1 '^FAILURE' "$OUT/census-$lg.log" | cut -d' ' -f2)
      echo "VERDICT a gcc VOID census $r"; echo "VERDICT a clang VOID census $r"; echo "VERDICT a FACT STOP census $r"; } > "$OUT/verdict.txt"
    tail -n 1 "$OUT/verdict.txt"; exit 0; fi
  [ $rc = 0 ] || { tail -5 "$OUT/census-$lg.log"; exit 1; }
  # the timed list: the judged rows (H W H2), the fixed point (H W H2), the corpus report (H W)
  awk -F'\t' 'NR>1{print $1}' "$OUT/judged-$lg.tsv" > "$OUT/timed-$lg.ids"
  awk -F'\t' 'NR>1 && ($2=="FP"||$2=="CR"){print $1}' "$OUT/rows.tsv" >> "$OUT/timed-$lg.ids"
  awk -F'\t' -v ids="$OUT/timed-$lg.ids" -v rows="$OUT/rows.tsv" 'BEGIN{while((getline l<ids)>0)want[l]=1; while((getline l<rows)>0){split(l,f,"\t"); kind[f[1]]=f[2]}}
    ($1 in want){print $1 "\t" (kind[$1]=="CR" ? "H W" : "H W H2") "\t" $2}' "$OUT/texts.tsv" > "$OUT/timed-$lg.tsv"
  step "placements $lg"
  mkdir -p "$OUT/so/$lg"
  awk -F'\t' '{n=split($2,a," "); for(i=1;i<=n;i++) print $1, a[i]}' "$OUT/timed-$lg.tsv" | xargs -P "$J" -L1 bash -c 'mkso "$0" "$1" "$2" "$3" "$4"' $lg $cc $ol || exit 1
  python3 -I -B "$HERE/r68a_prep.py" sizes $lg || exit 1
  "$TIMEOUT_BIN" 600 $cc -O2 -w $DRVF -o "$OUT/drv-$lg" "$OUT/tools/drv.c" || exit 1
  step "answers $lg"
  R68A_PLACEMENTS=1 python3 -I -B "$HERE/r68a_ptime.py" "$OUT/answers-$lg.out" "$OUT/so/$lg" "$OUT/bundle" "$OUT/timed-$lg.tsv" "$OUT/drv-$lg" "$CPU" 1 > "$OUT/answers-$lg.log" 2>&1 || { tail -3 "$OUT/answers-$lg.log"; exit 1; }
  python3 -I -B "$HERE/r68a_ana.py" answers "$OUT/rows.tsv" "$OUT"/answers-*.out > "$OUT/answers-$lg.red" 2>&1; rc=$?; tail -1 "$OUT/answers-$lg.red"
  if [ $rc != 0 ]; then { cat "$OUT/manifest.line"; grep '^RED' "$OUT/answers-$lg.red" | head -20; echo "VERDICT a gcc VOID RED"; echo "VERDICT a clang VOID RED"
      echo "VERDICT a FACT STOP RED: $(grep -m1 '^RED' "$OUT/answers-$lg.red" | cut -c5-)"; } > "$OUT/verdict.txt"; tail -n 1 "$OUT/verdict.txt"; exit 0; fi
  for run in 1 2; do
    tf=times-$lg.out; [ $run = 2 ] && tf=times-$lg.run2.out
    step "timing $lg run $run"
    python3 -I -B "$HERE/r68a_ptime.py" x "$OUT/so/$lg" "$OUT/bundle" "$OUT/timed-$lg.tsv" "$OUT/drv-$lg" "$CPU" $ROUNDS --check || exit 1
    python3 -I -B "$HERE/r68a_ptime.py" "$OUT/$tf" "$OUT/so/$lg" "$OUT/bundle" "$OUT/timed-$lg.tsv" "$OUT/drv-$lg" "$CPU" $ROUNDS > "$OUT/ptime-$lg-$run.log" 2>&1; tail -1 "$OUT/ptime-$lg-$run.log"
    grep -v "^$lg	" "$OUT/legs.tsv" > "$OUT/legs.tmp"; printf '%s\t%s\t%s\t%s\t%s\t%s\t%s\n' $lg $role ${lg#*-} $unit $tf judged-$lg.tsv census-$lg.line >> "$OUT/legs.tmp"; mv "$OUT/legs.tmp" "$OUT/legs.tsv"
    s=$(python3 -I -B "$HERE/r68a_ana.py" leg "$OUT" $lg $SMK); echo "$s" | tee -a "$OUT/legstatus.txt"
    case "$s" in *" VOID "*|*" UNREAD null"*|*"without their"*|*multiplexing*|*"not parsed"*) [ $run = 1 ] && [ -z "$SMK" ] && { echo "leg $lg runs ONCE more, whole (the rule's VOID re-run); the first file is not pooled"; continue; } ;; esac
    break
  done
done
step verdict
{ cat "$OUT/manifest.line"; echo "drops: $(tail -1 "$OUT/drops.log")"; cat "$OUT"/census-*.line; cat "$OUT/legstatus.txt"
  python3 -I -B "$HERE/r68a_ana.py" verdict "$OUT" $SMK; } > "$OUT/verdict.txt" || exit 1
tail -n 1 "$OUT/verdict.txt"   # the outcome, the job's last line
