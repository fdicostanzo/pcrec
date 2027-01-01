#!/usr/bin/env bash
# tests/memfn/run_handoff_reach.sh -- THE VM HYBRID HANDOFF ROUTE's REACH FLOOR
# ([MEMFN] R4c, integration.md §15.5; scope.md §4, Q9; [MECH-REACH]).
# `make test-memfn-reach`.
#
# The composite PRE site's third caller is the VM engine with a DFA prefilter
# in front (`vm_emit_search_body`): `req_handoff_applies` admits ENGM_VM with
# `fit.prefilter`, so the run pre-check's answer becomes the FIRST prefilter
# call's start. The design found no witness artifact for it (§15.5), so a
# migration's identity sweep (I2) could pass without ever rendering this
# route. This check closes that: three witness patterns, each compiled by
# build/pcrec and required to carry, in its ARTIFACT,
#     RX_ENGINE "vm", RX_VM_PREFILTER "hybrid", RX_REQ_HANDOFF "<k>" and
#     `handoff_position = rx_reqrun(` followed by an `rx_prefilter(` call
# (and, for the pair-arm witness, the pair arm's locals), AND to be a pattern
# of the oracle-verified corpus (tests/litscan/handoff.rxt, written by
# gen_handoff.py), so the sweep over the corpus reaches the route and the
# corpus answers on it. [REQRUN-VM] the two `RX_DFA_PREFILTER "handoff"`
# rows are the prefilter's own RE-ENTRY (tuning.md §2.41¶8a), bench subst
# case 2's pattern among them (a pattern of tests/litscan/handoff_vm.rxt).
# HANDOFF_REACH_FLOOR is the number of witnesses that
# must be reached, a literal sharing no source with the pattern list.
#
# Usage: bash tests/memfn/run_handoff_reach.sh [ROOT]
#   PCREC defaults to ROOT/build/pcrec; TMPDIR is the scratch (or the system's).

set -u

. "$(dirname "$0")/../../scripts/tmpdir.sh"    # TMPDIR -> the pcrec temp root even when not run under make
HANDOFF_REACH_FLOOR=4

here="$(cd "$(dirname "$0")" && pwd)"
root="${1:-$(cd "$here/../.." && pwd)}"
pcrec="${PCREC:-$root/build/pcrec}"
corpus="$root/tests/litscan/handoff.rxt"
work="$(mktemp -d "${TMPDIR:-/tmp}/handoffreach.XXXXXX")" || exit 2
trap 'rm -rf "$work"' EXIT

passed=0
failed=0
ok()  { passed=$((passed + 1)); echo "PASS: $*"; }
bad() { failed=$((failed + 1)); echo "FAIL: $*"; }

echo "== VM hybrid handoff route: reach floor =="
if [ ! -x "$pcrec" ]; then
    bad "no compiler at $pcrec (run make first)"
fi

reached=0
# pattern <TAB> RX_REQ_HANDOFF <TAB> extra fixed string the artifact must carry ('-' = none) <TAB> a flag, or nothing.
# ([ENG-TDFA] U4d-iv: a pattern whose groups all stand at fixed places ends its search at the DFA's span, off this route;
# two witnesses keep the route by -fno-vm-free-search, the arm the axes sweep renders over the whole corpus.)
while IFS=$'\t' read -r pat want extra flag; do
    [ -z "$pat" ] && continue
    out="$work/w.c"
    rm -f "$out"
    if ! "$pcrec" --features all ${flag:+"$flag"} -p rx -o "$out" --pattern "$pat" 2>"$work/err"; then
        bad "$pat: compile failed: $(head -c 200 "$work/err")"
        continue
    fi
    miss=""
    grep -qF '#define RX_ENGINE "vm"' "$out"            || miss="$miss RX_ENGINE=vm"
    grep -qF '#define RX_VM_PREFILTER "hybrid"' "$out"  || miss="$miss RX_VM_PREFILTER=hybrid"
    grep -qF '#define RX_VM_SEARCH "vm"' "$out"         || miss="$miss RX_VM_SEARCH=vm"
    grep -qF "#define RX_REQ_HANDOFF \"$want\"" "$out"   || miss="$miss RX_REQ_HANDOFF=$want"
    grep -qF 'handoff_position = rx_reqrun(' "$out"      || miss="$miss handoff_position"
    grep -qE 'rx_prefilter\(subject, subject_length, handoff_position' "$out" \
                                                         || miss="$miss prefilter-at-handoff"
    if [ "$extra" != "-" ]; then
        grep -qF "$extra" "$out" || miss="$miss [$extra]"
    fi
    if [ -n "$miss" ]; then
        bad "$pat: the artifact does not reach the route; missing:$miss"
        continue
    fi
    if grep -qxF "pattern $pat" "$corpus" "$root/tests/litscan/handoff_vm.rxt" 2>/dev/null; then
        ok "$pat: reaches the VM hybrid handoff (RX_REQ_HANDOFF $want) and is a corpus pattern"
        reached=$((reached + 1))
    else
        bad "$pat: reaches the route but is not a pattern of tests/litscan/handoff.rxt or handoff_vm.rxt (the sweep would not render it)"
    fi
done <<'WITNESSES'
(ab)c?userpass	3	-	-fno-vm-free-search
(x)?userz	1	#define RX_DFA_PREFILTER "handoff"
/(phpmyadmin|wp-admin)/[a-z]+\.php	3	#define RX_DFA_PREFILTER "handoff"
(?i)(cat)s?dog	4	size_t ha = 0, hb = 0, wa	-fno-vm-free-search
WITNESSES
# ([RUN-POS-SET] S2, PCREC_MAX_REQ_RUN_POS_SET 2 -> 128) the php witness's
# run is now the set run [7077][6d70][2d79]admin/[a-z] (the alternation's
# aligned tails are positions), so its handoff K re-derives 6 -> 3: the
# run's first position sits 3 bytes in on the `/php` arm. Same route.

echo "witnesses reached: $reached (floor $HANDOFF_REACH_FLOOR)"
if [ "$reached" -lt "$HANDOFF_REACH_FLOOR" ]; then
    bad "only $reached of the VM hybrid handoff witnesses are reached, below the floor of $HANDOFF_REACH_FLOOR"
else
    ok "reach floor: $reached >= $HANDOFF_REACH_FLOOR"
fi

# [REQ-PAST-LAST] (lane rpfix, review r2-reqpast CHK-5) A HYBRID WITH AN
# UNBOUNDED-K WHOLE RUN STAYS DECLINED. The unbounded row's `has_dfa_scan`
# conjunct is the only thing that keeps `([^@ ]+)@x` (a VM hybrid, its
# prefilter a DFA scan) off the attempt-loop row; planted away, the artifact
# stamps "unbounded" with no answer moved, so this pin is its detector.
# TWO CELLS per pattern ([K291]): by default the DFA finishes these searches
# (`RX_VM_SEARCH "dfa"`) and the plant has nothing to move; the
# `-fno-vm-free-search` cell keeps the VM search the conjunct guards.
while IFS=$'\t' read -r pat; do
    [ -z "$pat" ] && continue
    for finisher in dfa vm; do
        flag=""
        [ "$finisher" = vm ] && flag=-fno-vm-free-search
        out="$work/hu.c"
        rm -f "$out"
        if ! "$pcrec" --features all ${flag:+"$flag"} -p rx -o "$out" --pattern "$pat" 2>"$work/err"; then
            bad "$pat: compile failed: $(head -c 200 "$work/err")"
            continue
        fi
        if grep -qF '#define RX_VM_PREFILTER "hybrid"' "$out" \
           && grep -qF "#define RX_VM_SEARCH \"$finisher\"" "$out" \
           && grep -qF '#define RX_REQ_HANDOFF "none"' "$out" \
           && ! grep -qF 'attempt_position = handoff_position;' "$out"; then
            ok "$pat (hybrid, $finisher finishes the search, unbounded K): declined (RX_REQ_HANDOFF none)"
        else
            bad "$pat (hybrid, unbounded K): not a declined hybrid whose search the $finisher finishes (RX_REQ_HANDOFF $(sed -n 's/^#define RX_REQ_HANDOFF "\(.*\)"$/\1/p' "$out"), VM_SEARCH $(sed -n 's/^#define RX_VM_SEARCH "\(.*\)"$/\1/p' "$out"), VM_PREFILTER $(sed -n 's/^#define RX_VM_PREFILTER "\(.*\)"$/\1/p' "$out"))"
        fi
    done
done <<'HYBUNB'
([^@ ]+)@x
(\w+)@x
HYBUNB

# [REQRUN-VM] (lane reqvm1; tuning.md §2.41¶8b) THE VM ATTEMPT LOOP's ROWS.
# A VM artifact with no DFA scan (`--engine=vm`) hands off to the whole run's
# first hit less K (`attempt_position = handoff_position`) and, on
# `handoff-attempts`, re-enters after each failed attempt (the retry's
# `landmark_position < attempt_position` re-ask). Each witness pins the row
# the admission must reach: `re` (re-entered), `entry` (entry only: a
# set-rest byte the run does not hold) or `none` (declined: one attempt, an
# unbounded K whose set holds a byte the run does not). The declines move no answer (a skipped attempt on them would
# be sound or be no skip at all), so this pin is their only detector; an
# admitted witness must also be a pattern of tests/litscan/handoff_vm.rxt,
# whose answers the corpus checks on the route. VM_ATTEMPT_FLOOR counts the
# admitted witnesses reached, a literal sharing no source with the list.
# (Span arms R1, lane sar1: a repeat is its copies, so `x{2,5}(?i:cat)`'s run
# is `xxCAT`, K 3, and it holds the set's `x`: that witness is re-entered now,
# and `(ab)c?userpass`, whose set's `a`/`b` the run `userpass` lacks, is the
# entry-only one.)
# ([REQ-PAST-LAST], lane reqpast: `a+xyz` and `[^@ ]+@x`, whose whole run
# has an UNBOUNDED K, are the `handoff-attempts-unbounded` row now: stamp
# "unbounded", the entry keeps the hit and starts at the startpos, the
# re-entry stops past the last occurrence. `(a)\1xyz` stays declined: its
# set's `a` is not a byte of the run `xyz`.)
VM_ATTEMPT_FLOOR=6
vmcorpus="$root/tests/litscan/handoff_vm.rxt"
echo "== VM attempt loop handoff rows: reach floor and declines =="
vmreached=0
# pattern <TAB> encoding <TAB> RX_REQ_HANDOFF <TAB> re|entry|none <TAB> extra
# fixed string the artifact must carry ('-' = none)
while IFS=$'\t' read -r pat enc want row extra; do
    [ -z "$pat" ] && continue
    out="$work/v.c"
    rm -f "$out"
    if ! "$pcrec" --features all -p rx --engine=vm -e "$enc" -o "$out" --pattern "$pat" 2>"$work/err"; then
        bad "$pat: compile failed: $(head -c 200 "$work/err")"
        continue
    fi
    miss=""
    grep -qF '#define RX_VM_PREFILTER "none"' "$out"   || miss="$miss RX_VM_PREFILTER=none"
    grep -qF "#define RX_REQ_HANDOFF \"$want\"" "$out" || miss="$miss RX_REQ_HANDOFF=$want"
    entry=0; re=0
    grep -qF 'attempt_position = handoff_position;' "$out" && entry=1
    grep -qF 'if (landmark_position < attempt_position) {' "$out" && re=1
    case "$row" in
        re)    [ "$entry$re" = 11 ] || miss="$miss entry+re-entry(have $entry$re)" ;;
        entry) [ "$entry$re" = 10 ] || miss="$miss entry-only(have $entry$re)" ;;
        none)  [ "$entry$re" = 00 ] || miss="$miss no-handoff(have $entry$re)" ;;
    esac
    if [ "${extra:--}" != "-" ]; then
        grep -qF "$extra" "$out" || miss="$miss [$extra]"
    fi
    if [ -n "$miss" ]; then
        bad "$pat ($enc): not the $row row; missing:$miss"
        continue
    fi
    if [ "$row" = none ]; then
        ok "$pat ($enc): declined (RX_REQ_HANDOFF none)"
    elif [ -r "$vmcorpus" ] && grep -qxF "pattern $pat" "$vmcorpus"; then
        ok "$pat ($enc): reaches the attempt loop's $row row (RX_REQ_HANDOFF $want) and is a corpus pattern"
        vmreached=$((vmreached + 1))
    else
        bad "$pat ($enc): reaches the $row row but is not a pattern of tests/litscan/handoff_vm.rxt"
    fi
done <<'VMWITNESSES'
(?:xx|y)abc	byte	1	re	-
(a|aa){0,10}cxyz	byte	20	re	-
.{1,3}cd	utf8	12	re	while (!(attempt_position >= subject_length || (subject[attempt_position] & 0xC0) != 0x80)) attempt_position++;
x{2,5}(?i:cat)	byte	3	re	-
(ab)c?userpass	byte	3	entry	-
^abcd	byte	none	none	-
^(?:ab|x)cdef	byte	none	none	#define RX_REQ_WHY "emitted"
\Gabcd	byte	none	none	-
a+xyz	byte	unbounded	re	handoff_position = search_from;
[^@ ]+@x	byte	unbounded	re	-
(a)\1xyz	byte	none	none	-
VMWITNESSES

echo "attempt-loop witnesses reached: $vmreached (floor $VM_ATTEMPT_FLOOR)"
if [ "$vmreached" -lt "$VM_ATTEMPT_FLOOR" ]; then
    bad "only $vmreached of the VM attempt loop witnesses are reached, below the floor of $VM_ATTEMPT_FLOOR"
else
    ok "attempt-loop reach floor: $vmreached >= $VM_ATTEMPT_FLOOR"
fi

# [R-55 LC-0, r255 F4] THE NECESSARY-RUN COMMENT'S ORDER (mech row S4651): in
# the -fcomments artifact it precedes rx_reqrun__body. The kit's own script
# (memfn/tests/check_run_comment_order.sh) holds the check; this arm hosts it.
if PCREC="$pcrec" TMPDIR="$work" bash "$root/memfn/tests/check_run_comment_order.sh" "$root" >"$work/order.log" 2>&1; then
    ok "the necessary-run comment precedes its function ($(grep -m1 '^order witnesses reached' "$work/order.log"))"
else
    bad "the necessary-run comment's order check failed: $(grep -m3 '^FAIL' "$work/order.log" | tr '\n' ' ')"
fi

# [K192] A RE-ENTRY'S GATE READS THE SUBJECT ONCE: counted loads at n, 2n and
# 4n on the kept-gate witnesses and their controls (mech rows S4765, S4767,
# S4768, S4770, S4771; S4766 is an answer row, tests/litscan/gates.rxt).
if python3 "$root/tests/litscan/gate_growth.py" "$pcrec" "$root" >"$work/growth.log" 2>&1; then
    ok "$(tail -n 1 "$work/growth.log")"
else
    bad "a re-asked gate's cost: $(grep '^FAIL\|Error' "$work/growth.log" | head -n 12 | tr '\n' ';')"
fi

# [KEEP, R-58] THE NEEDED BYTE'S EARLY TEST STAYS UNLESS SOMETHING IMPLIES IT
# (tuning.md §2.59): counted loads as emitted and under --memfn=no-lone-byte,
# and the emitted tests by hand.
if python3 "$root/tests/litscan/lone_byte.py" "$pcrec" "$root" >"$work/lone.log" 2>&1; then
    ok "$(tail -n 1 "$work/lone.log")"
else
    bad "the needed byte's early test: $(grep '^FAIL\|Error' "$work/lone.log" | head -n 12 | tr '\n' ';')"
fi

# [K249] AND THE NEEDED BYTE IS TESTED (tuning.md §2.29): the level in basic blocks a byte
# on texts without the needed byte, and the stamps by hand.
if python3 "$root/tests/litscan/needed_level.py" "$pcrec" >"$work/level.log" 2>&1; then
    ok "$(tail -n 1 "$work/level.log")"
else
    bad "the needed byte's test on every call: $(grep '^FAIL\|Error' "$work/level.log" | head -n 12 | tr '\n' ';')"
fi

# [PAIR] AFTER A HIT THE TEXT IS TESTED FIRST (tuning.md §2.61): the order of a
# candidate's tests, both ways of --memfn=no-text-first.
if python3 "$root/tests/litscan/text_first.py" "$pcrec" >"$work/text.log" 2>&1; then
    ok "$(tail -n 1 "$work/text.log")"
else
    bad "the order of a hit's tests: $(grep '^FAIL\|Error' "$work/text.log" | head -n 12 | tr '\n' ';')"
fi

# [PAIR, R-60] A SEARCH IS PRICED IN CYCLES (tuning.md §2.60): one
# row per place that prices a position, both ways of --memfn=no-pair-price.
if python3 "$root/tests/litscan/pair_price.py" "$pcrec" "$root" >"$work/pair.log" 2>&1; then
    ok "$(tail -n 1 "$work/pair.log")"
else
    bad "the price of a pair: $(grep '^FAIL\|Error' "$work/pair.log" | head -n 12 | tr '\n' ';')"
fi

echo "checks passed: $passed"
echo "checks failed: $failed"
[ "$failed" -eq 0 ]
