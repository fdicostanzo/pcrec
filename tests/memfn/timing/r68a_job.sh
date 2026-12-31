#!/usr/bin/env bash
# 3xx-kit-r68a: R-68 (a)'s TIMING by docs/dev/lanes/r68time_rule.md rev 3.1 (FROZEN by the kit manager at 8243307c3, sha256
# 92f16d39...): the hop declined at k <= 2 (W, the U1a build's own text) against the hop (H, the same build with
# --memfn=no-skip-floor) and H again (H2, a second build tree: the null), over the FROZEN population (48 judged k = 2 movers M in
# four strata, 24 judged k >= 3 nulls N), the fixed point \b(\w\w)\b (groups on the DFA by the harness build, and without), the
# corpus report's 6 moved patterns plus the fixed point (13 sites); 4 code placements (16-byte steps) x 35 rounds a placement,
# each round a new process and the median of 5 samples of >= 1 ms (loopmend's driver), the first arm rotating, ONE core. The rows,
# placements, rounds, texts and marks are the rule's: none is an option here. Owner kit (lane r68a). Not before 01:00.
# THE SHAPE (R-3, main): EACH LEG IS A QUEUE JOB OF ITS OWN, and ONE READER combines them:
#   r68a_job.sh --leg x86-gcc-O2 | x86-clang-O2      the deciding legs (gcc 15.2, clang 21 at -O2, the x86 box)
#   r68a_job.sh --leg x86-gcc-O3 | x86-clang-O3      the -O3 vetoes (no-only)
#   r68a_job.sh --leg mac-gcc-O2 | mac-clang-O2      the Mac vetoes (gcc-16, Apple clang; the Mac suite lock)
#   r68a_job.sh --read DIR...                        THE READER: the legs' dirs -> (a)'s verdict, last line `VERDICT a FACT ..`
#   Main queues the 2 deciding legs, main's switch, then the 2 veto legs, then the reader. Each leg job's LAST LINE is its own
#   `VERDICT a leg NAME PASS | FAIL <marks> | VOID <why> | INCOMPLETE <why> | VETO <cause> | UNREAD <why> | CLEAR`; its dir holds
#   its own manifest (the commit, the texts' DEVIATION record and overlap check, the sha256 of every timed text). A leg that goes
#   VOID (or INCOMPLETE by rounds, multiplexing or an unparsed line) runs ONCE more, whole, inside its own job, into a new file;
#   the first is not pooled; VOID again goes to main.
# EXPECTED WALL: `--leg NAME --dry-run` MEASURES it on this box (R-3): it builds the U1a commit once into a cached dry dir, makes
#   the bundle for a SAMPLE of real rows (the first of each M stratum and of each N stratum, the fixed point, one corpus
#   pattern), compiles them with the leg's compiler and level, times 3 rounds of them, and scales: programs x placements x rounds
#   x the sampled seconds a program, plus the measured builds, bundle and census scaled to the population. A leg over 70 min is
#   flagged `OVER 70 MIN`. `--dry-run` alone estimates every leg of this box. The first dry run on a box pays the builds.
# K37: every step is bounded: make by timeout 1800, every compile, census and driver call by its python timeout=, ptime's
#   per-process timeout=600, the box queue's cap.
# BUILD STEPS of a leg job (its own detached worktree $WTR/r68a-U at U_SHA, shared by the legs; removed by nobody: scripts/wtprune):
#   1. inputs: the rule, the population, moved.tsv at RULE_SHA, sha256 checked, the rule's FROZEN line checked (lane r68b: no
#      R-67, so no R-67 list, R-0); u2time_bundle.py (blob 782e6176f1fd), u2time_lib.py by blob at TOOLS_SHA. A mismatch STOPS the job.
#   2. make BUILD_DIR=$OUT/bU, $OUT/bU2 (the U1a build again: H2), $OUT/tU (-DPCREC_CAND_TRACE: COVERSET for the made texts)
#   3. r68a_prep.py rows, texts (checked against r68a_texts.sha256 at U_SHA; the DEVIATION record and the overlap check, R-4/R-5,
#      written into the manifest BEFORE any data), bundle (H W H2 Wd o; the made texts, (a)'s near)
#   4. manifest.txt (R-8's form; R-12: ONLY the inputs every leg must share, byte-equal across the leg dirs): U_SHA, the rule's,
#      the population's and the drop list's sha256, the texts manifest, the gap-fills (no leg named), the judged-set sha256, the
#      sha256 of every timed text c/{H,W,H2}/*.[ch]; leg.txt: the leg's own facts (its name, compiler, not-before, the rows it
#      times apart), read by the reader per leg and never compared; `R68A TIMES` line (manifest.line). write_manifest is the
#      ONE writer (the leg and --selftest-manifest call it)
#   5. r68a_census.py drops, then the leg's census (an N row whose texts differ STOPS the job before any timing), placements,
#      sizes, the answer pass (RED stops the job), r68a_ptime.py, r68a_ana.py legverdict
# OUTPUT: $PCREC_TMPDIR/scratch/r68a/run-<LEG>-<U_SHA9>/ (the reader's: read-<U_SHA9>/). Every verdict ends 0; a broken step 1.
# SET BEFORE THE RUN: U_SHA below = the kit branch's hand-back tip (lane/memfn-r68a): the last commit that moves a timed byte.
# ENV: R68A_REPO (repo root; default the box's), R68A_OUT, R68A_WTR (worktree root), R68A_CPU (default 6), R68A_J,
#   R68A_UTREE (a source tree already at U_SHA: the Mac, where the job makes no worktree), R68A_DRYD (the dry run's cache dir).
# THE DROP LIST (R-9, main; it replaces R-8's bench list): the judged set is ONE committed list, made before any timing,
#   tests/memfn/timing/r68a_drops.tsv (id, the pattern's sha256, REASON, the LEGS that dropped it; the header names the U commit
#   and the pcrec-bench commit): the UNION of every leg's census drops (the 4 x86 legs and the 2 Mac legs), the bench drops and
#   (lane r68b: no R-67 list, R-0). Made by THREE commands, compile only, never a timing:
#     r68a_job.sh --drops-x86 OUT.tsv     (main, the Linux box; the 4 x86 censuses + the bench drops; 2 processes: make -j2, 2 workers)
#     r68a_job.sh --drops-mac OUT.tsv     (the kit, the Mac; the 2 Mac censuses)
#     r68a_job.sh --drops-union X86.tsv MAC.tsv OUT.tsv   (writes the list, or STOPS nonzero with a named line: the union takes more
#       than a tenth of an M stratum's rows that differ on some leg, leaves a text under 4 judged M rows, or breaks a floor)
#   Every leg reads the list at U_SHA and REFUSES when it is missing or when its U commit differs from U_SHA in EMITTED BYTES:
#   `git diff --quiet LIST_U U_SHA -- $EMIT` (the sources of every byte pcrec emits; a change there needs a new list). The leg's
#   own census must agree with the list (else STOP, exit 4 in the census: make the list again). Refill is per stratum from it. A
#   row dropped only by OTHER legs whose code differs on this leg is TIMED here apart, printed apart, never judged; over 1.05 on a
#   text there it is a FINDING for main, named in the verdict. The judged-row sha256 is in every manifest; the reader refuses
#   legs whose judged sets differ.
# GAP-FILLS (written into every manifest before any data, changing no mark): 1. (R-8, 2026-12-30) a text with under 4 judged M
#   rows makes the leg VOID (its VOID re-run applies); 2. (R-9, 2026-12-30) the judged set is the committed drop list above, with
#   its tenth/thin STOPs, its commit check, and the rows timed apart (FINDINGs).
# NOT-BEFORE (R-6, main): every leg job takes a FIXED date-time, `--not-before YYYY-MM-DDTHH:MM` or env R68A_NOT_BEFORE (the
#   argument wins), REQUIRED: a leg run or dry run without one refuses (exit 2). Nothing here computes a relative time ("the next
#   01:00" made R-67's job say tomorrow after 01:00 and never start); the dry run prints the value as given:
#   `boxqueue: not-before <value>`. `--selftest-notbefore` proves it: a not-before in the past still reads ready with that value.
#   --smoke (the Mac only): R68A_SMOKE_ROWS rows a stratum (default 2), 3 rounds, 1 placement, both Mac legs as two leg runs and
#   the reader; `SMOKE VERDICT` lines.
set -u
U_SHA=86e0f37e2fea2f4383489f0902459223677722e2    # lane/memfn-r68b: the commit that holds r68a_drops.tsv (and the fact, the deny and this job); THIS tree (U_SHA plus only this line) is the timed tree
RULE_SHA=8243307c3ffb947344a569da2cddad65a3d4f469 # the rule's freeze commit (R-1)
TOOLS_SHA=6ca3c31b9592bc85ed631db3aa9f740842a88394 # origin/lane/u2time-x86: u2time_bundle.py (blob 782e6176f1fd), u2time_lib.py
RULE_H=92f16d395e78d94c8071b0798353191c1fe3c790f64a4ab452f2d3843a4f8f2c
POP_H=a4c30fca19c9be406ead27bdff659b9b62d57f7319825d0b007d3d6b82c33cb2
ROWS_H=7b4178bb69accbc48e09ffd7aba5780e4734bdfd5787b1b7b054f4dddc7e6738   # tail -n +2 of the population (R-8, R-10)
MOVED_H=8f5334e030b25a940cbcbd55826357b4e98a0e9ef490575ac74a8d40f8e742ab  # r68rev3_evidence/census/moved.tsv at RULE_SHA
ROUNDS=35 LAYS=0,16,32,48
ALL_LEGS="x86-gcc-O2 x86-clang-O2 x86-gcc-O3 x86-clang-O3 mac-gcc-O2 mac-clang-O2"
E=docs/dev/lanes/r68rev3_evidence
MODE= LEG= DRY= DIRS= NB=${R68A_NOT_BEFORE:-}
while [ $# -gt 0 ]; do case $1 in
  --leg) LEG=${2:?--leg NAME}; shift 2 ;; --not-before) NB=${2:?--not-before YYYY-MM-DDTHH:MM}; shift 2 ;;
  --selftest-notbefore|--selftest-drops|--selftest-leg|--selftest-manifest|--selftest-selfline) MODE=$1; shift ;;
  --drops-x86|--drops-mac) MODE=$1; BDOUT=${2:?$1 OUT.tsv}; shift 2 ;;
  --drops-union) MODE=$1; UX=${2:?--drops-union X86.tsv MAC.tsv OUT.tsv}; UM=${3:?}; BDOUT=${4:?}; shift 4 ;; --dry-run) DRY=1; shift ;; --read) MODE=read; shift; for a in "$@"; do [ "$a" = --dry-run ] && DRY=1 || DIRS="$DIRS $a"; done; break ;;
  --ready|--smoke) MODE=$1; shift ;; *) echo "usage: $0 --leg NAME --not-before ISO [--dry-run] | --dry-run --not-before ISO | --read DIR... | --drops-x86 OUT.tsv | --drops-mac OUT.tsv | --drops-union X86 MAC OUT | --ready | --smoke | --selftest-notbefore | --selftest-drops | --selftest-leg | --selftest-manifest | --selftest-selfline" >&2; exit 2 ;; esac; done
if [ "$MODE" = --selftest-notbefore ]; then # R-6: the not-before is the value given, at any time of day, and required
  me=${BASH_SOURCE[0]}; ok=1; past=2000-01-01T01:00
  chk() { if [ "$1" = "$2" ]; then echo "selftest ok  $3"; else echo "selftest BAD $3: got [$1] want [$2]"; ok=0; fi; }
  o=$(R68A_NB_ONLY=1 bash "$me" --leg x86-gcc-O2 --dry-run --not-before $past 2>&1; echo "rc=$?")
  chk "$o" "boxqueue: not-before $past
rc=0" "a dry run after the not-before ($past, now $(date)) reads ready with that same value"
  o=$(R68A_NOT_BEFORE=2026-12-31T01:00 R68A_NB_ONLY=1 bash "$me" --leg x86-clang-O3 --dry-run 2>&1; echo "rc=$?")
  chk "$o" "boxqueue: not-before 2026-12-31T01:00
rc=0" "the env form R68A_NOT_BEFORE, printed as given"
  o=$(R68A_NOT_BEFORE=2026-12-31T01:00 R68A_NB_ONLY=1 bash "$me" --dry-run --not-before $past 2>&1; echo "rc=$?")
  chk "$o" "boxqueue: not-before $past
rc=0" "the argument wins over the env (the set's dry run)"
  o=$(env -u R68A_NOT_BEFORE R68A_NB_ONLY=1 bash "$me" --leg x86-gcc-O2 --dry-run 2>&1; echo "rc=$?")
  chk "$(printf '%s\n' "$o" | grep -c '^refused: no not-before')/${o##*rc=}" "1/2" "a leg dry run without a not-before refuses (exit 2)"
  o=$(env -u R68A_NOT_BEFORE R68A_NB_ONLY=1 bash "$me" --leg x86-gcc-O2 2>&1; echo "rc=$?")
  chk "$(printf '%s\n' "$o" | grep -c '^refused: no not-before')/${o##*rc=}" "1/2" "a leg RUN without a not-before refuses (exit 2)"
  o=$(R68A_NB_ONLY=1 bash "$me" --leg x86-gcc-O2 --dry-run --not-before 'next 01:00' 2>&1; echo "rc=$?")
  chk "$(printf '%s\n' "$o" | grep -c 'is not YYYY-MM-DDTHH:MM')/${o##*rc=}" "1/2" "a relative or malformed value refuses"
  chk "$(awk '/^if \[ "\$MODE" = --selftest-notbefore \]/{skip=1} !skip && !/^ *#/{print} skip && /^fi$/{skip=0}' "$me" | grep -cE 'tomorrow|date -v|date -d|[+]1d|[+]%Y')" 0 "no date-time computation anywhere in the job (outside this selftest)"
  [ $ok = 1 ] && { echo "r68a_job selftest-notbefore PASS"; exit 0; }; echo "r68a_job selftest-notbefore FAIL"; exit 1
fi
case "$(uname -s)" in Darwin) BOX=mac; BCC=gcc-16; M=${R68A_REPO:-/Users/claude/pcrec} ;; *) BOX=x86; BCC=gcc; M=${R68A_REPO:-/home/pcrec/projects/pcrec} ;; esac
BOXLEGS=$(for l in $ALL_LEGS; do case $l in $BOX-*) printf '%s ' $l ;; esac; done)
SMK=
if [ "$MODE" = --smoke ] || [ "${R68A_SMOKE:-}" = 1 ]; then
  [ "$BOX" = mac ] || { echo "--smoke is the Mac's" >&2; exit 1; }
  ROUNDS=3 LAYS=0; export R68A_SMOKE_ROWS=${R68A_SMOKE_ROWS:-2}; U_SHA=$(cat "${R68A_UTREE:-}/.r68a_sha" 2>/dev/null || git -C "${R68A_UTREE:-$M}" rev-parse HEAD); SMK=--smoke
fi
: "${PCREC_TMPDIR:=/var/tmp/pcrec-$(id -un)}"; export PCREC_TMPDIR
WTR=${R68A_WTR:-$M/worktrees}; CPU=${R68A_CPU:-6}; J=${R68A_J:-16}
. "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/../../lib/timeout_bin.sh"
leg_cc() { case $1 in x86-gcc-*) echo gcc ;; x86-clang-*) echo clang ;; mac-gcc-*) echo gcc-16 ;; mac-clang-*) echo clang ;; esac; }
leg_o() { echo "${1##*-O}"; }
nlays() { echo "$LAYS" | tr ',' ' ' | wc -w | tr -d ' '; }
nb_check() { # the FIXED not-before (R-6): given, well formed; printed as given, never computed
  [ -n "$NB" ] || { echo "refused: no not-before: give --not-before YYYY-MM-DDTHH:MM or R68A_NOT_BEFORE (R-6: a fixed date-time, never computed)" >&2; return 2; }
  printf '%s\n' "$NB" | grep -Eq '^[0-9]{4}-(0[1-9]|1[0-2])-(0[1-9]|[12][0-9]|3[01])T([01][0-9]|2[0-3]):[0-5][0-9]$' || { echo "refused: not-before '$NB' is not YYYY-MM-DDTHH:MM" >&2; return 2; }; }
self_line() { # WANT AT: AT differs from WANT only in r68a_job.sh's one U_SHA= line, which names WANT
  [ -n "$2" ] && git -C "$M" cat-file -e "$2^{commit}" 2>/dev/null || return 1
  git -C "$M" diff --quiet "$1" "$2" -- . ':(exclude)tests/memfn/timing/r68a_job.sh' || return 1
  local sd; sd=$(git -C "$M" diff -U0 "$1" "$2" -- tests/memfn/timing/r68a_job.sh | grep '^[-+]' | grep -Ev '^(---|[+][+][+]) ')
  [ "$(printf '%s\n' "$sd" | grep -c '^+')" = 1 ] && [ "$(printf '%s\n' "$sd" | grep -c '^-')" = 1 ] &&
    printf '%s\n' "$sd" | grep -Eq "^[+]U_SHA=$1( +#.*)?\$" && printf '%s\n' "$sd" | grep -Eq '^-U_SHA=[0-9a-f]{40}( +#.*)?$'; }   # the WHOLE line (FIX-3)
utree() { # the source tree at U_SHA: R68A_UTREE, or the shared detached worktree
  if [ -n "${R68A_UTREE:-}" ]; then WU=$R68A_UTREE
  else WU=$WTR/r68a-U; if [ ! -e "$WU" ]; then git -C "$M" worktree add -q --detach "$WU" "$U_SHA" || return 1; fi; fi
  at=$(git -C "$WU" rev-parse HEAD 2>/dev/null || cat "$WU/.r68a_sha" 2>/dev/null); want=$(git -C "$M" rev-parse "$U_SHA")
  # the U tree's own job names U_SHA (a commit cannot hold its own hash): a tree at U_SHA, or at a commit whose ONLY change
  # from U_SHA is this job's U_SHA line, is the timed tree (lane r68b, for the manager: the legs run the U tree's own job)
  [ "$at" = "$want" ] || self_line "$want" "$at" || { echo "STOP: $WU is at ${at:-no commit}, not at U_SHA $want (R-12: a reused r68a-U must be at U_SHA, or at a commit whose only change from it is this job's U_SHA line; scripts/wtprune --apply --force r68a-U, then run again)"; return 1; }
  HERE=$WU/tests/memfn/timing; }   # the tools are the timed commit's own
mk() { # BUILD_DIR [CFLAGS]
  "$TIMEOUT_BIN" 1800 make -s -C "$WU" -j"$J" CC="$BCC" BUILD_DIR="$1" ${2:+CFLAGS="$2"} all > "$1.build.log" 2>&1 || { tail -20 "$1.build.log"; return 1; }; }
inputs() { # OUT/in, OUT/tools; the rule's checks
  mkdir -p "$OUT/in" "$OUT/tools" || return 1
  git -C "$M" show "$RULE_SHA:docs/dev/lanes/r68time_rule.md" > "$OUT/in/r68time_rule.md" || return 1
  git -C "$M" show "$RULE_SHA:$E/r68a_pop.tsv" > "$OUT/in/r68a_pop.tsv" || return 1
  git -C "$M" show "$RULE_SHA:$E/census/moved.tsv" > "$OUT/in/moved.tsv" || return 1
  [ "$(shasum -a 256 < "$OUT/in/r68time_rule.md" | cut -d' ' -f1)" = $RULE_H ] || { echo "STOP: rule sha256 differs"; return 1; }
  grep -q '^STATUS: FROZEN ' "$OUT/in/r68time_rule.md" || { echo "STOP: the rule is not FROZEN"; return 1; }
  [ "$(shasum -a 256 < "$OUT/in/r68a_pop.tsv" | cut -d' ' -f1)" = $POP_H ] || { echo "STOP: population sha256 differs"; return 1; }
  [ "$(tail -n +2 "$OUT/in/r68a_pop.tsv" | shasum -a 256 | cut -d' ' -f1)" = $ROWS_H ] || { echo "STOP: population rows sha256 differs"; return 1; }
  [ "$(shasum -a 256 < "$OUT/in/moved.tsv" | cut -d' ' -f1)" = $MOVED_H ] || { echo "STOP: moved.tsv sha256 differs"; return 1; }
  for f in u2time_bundle.py u2time_lib.py; do git -C "$M" cat-file blob "$TOOLS_SHA:tests/memfn/timing/$f" > "$OUT/tools/$f" || return 1; done
  [ "$(git -C "$M" rev-parse "$TOOLS_SHA:tests/memfn/timing/u2time_bundle.py" | cut -c1-12)" = 782e6176f1fd ] || { echo "STOP: u2time_bundle.py blob differs"; return 1; }
  git -C "$M" show "$RULE_SHA:docs/dev/lanes/loopmend_evidence/bundle/drv.c" > "$OUT/tools/drv.c" || return 1; }
envs() { # BUILD dirs U U2 TRACE
  export OUT TOOLS="$OUT/tools" REPO="$M" J POP="$OUT/in/r68a_pop.tsv" MOVED="$OUT/in/moved.tsv" CC=$BCC
  export PU="$1/pcrec" PU2="$2/pcrec" HU="$1/pcrec-harness" HU2="$2/pcrec-harness" PTRACE="$3/pcrec"; }
texts_bundle() { # rows, texts + the DEVIATION record, bundle
  python3 -I -B "$HERE/r68a_prep.py" rows || return 1
  mkdir -p "$OUT/bundle/t"
  "$TIMEOUT_BIN" 600 python3 -I -B "$HERE/r68a_prep.py" texts "$M" "$OUT/bundle/t" "$OUT/texts_manifest.txt" | grep -v '^#' > "$OUT/texts.sha256" || return 1
  cmp -s "$OUT/texts.sha256" "$HERE/r68a_texts.sha256" || { echo "STOP: the natural texts differ from r68a_texts.sha256"; diff "$OUT/texts.sha256" "$HERE/r68a_texts.sha256"; return 1; }
  python3 -I -B "$HERE/r68a_prep.py" bundle > "$OUT/bundle.log" 2>&1 || { tail -20 "$OUT/bundle.log"; return 1; }; tail -1 "$OUT/bundle.log"; }
mkso() { # LEG CC OLEV ID ARM: the arm's text x the placements (16-byte steps)
  for z in $(echo "$LAYS" | tr ',' ' '); do
    { printf '__asm__(".text\\n.p2align 6\\n.skip %d,0x90\\n");\n' $z; cat "$OUT/c/$5/$4.c"; } > "$OUT/so/$1/$4.$5.$z.c"
    "$TIMEOUT_BIN" 600 "$2" -O"$3" -w -shared -fPIC -I "$OUT/c/$5" -o "$OUT/so/$1/$4.$5.$z.so" "$OUT/so/$1/$4.$5.$z.c" || { echo "build failed $1 $4 $5 $z"; return 1; }
  done; }
LDF=tests/memfn/timing/r68a_drops.tsv
EMIT="src lib cli shared memfn/src memfn/data memfn/include measure_store third_party Makefile"   # every source of an emitted byte
list_file() { # sets DROPLIST (the committed list at U_SHA, its U commit equal to U_SHA's in emitted bytes) or, for a dry run or a
  # smoke, says it is absent and lets the census judge alone; a leg run refuses (exit 2)
  unset DROPLIST
  if [ -e "$WU/$LDF" ]; then
    lu=$(sed -n '1s/.* U=\([0-9a-f]*\).*/\1/p' "$WU/$LDF")
    [ -n "$lu" ] && git -C "$M" cat-file -e "$lu^{commit}" 2>/dev/null || { echo "refused: $LDF names no U commit this repo has ('$lu'): make the list again (R-9)"; return 2; }
    git -C "$M" diff --quiet "$lu" "$U_SHA" -- $EMIT || { echo "refused: $LDF was made at U=${lu:0:12}, which differs from U_SHA ${U_SHA:0:12} in emitted bytes (git diff $lu $U_SHA -- $EMIT): make the list again (R-9)"; return 2; }
    export DROPLIST="$WU/$LDF"; echo "drop list: $LDF made at U=${lu:0:12} (emitted bytes equal to U_SHA's), $(grep -vc '^#' "$DROPLIST" | awk '{print $1-1}') rows"; return 0; fi
  if [ "${1:-}" = dry ] || [ -n "$SMK" ]; then
    echo "drop list: $LDF is NOT in the tree at U_SHA: a leg run refuses until it is committed (R-9: --drops-x86 on Linux, --drops-mac on the Mac, --drops-union); this ${SMK:+smoke}${SMK:-dry run} judges by its own census"; return 0; fi
  echo "refused: $LDF is not in the tree at U_SHA ($U_SHA): R-9, the judged set is ONE committed drop list; make it (--drops-x86, --drops-mac, --drops-union) and commit it"; return 2; }
census_step() { # LEG CC OLEV: the leg's census (with DROPLIST: against the committed list); sets crc and NAP; returns 0 to
  # go on (crc 0, or 3: the N FAILURE verdict is written after the manifest), 10 when it wrote the STOP verdict (exit 4: the
  # census disagrees with the list), 1 when the census broke. The leg and --selftest-leg both call it.
  python3 -I -B "$HERE/r68a_census.py" leg $1 $2 $3 > "$OUT/census-$1.log" 2>&1; crc=$?
  tail -1 "$OUT/census-$1.log" > "$OUT/census-$1.line"; cat "$OUT/census-$1.line"
  if [ $crc = 4 ]; then { cat "$OUT/census-$1.line"; echo "$P a leg $1 STOP its census disagrees with the committed drop list: make the list again (R-9; no timing)"; } > "$OUT/verdict.txt"; tail -n 1 "$OUT/verdict.txt"; return 10; fi
  [ $crc = 0 ] || [ $crc = 3 ] || { tail -5 "$OUT/census-$1.log"; return 1; }
  NAP=$(awk 'NR>1' "$OUT/apart-$1.tsv" | wc -l | tr -d ' '); return 0; }
timed_rows() { # LEG: the timed rows = the judged + the rows timed apart (R-9 1) + the fixed point and corpus rows -> timed-LEG.tsv
  awk -F'\t' 'FNR>1{print $1}' "$OUT/judged-$1.tsv" "$OUT/apart-$1.tsv" > "$OUT/timed-$1.ids"
  awk -F'\t' 'NR>1 && ($2=="FP"||$2=="CR"){print $1}' "$OUT/rows.tsv" >> "$OUT/timed-$1.ids"
  timed_list $1 "$OUT/timed-$1.ids"; }
write_legs() { # LEG TIMESFILE: legs.tsv, the reader's index of the leg dir (the apart file named)
  printf 'leg\trole\tcompiler\tunit\ttimes\tjudged\tcensus\tapart\n%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\n' $1 \
    "$(case $1 in x86-*-O2) echo decide ;; *) echo veto ;; esac)" ${1#*-} "$([ "$BOX" = x86 ] && echo cy || echo ns)" $2 judged-$1.tsv census-$1.line apart-$1.tsv > "$OUT/legs.tsv"; }
timed_list() { # LEG IDS-FILE: OUT/timed-LEG.tsv (id, arms, texts)
  awk -F'\t' -v ids="$2" -v rows="$OUT/rows.tsv" 'BEGIN{while((getline l<ids)>0)want[l]=1; while((getline l<rows)>0){split(l,f,"\t"); kind[f[1]]=f[2]}}
    ($1 in want){print $1 "\t" (kind[$1]=="CR" ? "H W" : "H W H2") "\t" $2}' "$OUT/texts.tsv" > "$OUT/timed-$1.tsv"; }
build_so() { # LEG CC OLEV
  mkdir -p "$OUT/so/$1"; export -f mkso; export OUT LAYS TIMEOUT_BIN
  awk -F'\t' '{n=split($2,a," "); for(i=1;i<=n;i++) print $1, a[i]}' "$OUT/timed-$1.tsv" | xargs -P "$J" -L1 bash -c 'mkso "$0" "$1" "$2" "$3" "$4"' $1 $2 $3 || return 1
  DRVF=; [ "$BOX" = x86 ] && DRVF="-DLM_PERF -ldl"
  "$TIMEOUT_BIN" 600 $2 -O2 -w $DRVF -o "$OUT/drv-$1" "$OUT/tools/drv.c"; }
secs() { python3 -c 'import time; print("%.3f" % time.time())'; }
write_manifest() { # LEG: THE ONE manifest writer (R-12). manifest.txt = the inputs every leg dir must share, byte for byte (the
  # reader compares it whole): no leg name, no leg count, no compiler, no time. leg.txt = this leg's own facts (read per leg,
  # never compared). manifest.line = the R68A TIMES line. Reads OUT/{texts_manifest.txt,judged-LEG.tsv,apart-LEG.tsv,c/}, DROPLIST.
  JS=$(python3 -I -B "$HERE/r68a_ana.py" judgedsha "$OUT/judged-$1.tsv") || return 1
  { echo "U_SHA $(git -C "$M" rev-parse "$U_SHA")"
    echo "RULE $RULE_SHA sha256 $RULE_H; POPULATION sha256 $POP_H, rows sha256 $ROWS_H; moved.tsv sha256 $MOVED_H"
    cat "$OUT/texts_manifest.txt"
    echo "GAP-FILL 1 (R-8, main, 2026-12-30, before any data; changes no mark): a text with under 4 judged M rows makes THE LEG VOID; the VOID line names the text and its row count; the leg's VOID re-run applies; a mark never drops a text silently"
    echo "GAP-FILL 2 (R-9, main, 2026-12-30, before any data; changes no mark): the judged set is ONE committed drop list, $LDF$( [ -n "${DROPLIST:-}" ] && echo " sha256 $(shasum -a 256 < "$DROPLIST" | cut -d' ' -f1), $(grep -vc '^#' "$DROPLIST" | awk '{print $1-1}') rows, made at U=$(sed -n '1s/.* U=\([0-9a-f]*\).*/\1/p' "$DROPLIST") (git diff --quiet to U_SHA over: $EMIT), pcrec-bench $(sed -n '1s/.* pcrec-bench=\([^ ]*\).*/\1/p' "$DROPLIST")" || echo " NOT COMMITTED (smoke only: the census judges alone)"): the union of every leg's census drops (4 x86, 2 Mac) and the bench drops; made with its tenth and thin-text STOPs before any timing; refill per stratum from it; each leg's census agrees with it"
    echo "GAP-FILL 2 apart (R-9 1, 2026-12-30): rows dropped only by other legs, whose code differs on a leg, are TIMED on that leg apart, printed apart and never judged; one over 1.05 on a text is a FINDING for main in the verdict (each leg's count: its leg.txt)"
    echo "judged rows sha256 $JS ($(awk 'NR>1' "$OUT/judged-$1.tsv" | wc -l | tr -d ' ') rows, the one definition: r68a_ana.py judgedsha)"
    (cd "$OUT/c" && find H W H2 -name '*.[ch]' | LC_ALL=C sort | xargs shasum -a 256); } > "$OUT/manifest.txt" || return 1
  grep -q '^DEVIATION log' "$OUT/manifest.txt" && grep -q '^  .*overlap' "$OUT/manifest.txt" && grep -q '^GAP-FILL 2 (R-9' "$OUT/manifest.txt" || { echo "STOP: the manifest holds no DEVIATION record, overlap check or GAP-FILLS"; return 1; }
  ! grep -q -e "$1" "$OUT/manifest.txt" || { echo "STOP: manifest.txt names the leg $1 (R-12: a leg's facts go to leg.txt)"; return 1; }
  na=$(awk 'NR>1' "$OUT/apart-$1.tsv" 2>/dev/null | wc -l | tr -d ' ')
  { echo "leg $1"; echo "compiler $(leg_cc $1) -O$(leg_o $1): $($(leg_cc $1) --version 2>/dev/null | head -1)"
    echo "not-before ${NB:-smoke}"; echo "box $BOX"
    echo "apart $na rows dropped only by other legs, timed here apart, never judged (apart-$1.tsv)"; } > "$OUT/leg.txt" || return 1
  echo "R68A TIMES leg=$1 not-before=${NB:-smoke} U=$(git -C "$M" rev-parse "$U_SHA") judged=$JS texts=$(grep -c '^[0-9a-f]\{64\}  ' "$OUT/manifest.txt") manifest-sha256=$(shasum -a 256 < "$OUT/manifest.txt" | cut -d' ' -f1)" | tee "$OUT/manifest.line"; }

# ---------------------------------------------------------------- the fake legs (--selftest-leg, --selftest-manifest; no timing)
fake_leg() { # DIR [LISTROW]: a fake leg dir (rows, texts, params, census verdicts all kept) and its list (LISTROW: one row); $pop
  export OUT=$1; mkdir -p "$OUT"
  awk -F'\t' '/^#/{next} !h{h=1; for(i=1;i<=NF;i++)c[$i]=i; print "id\tkind\tstratum\trank\tsites\tpattern_esc\tw_walk"; next}
    {print $(c["id"]) "\t" $(c["group"]) "\t" $(c["stratum"]) "\t" $(c["rank"]) "\t0\t" $(c["pattern_esc"]) "\t" $(c["w_walk"])}' "$pop" > "$OUT/rows.tsv"
  printf 'fp_g\tFP\t-\t0\t0\tfp\t-\nfp_n\tFP\t-\t0\t1\tfp\t-\ncr_1\tCR\t-\t0\t2\t..\t-\n' >> "$OUT/rows.tsv"
  awk -F'\t' 'NR>1{print $1 "\tt/prose t/log t/source t/records t/short ../" $1 "/none ../" $1 "/late ../" $1 "/dense ../" $1 "/freq.set ../" $1 "/near"}' "$OUT/rows.tsv" > "$OUT/texts.tsv"
  printf 'key\tvalue\nrounds\t3\nplacements\t0\n' > "$OUT/params.tsv"
  awk -F'\t' '/^#/{next} !h{h=1; print "id\tcensus\treason"; next}{print $1 "\tkept\t-"}' "$pop" > "$OUT/fake_census.tsv"
  { echo "# r68a drops (R-9): made by r68a_job.sh --drops-union U=0 pcrec-bench=none legs=x: fake"; printf 'id\tpattern_sha256\treason\tlegs\n'; [ -n "${2:-}" ] && printf '%s\n' "$2"; } > "$OUT/list.tsv"; }
fake_pe() { awk -F'\t' -v i=$1 '/^#/{next} !h{h=1; for(k=1;k<=NF;k++)c[$k]=k; next} $1==i{print $(c["pattern_esc"])}' "$pop"; }
fake_sha() { python3 -I -B -c 'import sys; sys.path.insert(0, sys.argv[1]); import u2time_lib as L, hashlib; print(hashlib.sha256(L.unesc(sys.argv[2])).hexdigest())' "$TOOLS" "$1"; }
fake_shared() { # DIR: the inputs a real night's legs share, one copy (texts manifest with its DEVIATION and overlap lines,
  # the natural and made texts' sha256 files, the timed C texts c/{H,W,H2})
  mkdir -p "$1/bundle" "$1/c/H" "$1/c/W" "$1/c/H2"
  printf 'texts (fake)\nDEVIATION log: fake, for the selftest\n  loopmend overlap: none\n' > "$1/texts_manifest.txt"
  printf 'aa  t/prose\n' > "$1/texts.sha256"; printf 'id\tsha\nx\taa\n' > "$1/bundle/texts_sha.tsv"
  for a in H W H2; do printf 'int x_%s;\n' $a > "$1/c/$a/m01.c"; printf '#define X 1\n' > "$1/c/$a/m01.h"; done; }

# ------------------------------------------------------------------------------------------------- --dry-run: measured estimate
dry_checks() {
  for c in $RULE_SHA $TOOLS_SHA $U_SHA; do git -C "$M" cat-file -e "$c^{commit}" 2>/dev/null || { echo "no commit $c in $M: git -C $M fetch origin first" >&2; return 1; }; done
  for t in clang objdump python3 make git; do command -v $t >/dev/null 2>&1 || { echo "no $t on this box" >&2; return 1; }; done
  if [ "$BOX" = x86 ]; then
    command -v taskset >/dev/null 2>&1 || { echo "no taskset" >&2; return 1; }
    gcc --version | head -1 | grep -q ' 15\.2' || { echo "gcc is not 15.2: $(gcc --version | head -1)" >&2; return 1; }
    clang --version | head -1 | grep -q 'version 21\.' || { echo "clang is not 21: $(clang --version | head -1)" >&2; return 1; }
  fi
  rule=$(git -C "$M" show "$RULE_SHA:docs/dev/lanes/r68time_rule.md") || return 1
  [ "$(printf '%s\n' "$rule" | shasum -a 256 | cut -d' ' -f1)" = $RULE_H ] || { echo "rule sha256 differs" >&2; return 1; }
  printf '%s\n' "$rule" | grep -q '^STATUS: FROZEN ' || { echo "the rule is not FROZEN" >&2; return 1; }
  [ "$(git -C "$M" show "$RULE_SHA:$E/r68a_pop.tsv" | shasum -a 256 | cut -d' ' -f1)" = $POP_H ] || { echo "population sha256 differs" >&2; return 1; }
  [ "$(git -C "$M" show "$RULE_SHA:$E/r68a_pop.tsv" | tail -n +2 | shasum -a 256 | cut -d' ' -f1)" = $ROWS_H ] || { echo "population rows sha256 differs" >&2; return 1; }
  [ "$(git -C "$M" show "$RULE_SHA:$E/census/moved.tsv" | shasum -a 256 | cut -d' ' -f1)" = $MOVED_H ] || { echo "moved.tsv sha256 differs" >&2; return 1; }
  [ "$(git -C "$M" rev-parse "$TOOLS_SHA:tests/memfn/timing/u2time_bundle.py" | cut -c1-12)" = 782e6176f1fd ] || { echo "u2time_bundle.py blob is not 782e6176f1fd" >&2; return 1; }
  git -C "$M" show "$U_SHA:memfn/src/options.def" | grep -q '^MF_OPT("skip-floor"' || { echo "U_SHA holds no skip-floor deny row" >&2; return 1; }
  for f in r68a_prep.py r68a_census.py r68a_ptime.py r68a_ana.py r68a_texts.sha256 r68a_job.sh; do git -C "$M" cat-file -e "$U_SHA:tests/memfn/timing/$f" 2>/dev/null || { echo "no tests/memfn/timing/$f at U_SHA" >&2; return 1; }; done
  d=$WTR/r68a-U; if [ -z "${R68A_UTREE:-}" ] && [ -e "$d" ] && [ "$(git -C "$d" rev-parse HEAD 2>/dev/null)" != "$(git -C "$M" rev-parse "$U_SHA")" ]; then echo "$d exists at another commit: scripts/wtprune it first" >&2; return 1; fi
  mkdir -p "${PCREC_TMPDIR}/scratch" && dd=$(mktemp -d "${PCREC_TMPDIR}/scratch/r68a-dry.XXXXXX") || return 1
  git -C "$M" archive "$U_SHA" tests/memfn/timing tests/lib/pcrec_tmproot.py scripts/tmpdir.sh | tar -x -C "$dd" || return 1   # the tree's layout: the selftests root their temp dirs by ../../lib/pcrec_tmproot
  for f in r68a_census.py r68a_ana.py; do
    TMPDIR=$dd "$TIMEOUT_BIN" 600 python3 -I -B "$dd/tests/memfn/timing/$f" --selftest > "$dd/$f.selftest" 2>&1 || { tail -5 "$dd/$f.selftest" >&2; return 1; }; done
  bash "${BASH_SOURCE[0]}" --selftest-notbefore > "$dd/notbefore.selftest" 2>&1 || { cat "$dd/notbefore.selftest" >&2; return 1; }
  R68A_REPO=$M bash "${BASH_SOURCE[0]}" --selftest-drops > "$dd/drops.selftest" 2>&1 || { cat "$dd/drops.selftest" >&2; return 1; }
  R68A_REPO=$M bash "${BASH_SOURCE[0]}" --selftest-leg > "$dd/leg.selftest" 2>&1 || { cat "$dd/leg.selftest" >&2; return 1; }
  R68A_REPO=$M bash "${BASH_SOURCE[0]}" --selftest-manifest > "$dd/manifest.selftest" 2>&1 || { cat "$dd/manifest.selftest" >&2; return 1; }
  bash "${BASH_SOURCE[0]}" --selftest-selfline > "$dd/selfline.selftest" 2>&1 || { cat "$dd/selfline.selftest" >&2; return 1; }
  echo "checks: commits, tools, rule FROZEN + sha256, population file + rows sha256, moved.tsv, the skip-floor row at U_SHA; $(tail -1 "$dd/r68a_census.py.selftest"); $(tail -1 "$dd/r68a_ana.py.selftest"); $(tail -1 "$dd/notbefore.selftest"); $(tail -1 "$dd/drops.selftest"); $(tail -1 "$dd/leg.selftest"); $(tail -1 "$dd/manifest.selftest")"
  bash -n "${BASH_SOURCE[0]}"; }
dry_prepare() { # the cached dry dir: one build of U and of its trace, the sample's bundle (the first row of each stratum)
  DRYD=${R68A_DRYD:-${PCREC_TMPDIR}/scratch/r68a/dry-$BOX-${U_SHA:0:9}}; OUT=$DRYD; export TMPDIR=$OUT/tmp; mkdir -p "$TMPDIR"
  utree || return 1
  list_file dry || return 1
  if [ ! -e "$DRYD/prep.secs" ]; then
    inputs || return 1
    t0=$(secs); mk "$DRYD/bU" || return 1; t1=$(secs); mk "$DRYD/tU" "-O2 -g -DPCREC_CAND_TRACE" || return 1
    envs "$DRYD/bU" "$DRYD/bU" "$DRYD/tU"
    t2=$(secs); R68A_SMOKE_ROWS=1 texts_bundle > "$DRYD/bundle.out" || { cat "$DRYD/bundle.out"; return 1; }; t3=$(secs)
    t4=$(secs)
    awk -v a=$t0 -v b=$t1 -v c=$t2 -v d=$t3 -v e=$t4 'BEGIN{printf "%.1f %.1f %.1f\n", b-a, d-c, e-d}' > "$DRYD/prep.secs"
  fi
  envs "$DRYD/bU" "$DRYD/bU" "$DRYD/tU"; read BUILD_S BUNDLE_S DROPS_S < "$DRYD/prep.secs"; }
dry_leg() { # LEG: the measured estimate
  lg=$1; cc=$(leg_cc $lg); ol=$(leg_o $lg)
  [ -n "$cc" ] || { echo "unknown leg $lg" >&2; return 1; }
  case $lg in $BOX-*) ;; *) echo "LEG $lg: not this box's (the $BOX box): its estimate is measured by its own --leg $lg --dry-run there"; return 0 ;; esac
  command -v $cc >/dev/null 2>&1 || { echo "no $cc for $lg" >&2; return 1; }
  t0=$(secs); python3 -I -B "$HERE/r68a_census.py" leg $lg $cc $ol > "$OUT/census-$lg.log" 2>&1; t1=$(secs)
  awk -F'\t' 'NR>1 && $7=="y"{print $1}' "$OUT/census-$lg.tsv" > "$OUT/sample-$lg.ids"
  awk -F'\t' 'NR>1 && ($2=="FP"||$2=="CR"){print $1}' "$OUT/rows.tsv" >> "$OUT/sample-$lg.ids"
  nkept=$(awk -F'\t' 'NR>1' "$OUT/census-$lg.tsv" | wc -l | tr -d ' ')   # the census rows of the sample (the full census: 96)
  timed_list $lg "$OUT/sample-$lg.ids"
  LAYS=0 build_so $lg $cc $ol > "$OUT/so-$lg.log" 2>&1 || { tail -3 "$OUT/so-$lg.log"; return 1; }
  t2=$(secs); R68A_PLACEMENTS=1 python3 -I -B "$HERE/r68a_ptime.py" "$OUT/sample-$lg.out" "$OUT/so/$lg" "$OUT/bundle" "$OUT/timed-$lg.tsv" "$OUT/drv-$lg" "$CPU" 3 > "$OUT/sample-$lg.log" 2>&1 || { tail -3 "$OUT/sample-$lg.log"; return 1; }; t3=$(secs)
  np=$(grep -o 'programs [0-9]*' "$OUT/sample-$lg.log" | tail -1 | cut -d' ' -f2)   # ptime's count: processes over the 3 rounds
  # the full leg: (48 M + 24 N + 2 fixed point) x 3 arms + 6 corpus patterns x 2 arms = 234 programs x 4 placements x 35 rounds
  awk -v np=$np -v ts=$(awk -v a=$t2 -v b=$t3 'BEGIN{print b-a}') -v cs=$(awk -v a=$t0 -v b=$t1 'BEGIN{print b-a}') -v km=$nkept \
      -v bs=$BUILD_S -v us=$BUNDLE_S -v ds=$DROPS_S -v lg=$lg -v nl=4 -v r=35 'BEGIN{
    tp=ts/np; prog=234; timing=prog*nl*r*tp; census=(km>0? cs*96/km : cs); bundle=us*104/9; so=prog*nl*0.05
    over=3*bs+bundle+ds+census+so; wall=timing+over
    printf "LEG %s: T_PROG %.3f s a program (measured: %d sample processes in %.1f s on this box), timing %d processes = %.0f min, + builds/bundle/census/placements %.0f min = WALL %.0f min%s; if it runs VOID once more, %.0f min\n",
      lg, tp, np, ts, prog*nl*r, timing/60, over/60, wall/60, (wall>4200? "  ** OVER 70 MIN **":""), (wall+timing)/60
    printf "%d\n", wall+timing > "/dev/stderr" }' 2> "$OUT/est-$lg.secs"; }

if [ -z "$MODE" ] && { [ -n "$LEG" ] || [ -n "$DRY" ]; }; then   # a leg run or a dry run: the fixed not-before (R-6)
  [ "${R68A_SMOKE:-}" = 1 ] || nb_check || exit 2
  if [ "${R68A_NB_ONLY:-}" = 1 ]; then echo "boxqueue: not-before $NB"; exit 0; fi
fi
if [ -n "$DRY" ] && [ "$MODE" = "" ]; then
  dry_checks || exit 1
  legs=${LEG:-$BOXLEGS}
  echo "the sample (measured here): the first judged row of each M stratum and of each N stratum, the fixed point x2, one corpus pattern; 1 placement, 3 rounds"
  dry_prepare || exit 1
  echo "measured once a box (cached in $DRYD): one pcrec build $BUILD_S s, the sample's bundle $BUNDLE_S s"
  cap=0; est=0
  for lg in $legs; do dry_leg $lg || exit 1; [ -s "$DRYD/est-$lg.secs" ] && { s=$(cat "$DRYD/est-$lg.secs"); est=$((est + s / 2)); [ $s -gt $cap ] && cap=$s; }; done
  [ -z "$LEG" ] && for lg in $ALL_LEGS; do case " $legs " in *" $lg "*) ;; *) dry_leg $lg ;; esac; done
  echo "boxqueue: not-before $NB"
  echo "boxqueue: cap $((cap + 1800))"; echo "boxqueue: patience none"; echo "boxqueue: est $est"; echo "boxqueue: idle-ok"
  echo "boxqueue: expect verdict=1 lines=^VERDICT "
  exit 0
fi
case "$MODE" in
  --ready) l=$(cut -d. -f1 /proc/loadavg 2>/dev/null || echo 0); if [ "$l" -ge 2 ]; then echo "box not quiet: load $l"; exit 75; fi
    if [ ! -x "$M/scripts/loadshame" ] || "$M/scripts/loadshame" --present >/dev/null 2>&1; then exit 0; fi; echo "box not quiet (loadshame --present names a loader)"; exit 75 ;;
  read)
    if [ -n "$DRY" ]; then echo "reader: reads the leg dirs named (each with legs.tsv, manifest.txt, texts_manifest.txt); seconds"
      echo "boxqueue: cap 1800"; echo "boxqueue: patience none"; echo "boxqueue: est 60"; echo "boxqueue: expect verdict=1 lines=^VERDICT a FACT "; exit 0; fi
    [ -n "$DIRS" ] || { echo "usage: $0 --read DIR..." >&2; exit 2; }
    OUT=${R68A_OUT:-${PCREC_TMPDIR}/scratch/r68a/read-${U_SHA:0:9}}; mkdir -p "$OUT" || exit 1
    HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
    for d in $DIRS; do [ -e "$d/legs.tsv" ] && continue   # R-14 JOB-3: a leg that ended before timing carries its own reason
      if [ -s "$d/verdict.txt" ]; then echo "VERDICT a FACT STOP $d ended before timing: $(grep -v '^#' "$d/verdict.txt" | tail -n 1)"
      else echo "VERDICT a FACT STOP $d is not a leg dir (no legs.tsv, no verdict.txt)"; fi; exit 0; done
    { for d in $DIRS; do echo "== $d"; cat "$d/manifest.line" 2>/dev/null; tail -1 "$d/verdict.txt" 2>/dev/null; done
      "$TIMEOUT_BIN" 1800 python3 -I -B "$HERE/r68a_ana.py" verdict $DIRS --out "$OUT" $SMK; } > "$OUT/verdict.txt" || exit 1
    cat "$OUT/verdict.txt"; exit 0 ;;
  --drops-x86|--drops-mac)   # R-9: ONE box's census drops, COMPILE ONLY (no timing); x86: + the bench drops, 2 processes
    want=${MODE#--drops-}; [ "$want" = "$BOX" ] || { echo "refused: $MODE runs on the $want box (this is the $BOX box)"; exit 2; }
    [ "$BOX" = x86 ] && J=2   # main's ruling: at most 2 processes (make -j2, 2 compile workers)
    OUT=${R68A_OUT:-${PCREC_TMPDIR}/scratch/r68a/drops-$BOX-${U_SHA:0:9}}; export TMPDIR=$OUT/tmp; mkdir -p "$TMPDIR" || exit 1
    case "$BDOUT" in /*) ;; *) BDOUT=$PWD/$BDOUT ;; esac
    [ -e "$BDOUT" ] && { echo "refused: $BDOUT exists: give a new OUT.tsv"; exit 1; }
    step() { echo "== r68a drops-$BOX step $1 $(date +%H:%M:%S)"; }
    T0=$(secs); step inputs; inputs || exit 1
    step worktree; utree || exit 1
    step "build (-j$J)"; mk "$OUT/bU" || exit 1; mk "$OUT/tU" "-O2 -g -DPCREC_CAND_TRACE" || exit 1; T1=$(secs)
    envs "$OUT/bU" "$OUT/bU" "$OUT/tU"; export J
    step texts+bundle; texts_bundle || exit 1; T2=$(secs)
    for lg in $BOXLEGS; do
      step "census $lg (compile only, $J workers)"; t=$(secs)
      python3 -I -B "$HERE/r68a_census.py" leg $lg $(leg_cc $lg) $(leg_o $lg) > "$OUT/census-$lg.log" 2>&1; rc=$?
      [ $rc = 0 ] || [ $rc = 3 ] || { tail -5 "$OUT/census-$lg.log"; exit 1; }
      nc=$(awk -F'\t' 'NR>1 && $2=="M" && ($5=="kept" || $8 ~ /machine code equal|did not build/)' "$OUT/census-$lg.tsv" | wc -l | tr -d ' ')
      echo "$(tail -1 "$OUT/census-$lg.log")"; awk -v a=$t -v b=$(secs) -v n=$nc -v l=$lg 'BEGIN{printf "# census %s: %d rows compiled H+W (%d compiles), %.1f s\n", l, n, 2*n, b-a}'
    done; T3=$(secs)
    step "box drops$([ "$BOX" = x86 ] && echo ' + bench (pcrec-bench read only)')"
    U_SHA=$(git -C "$M" rev-parse "$U_SHA") "$TIMEOUT_BIN" 3600 python3 -I -B "$HERE/r68a_census.py" boxdrops $BOX "$BDOUT" $BOXLEGS || exit 1; T4=$(secs)
    awk -v a=$T0 -v b=$T1 -v c=$T2 -v d=$T3 -v e=$T4 'BEGIN{printf "R68ADROPS%s builds %.0f s, bundle %.0f s, censuses %.0f s, box drops %.0f s: %.1f min\n", "-'$BOX'", b-a, c-b, d-c, e-d, (e-a)/60}'
    echo "next: r68a_job.sh --drops-union X86.tsv MAC.tsv OUT.tsv (the kit), then commit OUT.tsv as $LDF"; exit 0 ;;
  --drops-union)   # R-9: the ONE committed list from the two boxes' files, or STOP before any timing
    OUT=${R68A_OUT:-${PCREC_TMPDIR}/scratch/r68a/drops-union-${U_SHA:0:9}}; export TMPDIR=$OUT/tmp; mkdir -p "$TMPDIR" || exit 1
    HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
    [ -e "$BDOUT" ] && { echo "refused: $BDOUT exists: give a new OUT.tsv"; exit 1; }
    inputs || exit 1
    POP="$OUT/in/r68a_pop.tsv" python3 -I -B "$HERE/r68a_census.py" union "$UX" "$UM" "$BDOUT"; exit $? ;;
  --selftest-leg)   # the FAKE leg: the leg's census_step, timed_rows, write_legs and the ana's legverdict/verdict, driven by a
    # synthetic census, a synthetic drop list and synthetic cells (r68a_ana.py fakecells); no pcrec build, no compiler, no timing
    HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd); ok=1; P=VERDICT; SMK=
    mkdir -p "${PCREC_TMPDIR}/scratch" && sl=$(mktemp -d "${PCREC_TMPDIR}/scratch/r68a-sleg.XXXXXX") || exit 1
    OUT=$sl/in; inputs > /dev/null || exit 1; export POP=$sl/in/in/r68a_pop.tsv TOOLS=$sl/in/tools
    lg=x86-gcc-O2; pop=$POP
    tst() { if [ "$1" = 0 ]; then echo "selftest ok  $2"; else echo "selftest BAD $2${3:+: $3}"; ok=0; fi; }
    A=$(awk -F'\t' '/^#/{next} ++n==2{print $1}' "$pop"); B=$(awk -F'\t' '/^#/{next} ++n==3{print $1}' "$pop")   # two M rows of rank 1 and 2
    run() { R68A_FAKE_CENSUS=$OUT/fake_census.tsv DROPLIST=$OUT/list.tsv census_step $lg - - > "$OUT/step.out"; echo $?; }
    # 1. the census agrees: proceeds
    fake_leg $sl/agree; r=$(run); tst $([ "$r" = 0 ] && [ ! -e "$OUT/verdict.txt" ] && grep -q "leg=$lg M=48 N=24 .*apart=0 failures=0 floors-ok" "$OUT/census-$lg.line"; echo $?) "the census agrees with the list: the leg proceeds (census_step 0; M 48, N 24, apart 0)" "$(cat "$OUT/step.out")"
    # 2. kept by the leg, listed as dropped for this leg: STOP 4
    fake_leg $sl/keptlisted "$(printf '%s\t%s\tH and W machine code equal in the leg (%s)\t%s' $A $(fake_sha "$(fake_pe $A)") $lg $lg)"; r=$(run)
    tst $([ "$r" = 10 ] && grep -q "^VERDICT a leg $lg STOP its census disagrees with the committed drop list" "$OUT/verdict.txt" && grep -q "$A (census kept: -; list drops it on $lg)" "$OUT/census-$lg.line"; echo $?) "a row the leg keeps but the list drops for this leg: STOP (census exit 4, the STOP verdict, no timing)" "$(cat "$OUT/step.out")"
    # 3. dropped by the leg, missing from the list: STOP 4
    fake_leg $sl/droppedunlisted; sed -i.b "s/^$A	kept	-$/$A	drop	H and W machine code equal in the leg/" "$OUT/fake_census.tsv"; r=$(run)
    tst $([ "$r" = 10 ] && grep -q "$A (census drop: H and W machine code equal in the leg; list keeps it)" "$OUT/census-$lg.line"; echo $?) "a row the leg drops but the list does not: STOP (census exit 4)" "$(cat "$OUT/step.out")"
    # 4. dropped only by OTHER legs: timed apart, never judged; a FINDING at 1.06, none at 1.04; the FACT unchanged
    for h in base 1.06 1.04; do
      fake_leg $sl/apart$h "$(printf '%s\t%s\tH and W machine code equal in the leg (x86-clang-O2)\tx86-clang-O2' $B $(fake_sha "$(fake_pe $B)"))"; r=$(run)
      [ "$r" = 0 ] || { tst 1 "the apart leg ($h) proceeds" "$(cat "$OUT/step.out")"; continue; }
      timed_rows $lg; write_legs $lg times-$lg.out
      python3 -I -B "$HERE/r68a_ana.py" fakecells "$OUT" $lg "$OUT/timed-$lg.tsv" $([ $h != base ] && echo "$B:prose:$h") || ok=0
      python3 -I -B "$HERE/r68a_ana.py" legverdict "$OUT" $lg > "$OUT/legverdict.txt"; python3 -I -B "$HERE/r68a_ana.py" verdict "$OUT" > "$OUT/verdict.out"
    done
    D=$sl/apartbase; H6=$sl/apart1.06; H4=$sl/apart1.04
    tst $(! grep -q "^$B	" "$D/judged-$lg.tsv" && grep -q "^$B	.*	x86-clang-O2$" "$D/apart-$lg.tsv" && grep -q "^$B	" "$D/timed-$lg.tsv" && ! grep -q '^id	' "$D/timed-$lg.tsv"; echo $?) "a row dropped only by another leg: not in the judged set, in apart-$lg.tsv, in the timed rows (and no header row timed)"
    tst $(grep -q "(timed apart, not judged: dropped by x86-clang-O2) $B: " "$D/report.txt"; echo $?) "the report prints it apart"
    f6=$(grep -c "^VERDICT a FINDING $lg row $B W/H on prose 1.06[0-9]* over 1.05 (timed apart: dropped by x86-clang-O2" "$H6/verdict.out"); f6l=$(grep -c "^VERDICT a FINDING $lg row $B W/H on prose" "$H6/legverdict.txt")
    tst $([ "$f6" = 1 ] && [ "$f6l" = 1 ]; echo $?) "at W/H 1.06 a FINDING names the leg, the row and the text (in the reader's verdict and the leg's)" "$(grep FINDING "$H6/verdict.out")"
    tst $([ -s "$H4/verdict.out" ] && [ -s "$H4/legverdict.txt" ] && [ -s "$D/verdict.out" ] && ! grep -q FINDING "$H4/verdict.out" "$H4/legverdict.txt" "$D/verdict.out"; echo $?) "at 1.04 (and with no plant) no FINDING"
    tst $([ "$(tail -1 "$H6/verdict.out")" = "$(tail -1 "$D/verdict.out")" ] && [ "$(tail -1 "$H4/verdict.out")" = "$(tail -1 "$D/verdict.out")" ] && [ "$(grep -v '^#\|FINDING' "$H6/legverdict.txt" | tail -1)" = "$(grep -v '^#' "$D/legverdict.txt" | tail -1)" ] && grep -q "^VERDICT a leg $lg PASS$" "$D/legverdict.txt"; echo $?) "the FACT and the leg's verdict are the same with and without the FINDING ($(tail -1 "$D/verdict.out" | cut -c1-40)..; leg PASS)"
    [ $ok = 1 ] && { echo "r68a_job selftest-leg PASS"; exit 0; }; echo "r68a_job selftest-leg FAIL"; exit 1 ;;
  --selftest-selfline)   # FIX-1 (r429): the U exemption (self_line) ACCEPTS a tree whose only change from U_SHA is the job's
    # one U_SHA= line naming U_SHA, and REFUSES every other diff; on a throwaway repo, never the real one
    ok=1; tst() { if [ "$1" = 0 ]; then echo "selftest ok  $2"; else echo "selftest BAD $2${3:+: $3}"; ok=0; fi; }
    mkdir -p "${PCREC_TMPDIR}/scratch" && sr=$(mktemp -d "${PCREC_TMPDIR}/scratch/r68a-sself.XXXXXX") || exit 1
    g() { git -C "$sr" -c user.name=selftest -c user.email=selftest@localhost "$@" > /dev/null; }
    J=tests/memfn/timing/r68a_job.sh; g init -q; mkdir -p "$sr/tests/memfn/timing" "$sr/src"
    printf 'set -u\nU_SHA=0000000000000000000000000000000000000000    # the pin\nRULE=1\n' > "$sr/$J"; echo a > "$sr/src/a.c"
    g add -A; g commit -q -m U; u=$(git -C "$sr" rev-parse HEAD)
    mk_at() { # NAME EDIT..: a commit on U, its job's U_SHA line naming U, plus the edits; prints its sha
      local n=$1; shift; g checkout -q --detach "$u"; perl -pi -e "s/^U_SHA=[0-9a-f]*/U_SHA=$u/" "$sr/$J"; for e in "$@"; do eval "$e"; done
      g add -A; g commit -q -m "$n"; git -C "$sr" rev-parse HEAD; }
    at=$(mk_at self); oth=$(mk_at srcmoved 'echo b > "$sr/src/a.c"'); two=$(mk_at twolines 'perl -pi -e "s/^RULE=1/RULE=2/" "$sr/$J"')
    wrong=$(mk_at wrongname 'perl -pi -e "s/^U_SHA=[0-9a-f]*/U_SHA=1111111111111111111111111111111111111111/" "$sr/$J"')
    nonew=$(mk_at newfile 'echo x > "$sr/tests/memfn/timing/r68a_drops.tsv"')
    semi=$(mk_at semi 'perl -pi -e "s/^(U_SHA=[0-9a-f]+).*/\\1 ; EMIT=\"\" ; echo x/" "$sr/$J"')
    subst=$(mk_at subst 'perl -pi -e "s/^(U_SHA=[0-9a-f]+).*/\\1 \\\$(true)/" "$sr/$J"')
    cmt=$(mk_at comment 'perl -pi -e "s/^(U_SHA=[0-9a-f]+).*/\\1    # another comment/" "$sr/$J"')
    g checkout -q --detach "$u"; perl -pi -e 's/^(U_SHA=[0-9a-f]+).*/$1 ; EMIT=""/' "$sr/$J"; g add -A; g commit -q -m badbase; ub=$(git -C "$sr" rev-parse HEAD)
    g checkout -q --detach "$ub"; perl -pi -e "s/^U_SHA=.*/U_SHA=$ub    # the pin/" "$sr/$J"; g add -A; g commit -q -m frombad; fb=$(git -C "$sr" rev-parse HEAD)
    M0=$M; M=$sr
    self_line "$u" "$at"; tst $? "a tree whose only change from U_SHA is the job's U_SHA line naming U_SHA is accepted"
    self_line "$u" "$u"; [ $? != 0 ]; tst $? "U_SHA itself is not a self-line tree (the exact match is utree's own first test)"
    self_line "$u" "$cmt"; tst $? "accepted: the line naming U_SHA with only a comment after it"
    self_line "$ub" "$fb"; [ $? != 0 ]; tst $? "refused: U_SHA's own line is not a whole U_SHA= line (FIX-3, the - side: \`U_SHA=<sha> ; EMIT=\"\"\`)"
    for c in "oth:another file moved" "two:a second job line moved" "wrong:the line names another commit" "nonew:a file added beside it" \
        "semi:the line names U_SHA, then runs more (FIX-3: \`U_SHA=<sha> ; EMIT=\"\" ; echo x\`)" "subst:the line names U_SHA, then a command substitution (FIX-3: \`U_SHA=<sha> \$(true)\`)"; do
      v=${c%%:*}; self_line "$u" "${!v}"; [ $? != 0 ]; tst $? "refused: ${c#*:}"; done
    self_line "$u" 0123456789abcdef0123456789abcdef01234567; [ $? != 0 ]; tst $? "refused: a commit the repo lacks"
    M=$M0
    [ $ok = 1 ] && { echo "r68a_job selftest-selfline PASS"; exit 0; }; echo "r68a_job selftest-selfline FAIL"; exit 1 ;;
  --selftest-manifest)   # R-12: the REAL writer (write_manifest, write_legs) over the six legs, then the REAL reader (--read):
    # LAND on agreeing legs, STOP on a real input difference; R-14 JOB-3 (a leg that ended before timing: its own reason) and
    # R-12's U check. The fake legs' cells come from r68a_ana.py fakecells (no build, no compiler run, no timing).
    me=${BASH_SOURCE[0]}; HERE=$(cd "$(dirname "$me")" && pwd); ok=1; P=VERDICT; SMK=
    mkdir -p "${PCREC_TMPDIR}/scratch" && sl=$(mktemp -d "${PCREC_TMPDIR}/scratch/r68a-smf.XXXXXX") || exit 1
    OUT=$sl/in; inputs > /dev/null || exit 1; export POP=$sl/in/in/r68a_pop.tsv TOOLS=$sl/in/tools; pop=$POP
    tst() { if [ "$1" = 0 ]; then echo "selftest ok  $2"; else echo "selftest BAD $2${3:+: $3}"; ok=0; fi; }
    night() { # SET [HOT LEG]: the six legs through the real writer into SET/LEG
      for lg in $ALL_LEGS; do
        fake_leg $sl/$1/$lg; fake_shared "$OUT"
        R68A_FAKE_CENSUS=$OUT/fake_census.tsv DROPLIST=$OUT/list.tsv census_step $lg - - > "$OUT/step.out" || return 1
        DROPLIST=$OUT/list.tsv NB=2000-01-01T01:00 write_manifest $lg > /dev/null || return 1
        timed_rows $lg; write_legs $lg times-$lg.out
        python3 -I -B "$HERE/r68a_ana.py" fakecells "$OUT" $lg "$OUT/timed-$lg.tsv" $([ "${3:-}" = $lg ] && echo "$2") || return 1
      done; }
    rd() { R68A_OUT=$sl/read-$1 bash "$me" --read $(for lg in $ALL_LEGS; do printf '%s ' $sl/$1/$lg; done) 2>&1 | tail -n 1; }
    night agree || { echo "r68a_job selftest-manifest FAIL (the fake night did not build)"; exit 1; }
    same=$(for lg in $ALL_LEGS; do shasum -a 256 < $sl/agree/$lg/manifest.txt; done | LC_ALL=C sort -u | wc -l | tr -d ' ')
    legs=$(for lg in $ALL_LEGS; do head -1 $sl/agree/$lg/leg.txt; done | LC_ALL=C sort -u | wc -l | tr -d ' ')
    tst $([ "$same" = 1 ] && [ "$legs" = 6 ]; echo $?) "the real writer: six legs' manifest.txt byte-equal, six different leg.txt (got $same / $legs)"
    v=$(rd agree); tst $([ "$v" = "VERDICT a FACT LAND" ]; echo $?) "agreeing legs through the real writer: the reader LANDs" "$v"
    night fail 'r68a_000:prose:1.30' x86-clang-O2; v=$(rd fail); tst $(case "$v" in "VERDICT a FACT STOP "*) echo 0 ;; *) echo 1 ;; esac) "the same night with one deciding leg's cell planted over its mark: the reader STOPs on the marks" "$v"
    night differ; printf 'int x_H_moved;\n' > $sl/differ/mac-clang-O2/c/H/m01.c
    OUT=$sl/differ/mac-clang-O2 DROPLIST=$sl/differ/mac-clang-O2/list.tsv NB=2000-01-01T01:00 write_manifest mac-clang-O2 > /dev/null
    v=$(rd differ); tst $(case "$v" in "VERDICT a FACT STOP the legs differ: the commit and the timed texts (manifest.txt) differ"*) echo 0 ;; *) echo 1 ;; esac) "one leg timed a different text (a real input difference): the reader STOPs, the legs differ" "$v"
    night early; mv "$sl/early/mac-gcc-O2/legs.tsv" "$sl/early/mac-gcc-O2/legs.tsv.gone"; printf 'R68A TIMES leg=mac-gcc-O2\nVERDICT a leg mac-gcc-O2 VOID RED: pattern .. on prose: 2 different answers\n' > "$sl/early/mac-gcc-O2/verdict.txt"
    v=$(rd early); tst $([ "$v" = "VERDICT a FACT STOP $sl/early/mac-gcc-O2 ended before timing: VERDICT a leg mac-gcc-O2 VOID RED: pattern .. on prose: 2 different answers" ]; echo $?) "JOB-3: a leg dir with verdict.txt and no legs.tsv: the STOP carries that leg's own reason (VOID RED)" "$v"
    mkdir -p "$sl/Uold"; echo 0123456789abcdef0123456789abcdef01234567 > "$sl/Uold/.r68a_sha"
    o=$(R68A_UTREE=$sl/Uold utree 2>&1); tst $(printf '%s' "$o" | grep -q "^STOP: $sl/Uold is at 0123456789abcdef0123456789abcdef01234567, not at U_SHA $(git -C "$M" rev-parse "$U_SHA")"; echo $?) "R-12: a U tree at another commit is refused, naming both commits" "$o"
    [ $ok = 1 ] && { echo "r68a_job selftest-manifest PASS"; exit 0; }; echo "r68a_job selftest-manifest FAIL"; exit 1 ;;
  --selftest-drops)   # R-9: a leg run without the committed list refuses, and with a list made at other emitted bytes
    me=${BASH_SOURCE[0]}; ok=1; mkdir -p "${PCREC_TMPDIR}/scratch" && sd=$(mktemp -d "${PCREC_TMPDIR}/scratch/r68a-sdrops.XXXXXX") || exit 1
    mkdir -p "$sd/U/tests/memfn/timing"; git -C "$M" rev-parse "$U_SHA" > "$sd/U/.r68a_sha"; l1=$(echo $BOXLEGS | cut -d' ' -f1)
    leg1() { o=$(R68A_UTREE=$sd/U R68A_OUT=$sd/run$1 bash "$me" --leg $l1 --not-before 2000-01-01T01:00 2>&1; echo "rc=$?"); }
    tst() { if [ "$1" = 0 ]; then echo "selftest ok  $2"; else echo "selftest BAD $2: $(printf '%s' "$o" | tail -3 | tr '\n' '|')"; ok=0; fi; }
    leg1 1; printf '%s\n' "$o" | grep -q "^refused: $LDF is not in the tree" && [ "${o##*rc=}" = 2 ] && [ ! -e "$sd/run1/bU" ]; tst $? "a leg run without $LDF refuses (exit 2), before any build"
    WU=$sd/U SMK= ; o=$(list_file dry); printf '%s\n' "$o" | grep -q 'NOT in the tree at U_SHA: a leg run refuses'; tst $? "a dry run without it says so and estimates"
    hd() { printf '# r68a drops (R-9): made by r68a_job.sh --drops-union U=%s pcrec-bench=none legs=x: 0 rows.\nid\tpattern_sha256\treason\tlegs\n' "$1" > "$sd/U/$LDF"; }
    git -C "$M" diff --quiet $RULE_SHA "$U_SHA" -- $EMIT; [ $? = 1 ]; tst $? "the control: RULE_SHA ${RULE_SHA:0:9} and U_SHA differ in emitted bytes"
    hd $RULE_SHA; leg1 2; printf '%s\n' "$o" | grep -q "^refused: $LDF was made at U=${RULE_SHA:0:12}, which differs from U_SHA" && [ "${o##*rc=}" = 2 ] && [ ! -e "$sd/run2/bU" ]; tst $? "a list made at other emitted bytes: the leg refuses (exit 2), before any build"
    hd 0123456789abcdef0123456789abcdef01234567; leg1 3; printf '%s\n' "$o" | grep -q "^refused: $LDF names no U commit this repo has" && [ "${o##*rc=}" = 2 ]; tst $? "a list naming a commit the repo lacks: the leg refuses"
    hd $(git -C "$M" rev-parse "$U_SHA"); list_file > "$sd/lf.out"; rc=$?; o=$(cat "$sd/lf.out"); [ $rc = 0 ] && [ "${DROPLIST:-}" = "$sd/U/$LDF" ]; tst $? "a list made at U_SHA's emitted bytes is read (never a live checkout)"
    [ $ok = 1 ] && { echo "r68a_job selftest-drops PASS"; exit 0; }; echo "r68a_job selftest-drops FAIL"; exit 1 ;;
  --smoke)
    HERE0=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd); base=${R68A_OUT:-${PCREC_TMPDIR}/scratch/r68a/smoke-${U_SHA:0:9}}; ds=
    for lg in $BOXLEGS; do R68A_SMOKE=1 R68A_OUT=$base/$lg bash "$HERE0/r68a_job.sh" --leg $lg || exit 1; ds="$ds $base/$lg"; done
    R68A_SMOKE=1 R68A_OUT=$base/read bash "$HERE0/r68a_job.sh" --read $ds; exit $? ;;
esac
[ -n "$LEG" ] || { echo "usage: $0 --leg NAME [--dry-run] | --dry-run | --read DIR... | --ready | --smoke" >&2; exit 2; }
case " $ALL_LEGS " in *" $LEG "*) ;; *) echo "unknown leg $LEG (one of: $ALL_LEGS)" >&2; exit 2 ;; esac
case $LEG in $BOX-*) ;; *) echo "$LEG is not this box's (the $BOX box)" >&2; exit 2 ;; esac

# ----------------------------------------------------------------------------------------------------------- one leg's job
OUT=${R68A_OUT:-${PCREC_TMPDIR}/scratch/r68a/run-$LEG-${U_SHA:0:9}}; export TMPDIR=$OUT/tmp
[ -e "$OUT/verdict.txt" ] && { echo "STOP: $OUT/verdict.txt is there already: give a new R68A_OUT"; exit 1; }
mkdir -p "$OUT" "$TMPDIR" || exit 1
step() { echo "== r68a $LEG step $1 $(date +%H:%M:%S)"; }
step inputs; inputs || exit 1
step worktree; utree || exit 1
list_file || exit 2
step build; mk "$OUT/bU" || exit 1; mk "$OUT/bU2" || exit 1; mk "$OUT/tU" "-O2 -g -DPCREC_CAND_TRACE" || exit 1
envs "$OUT/bU" "$OUT/bU2" "$OUT/tU"
step texts+bundle; texts_bundle || exit 1
printf 'key\tvalue\nrounds\t%s\nplacements\t%s\n' $ROUNDS $LAYS > "$OUT/params.tsv"
cc=$(leg_cc $LEG); ol=$(leg_o $LEG); unit=$([ "$BOX" = x86 ] && echo cy || echo ns); role=$(case $LEG in x86-*-O2) echo decide ;; *) echo veto ;; esac)
step census
P=VERDICT; [ -n "$SMK" ] && P="SMOKE VERDICT"
census_step $LEG $cc $ol; r=$?; [ $r = 10 ] && exit 0; [ $r = 0 ] || exit 1
step manifest   # R-8's form + R-4/R-5's DEVIATION record and overlap check + R-8's GAP-FILLS and judged sha256: before any data
write_manifest $LEG || exit 1
grep '^  ' "$OUT/texts_manifest.txt" | grep -v 'overlap: none' | sed 's/^/NOTE overlap check: /'
if [ $crc = 3 ]; then r=$(grep -m1 '^FAILURE' "$OUT/census-$LEG.log" | cut -d' ' -f2)
  { cat "$OUT/manifest.line"; grep '^FAILURE' "$OUT/census-$LEG.log"; echo "$P a leg $LEG VOID census $r (an N row whose texts differ: to main)"; } > "$OUT/verdict.txt"; tail -n 1 "$OUT/verdict.txt"; exit 0; fi
timed_rows $LEG
step placements; build_so $LEG $cc $ol || exit 1; python3 -I -B "$HERE/r68a_prep.py" sizes $LEG || exit 1
export R68A_PLACEMENTS=$(nlays)
step answers
R68A_PLACEMENTS=1 python3 -I -B "$HERE/r68a_ptime.py" "$OUT/answers-$LEG.out" "$OUT/so/$LEG" "$OUT/bundle" "$OUT/timed-$LEG.tsv" "$OUT/drv-$LEG" "$CPU" 1 > "$OUT/answers-$LEG.log" 2>&1 || { tail -3 "$OUT/answers-$LEG.log"; exit 1; }
python3 -I -B "$HERE/r68a_ana.py" answers "$OUT/rows.tsv" "$OUT/answers-$LEG.out" > "$OUT/answers-$LEG.red" 2>&1; rc=$?; tail -1 "$OUT/answers-$LEG.red"
if [ $rc != 0 ]; then { cat "$OUT/manifest.line"; grep '^RED' "$OUT/answers-$LEG.red" | head -20; echo "$P a leg $LEG VOID RED: $(grep -m1 '^RED' "$OUT/answers-$LEG.red" | cut -c5-)"; } > "$OUT/verdict.txt"; tail -n 1 "$OUT/verdict.txt"; exit 0; fi
for run in 1 2; do
  tf=times-$LEG.out; [ $run = 2 ] && tf=times-$LEG.run2.out
  step "timing run $run"
  python3 -I -B "$HERE/r68a_ptime.py" x "$OUT/so/$LEG" "$OUT/bundle" "$OUT/timed-$LEG.tsv" "$OUT/drv-$LEG" "$CPU" $ROUNDS --check || exit 1
  python3 -I -B "$HERE/r68a_ptime.py" "$OUT/$tf" "$OUT/so/$LEG" "$OUT/bundle" "$OUT/timed-$LEG.tsv" "$OUT/drv-$LEG" "$CPU" $ROUNDS > "$OUT/ptime-$run.log" 2>&1; tail -1 "$OUT/ptime-$run.log"
  write_legs $LEG $tf
  s=$(python3 -I -B "$HERE/r68a_ana.py" leg "$OUT" $LEG $SMK); echo "$s" | tee -a "$OUT/legstatus.txt"
  case "$s" in *" VOID "*|*" UNREAD null"*|*"without their"*|*multiplexing*|*"not parsed"*) [ $run = 1 ] && [ -z "$SMK" ] && { echo "leg $LEG runs ONCE more, whole (the rule's VOID re-run); the first file is not pooled"; continue; } ;; esac
  break
done
step verdict
{ cat "$OUT/manifest.line"; cat "$OUT/census-$LEG.line" "$OUT/legstatus.txt"
  python3 -I -B "$HERE/r68a_ana.py" legverdict "$OUT" $LEG $SMK; } > "$OUT/verdict.txt" || exit 1
grep -v '^#' "$OUT/verdict.txt" | tail -n 1   # the leg's own verdict, the job's last line
