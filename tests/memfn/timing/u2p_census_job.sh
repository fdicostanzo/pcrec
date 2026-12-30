#!/usr/bin/env bash
# 300-kit-u2pcensus: R-64 U2''s MACHINE-CODE CENSUS on the Linux x86 box (docs/design/memfn/walk_vector.md rev 4.1 §0.4,
# the unit's done-when): OLD (the walk inline, --memfn=no-walk-vector) against NEW (the walk macro, the default), and the
# FUNC control (NEW plus §0.5 (b) with no level), at gcc 15.2 and clang 21, -O2 and -O3, over u2time's 606 population
# rows plus every pcrec-bench pattern on the box; plus the token proof, and U2NOW (U2's own kit, the walk FUNCTION,
# built at this commit's base) as the re-taken U2 reading (ruling `census-exclusion-vacuous`, lane r64u2p). Owner kit
# (lane r64u2p). NOT a timing job (ruling R-1): no quiet gate, no idle-ok, no pinned core; any time but 20:00-01:00.
# POOL: J = min(8, nproc) for the builds and the census (owner 11-23 parallelism review, R-1). ITS CONTROL: step 4a runs
#   the census twice over the first 40 population rows (no bench), at --jobs 1 and --jobs J, and requires rows.tsv,
#   tokens.tsv, census.tsv and verdict.txt byte-identical (a red ends the job 1 before the full census).
# EXPECTED WALL ~40 min (est 2400 s; cap 5400 s). Scale: the Mac run (606 rows, 2 compilers x 2 levels, OLD+NEW+FUNC+
#   U2NOW objects, -j6, M-series) took 15 min; x86 adds the bench rows (~1,000 rows in all) at -j8, two pcrec builds
#   (~3 min each) and the 40-row control (~2 min).
# BUILD STEPS (in its own worktrees, detached; removed by nobody: scripts/wtprune takes them):
#   1. $M/worktrees/u2pcensus-job at $TOOL: make -s -j$J all                    (build/pcrec, the U2' compiler, gcc 15.2)
#   2. $M/worktrees/u2pcensus-u2now at $BASE, with U2's kit source applied (git diff $U2A $U2B -- memfn/src, --3way):
#      make -s -j$J all                                                       (U2NOW's compiler)
#   3. U2's x86 census reading: git show lane/memfn-r64u2:docs/dev/lanes/u2time_evidence/x86/census.tsv.gz
#   4a. the pool control (above)                                              -> $OUT/ctl/{j1,jN}/
#   4. u2p_census.py gcc clang, -O2 -O3, --floor 617                          -> $OUT/census/{verdict.txt,census.tsv,..}
# OUTPUT: ${PCREC_TMPDIR}/scratch/u2pcensus/run-<sha9>/ (default /var/tmp/pcrec-pcrec): census/verdict.txt (the
#   VERDICT lines, U2NOW deciding (R-2), each with its INFO-LITERAL and INFO-DRIFT lines, then `CENSUS COMPLETE
#   PASS|NOT-PASS cells 4 at <sha>`), census/census.tsv, rows.tsv, tokens.tsv, job
#   logs. The job's log gets verdict.txt's VERDICT, INFO-DRIFT, TOKENS and CENSUS COMPLETE lines (the
#   expect counts the 4 VERDICT lines there), the last line the outcome. NOT-PASS still ends 0 (a verdict, not a failure; a STOP or VOID
#   line goes back to main with its rows); a broken step ends 1.
# U2'S x86 OLD TEXTS (§0.4's literal exclusion): read from $U2OLD (the u2time x86 job's bundle o/, at e280d2219) when it
#   is still on the box; else an empty directory, and every row is "no-u2-text" (excluded; the literal verdict line then
#   says VACUOUS and VERDICT-U2NOW is the reading, as on the Mac, where every OLD text had moved anyway).
# AFTER r415 (lane r64u2pfix): TOOL stays 7b3dc0f6b, the tool this job RAN (PASS, 4 cells, R-5). The tool's F10/F11
#   fixes (one-arm-refused a STOP, the floor checked against the population's own walk rows and its source named by the
#   now-required --floor-source, U2NOW's deny under OLD's basename) are at later commits whose memfn/src differs from
#   SHA's by comments only, so the dry run's src check refuses them as TOOL. A re-run bumps SHA and TOOL together, adds
#   `--floor-source "..."` to both calls, and gives the 40-row control the floor of its own walk rows (else VOID).
# U2PC_REPO overrides the repository root for the dry run on another box (default the Linux dev box's
# /home/pcrec/projects/pcrec).
set -u
SHA=de44e34dc   # the U2' code commit (lane/memfn-r64u2p): the sha the verdict lines name; a later src commit re-pins it
TOOL=7b3dc0f6b  # the commit the job builds and runs: SHA's src byte for byte (the dry run checks) + the final census tool
BASE=1c85db268  # its base (origin/main 3a139fb2d + rev 4/4.1 docs): U2's kit is applied here for U2NOW
U2A=794c3c778; U2B=2ec23723d   # U2's code on lane/memfn-r64u2 (d0382ee93 + r411's fixes), memfn/src only
M=${U2PC_REPO:-/home/pcrec/projects/pcrec}
: "${PCREC_TMPDIR:=/var/tmp/pcrec-$(id -un)}"; export PCREC_TMPDIR
OUT=${PCREC_TMPDIR}/scratch/u2pcensus/run-${SHA:0:9}; export TMPDIR=$OUT/tmp
U2OLD=${U2OLD:-${PCREC_TMPDIR}/scratch/u2time/run-e280d2219/bundle/o}
WT=$M/worktrees/u2pcensus-job; WU=$M/worktrees/u2pcensus-u2now; TD=tests/memfn/timing
EST=2400 CAP=5400
J=$(nproc 2>/dev/null || sysctl -n hw.ncpu); [ "$J" -gt 8 ] && J=8
case "${1:-}" in
  --dry-run)
    for c in "$SHA" "$TOOL" "$BASE" "$U2A" "$U2B"; do
      git -C "$M" cat-file -e "$c^{commit}" 2>/dev/null || { echo "no commit $c in $M: git -C $M fetch origin lane/memfn-r64u2p lane/memfn-r64u2 first" >&2; exit 1; }
    done
    git -C "$M" cat-file -e "lane/memfn-r64u2:docs/dev/lanes/u2time_evidence/x86/census.tsv.gz" 2>/dev/null ||
      { echo "no U2 x86 census on lane/memfn-r64u2 in $M" >&2; exit 1; }
    git -C "$M" diff --quiet "$SHA" "$TOOL" -- src cli lib memfn/src shared Makefile ||
      { echo "$TOOL's compiler source is not $SHA's" >&2; exit 1; }
    for t in gcc clang objdump python3 make; do command -v $t >/dev/null 2>&1 || { echo "no $t on this box" >&2; exit 1; }; done
    if [ "$(uname -s)" = Linux ]; then
      gcc --version | head -1 | grep -q ' 15\.2' || { echo "gcc is not 15.2: $(gcc --version | head -1)" >&2; exit 1; }
      clang --version | head -1 | grep -q ' 21\.' || { echo "clang is not 21: $(clang --version | head -1)" >&2; exit 1; }
    fi
    [ -e "$OUT/census/verdict.txt" ] && { echo "$OUT/census/verdict.txt is there already" >&2; exit 1; }
    for w in "$WT:$TOOL" "$WU:$BASE"; do
      p=${w%%:*}; c=${w##*:}
      if [ -e "$p" ] && [ "$(git -C "$p" rev-parse HEAD 2>/dev/null)" != "$(git -C "$M" rev-parse "$c")" ]; then
        echo "$p exists at another commit: scripts/wtprune it first" >&2; exit 1; fi
    done
    d=$(mktemp -d "${PCREC_TMPDIR}/scratch/u2pcensus-dry.XXXXXX" 2>/dev/null) || { mkdir -p "${PCREC_TMPDIR}/scratch" && d=$(mktemp -d "${PCREC_TMPDIR}/scratch/u2pcensus-dry.XXXXXX"); } || exit 1
    for f in u2time_lib.py u2time_pop.tsv u2p_census.py; do git -C "$M" show "$TOOL:$TD/$f" > "$d/$f" || { echo "no $TD/$f at $TOOL" >&2; exit 1; }; done
    python3 -I -B -m py_compile "$d/u2p_census.py" || exit 1
    git -C "$M" diff "$U2A" "$U2B" -- memfn/src > "$d/u2kit.diff" && [ -s "$d/u2kit.diff" ] || { echo "U2's kit diff is empty" >&2; exit 1; }
    n=$(($(wc -l < "$d/u2time_pop.tsv") - 1))
    bench=$(ls "$(dirname "$M")"/pcrec-bench/bench/*/patterns/*.rx 2>/dev/null | wc -l | tr -d ' ')
    old=$(ls "$U2OLD" 2>/dev/null | grep -c '\.c$')
    echo "would make worktrees $WT at $TOOL (= $SHA's src) and $WU at $BASE (+ U2's kit, $(grep -c '^diff --git' "$d/u2kit.diff") files), build both, then in $OUT:"
    echo "  pool control: 40 rows at --jobs 1 and --jobs $J, outputs byte-identical"
    echo "  census: $n population rows + $bench pcrec-bench patterns; gcc clang at -O2 -O3; floor 617; --jobs $J; U2 OLD texts: $old"
    echo "boxqueue: cap $CAP"; echo "boxqueue: patience none"; echo "boxqueue: est $EST"
    echo "boxqueue: expect verdicts=4 lines=^VERDICT (PASS|VOID|STOP) at "
    exit 0 ;;
  --ready) exit 0 ;;
esac
mkdir -p "$OUT/ctl" "$TMPDIR" || exit 1
step() { echo "== u2pcensus step $1 $(date +%H:%M:%S)"; }
step worktrees
[ -e "$WT" ] || git -C "$M" worktree add --detach "$WT" "$TOOL" || exit 1
[ "$(git -C "$WT" rev-parse HEAD)" = "$(git -C "$M" rev-parse "$TOOL")" ] || { echo "$WT is not at $TOOL"; exit 1; }
if [ ! -e "$WU" ]; then
  git -C "$M" worktree add --detach "$WU" "$BASE" || exit 1
  git -C "$M" diff "$U2A" "$U2B" -- memfn/src > "$OUT/u2kit.diff" || exit 1
  git -C "$WU" apply --3way "$OUT/u2kit.diff" || { echo "U2's kit does not apply at $BASE"; exit 1; }
fi
step build;  make -s -C "$WT" -j$J all > "$OUT/build.log" 2>&1 || { tail -20 "$OUT/build.log"; exit 1; }
step u2now;  make -s -C "$WU" -j$J all > "$OUT/u2now.log" 2>&1 || { tail -20 "$OUT/u2now.log"; exit 1; }
"$WU/build/pcrec" -p rx --no-captures -o - --pattern '\d{8}' | grep -q 'rx_mf1_wv(' || { echo "U2NOW writes no walk function"; exit 1; }
step u2read; git -C "$M" show lane/memfn-r64u2:docs/dev/lanes/u2time_evidence/x86/census.tsv.gz > "$OUT/u2_x86_census.tsv.gz" || exit 1
[ -d "$U2OLD" ] || { U2OLD=$OUT/u2old-none; mkdir -p "$U2OLD"; }
step control
head -n 41 "$WT/$TD/u2time_pop.tsv" > "$OUT/ctl_pop.tsv" || exit 1
for jj in 1 "$J"; do
  python3 -I -B "$WT/$TD/u2p_census.py" --pcrec "$WT/build/pcrec" --u2-bin "$WU/build/pcrec" --out "$OUT/ctl/j$jj" \
      --pop "$OUT/ctl_pop.tsv" --no-bench --u2-census "$OUT/u2_x86_census.tsv.gz" --u2-old "$U2OLD" --floor 1 \
      --cc gcc --cc clang --sha "$SHA" --jobs "$jj" > "$OUT/ctl/j$jj.log" 2>&1
  [ -s "$OUT/ctl/j$jj/verdict.txt" ] || { tail -20 "$OUT/ctl/j$jj.log"; exit 1; }
done
for f in rows.tsv tokens.tsv census.tsv verdict.txt; do
  cmp -s "$OUT/ctl/j1/$f" "$OUT/ctl/j$J/$f" || { echo "POOL CONTROL RED: $f differs between --jobs 1 and --jobs $J"; exit 1; }
done
echo "pool control: 40 rows, --jobs 1 == --jobs $J on rows, tokens, census, verdict"
step census
python3 -I -B "$WT/$TD/u2p_census.py" --pcrec "$WT/build/pcrec" --u2-bin "$WU/build/pcrec" --out "$OUT/census" \
    --u2-census "$OUT/u2_x86_census.tsv.gz" --u2-old "$U2OLD" --floor 617 --cc gcc --cc clang --sha "$SHA" --jobs "$J" \
    > "$OUT/census.log" 2>&1
rc=$?
[ -s "$OUT/census/verdict.txt" ] || { tail -20 "$OUT/census.log"; exit 1; }
[ "$rc" -le 1 ] || { tail -20 "$OUT/census.log"; exit 1; }
grep -E '^(VERDICT|INFO-DRIFT|TOKENS|CENSUS COMPLETE) ' "$OUT/census/verdict.txt"   # into job.log; the last line is the outcome
