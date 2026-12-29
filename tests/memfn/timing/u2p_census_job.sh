#!/usr/bin/env bash
# 300-kit-u2pcensus: R-64 U2''s MACHINE-CODE CENSUS on the Linux x86 box (docs/design/memfn/walk_vector.md rev 4.1 §0.4,
# the unit's done-when): OLD (the walk inline, --memfn=no-walk-vector) against NEW (the walk macro, the default), and the
# FUNC control (NEW plus §0.5 (b) with no level), at gcc 15.2 and clang 21, -O2 and -O3, over u2time's 606 population
# rows plus every pcrec-bench pattern on the box; plus the token proof, and U2NOW (U2's own kit, the walk FUNCTION,
# built at this commit's base) as the re-taken U2 reading (ruling `census-exclusion-vacuous`, lane r64u2p). Owner kit
# (lane r64u2p). NOT a timing job: no quiet gate, no idle-ok, no pinned core.
# EXPECTED WALL ~25 min (est 1500 s; cap 5400 s). Scale: the Mac run of the same script (606 rows, 2 compilers x 2
#   levels, OLD+NEW+FUNC+U2NOW objects, -j6) took the time in docs/dev/lanes/r64u2p_evidence/census_mac/verdict.txt's
#   log; x86 adds 412 bench rows (1,018 rows) at -j16, and three pcrec builds (~3 min each at -j16).
# BUILD STEPS (in its own worktrees, detached; removed by nobody: scripts/wtprune takes them):
#   1. $M/worktrees/u2pcensus-job at $SHA: make -s -j16 all                    (build/pcrec, the U2' compiler, gcc 15.2)
#   2. $M/worktrees/u2pcensus-u2now at $BASE, with U2's kit source applied (git diff $U2A $U2B -- memfn/src, --3way):
#      make -s -j16 all                                                       (U2NOW's compiler)
#   3. U2's x86 census reading: git show lane/memfn-r64u2:docs/dev/lanes/u2time_evidence/x86/census.tsv.gz
#   4. u2p_census.py gcc clang, -O2 -O3, --floor 617                          -> $OUT/census/{verdict.txt,census.tsv,..}
# OUTPUT: $PCREC_TMPDIR/scratch/u2pcensus/run-<sha9>/ (default /var/tmp/pcrec-pcrec): census/verdict.txt (the
#   verdict lines, then `CENSUS COMPLETE PASS|NOT-PASS cells 4 at <sha>`), census/census.tsv, rows.tsv, tokens.tsv, job
#   logs. The job's last line is verdict.txt's last line. NOT-PASS still ends 0 (a verdict, not a failure; a STOP or VOID
#   line goes back to main with its rows); a broken step ends 1.
# U2'S x86 OLD TEXTS (§0.4's literal exclusion): read from $U2OLD (the u2time x86 job's bundle o/, at e280d2219) when it
#   is still on the box; else an empty directory, and every row is "no-u2-text" (excluded; the literal verdict line then
#   says VACUOUS and VERDICT-U2NOW is the reading, as on the Mac, where every OLD text had moved anyway).
# U2PC_REPO overrides the repository root for the dry run on another box (default the Linux dev box's
# /home/pcrec/projects/pcrec).
set -u
SHA=de44e34dc   # the U2' code commit (lane/memfn-r64u2p): its src and this census; a later src commit re-pins it
BASE=1c85db268  # its base (origin/main 3a139fb2d + rev 4/4.1 docs): U2's kit is applied here for U2NOW
U2A=794c3c778; U2B=2ec23723d   # U2's code on lane/memfn-r64u2 (d0382ee93 + r411's fixes), memfn/src only
M=${U2PC_REPO:-/home/pcrec/projects/pcrec}
: "${PCREC_TMPDIR:=/var/tmp/pcrec-$(id -un)}"; export PCREC_TMPDIR
OUT=$PCREC_TMPDIR/scratch/u2pcensus/run-${SHA:0:9}; export TMPDIR=$OUT/tmp
U2OLD=${U2OLD:-$PCREC_TMPDIR/scratch/u2time/run-e280d2219/bundle/o}
WT=$M/worktrees/u2pcensus-job; WU=$M/worktrees/u2pcensus-u2now; TD=tests/memfn/timing
EST=1500 CAP=5400
case "${1:-}" in
  --dry-run)
    for c in "$SHA" "$BASE" "$U2A" "$U2B"; do
      git -C "$M" cat-file -e "$c^{commit}" 2>/dev/null || { echo "no commit $c in $M: git -C $M fetch origin lane/memfn-r64u2p lane/memfn-r64u2 first" >&2; exit 1; }
    done
    git -C "$M" cat-file -e "lane/memfn-r64u2:docs/dev/lanes/u2time_evidence/x86/census.tsv.gz" 2>/dev/null ||
      { echo "no U2 x86 census on lane/memfn-r64u2 in $M" >&2; exit 1; }
    for t in gcc clang objdump python3 make; do command -v $t >/dev/null 2>&1 || { echo "no $t on this box" >&2; exit 1; }; done
    if [ "$(uname -s)" = Linux ]; then
      gcc --version | head -1 | grep -q ' 15\.2' || { echo "gcc is not 15.2: $(gcc --version | head -1)" >&2; exit 1; }
      clang --version | head -1 | grep -q ' 21\.' || { echo "clang is not 21: $(clang --version | head -1)" >&2; exit 1; }
    fi
    [ -e "$OUT/census/verdict.txt" ] && { echo "$OUT/census/verdict.txt is there already" >&2; exit 1; }
    for w in "$WT:$SHA" "$WU:$BASE"; do
      p=${w%%:*}; c=${w##*:}
      if [ -e "$p" ] && [ "$(git -C "$p" rev-parse HEAD 2>/dev/null)" != "$(git -C "$M" rev-parse "$c")" ]; then
        echo "$p exists at another commit: scripts/wtprune it first" >&2; exit 1; fi
    done
    d=$(mktemp -d "${PCREC_TMPDIR}/scratch/u2pcensus-dry.XXXXXX" 2>/dev/null) || { mkdir -p "$PCREC_TMPDIR/scratch" && d=$(mktemp -d "$PCREC_TMPDIR/scratch/u2pcensus-dry.XXXXXX"); } || exit 1
    for f in u2time_lib.py u2time_pop.tsv u2p_census.py; do git -C "$M" show "$SHA:$TD/$f" > "$d/$f" || { echo "no $TD/$f at $SHA" >&2; exit 1; }; done
    python3 -I -B -m py_compile "$d/u2p_census.py" || exit 1
    git -C "$M" diff "$U2A" "$U2B" -- memfn/src > "$d/u2kit.diff" && [ -s "$d/u2kit.diff" ] || { echo "U2's kit diff is empty" >&2; exit 1; }
    n=$(($(wc -l < "$d/u2time_pop.tsv") - 1))
    bench=$(ls "$(dirname "$M")"/pcrec-bench/bench/*/patterns/*.rx 2>/dev/null | wc -l | tr -d ' ')
    old=$(ls "$U2OLD" 2>/dev/null | grep -c '\.c$')
    echo "would make worktrees $WT at $SHA and $WU at $BASE (+ U2's kit, $(grep -c '^diff --git' "$d/u2kit.diff") files), build both, then in $OUT:"
    echo "  census: $n population rows + $bench pcrec-bench patterns; gcc clang at -O2 -O3; floor 617; U2 OLD texts: $old"
    echo "boxqueue: cap $CAP"; echo "boxqueue: patience none"; echo "boxqueue: est $EST"
    echo "boxqueue: expect verdicts=8 log=census/verdict.txt lines=^VERDICT(-U2NOW)? (PASS|VOID|STOP) at "
    exit 0 ;;
  --ready) exit 0 ;;
esac
mkdir -p "$OUT" "$TMPDIR" || exit 1
step() { echo "== u2pcensus step $1 $(date +%H:%M:%S)"; }
step worktrees
[ -e "$WT" ] || git -C "$M" worktree add --detach "$WT" "$SHA" || exit 1
[ "$(git -C "$WT" rev-parse HEAD)" = "$(git -C "$M" rev-parse "$SHA")" ] || { echo "$WT is not at $SHA"; exit 1; }
if [ ! -e "$WU" ]; then
  git -C "$M" worktree add --detach "$WU" "$BASE" || exit 1
  git -C "$M" diff "$U2A" "$U2B" -- memfn/src > "$OUT/u2kit.diff" || exit 1
  git -C "$WU" apply --3way "$OUT/u2kit.diff" || { echo "U2's kit does not apply at $BASE"; exit 1; }
fi
step build;  make -s -C "$WT" -j16 all > "$OUT/build.log" 2>&1 || { tail -20 "$OUT/build.log"; exit 1; }
step u2now;  make -s -C "$WU" -j16 all > "$OUT/u2now.log" 2>&1 || { tail -20 "$OUT/u2now.log"; exit 1; }
"$WU/build/pcrec" -p rx --no-captures -o - --pattern '\d{8}' | grep -q 'rx_mf1_wv(' || { echo "U2NOW writes no walk function"; exit 1; }
step u2read; git -C "$M" show lane/memfn-r64u2:docs/dev/lanes/u2time_evidence/x86/census.tsv.gz > "$OUT/u2_x86_census.tsv.gz" || exit 1
[ -d "$U2OLD" ] || { U2OLD=$OUT/u2old-none; mkdir -p "$U2OLD"; }
step census
python3 -I -B "$WT/$TD/u2p_census.py" --pcrec "$WT/build/pcrec" --u2-bin "$WU/build/pcrec" --out "$OUT/census" \
    --u2-census "$OUT/u2_x86_census.tsv.gz" --u2-old "$U2OLD" --floor 617 --cc gcc --cc clang --sha "$SHA" --jobs 16 \
    > "$OUT/census.log" 2>&1
rc=$?
[ -s "$OUT/census/verdict.txt" ] || { tail -20 "$OUT/census.log"; exit 1; }
[ "$rc" -le 1 ] || { tail -20 "$OUT/census.log"; exit 1; }
tail -n 1 "$OUT/census/verdict.txt"   # the outcome, the job's last line
