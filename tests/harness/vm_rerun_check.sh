#!/usr/bin/env bash
# tests/harness/vm_rerun_check.sh -- the VM re-run of tests/harness/run.sh (RXTVM=1, K289) is there and can fail.
# On three small corpus files, through tests/size/run_size_log.sh as `make test-corpus` runs them:
#   1. the re-run happens, and every block is run again, on the VM already or a DFA block without groups (the size
#      log against run.sh's own line); a VM artifact whose search the DFA runs (`RX_VM_SEARCH "dfa"`) and a DFA
#      artifact with a group are run again, each also with its prefilter; each of the two VM counts is red below
#      its floor and above its band;
#   2. PROCS=4 prints what PROCS=1 prints, and `cases passed` is what a run without the re-run says;
#   3. six compilers that are wrong only under `--engine=vm` each turn it red, on tagged lines only: another
#      pattern's artifact, the option ignored, `-fprefilter` ignored, a refusal, a tiny frame budget (give-ups), an
#      artifact that does not compile; `-fprefilter` ignored also breaks the count of third runs;
#   4. a compiler whose default artifact says an unknown VM search word turns it red, by run.sh and by the
#      population equation;
#   5. the Makefile's test-corpus recipe and the sabotage matrix's corpus arm ask for it.
# Sabotage: S6060-S6067, S6086-S6089 (arm `vmrerun`). Run by `make test-rxtsource`.
set -u
. "$(dirname "$0")/../../scripts/tmpdir.sh"    # TMPDIR -> the pcrec temp root even when not run under make
export LC_ALL=C
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "$SCRIPT_DIR/../.." && pwd)"
PCREC="${PCREC:-$ROOT_DIR/build/pcrec}"
. "$ROOT_DIR/tests/lib/gen_timeout.sh"   # [K37] pcrec_run
export REAL_PCREC="$PCREC"
W="$(mktemp -d "${TMPDIR:-/var/tmp}/vm_rerun.XXXXXX")" || exit 1
trap 'rm -rf "$W"' EXIT
pass=0 fail=0
ok()  { pass=$((pass + 1)); echo "PASS: $1"; }
bad() { fail=$((fail + 1)); echo "FAIL: $1"; [ -z "${2:-}" ] || tail -n 8 "$2" | sed 's/^/    /'; }

FILES=("$ROOT_DIR/tests/possessify/k206.rxt" "$ROOT_DIR/tests/base/dot.rxt" "$ROOT_DIR/tests/base/groups.rxt"
       "$ROOT_DIR/tests/mixed/groups.rxt")   # the last: blocks with `&` and groups, which the VM refuses
# run LOG PROCS RXTVM [PCREC]: the corpus wrapper on FILES
run() {
    local PCREC="${4:-$PCREC}"
    PCREC="$PCREC" PROCS="$2" RXTVM="$3" bash "$ROOT_DIR/tests/size/run_size_log.sh" "${FILES[@]}" > "$1" 2>&1
}
cases() { sed -n 's/^cases passed: //p' "$1"; }

run "$W/one" 1 1; rc1=$?
read -r b v d h u n p <<< "$(sed -n 's/^vm re-run: blocks=\([0-9]*\) on-vm=\([0-9]*\) plain-dfa=\([0-9]*\) hybrid=\([0-9]*\) unfiltered=\([0-9]*\) no-vm=\([0-9]*\) cases passed=\([0-9]*\)$/\1 \2 \3 \4 \5 \6 \7/p' "$W/one")"
if [ "$rc1" -eq 0 ] && grep -q '^run_size_log.sh: VM re-run population: ' "$W/one"; then
    ok "the re-run is green and its population is the size log's: $(sed -n 's/^run_size_log.sh: VM re-run population: //p' "$W/one")"
else
    bad "the re-run on the unplanted compiler (exit $rc1)" "$W/one"
fi
for w in "blocks ${b:-0}" "on-vm ${v:-0}" "plain-dfa ${d:-0}" "hybrid ${h:-0}" "unfiltered ${u:-0}" "no-vm ${n:-0}" "cases-passed ${p:-0}"; do
    [ "${w#* }" -gt 0 ] && ok "the files reach it: $w" || bad "the files reach nothing: $w"
done

# K289's own shape: the engine word stays "vm" and the search is the DFA's; the third is all DFA, and has a group
printf 'pattern x(abc)defg\nm "xabcdefg" 0 8\ng 1 1 4\n\npattern (z)[,a]+(?<=a),\nfeatures lookaround\nm "za," 0 3\n\npattern (a)$^b\nn "ab"\n' > "$W/split.rxt"
pcrec_run "$PCREC" -p rx -o "$W/s.c" --pattern 'x(abc)defg' && words="$(grep -hE '^#define RX_(ENGINE|VM_SEARCH) ' "$W/s.c" | sed 's/.* //' | tr -d '\n')"
PCREC="$PCREC" RXTVM=1 bash "$ROOT_DIR/tests/harness/run.sh" "$W/split.rxt" > "$W/split" 2>&1
if [ "${words:-}" = '"vm""dfa"' ] && grep -q '^vm re-run: blocks=3 on-vm=0 plain-dfa=0 ' "$W/split"; then
    ok "a VM artifact whose search the DFA runs is re-run, and a DFA artifact with a group"
else
    bad "a VM artifact whose search the DFA runs (${words:-no artifact}) is not re-run" "$W/split"
fi
if grep -q ' hybrid=3 unfiltered=3 no-vm=0 cases passed=8$' "$W/split"; then
    ok "each block run again also runs with its prefilter, the DFA artifact's too"
else
    bad "a block run again is not also run with its prefilter" "$W/split"
fi

# band NAME MESSAGE VAR=VALUE...: one of the two counts out of its band is red, by its own message
band() {
    local name="$1" msg="$2"; shift 2
    (export "$@"; run "$W/$name" 4 1)
    local rc=$?
    if [ "$rc" -ne 0 ] && grep -q "$msg" "$W/$name"; then ok "$name is red"; else bad "$name (exit $rc)" "$W/$name"; fi
}
band "too few blocks on the VM" ' blocks, below its floor of 9999' RXTVM_FLOOR=9999
band "too few unfiltered blocks" ' blocks with no prefilter in front, below its floor of 9999' RXTVM_UNFILTERED_FLOOR=9999
band "the blocks above their band" 'raise vm_floor to ' RXTVM_FLOOR=1 RXTVM_BAND=0
band "the unfiltered blocks above their band" 'raise vm_unfiltered_floor to ' RXTVM_UNFILTERED_FLOOR=1 RXTVM_BAND=0
if grep -q '"\$full_corpus" -eq 1 \] && vm_floor=[1-9][0-9][0-9][0-9]$' "$ROOT_DIR/tests/size/run_size_log.sh" &&
   grep -q '"\$full_corpus" -eq 1 \] && vm_unfiltered_floor=[1-9][0-9][0-9][0-9]$' "$ROOT_DIR/tests/size/run_size_log.sh" &&
   grep -q 'vm_band="\${RXTVM_BAND:-150}"$' "$ROOT_DIR/tests/size/run_size_log.sh"; then
    ok "a full corpus has both floors, and a band of 150"
else
    bad "a full corpus has not both floors and a band of 150"
fi

run "$W/four" 4 1
if grep -E '^(cases|vm re-run)' "$W/one" > "$W/one.k"; grep -E '^(cases|vm re-run)' "$W/four" > "$W/four.k"; cmp -s "$W/one.k" "$W/four.k"; then
    ok "PROCS=4 prints the counts PROCS=1 prints"
else
    bad "PROCS=4 and PROCS=1 disagree" "$W/four.k"
fi
run "$W/off" 4 0
if [ -n "$(cases "$W/off")" ] && [ "$(cases "$W/off")" = "$(cases "$W/one")" ] && ! grep -q '^vm re-run' "$W/off"; then
    ok "'cases passed' ($(cases "$W/off")) is the default run's own count"
else
    bad "'cases passed' moved with the re-run: $(cases "$W/off") without, $(cases "$W/one") with" "$W/off"
fi

# wrong NAME BODY: a compiler that runs BODY under --engine=vm and is the real one otherwise. In BODY "$@" is the call.
wrong() {
    local name="$1" d="$W/$1"
    mkdir -p "$d"
    printf '#!/usr/bin/env bash\ncase " $* " in (*" --engine=vm "*)\n%s\n;; esac\nexec "$REAL_PCREC" "$@"\n' "$2" > "$d/pcrec"
    chmod +x "$d/pcrec"
    run "$W/$name.log" 4 1 "$d/pcrec"
    local rc=$? tagged plain
    tagged="$(grep -c '^[^ ]*\.rxt:[0-9]*: \[--engine=vm[a-z -]* re-run\] ' "$W/$name.log")"
    plain="$(grep '^[^ ]*\.rxt:[0-9]*: ' "$W/$name.log" | grep -vc '\[--engine=vm[a-z -]* re-run\] ')"
    if [ "$rc" -ne 0 ] && [ "$tagged" -gt 0 ] && [ "$plain" -eq 0 ]; then
        ok "a compiler wrong only under --engine=vm is seen ($name): $tagged tagged failures"
    else
        bad "a compiler wrong only under --engine=vm ($name): exit $rc, $tagged tagged and $plain other failures" "$W/$name.log"
    fi
}
wrong other-pattern 'a=("$@"); a[$(($# - 1))]="qqq"; exec "$REAL_PCREC" "${a[@]}"'
wrong option-ignored 'a=(); for x in "$@"; do [ "$x" = --engine=vm ] || a+=("$x"); done; exec "$REAL_PCREC" "${a[@]}"'
wrong prefilter-ignored 'a=(); for x in "$@"; do [ "$x" = -fprefilter ] || a+=("$x"); done; exec "$REAL_PCREC" "${a[@]}"'
if grep -q '^run_size_log.sh: FAIL: VM re-run third runs: ' "$W/prefilter-ignored.log"; then
    ok "a third run that did not happen breaks the count of third runs"
else
    bad "the count of third runs does not see third runs missing" "$W/prefilter-ignored.log"
fi
wrong refuses 'echo "pcrec: error: not today" >&2; exit 1'
wrong gives-up 'exec "$REAL_PCREC" --backtrack-frames=1 "$@"'
wrong does-not-compile '"$REAL_PCREC" "$@" || exit; while [ "$1" != -o ]; do shift; done; echo "not C" >> "$2"; exit 0'

# a compiler whose DEFAULT artifact carries a VM search word run.sh has never heard of
mkdir -p "$W/new-word"
cat > "$W/new-word/pcrec" <<'STUB'
#!/usr/bin/env bash
case " $* " in (*" --engine=vm "*) exec "$REAL_PCREC" "$@" ;; esac
"$REAL_PCREC" "$@" || exit
while [ $# -gt 1 ] && [ "$1" != -o ]; do shift; done
[ "$1" != -o ] || sed -i.bak 's/^\(#define RX_VM_SEARCH *\)"dfa"$/\1"xyz"/' "$2"
STUB
chmod +x "$W/new-word/pcrec"
run "$W/new-word.log" 4 1 "$W/new-word/pcrec"; rcw=$?
if [ "$rcw" -ne 0 ] && grep -q "engine and VM search words read 'vm xyz'" "$W/new-word.log"; then
    ok "an unknown VM search word is a failure of the run"
else
    bad "an unknown VM search word (exit $rcw)" "$W/new-word.log"
fi
if grep -q '^run_size_log.sh: FAIL: VM re-run population: the size log has ' "$W/new-word.log"; then
    ok "and the population equation does not add up"
else
    bad "the population equation adds up with blocks missing from it" "$W/new-word.log"
fi

# the VM's refusal of `&` is a class of its own (no-vm); its refusal of anything else is a failure
mkdir -p "$W/refuses"
cat > "$W/refuses/pcrec" <<'STUB'
#!/usr/bin/env bash
case " $* " in (*" --engine=vm "*) echo "pcrec: --engine=vm needs the VM engine, which cannot run 'z' (pattern offset 0)" >&2; exit 1 ;; esac
exec "$REAL_PCREC" "$@"
STUB
chmod +x "$W/refuses/pcrec"
run "$W/refuses.log" 4 1 "$W/refuses/pcrec"; rcr=$?
if [ "$rcr" -ne 0 ] && grep -q "pcrec exit 1 for pattern .*cannot run 'z'" "$W/refuses.log"; then
    ok "a refusal of the VM that is not about \`&\` is a failure of the run"
else
    bad "a refusal of the VM that is not about \`&\` (exit $rcr)" "$W/refuses.log"
fi

if awk '/^            harness\)/{on=1} on && /^                ;;/{on=0} on' "$ROOT_DIR/tests/mech/run_sabotage_matrix.sh" |
   grep -v '^ *#' | grep -q 'RXTVM=1 '; then
    ok "the sabotage matrix's corpus arm asks for the re-run"
else
    bad "the sabotage matrix's corpus arm does not set RXTVM=1"
fi

if awk '/^test-corpus:/{on=1; next} on && /^[^\t]/{on=0} on' "$ROOT_DIR/Makefile" | grep -q 'RXTVM=1 .*tests/size/run_size_log\.sh'; then
    ok "make test-corpus asks for the re-run"
else
    bad "make test-corpus does not set RXTVM=1"
fi
echo "checks passed: $pass"
echo "checks failed: $fail"
[ "$fail" -eq 0 ]
