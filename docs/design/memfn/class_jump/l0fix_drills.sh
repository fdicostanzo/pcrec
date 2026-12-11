#!/bin/bash
# l0fix_drills.sh -- the DRILLS for the L0 job fixes (lane cjl0fix, r217 L0JOB-1..8; rulings R-1): each shows the
# defect BEFORE the fix (the c5f7a1bdf copy of the file, `git show`) and its absence AFTER. Output: l0fix_drills_run.txt.
# usage: bash l0fix_drills.sh WORKTREE SCRATCH [fast]   ("fast": the quick drills only; the default also runs the two
#   full-job drills, each a rehearsal's compile phase under Rosetta, ~4 min). Plumbing only; nothing is timed.
#   Mac: clang -arch x86_64; the worktree needs build/pcrec (`make CC=gcc-16`).
set -u
WT=$1; S=$2; MODE=${3:-full}; BASE=c5f7a1bdf
D=$WT/docs/design/memfn/class_jump; C=$WT/docs/design/memfn/classscan; O=$D/out; mkdir -p "$S/drill" "$S/tmp"; export TMPDIR=$S/tmp
export PCREC_TMPDIR=$S/pt; mkdir -p "$PCREC_TMPDIR"
old() { git -C "$WT" show "$BASE:docs/design/memfn/$1" > "$S/drill/old_$(basename "$1")"; }
old class_jump/decide.py; old class_jump/linux_job.sh; old classscan/oracle_gen.py
B=(rev2_g16_1.txt rev2_g16_2.txt rev2h64_g16_1.txt rev2h64_g16_2.txt)
args() { local d=$1; for f in "${B[@]}"; do echo "$d/$f"; done; }

echo "== DRILL 1 FLOOR [L0JOB-5]: the Mac batch (class_jump/out/rev2*), --w 16"
for v in before after; do
    if [ $v = before ]; then P=$S/drill/old_decide.py; else P=$D/decide.py; fi
    python3 -I "$P" --counts "$D/count_run.txt" --w 16 $(args "$O") > "$S/drill/floor_$v.txt"; rc=$?
    echo "-- $v (rc $rc): $(head -1 "$S/drill/floor_$v.txt")"
    echo "   rows flagged ABOVE FLOOR: $(grep -c 'ABOVE FLOOR' "$S/drill/floor_$v.txt"); LOSS marks $(grep -o '[0-9.]*\*' "$S/drill/floor_$v.txt" | wc -l | tr -d ' '), WIN marks $(grep -o '[0-9.]*+' "$S/drill/floor_$v.txt" | wc -l | tr -d ' ')"
done
echo "-- before: the flagged rows (max round spread above the 0.176 FLOOR it applied):"; grep 'ABOVE FLOOR' "$S/drill/floor_before.txt" | sed 's/^/   /'
echo "-- after: rows flagged: $(grep -c 'ABOVE FLOOR' "$S/drill/floor_after.txt") (every spread is <= FLOOR by construction)"
echo "-- verdict flips (the summary lines, before '<' -> after '>'):"
diff <(grep '^  d[0-9]* .*exactk\|^K_MIN\|4c wins' "$S/drill/floor_before.txt") <(grep '^  d[0-9]* .*exactk\|^K_MIN\|4c wins' "$S/drill/floor_after.txt") | sed 's/^/   /' | cut -c1-200

echo; echo "== DRILL 2 no cut-over [L0JOB-6]: d1000 b4 solid x10 (c_s W <= c_b)"
mkdir -p "$S/drill/sc"
for r in 1 2; do awk '{ if ($3=="d1000" && $4=="b4" && $5=="solid") { $6=$6*10 } print }' "$O/rev2_g16_$r.txt" > "$S/drill/sc/rev2_g16_$r.txt"; done
SC=("$S/drill/sc/rev2_g16_1.txt" "$S/drill/sc/rev2_g16_2.txt" "$O/rev2h64_g16_1.txt" "$O/rev2h64_g16_2.txt")
echo "-- before:"; python3 -I "$S/drill/old_decide.py" --counts "$D/count_run.txt" --w 16 "${SC[@]}" 2>&1 | tail -3 | sed 's/^/   /'; echo "   rc ${PIPESTATUS[0]}"
echo "-- after:"; python3 -I "$D/decide.py" --counts "$D/count_run.txt" --w 16 "${SC[@]}" > "$S/drill/nocut.txt" 2>&1; echo "   rc $?"
grep -n 'no cut-over\|K_derived none\|^## HEAD\|^## COMPOSE\|^## F-V\|^decide: DONE' "$S/drill/nocut.txt" | cut -c1-170 | sed 's/^/   /'

echo; echo "== DRILL 3 counts that do not parse [L0JOB-4]: an empty --counts file"
: > "$S/drill/empty.txt"
echo "-- before:"; python3 -I "$S/drill/old_decide.py" --counts "$S/drill/empty.txt" --w 16 $(args "$O") | tail -2 | sed 's/^/   /'; echo "   rc ${PIPESTATUS[0]}"
echo "-- after:"; python3 -I "$D/decide.py" --counts "$S/drill/empty.txt" --w 16 $(args "$O") | tail -1 | cut -c1-200 | sed 's/^/   /'; echo "   rc ${PIPESTATUS[0]}"

echo; echo "== DRILL 4 provenance [L0JOB-7]: CLASSJUMP_REV is not the tree's HEAD"
echo "-- HEAD $(git -C "$WT" rev-parse HEAD)"
CLASSJUMP_TREE=$WT CLASSJUMP_REHEARSE=1 CLASSJUMP_REV=deadbeef bash "$D/linux_job.sh" 2>&1 | tail -3 | sed 's/^/   /'; echo "   rc ${PIPESTATUS[0]}"

echo; echo "== DRILL 5 the brace group [L0JOB-1]: before (the critic's repro), and the subshell"
( set -u; fail() { echo "job: DONE rc=1"; exit 1; }; { for m in a b; do false || exit 1; done; } >"$S/drill/o1" 2>&1 || fail count; echo after ); echo "   before: rc $? (no DONE line above)"
( set -u; fail() { echo "job: DONE rc=1"; exit 1; }; ( for m in a b; do false || exit 1; done ) >"$S/drill/o1" 2>&1 || fail count; echo after ); echo "   after: rc $? (the DONE line above)"

[ "$MODE" = fast ] && { echo; echo "drills: fast part done"; exit 0; }
export CLASSJUMP_TREE=$WT CLASSJUMP_REHEARSE=1
echo; echo "== DRILL 6 forced count failure [L0JOB-1]: a CC wrapper makes count.c's binary exit 3; the whole job, rehearsal"
cat > "$S/drill/ccfail.sh" <<'CC'
#!/bin/bash
# real clang for everything but count.c, whose output becomes `int main(){return 3;}`
case " $* " in *"/count.c "*) o=; while [ $# -gt 0 ]; do [ "$1" = -o ] && o=$2; shift; done
    echo 'int main(void){return 3;}' | clang -arch x86_64 -x c - -o "$o"; exit $?;; esac
exec clang -arch x86_64 "$@"
CC
chmod +x "$S/drill/ccfail.sh"
CLASSJUMP_CC="$S/drill/ccfail.sh" bash "$D/linux_job.sh" > "$S/drill/count_fail.log" 2>&1; echo "   rc $?"; tail -3 "$S/drill/count_fail.log" | sed 's/^/   /'

echo; echo "== DRILL 7 artcheck at K 128 [L0JOB-2]: a built d128 arm against the new and the OLD generator's cases"
R=$PCREC_TMPDIR/scratch/classjump/rehearse/r/x86; K=$R/k_a_d128
python3 -I "$C/oracle_gen.py" "$S/drill/new.bin" 1 > /dev/null; python3 -I "$S/drill/old_oracle_gen.py" "$S/drill/old.bin" 1 > /dev/null
echo "-- new generator: $("$K" "$S/drill/new.bin" 0 128)"
echo "-- old generator: $("$K" "$S/drill/old.bin" 0 128)   <- the vacuous pass"
echo "-- classscan/artcheck_all.sh on that arm with the old cases FAILS it:"
mkdir -p "$S/drill/aa/x86"; cp "$K" "$S/drill/aa/x86/"; bash "$C/artcheck_all.sh" "$S/drill/aa" x86 "$S/drill/old.bin" | sed 's/^/   /'
echo "-- the whole job with the OLD generator (a python3 shim): the 0-case arms FAIL, DONE rc=1"
mkdir -p "$S/drill/shim"; cat > "$S/drill/shim/python3" <<SH
#!/bin/bash
case "\$*" in *oracle_gen.py*) shift; shift; exec $(command -v python3) -I "$S/drill/old_oracle_gen.py" "\$@";; esac
exec $(command -v python3) "\$@"
SH
chmod +x "$S/drill/shim/python3"
PATH=$S/drill/shim:$PATH CLASSJUMP_CC="clang -arch x86_64" bash "$D/linux_job.sh" > "$S/drill/zero_case.log" 2>&1; echo "   rc $?"; tail -2 "$S/drill/zero_case.log" | sed 's/^/   /'
echo "   artcheck_lin.txt VACUOUS lines: $(grep -c VACUOUS "$PCREC_TMPDIR/scratch/classjump/rehearse/artcheck_lin.txt")"
echo; echo "drills: done"
