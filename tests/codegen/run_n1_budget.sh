#!/usr/bin/env bash
# tests/codegen/run_n1_budget.sh — [LIM-2] N1's structural check: the
# AUTO route's own DFA-attempt work budget (`PCREC_MAX_AUTO_DFA_ELEMS`,
# src/core/limits.def) and its raise surface.
#
# THE NATURAL POPULATION IS ZERO, run_size_term.sh's OWN REASON. The shipped
# default (30,000,000 K7 elements) sits above every corpus/bench artifact's
# measured spend (docs/dev/lanes/n1budget_report.md), so no pattern in the
# tree trips the budget at the shipped default and the CLI override is
# RAISE-ONLY, so it cannot be lowered from outside either. Exactly
# run_size_term.sh's §5 shape: a reference compiler built with the cap
# LOWERED at pcrec's own compile time (`-DPCREC_MAX_AUTO_DFA_ELEMS`, a
# FLAG_D row for precisely this reason -- was BUILD_D until [LIM-OVR]
# (2026-09-22) split the token so the dump would stop claiming this row
# has no caller lever, when --max-auto-dfa-elems is exactly that lever --
# see limits.def's own comment on the row).
#
# THE WITNESS. `a{0,2000}` is an ordinary, capture-free, DFA-eligible
# pattern; studies/n1budget/n1_measure reports 6,000 K7 elements TOTAL
# (forward + reverse + the OPTIONAL third [ENG-ABS] anchored machine, which
# this budget deliberately does NOT charge against — an optional machine's
# overflow already never refuses). The two MANDATORY machines (forward +
# reverse, the ones this budget actually gates) were bisected directly
# against a reference compiler: a budget of 3,500 trips, 4,000 does not —
# so a budget of 2,000 trips reliably. [FINDALL-NEXT] I1 added a THIRD
# mandatory machine on this witness (it is nullable, so it reports empty
# spans): the iterator's notempty retry machine. Re-bisected on the I1
# build: 5,999 trips, 6,000 does not, so the raise below is 8,000.
set -u
. "$(dirname "$0")/../../scripts/tmpdir.sh"    # TMPDIR -> the pcrec temp root even when not run under make
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "$SCRIPT_DIR/../.." && pwd)"
PCREC="${PCREC:-$ROOT_DIR/build/pcrec}"
CC="${CC:-cc}"
WORK="$(mktemp -d "$TMPDIR/tmp.XXXXXXXXXX")"; trap 'rm -rf "$WORK"' EXIT
. "$ROOT_DIR/tests/lib/gen_timeout.sh"   # [K37]: pcrec_run bounds every call below
. "$ROOT_DIR/tests/lib/lib_srcs.sh"   # [MEMFN] R4a: the library's source list (src/ + memfn/src/)

pass=0; fail=0
ok()  { printf 'PASS: %s\n' "$1"; pass=$((pass+1)); }
bad() { printf 'FAIL: %s\n' "$1"; fail=$((fail+1)); }
stamp() { grep -oE "^#define RX_$1 .*" "$2" 2>/dev/null | head -1 | sed "s/^#define RX_$1 //"; }

WITNESS='a{0,2000}'

# --- 0. the shipped default does not move the witness (positive baseline) --
if pcrec_run "$PCREC" -p rx -o "$WORK/base.c" --pattern "$WITNESS" 2>"$WORK/base.err"; then
    got="$(stamp ENGINE "$WORK/base.c" | tr -d '"')"
    [ "$got" = "dfa" ] && ok "shipped default: '$WITNESS' compiles to the DFA engine (budget does not fire at 30,000,000)" \
                       || bad "shipped default: expected RX_ENGINE \"dfa\", got \"$got\""
    if grep -q 'auto-dfa-elems' "$WORK/base.err"; then
        bad "shipped default: unexpected N1 budget note on stderr — the natural population must be zero"
    else
        ok "shipped default: no N1 budget note (natural population is zero, as designed)"
    fi
else
    bad "shipped default: '$WITNESS' did not compile at all"
fi

# --- 1. build the reference compiler with the budget LOWERED -----------------
REF="$WORK/pcrec_lowbudget"
srcs=$(pcrec_lib_srcs "$ROOT_DIR" | tr '\n' ' ')
# shellcheck disable=SC2086
if $CC -O1 -std=gnu11 -I"$ROOT_DIR/lib" -I"$ROOT_DIR/src" \
       -DPCREC_MAX_AUTO_DFA_ELEMS=2000 \
       -o "$REF" "$ROOT_DIR/cli/main.c" $srcs 2>"$WORK/ref.err"; then
    ok "reference compiler built with the auto-route work budget at 2,000 (the mandatory machines' own spend crosses 5,999-6,000)"
else
    bad "could not build the lowered-budget reference compiler: $(head -3 "$WORK/ref.err")"
    echo "SKIP: remaining N1 budget checks (no reference compiler)"
    echo "checks passed: $pass  checks failed: $((fail + 1))"
    exit 1
fi

# --- 2. UNDER AUTO, the lowered reference compiler falls back to the VM -----
if pcrec_run "$REF" -p rx -o "$WORK/auto.c" --pattern "$WITNESS" 2>"$WORK/auto.err"; then
    ok "auto mode compiles '$WITNESS' under the lowered budget (falls back rather than refusing)"
    got="$(stamp ENGINE "$WORK/auto.c" | tr -d '"')"
    [ "$got" = "vm" ] && ok "auto mode: RX_ENGINE is \"vm\" — the DFA attempt was abandoned" \
                      || bad "auto mode: expected RX_ENGINE \"vm\" after the fallback, got \"$got\""
    if grep -q 'exceeded the work budget' "$WORK/auto.err" && grep -q -- '--max-auto-dfa-elems' "$WORK/auto.err"; then
        ok "auto mode: the one-line stderr note names the limit and its raise flag"
    else
        bad "auto mode: no stderr note (or it does not name --max-auto-dfa-elems): $(cat "$WORK/auto.err")"
    fi
else
    bad "auto mode: '$WITNESS' REFUSED under the lowered budget — SEL-1's fallback did not fire"
fi

# --- 2c. THE FALLBACK ARTIFACT ANSWERS CORRECTLY, not merely "compiles" -----
if pcrec_run "$REF" -p rx --emit-main -o "$WORK/m.c" --pattern "$WITNESS" 2>/dev/null \
   && "$CC" -O1 -o "$WORK/m" "$WORK/m.c" 2>"$WORK/m.err"; then
    got1="$(gen_cell "$WORK/m" "$(printf 'a%.0s' $(seq 1 50))")"
    got2="$(gen_cell "$WORK/m" "$(printf 'b%.0s' $(seq 1 5))$(printf 'a%.0s' $(seq 1 10))")"
    if [ "$got1" = "match 0 50" ] && [ "$got2" = "match 0 0" ]; then
        ok "the VM-fallback artifact answers correctly (leftmost-first greedy span, both witnesses)"
    else
        bad "the VM-fallback artifact answers WRONG: got1='$got1' (want 'match 0 50'), got2='$got2' (want 'match 0 0')"
    fi
else
    bad "could not build/run the VM-fallback artifact's --emit-main binary: $(head -3 "$WORK/m.err" 2>/dev/null)"
fi

# --- 3. UNDER --engine=dfa, the SAME reference compiler is UNAFFECTED -------
if pcrec_run "$REF" -p rx --engine=dfa -o "$WORK/dfa.c" --pattern "$WITNESS" 2>"$WORK/dfa.err"; then
    got="$(stamp ENGINE "$WORK/dfa.c" | tr -d '"')"
    [ "$got" = "dfa" ] && ok "--engine=dfa: '$WITNESS' still compiles to the DFA engine under the SAME lowered reference (the budget is auto-only)" \
                       || bad "--engine=dfa: expected RX_ENGINE \"dfa\", got \"$got\""
    if grep -q 'auto-dfa-elems' "$WORK/dfa.err"; then
        bad "--engine=dfa: unexpected N1 budget note — the budget must not apply to an explicit --engine=dfa request"
    else
        ok "--engine=dfa: no N1 budget note (the explicit request pays the full PCREC_MAX_SUBSET_ELEMS cap only)"
    fi
else
    bad "--engine=dfa: '$WITNESS' REFUSED under the lowered auto budget — it must be unaffected by that cap entirely"
fi

# --- 4. THE RAISE FLAG ROUND TRIP: raising past the spend cancels the fallback
if pcrec_run "$REF" -p rx --max-auto-dfa-elems=8000 -o "$WORK/raised.c" --pattern "$WITNESS" 2>"$WORK/raised.err"; then
    got="$(stamp ENGINE "$WORK/raised.c" | tr -d '"')"
    [ "$got" = "dfa" ] && ok "--max-auto-dfa-elems=8000 (above the mandatory machines' own spend): DFA stays the engine, no fallback" \
                       || bad "raised budget: expected RX_ENGINE \"dfa\", got \"$got\""
    if grep -q 'auto-dfa-elems' "$WORK/raised.err"; then
        bad "raised budget: unexpected fallback note even though the raise covers the witness's spend"
    else
        ok "raised budget: no fallback note (the raise round-trips: parsed, applied, and it moved the outcome)"
    fi
else
    bad "raised budget: '$WITNESS' REFUSED even after raising --max-auto-dfa-elems above its own spend"
fi

# --- 5. RAISE-ONLY: a value below the REFERENCE BUILD'S OWN -D floor refuses -
if pcrec_run "$REF" -p rx --max-auto-dfa-elems=500 -o "$WORK/low.c" --pattern "$WITNESS" 2>"$WORK/low.err"; then
    bad "raise-only: --max-auto-dfa-elems=500 was ACCEPTED below the reference build's own 2,000 floor"
else
    if grep -q 'RAISE-ONLY' "$WORK/low.err" && grep -q '2000' "$WORK/low.err"; then
        ok "raise-only: --max-auto-dfa-elems=500 refused, citing the reference build's own 2,000 floor"
    else
        bad "raise-only: refused for the wrong reason: $(cat "$WORK/low.err")"
    fi
fi

# --- 6. RAISE-ONLY against the SHIPPED default, on the shipped compiler -----
if pcrec_run "$PCREC" -p rx --max-auto-dfa-elems=100 -o "$WORK/shiplow.c" --pattern "$WITNESS" 2>"$WORK/shiplow.err"; then
    bad "raise-only (shipped): --max-auto-dfa-elems=100 was ACCEPTED below the shipped 30,000,000 default"
else
    grep -q 'RAISE-ONLY' "$WORK/shiplow.err" \
        && ok "raise-only (shipped): --max-auto-dfa-elems=100 refused against the shipped default" \
        || bad "raise-only (shipped): refused for the wrong reason: $(cat "$WORK/shiplow.err")"
fi

# --- 7. THE OPEN-LOOP CONTEXTS ARE NOT CHARGED (review r158 CTX-CHARGE) -----
# No budget has ever counted the closure's open-loop contexts; lane u2c1
# charged them (3 cells each, (depth+1)^2 per nested loop) and that moved the
# auto route's engine at the shipped budget's boundary
# (`(?:(?:a*b*)*c?){1825}d`: DFA -> VM). The ruling keeps them uncharged; a
# re-pricing is its own measured change with its own spec hunk. Witness: 32
# nested `(?:...)*` around `a*`. Uncharged, the three mandatory machines spend
# 3 + 2 + 2 elements, far under the reference's 2,000; with the contexts
# charged the search machine alone spends 1,689 and the reverse 1,688, so the
# lowered reference falls back to the VM (drilled, lane u2c1fix 2026-12-03).
NEST="$(printf '(?:%.0s' $(seq 32))a*$(printf ')*%.0s' $(seq 32))b"
if pcrec_run "$REF" -p rx --features all -o "$WORK/nest.c" --pattern "$NEST" 2>"$WORK/nest.err"; then
    got="$(stamp ENGINE "$WORK/nest.c" | tr -d '"')"
    [ "$got" = "dfa" ] && ok "32 nested loops stay on the DFA under the 2,000 budget: open-loop contexts are not charged to the subset budget" \
                       || bad "32 nested loops fell back to \"$got\" under the 2,000 budget: the open-loop contexts are being charged (r158 CTX-CHARGE)"
else
    bad "32 nested loops REFUSED under the lowered reference: $(head -3 "$WORK/nest.err")"
fi

# --- 8. A RAISE OF 2^63 OR MORE SATURATES, never wraps (r197 F1) -------------
# The `long long` readers of a limit row read `pcrec_limit_count`, saturated at
# LLONG_MAX (limits.md §3.3.2¶1). Before r197 a cast wrapped 2^63 to a negative
# budget: the RAISE made the lowered reference fall back on the witness (and
# `--max-subset-elems` refused it under --engine=dfa). One arm per pre-existing
# reader (the auto budget, the K7 cap, the NFA ceiling), and the CLI's ERANGE.
for arm in "--max-auto-dfa-elems=9223372036854775808" \
           "--max-auto-dfa-elems=18446744073709551615" \
           "--max-subset-elems=9223372036854775808 --engine=dfa" \
           "--max-nfa-states=9223372036854775808 --engine=dfa"; do
    # shellcheck disable=SC2086
    if pcrec_run "$REF" -p rx $arm -o "$WORK/sat.c" --pattern "$WITNESS" 2>"$WORK/sat.err"; then
        got="$(stamp ENGINE "$WORK/sat.c" | tr -d '"')"
        [ "$got" = "dfa" ] && ok "saturation: $arm keeps '$WITNESS' on the DFA (no wrap to a negative budget)" \
                           || bad "saturation: $arm moved '$WITNESS' to \"$got\" (a wrapped budget)"
    else
        bad "saturation: $arm REFUSED '$WITNESS': $(head -2 "$WORK/sat.err")"
    fi
done
if pcrec_run "$PCREC" -p rx --max-auto-dfa-elems=18446744073709551616 -o "$WORK/erange.c" --pattern "$WITNESS" 2>"$WORK/erange.err"; then
    bad "ERANGE: --max-auto-dfa-elems=2^64 was ACCEPTED (strtoull's ULLONG_MAX taken as the value)"
else
    grep -q 'below 2^64' "$WORK/erange.err" \
        && ok "ERANGE: --max-auto-dfa-elems=2^64 refused as a malformed option" \
        || bad "ERANGE: refused for the wrong reason: $(cat "$WORK/erange.err")"
fi

# --- 9. THE LIBRARY ENFORCES RAISE-ONLY (RAISE-ONLY-FAMILY, r197 F1b) --------
# limits.md §3.3.2¶1 / match_api.md §8.2¶2: a `max_*` member below its
# built-in is refused by pcrec_compile itself (-1, the message naming the
# member), not only by the CLI. Per member: built-in - 1 refused; the
# built-in, 0 and 2^64 - 1 compile. The built-ins come from --list-limits
# (never a pcrec header); the member map is raise_only_lib.c's OWN table.
LIBA="${LIBPCREC:-${PCREC%/*}/libpcrec.a}"
if "$CC" -std=gnu11 -O0 -I"$ROOT_DIR/lib" -o "$WORK/rolib" "$SCRIPT_DIR/raise_only_lib.c" "$LIBA" -lm 2>"$WORK/rolib.gcc"; then
    LIMS="$(pcrec_run "$PCREC" --list-limits)"
    args=(); nrows=0
    for pair in max_emit_code_bytes:PCREC_MAX_VM_EMIT_CODE_BYTES max_emit_bytes:PCREC_MAX_EMIT_BYTES \
                max_nfa_states:PCREC_MAX_NFA_STATES max_dfa_states_goto:PCREC_MAX_DFA_STATES_GOTO \
                max_subset_elems:PCREC_MAX_SUBSET_ELEMS max_auto_dfa_elems:PCREC_MAX_AUTO_DFA_ELEMS \
                max_lookaround_dfa_cells:PCREC_MAX_LOOKAROUND_DFA_CELLS \
                max_attempt_dfa_cells:PCREC_MAX_ATTEMPT_DFA_CELLS; do
        f="${pair%%:*}"; row="${pair#*:}"
        v="$(awk -F'\t' -v r="$row" '$1 == r { print $2 }' <<< "$LIMS")"
        case "$v" in ''|*[!0-9]*) bad "library raise-only: no numeric --list-limits row $row"; continue ;; esac
        args+=("$f" "$((v - 1))" "$f" "$v" "$f" 0 "$f" 18446744073709551615)
        nrows=$((nrows + 1))
    done
    "$TIMEOUT_BIN" 120 "$WORK/rolib" "${args[@]}" > "$WORK/rolib.out" 2>"$WORK/rolib.err"
    # the four values per member, judged: lowered (first) refused, the rest compile
    lowered_ok="$(awk 'NR % 4 == 1 && $3 == "rc=-1" && index($0, "msg=pcrec_options." $1 " is RAISE-ONLY")' "$WORK/rolib.out" | wc -l)"
    rest_ok="$(awk 'NR % 4 != 1 && $3 == "rc=0"' "$WORK/rolib.out" | wc -l)"
    if [ "$nrows" -eq 8 ] && [ "$lowered_ok" -eq 8 ] && [ "$rest_ok" -eq 24 ]; then
        ok "library raise-only: all 8 max_* members refuse built-in - 1 in pcrec_compile (message names the member) and compile at the built-in, 0 and 2^64 - 1"
    else
        bad "library raise-only: members $nrows/8, lowered refused $lowered_ok/8, others compiled $rest_ok/24: $(cat "$WORK/rolib.out")"
    fi
else
    bad "raise_only_lib.c does not build against $LIBA: $(head -3 "$WORK/rolib.gcc")"
fi

echo "checks passed: $pass  checks failed: $fail"
[ "$fail" -eq 0 ]
