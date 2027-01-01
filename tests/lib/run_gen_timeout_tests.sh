#!/usr/bin/env bash
# tests/lib/run_gen_timeout_tests.sh — D45's own checks.
#
# D45 makes every compile of generated C run under a budget and makes exceeding
# it a loud FAILURE. That is a property of the TEST INFRASTRUCTURE, which means
# nothing else in the tree can see it: if the wrapper silently stopped applying
# the timeout, every suite would keep passing and the next pathological
# artifact would hang a battery for hours again — which is exactly what
# happened before the ruling, and exactly the shape tests/codegen exists to
# guard against for optimizations ("could be disabled with zero signal").
#
# So the wrapper gets a positive control (it FIRES, loudly, naming the case)
# and a COVERAGE assertion (every suite that compiles generated C actually
# routes through it). The second is the one that survives contact with future
# work: a new compile site added without the wrapper is the realistic way this
# protection erodes, and a grep is the only thing that notices.
#
# Usage: bash tests/lib/run_gen_timeout_tests.sh
# Env: CC, KEEP=1

set -u

. "$(dirname "$0")/../../scripts/tmpdir.sh"    # TMPDIR -> the pcrec temp root even when not run under make
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"
ROOT_DIR="$(cd "$ROOT_DIR/.." && pwd)"
PCREC="${PCREC:-$ROOT_DIR/build/pcrec}"
. "$ROOT_DIR/tests/lib/cc_resolve.sh"   # [MACPORT] resolves a real GNU gcc when bare gcc is Apple clang
KEEP="${KEEP:-0}"

. "$ROOT_DIR/tests/lib/gen_timeout.sh"

WORKDIR="$(mktemp -d "$TMPDIR/tmp.XXXXXXXXXX")"
cleanup() {
    if [ "$KEEP" = "1" ]; then echo "gen-timeout: KEEP=1, temp dir: $WORKDIR" >&2
    else rm -rf "$WORKDIR"; fi
}
trap cleanup EXIT

pass=0; fail=0
ok()  { echo "PASS: $1"; pass=$((pass + 1)); }
bad() { echo "FAIL: $1" >&2; fail=$((fail + 1)); }

# ---- 1. the budget, per axis and per override ---------------------------
#
# Every scenario states its COMPLETE environment, all six variables, rather
# than setting the one it cares about and inheriting the rest.
#
# That is not tidiness. `gen_timeout_secs` reads GENCFLAGS, CFLAGS, SANFLAGS
# AND TSANFLAGS, so under `make ubsan`/`make asan` the ambient environment
# already carries `-fsanitize=` in several of them — and a "plain axis"
# scenario that sets only GENCFLAGS INHERITS THE VERY AXIS IT IS SIMULATING
# and reports 60 where it asserted 5. These checks failed exactly that way on
# the sanitizer legs of the composed battery while passing on the plain one: a
# unit check that reads its own ambient state is not a unit check.
#
# The checks BELOW this section deliberately do NOT do this — they compile real
# artifacts and should follow whichever axis the suite is actually running on.
axis() {   # axis <GENCFLAGS> <CFLAGS> <SANFLAGS> <TSANFLAGS> <GENTIMEOUT> <GENTIMEOUT_SAN>
    GENCFLAGS="$1" CFLAGS="$2" SANFLAGS="$3" TSANFLAGS="$4" \
    GENTIMEOUT="$5" GENTIMEOUT_SAN="$6" gen_timeout_secs
}
b_plain="$(axis '-O1 -std=gnu11' '' '' '' '' '')"
b_gen="$(axis '-O1 -fsanitize=undefined' '' '' '' '' '')"
b_cf="$(axis '-O1' '-fsanitize=address' '' '' '' '')"
b_san="$(axis '-O1' '' '-fsanitize=undefined' '' '' '')"
b_tsan="$(axis '-O1' '' '' '-fsanitize=thread' '' '')"
b_env="$(axis '-O1' '' '' '' 9 '')"
b_envs="$(axis '-fsanitize=address' '' '' '' '' 99)"
if [ "$b_plain" = "60" ] && [ "$b_gen" = "180" ] && [ "$b_cf" = "180" ] \
   && [ "$b_san" = "180" ] && [ "$b_tsan" = "180" ]; then
    ok "D45 wall BACKSTOP: 60s plain / 180s sanitizer (CPU-primary since 2026-08-16 — see gen_timeout.sh header), axis read from ANY of the four flag variables"
else
    bad "D45 wall backstop wrong: plain=$b_plain gencflags=$b_gen cflags=$b_cf sanflags=$b_san tsanflags=$b_tsan (expected 60/180/180/180/180)"
fi

# ---- 1a2. the CPU-PRIMARY budget (D45 third addendum, 2026-08-16) --------
caxis() {  # caxis <GENCFLAGS> <CFLAGS> <SANFLAGS> <TSANFLAGS> <GENCPU> <GENCPU_SAN>
    GENCFLAGS="$1" CFLAGS="$2" SANFLAGS="$3" TSANFLAGS="$4" \
    GENCPU="$5" GENCPU_SAN="$6" gen_cpu_secs
}
c_plain="$(caxis '-O1 -std=gnu11' '' '' '' '' '')"
c_cf="$(caxis '-O1' '-fsanitize=address' '' '' '' '')"
c_san="$(caxis '-O1' '' '-fsanitize=undefined' '' '' '')"
c_env="$(caxis '-O1' '' '' '' 2 '')"
c_envs="$(caxis '-fsanitize=address' '' '' '' '' 22)"
# [D45 fourth addendum, 2026-08-24] the sanitizer default moved 60 -> 200
# (k18_cost_gates.rxt:91 measures 51.9 s quiet under san; the plain
# budget's ~4x-quiet rule applied). This control hard-codes the expected
# numbers ON PURPOSE — it does not read gen_timeout.sh's default — so a
# budget edit that is not also a ruling fails here, as this one did the
# first time (merged-tree make test on 67e40b9).
if [ "$c_plain" = "10" ] && [ "$c_cf" = "200" ] && [ "$c_san" = "200" ] \
   && [ "$c_env" = "2" ] && [ "$c_envs" = "22" ]; then
    ok "D45 CPU budget (the PRIMARY bound): 10s plain / 200s sanitizer (D45 fourth addendum), GENCPU/GENCPU_SAN overrides — load-resilient (CPU inflation under contention tops out ~2x, measured; wall stretches unboundedly)"
else
    bad "D45 CPU budget wrong: plain=$c_plain cflags=$c_cf sanflags=$c_san env=$c_env envsan=$c_envs (expected 10/200/200/2/22 -- D45 fourth addendum)"
fi
if [ "$b_env" = "9" ] && [ "$b_envs" = "99" ]; then
    ok "D45 budgets: GENTIMEOUT / GENTIMEOUT_SAN override, per the ruling's slow-box escape"
else
    bad "D45 env overrides wrong: GENTIMEOUT->$b_env GENTIMEOUT_SAN->$b_envs"
fi

# ---- 1b. the same, for PCREC's OWN invocation (R23 V1) -------------------
#
# The harness's pcrec invocation carried a bare hardcoded `timeout 60` that
# did not scale with the axis, which is the gap the K18 rewrite folded into
# this file. Checked here for the reason section 1 exists at all: a budget
# nothing asserts is a budget that quietly becomes a literal again. Hermetic
# in the same way and for the same reason.
paxis() {  # paxis <GENCFLAGS> <CFLAGS> <SANFLAGS> <TSANFLAGS> <PCRECTIMEOUT> <PCRECTIMEOUT_SAN>
    GENCFLAGS="$1" CFLAGS="$2" SANFLAGS="$3" TSANFLAGS="$4" \
    PCRECTIMEOUT="$5" PCRECTIMEOUT_SAN="$6" pcrec_timeout_secs
}
p_plain="$(paxis '-O1 -std=gnu11' '' '' '' '' '')"
p_cf="$(paxis '-O1' '-fsanitize=address' '' '' '' '')"
p_san="$(paxis '-O1' '' '-fsanitize=undefined' '' '' '')"
p_env="$(paxis '-O1' '' '' '' 7 '')"
p_envs="$(paxis '-fsanitize=address' '' '' '' '' 77)"
if [ "$p_plain" = "20" ] && [ "$p_cf" = "60" ] && [ "$p_san" = "60" ] \
   && [ "$p_env" = "7" ] && [ "$p_envs" = "77" ]; then
    ok "R23 V1: pcrec's OWN invocation budget is axis-aware too (20s plain, 60s sanitizer, PCRECTIMEOUT/PCRECTIMEOUT_SAN overrides) — not the hardcoded 60 it used to carry"
else
    bad "pcrec budget wrong: plain=$p_plain cflags=$p_cf sanflags=$p_san env=$p_env envsan=$p_envs (expected 20/60/60/7/77)"
fi
if grep -qE 'timeout[ \t]+[0-9]+[ \t]+"\$PCREC"' "$ROOT_DIR/tests/harness/run.sh"; then
    bad "R23 V1: tests/harness/run.sh has gone back to a hand-rolled numeric timeout on pcrec's own invocation"
else
    ok "R23 V1: no hand-rolled numeric timeout remains on pcrec's own invocation in the harness"
fi
# ...and the same for the harness's per-cell MATCHER run, which carried a
# hardcoded `timeout 10` from before D45 (axis-blind: sanitizer cells shared
# the plain budget) until the twenty-fifth session routed it through
# gen_run_secs.
if grep -qE 'timeout[ \t]+[0-9]+[ \t]+"\$bdir/t"' "$ROOT_DIR/tests/harness/run.sh"; then
    bad "gen_run: tests/harness/run.sh has gone back to a hand-rolled numeric timeout on the per-cell matcher run"
else
    ok "gen_run: the harness's per-cell matcher run reads the shared run budget, not a hand-rolled number"
fi

# ---- 1c. the same, for EXECUTION of generated matchers (gen_run) ---------
#
# The twenty-fifth session's addition: D45 bounded every COMPILE and nothing
# bounded EXECUTION, so a merely-slow matcher read as a hang (nine battery
# minutes, 2026-08-15, tests/vm/CLAUDE.md). Same rule, same shape, same
# hermeticity reasoning as sections 1/1b.
raxis() {  # raxis <GENCFLAGS> <CFLAGS> <SANFLAGS> <TSANFLAGS> <GENRUNTIMEOUT> <GENRUNTIMEOUT_SAN>
    GENCFLAGS="$1" CFLAGS="$2" SANFLAGS="$3" TSANFLAGS="$4" \
    GENRUNTIMEOUT="$5" GENRUNTIMEOUT_SAN="$6" gen_run_secs
}
r_plain="$(raxis '-O1 -std=gnu11' '' '' '' '' '')"
r_cf="$(raxis '-O1' '-fsanitize=address' '' '' '' '')"
r_san="$(raxis '-O1' '' '-fsanitize=undefined' '' '' '')"
r_env="$(raxis '-O1' '' '' '' 3 '')"
r_envs="$(raxis '-fsanitize=address' '' '' '' '' 33)"
if [ "$r_plain" = "10" ] && [ "$r_cf" = "60" ] && [ "$r_san" = "60" ] \
   && [ "$r_env" = "3" ] && [ "$r_envs" = "33" ]; then
    ok "gen_run budgets: matcher EXECUTION is axis-aware too (10s plain, 60s sanitizer, GENRUNTIMEOUT/GENRUNTIMEOUT_SAN overrides)"
else
    bad "gen_run budgets wrong: plain=$r_plain cflags=$r_cf sanflags=$r_san env=$r_env envsan=$r_envs (expected 10/60/60/3/33)"
fi

# ---- 2. the wrapper FIRES, and says so ----------------------------------
#
# A real artifact, deliberately near the compiler-side cap, under a
# deliberately tiny budget. Using a real one matters: a `sleep` stub would
# prove `timeout` works, not that this wrapper is wired into a compile.
#
# HERMETIC for the same reason as section 1 — this scenario is "the plain axis
# with a 1s budget", and inheriting an ambient `-fsanitize=` would silently
# make the budget 60s and the compile succeed, turning a positive control into
# a vacuous pass on exactly the axes it most needs to hold.
#
# `--harness=no-revdet` IS WHAT MAKES THIS ARTIFACT SLOW, and it is not optional
# ([ENG-BREP] rung-select, 2026-08-16). `((a)|b){0,64}c` was slow because the VM
# emitter REPLICATED its body sixty-four times (1,939 lines, 2.3 s at -O2); the
# reverse-deterministic rung emits it as ONE body copy in 293 lines and 0.12 s,
# and this control went green-because-fast — a positive control that stopped
# controlling anything. That is exactly D46's own motivating scenario ("an
# optimization added ABOVE a strategy un-tests the strategy below it unless the
# harness can pin the selection"), reached here rather than in the rung's own
# tests, and the fix is D46's: PIN THE SELECTION. Denying the rung puts the
# quantifier back on the frames rung, where replication is what this control has
# always been made of.
#
# THE NEXT RUNG DOWN THE LADDER WILL MEET THIS AGAIN. Counter-K is the strategy
# that replaces replication for exactly this shape, so when it lands this line
# needs its denial too, or the control goes quiet a second time.
#
# IT LANDED, AND IT DID (2026-08-17, the counter-K lane). The prediction above
# was exact: with the counter rung selecting, this artifact fell to 398 lines
# and the size floor below fired — naming the cause, which is the whole reason
# the floor exists rather than the section simply reading as "the budget is not
# wired". `--harness=no-counter` joins `--harness=no-revdet` for the same reason and by the same
# rule: this control is MADE OF replication, so every strategy that replaces
# replication for this shape has to be denied for the control to keep
# controlling anything.
#
# AND AGAIN, ONE MORE TIME, IN A FORM THE SIZE FLOOR STRUCTURALLY CANNOT SEE
# (2026-08-17, the [M4.6d] MRL lane). MINIMUM-REMAINING-LENGTH pruning is not a
# rung and replaces no replication — this artifact is still 64 copies — but the
# `c` in the follow gives every optional copy a cut-before-push test, and gcc
# -O2 turns out to find the resulting control flow far cheaper: 2.45 s of CPU
# became 0.88 s, on an artifact that grew from 2,157 to 2,244 LINES. So the
# control went green-because-fast for the third time, and the SIZE FLOOR below
# could not fire, because the artifact got BIGGER while getting cheaper.
#
# The lesson, which is worth more than the fix: the floor guards the mechanism
# this control was absorbed by TWICE (a strategy shrinking the artifact) and is
# blind to the one that absorbed it the third time. A CPU floor would be the
# general guard and is not added here, because a wall/CPU number measured on
# one box is exactly the thing D45 spent three revisions learning not to pin.
# What is added is the denial, per the rule above, plus this paragraph so the
# fourth occurrence is recognised rather than re-diagnosed.
#
# `--harness=no-length-prune` therefore joins the two denials, and the ladder plus the
# bound are now all denied for this shape.
mkdir -p "$WORKDIR/slow"
if ! pcrec_run "$PCREC" -p rx --harness=no-revdet --harness=no-counter --harness=no-length-prune \
        -o "$WORKDIR/slow/gen.c" --pattern '((a)|b){0,64}c' >/dev/null 2>&1; then
    bad "gen-timeout: could not build the positive-control artifact"
elif [ "$(wc -l < "$WORKDIR/slow/gen.c")" -lt 1000 ]; then
    # A SIZE FLOOR, so the next time a strategy quietly absorbs this shape the
    # failure names the cause instead of reading as "the budget is not wired".
    bad "gen-timeout: the positive-control artifact is only $(wc -l < "$WORKDIR/slow/gen.c") lines — it is no longer big enough to exceed a 1s CPU budget, so some emission strategy has absorbed it and this control needs that strategy denied too"
else
    # (a) CPU fire: a real compile that needs >1s of CPU, under GENCPU=1 with
    # a generous wall — the CPU budget must kill it and say CPU, not wall.
    # The rc is the gcc DRIVER's own report of cc1's SIGXCPU death (measured
    # 1 or 4 depending on how gcc words it), so the assertion is on the
    # diagnostic, plus rc != 124 (it must NOT read as a wall timeout).
    if GENCFLAGS='-O2 -std=gnu11' CFLAGS='' SANFLAGS='' TSANFLAGS='' \
       GENCPU=1 GENCPU_SAN='' GENTIMEOUT=60 GENTIMEOUT_SAN='' \
       gen_cc "the positive control" "$CC" -O2 -std=gnu11 -c -o /dev/null "$WORKDIR/slow/gen.c"; then
        bad "gen-timeout: a compile that must exceed a 1s CPU budget returned SUCCESS — the CPU limit is not being applied"
    else
        rc=$?
        if [ "$rc" -eq 124 ]; then
            bad "gen-timeout: the over-CPU-budget compile was reported as a WALL timeout (124) — the two bounds are confused"
        elif printf '%s' "$GEN_CC_LOG" | grep -q 'D45 CPU BUDGET' \
             && printf '%s' "$GEN_CC_LOG" | grep -q 'the positive control' \
             && printf '%s' "$GEN_CC_LOG" | grep -q 'GENCPU'; then
            ok "gen-timeout: an over-CPU-budget compile FAILS with a diagnostic naming the case, the CPU clock, and the override (never a hang)"
        else
            bad "gen-timeout: CPU control fired (rc=$rc) but the diagnostic is wrong: $GEN_CC_LOG"
        fi
    fi
    # (b) wall backstop WIRED: same real compile, GENTIMEOUT=1 with a
    # generous CPU budget — coreutils timeout must fire and the diagnostic
    # must say BACKSTOP. (A working compile hitting the backstop is the
    # verdict-mislabel geometry the defaults are sized to avoid; here it is
    # forced deliberately, as a WIRING control, because a genuinely blocked
    # compile cannot be staged with a real artifact.)
    if GENCFLAGS='-O2 -std=gnu11' CFLAGS='' SANFLAGS='' TSANFLAGS='' \
       GENCPU=999 GENCPU_SAN='' GENTIMEOUT=1 GENTIMEOUT_SAN='' \
       gen_cc "the backstop control" "$CC" -O2 -std=gnu11 -c -o /dev/null "$WORKDIR/slow/gen.c"; then
        bad "gen-timeout: a compile that must exceed a 1s wall backstop returned SUCCESS — the backstop is not wired"
    else
        rc=$?
        if [ "$rc" -ne 124 ]; then
            bad "gen-timeout: the backstop control returned $rc, not 124"
        elif printf '%s' "$GEN_CC_LOG" | grep -q 'D45 WALL BACKSTOP'; then
            ok "gen-timeout: the wall backstop is wired through a real compile and its diagnostic says BACKSTOP (stuck), not work"
        else
            bad "gen-timeout: backstop fired but the diagnostic is wrong: $GEN_CC_LOG"
        fi
    fi
fi

# ---- 2b. gen_run FIRES on a real over-budget RUN -------------------------
#
# A REAL generated matcher whose execution is budget-bound to a few seconds:
# `(a*)*b` under --engine=vm with a step budget sized so the run takes ~5 s
# NATURALLY (measured 4.6 s at --step-budget=400000000 on 'a'x200, ending in
# an honest err_steps) — so if the wrapper silently stopped killing, this
# control still terminates instead of hanging the section. A sleep stub would
# prove watchdog works (scripts/test_watchdog.sh already does); a real
# artifact proves the wrapper is WIRED into a matcher execution.
#
# There is deliberately NO memory-kill (122) sibling control here: a generated
# matcher is allocation-free by construction, so no real artifact can runaway
# on RSS — the 122 path's positive control lives in scripts/test_watchdog.sh
# (case 5), and gen_run adds only the budget selection this section covers.
#
# -fno-req-byte: [OPT-REQBYTE] (src/facts/req.c) stamps a whole-window
# memchr for this pattern's one required byte ('b'), which the 200-'a'
# subject deliberately never carries — with the axis on, that pre-check
# answers nomatch in microseconds and the artifact never reaches the ~5s
# VM run this control needs ([MECH-REACH]). Deny it so the slow run is real.
mkdir -p "$WORKDIR/slowrun"
slow_subj="$(printf 'a%.0s' $(seq 200))"
if ! pcrec_run "$PCREC" -p rx --engine=vm -fno-req-byte --step-budget=400000000 \
        -o "$WORKDIR/slowrun/gen.c" --pattern '(a*)*b' >/dev/null 2>&1 \
   || ! gen_cc "the run positive control" "$CC" -O1 -std=gnu11 \
        -I "$WORKDIR/slowrun" -o "$WORKDIR/slowrun/t" \
        "$ROOT_DIR/tests/vm/vm_driver.c" "$WORKDIR/slowrun/gen.c"; then
    bad "gen-run: could not build the run positive-control artifact"
else
    # (a) CPU fire: the artifact spins CPU by construction, so under GENCPU=1
    # with a generous wall it must die by cpukill (123), not timeout.
    run_out="$(GENCFLAGS='-O1 -std=gnu11' CFLAGS='' SANFLAGS='' TSANFLAGS='' \
        GENCPU=1 GENCPU_SAN='' GENRUNTIMEOUT=30 GENRUNTIMEOUT_SAN='' \
        WATCHDOG_SECTION=gen-timeout WATCHDOG_LOG="$WORKDIR/wd.log" \
        gen_run "the run cpu control" "$WORKDIR/slowrun/t" "$slow_subj" 2>"$WORKDIR/wd.err")"
    rc=$?
    if [ "$rc" -ne 123 ]; then
        bad "gen-run: a run that must exceed a 1s CPU budget returned $rc, not 123 (output: '$run_out')"
    elif ! grep -q "verdict=cpukill" "$WORKDIR/wd.log" 2>/dev/null; then
        bad "gen-run: CPU control killed with 123 but the log verdict is not cpukill: $(tail -c 300 "$WORKDIR/wd.log" 2>/dev/null)"
    else
        ok "gen-run: an over-CPU-budget matcher EXECUTION is killed with 123 and verdict=cpukill — load-independent, a real artifact"
    fi
    # (b) wall fire: same artifact under GENRUNTIMEOUT=1 with a generous CPU
    # budget — the wall bound must fire with 124/verdict=timeout.
    run_out="$(GENCFLAGS='-O1 -std=gnu11' CFLAGS='' SANFLAGS='' TSANFLAGS='' \
        GENCPU=999 GENCPU_SAN='' GENRUNTIMEOUT=1 GENRUNTIMEOUT_SAN='' \
        WATCHDOG_SECTION=gen-timeout WATCHDOG_LOG="$WORKDIR/wd.log" \
        gen_run "the run positive control" "$WORKDIR/slowrun/t" "$slow_subj" 2>"$WORKDIR/wd.err")"
    rc=$?
    if [ "$rc" -ne 124 ]; then
        bad "gen-run: a run that must exceed a 1s wall budget returned $rc, not 124 — the wrapper is not applying the run timeout (output: '$run_out')"
    elif ! grep -q "verdict=timeout" "$WORKDIR/wd.log" 2>/dev/null \
         || ! grep -q "the run positive control" "$WORKDIR/wd.log" 2>/dev/null; then
        bad "gen-run: fired with 124 but the watchdog log line is missing or does not name the case: $(tail -c 300 "$WORKDIR/wd.log" 2>/dev/null)"
    else
        ok "gen-run: an over-wall-budget matcher EXECUTION is killed with 124 and a log line naming the case (never a hang) — a real artifact, budget-bound so the control terminates even if the wrapper breaks"
    fi
fi

# ...and an ordinary run is untouched, hermetically on the plain axis.
if [ -x "$WORKDIR/slowrun/t" ]; then
    fast_out="$(GENCFLAGS='-O1 -std=gnu11' CFLAGS='' SANFLAGS='' TSANFLAGS='' \
        GENRUNTIMEOUT='' GENRUNTIMEOUT_SAN='' \
        WATCHDOG_SECTION=gen-timeout WATCHDOG_LOG="$WORKDIR/wd.log" \
        gen_run "the run pass-through control" "$WORKDIR/slowrun/t" 'aaab')"
    fast_rc=$?
    # 'match 0 4 3 3' is oracle-verified: python re.match(r'(a*)*b','aaab')
    # gives span (0,4), span(1) (3,3) — the last (a*) iteration is empty.
    if [ "$fast_rc" -eq 0 ] && [ "$fast_out" = "match 0 4 3 3" ]; then
        ok "gen-run: an ordinary run passes through untouched (stdout intact, exit 0, inside the budget)"
    else
        bad "gen-run: ordinary run disturbed under the wrapper: rc=$fast_rc out='$fast_out'"
    fi
fi

# ---- 3. an ordinary failure is NOT reported as a timeout -----------------
#
# 124 is `timeout`'s status and is checked exactly. A compiler that fails to
# compile, segfaults, or is OOM-killed must pass its own status through, or the
# reader goes looking for a slow machine instead of the real fault -- and this
# tree HAS such a case: K7's `a{0,65535}` is SIGKILLed for memory.
printf 'this is not C\n' > "$WORKDIR/bad.c"
if gen_cc "a deliberate syntax error" "$CC" -c -o /dev/null "$WORKDIR/bad.c"; then
    bad "gen-timeout: a file that cannot compile returned SUCCESS"
elif [ "$?" -eq 124 ]; then
    bad "gen-timeout: an ordinary compile ERROR was reported as a timeout"
elif printf '%s' "$GEN_CC_LOG" | grep -qi 'error'; then
    ok "gen-timeout: an ordinary compile error passes the compiler's own status and output through, NOT a timeout"
else
    bad "gen-timeout: compile error lost the compiler's output: $GEN_CC_LOG"
fi

# ---- 4. a normal compile is untouched ------------------------------------
mkdir -p "$WORKDIR/fast"
if pcrec_run "$PCREC" -p rx -o "$WORKDIR/fast/gen.c" --pattern 'a(b|c)+d' >/dev/null 2>&1 \
   && gen_cc "a normal artifact" "$CC" -O1 -std=gnu11 -Wall -Wextra -Werror \
             -c -o /dev/null "$WORKDIR/fast/gen.c"; then
    ok "gen-timeout: an ordinary generated artifact compiles inside the budget with the wrapper in place"
else
    bad "gen-timeout: an ordinary artifact failed under the wrapper: $GEN_CC_LOG"
fi

# ---- 5. COVERAGE: every generated-C compile site routes through it -------
#
# The check that survives future work. D45 names the suites; this asserts each
# one actually sources the helper, so a compile site added later without it is
# caught here rather than by the next multi-hour hang.
missing=""
for f in tests/harness/run.sh tests/cli/run_cli_tests.sh \
         tests/codegen/run_codegen_tests.sh tests/codegen/run_ir_listing.sh \
         tests/vm/run_vm_tests.sh tests/registry/run_pc4.sh \
         tests/thread/run_thread_tests.sh tests/possessify/run_possdiff.sh; do
    grep -q 'gen_timeout\.sh' "$ROOT_DIR/$f" || missing="$missing $f"
done
if [ -z "$missing" ]; then
    ok "D45 coverage: all 8 shell suites that compile generated C source the shared helper"
else
    bad "D45 coverage: these compile generated C but do not source tests/lib/gen_timeout.sh:$missing"
fi
# EXECUTION coverage (twenty-fifth session): suites that RUN generated
# matchers route the run through gen_run (shell) or read the run budget from
# this file (python inner loops, where a per-run watchdog's startup cost
# would multiply the sweep's runtime — the number is shared even where the
# wrapper is not). This list grows as suites adopt the run bound; a suite
# listed here that drops the helper is caught the same way section 5's
# compile list catches it.
runmissing=""
for f in tests/vm/run_vm_tests.sh tests/possessify/run_possdiff.sh \
         tests/possessify/run_possessify_tests.sh tests/codegen/run_ir_listing.sh \
         tests/thread/run_thread_tests.sh tests/cli/run_cli_tests.sh \
         tests/registry/run_pc4.sh; do
    grep -q 'gen_run ' "$ROOT_DIR/$f" || runmissing="$runmissing $f"
done
grep -q 'runsecs' "$ROOT_DIR/tests/vm/vm_oracle.py" \
    || runmissing="$runmissing tests/vm/vm_oracle.py(runsecs)"
grep -q 'runsecs' "$ROOT_DIR/tests/fuzz/fuzz.py" \
    || runmissing="$runmissing tests/fuzz/fuzz.py(runsecs)"
if [ -z "$runmissing" ]; then
    ok "gen_run coverage: the wired suites route matcher EXECUTION through the shared run budget"
else
    bad "gen_run coverage: these no longer route matcher execution through the shared budget:$runmissing"
fi

# the two python suites take the SAME number from the SAME file rather than
# re-deriving the rule
pymissing=""
for f in tests/vm/vm_oracle.py tests/fuzz/fuzz.py; do
    grep -q 'gen_timeout\.sh' "$ROOT_DIR/$f" || pymissing="$pymissing $f"
done
if [ -z "$pymissing" ]; then
    ok "D45 coverage: both python suites read the budget from tests/lib/gen_timeout.sh (one rule, not one per language)"
else
    bad "D45 coverage: these python suites do not read the shared budget:$pymissing"
fi
# ...and no compile OF GENERATED CODE still carries a hand-rolled timeout,
# which is how the tree looked before D45: three different numbers in three
# files, none of them shared.
#
# The rule has to be precise about "generated", or it flags the wrong things.
# It did on its first run: tests/thread's TS-3 builds libpcrec ITSELF under
# TSan, which is compiler-axis code and outside D45's scope, and a broad grep
# called that a violation. So the scan joins backslash continuations and keeps
# only commands that actually name a generated source. tests/bench is excluded
# for a different and stronger reason: its timeouts ARE its measurement (it
# reports DNF against a compile-time budget), so replacing them with a shared
# one would delete the instrument.
stray="$(for f in $(find "$ROOT_DIR/tests" -name '*.sh' -not -path '*/bench/*'); do
    awk -v F="$f" '
        { line = line $0 }
        /\\$/ { sub(/\\$/, "", line); next }
        { if (line ~ /timeout[ \t]+[0-9]+[ \t]+"?\$\{?CC/ && line ~ /gen[a-z_]*\.c/)
              printf "%s: %s\n", F, substr(line, 1, 100)
          line = "" }
    ' "$f"
done)"
if [ -z "$stray" ]; then
    ok "D45: no compile of GENERATED code still carries a hand-rolled timeout (tests/bench excluded: its budgets ARE its measurement)"
else
    bad "D45: hand-rolled timeouts on generated-code compiles remain:
$stray"
fi

# ---- 6. gen_cell: a hang on an EMPTY-expected cell is a FAIL (r176 GB-2) ---
# The old per-cell shape got="$("$TIMEOUT_BIN" N bin ...)" turned a hang into
# an empty answer, which PASSES wherever the expected answer is empty. gen_cell
# prints a TIMED OUT line instead, so no expected value can match it.
cell_stub="$WORKDIR/cell_loop"
printf '#!/bin/sh\nwhile :; do :; done\n' > "$cell_stub"; chmod +x "$cell_stub"
cell_ok="$WORKDIR/cell_ok"
printf '#!/bin/sh\nprintf "0,2"\n' > "$cell_ok"; chmod +x "$cell_ok"
old_got="$(GENRUNTIMEOUT=1 GENRUNTIMEOUT_SAN=1 "$TIMEOUT_BIN" "$(GENRUNTIMEOUT=1 GENRUNTIMEOUT_SAN=1 gen_run_secs)" "$cell_stub")"
new_got="$(GENRUNTIMEOUT=1 GENRUNTIMEOUT_SAN=1 gen_cell "$cell_stub" 2>/dev/null)"; new_rc=$?
ok_got="$(gen_cell "$cell_ok")"
if [ -z "$old_got" ] && [ "$new_got" != "" ] && [ "$new_rc" -eq 124 ] \
   && case "$new_got" in "TIMED OUT after 1s: "*) true;; *) false;; esac \
   && [ "$ok_got" = "0,2" ]; then
    ok "gen_cell: a looping cell prints TIMED OUT (rc 124), where the old shape read it as the empty answer; a normal cell is untouched"
else
    bad "gen_cell: old=[$old_got] new=[$new_got] rc=$new_rc ok=[$ok_got] (want old empty, new 'TIMED OUT after 1s: ...' rc 124, ok '0,2')"
fi

# ---- 7. EXECUTION census: no compiled generated matcher/driver runs bare ----
# tests/lib/scan_bare_exec.py scans every shell file under tests/ and scripts/
# for a binary built from generated code (gen_cc, a pcrec output, gen*.c/.o)
# that is later run at command position with no gen_run/gen_cell/$TIMEOUT_BIN in
# front. Allowlist: tests/lib/bare_exec_allowlist.tsv (reasoned rows; goal empty).
# Drilled here: a planted bare site in a scratch tree must be CAUGHT.
census_out="$(python3 -I "$ROOT_DIR/tests/lib/scan_bare_exec.py" "$ROOT_DIR" "$ROOT_DIR/tests/lib/bare_exec_allowlist.tsv" 2>&1)"
if [ -z "$census_out" ]; then
    ok "execution census: every compiled generated matcher/driver in tests/ and scripts/ runs under a bound (allowlist rows: $(grep -vc '^#' "$ROOT_DIR/tests/lib/bare_exec_allowlist.tsv"), each with a reason)"
else
    bad "execution census: bare executions of generated binaries:
$census_out"
fi
plant="$WORKDIR/plant"; mkdir -p "$plant/tests/x"
cat > "$plant/tests/x/run_x.sh" <<'PLANT'
gen_cc "x" "$CC" -O1 -o "$d/t" "$d/gen.c" driver.c
got="$("$d/t" "$subj")"
PLANT
planted="$(python3 -I "$ROOT_DIR/tests/lib/scan_bare_exec.py" "$plant" /dev/null 2>&1)"
cat > "$plant/tests/x/run_x.sh" <<'PLANT'
gen_cc "x" "$CC" -O1 -o "$d/t" "$d/gen.c" driver.c
got="$(gen_cell "$d/t" "$subj")"
PLANT
cleaned="$(python3 -I "$ROOT_DIR/tests/lib/scan_bare_exec.py" "$plant" /dev/null 2>&1)"
if [ -n "$planted" ] && [ -z "$cleaned" ]; then
    ok "execution census drill: a planted bare run is caught, the gen_cell form is clean"
else
    bad "execution census drill: planted=[$planted] cleaned=[$cleaned] (want a hit, then none)"
fi

# One plant per command position the scanner's docstring claims (r176b GBC-1):
# each must be caught on its own; a position the pattern misses reads green.
pos_miss=""
# The forms live in a heredoc (the scanner drops heredoc bodies as data), so
# this file does not trip the census it drills.
cat > "$plant/forms.txt" <<'FORMS'
if "$d/t" x; then :; fi
elif "$d/t" x; then :; fi
while "$d/t" x; do :; done
until "$d/t" x; do :; done
{ "$d/t" x; }
v=`"$d/t" x`
time "$d/t" x
exec "$d/t" x
env -i FOO=1 "$d/t" x
FOO=1 BAR=2 "$d/t" x
! "$d/t" x
true && "$d/t" x
v=$("$d/t" x)
FORMS
while IFS= read -r form; do
    { echo 'gen_cc "x" "$CC" -O1 -o "$d/t" "$d/gen.c" driver.c'; echo "$form"; } > "$plant/tests/x/run_x.sh"
    if python3 -I "$ROOT_DIR/tests/lib/scan_bare_exec.py" "$plant" /dev/null >/dev/null 2>&1; then
        pos_miss="$pos_miss [$form]"
    fi
done < "$plant/forms.txt"
if [ -z "$pos_miss" ]; then
    ok "execution census drill: every claimed command position (if elif while until { backtick time exec env/VAR= ! && \$() is caught"
else
    bad "execution census drill: command positions the scanner misses:$pos_miss"
fi

# ---- 8. TEMP-ROOT census: every test script's scratch lands under the temp root ----
# tests/lib/scan_bare_tmp.py: a command-position `mktemp` (or an unrooted python
# tempfile call) in a file that does not source scripts/tmpdir.sh first lands in /tmp
# when the script is run directly instead of under make; a BARE call (no template)
# leaves the root on a Mac even then (K287). Allowlist:
# tests/lib/bare_tmp_allowlist.tsv (reasoned rows; goal empty). Each claimed
# form is plant-tested one by one (a plant the scanner passes = a blind form);
# the scanner itself was mutation-tested against these plants at r178b/r178c (r178 CHECK-4; harness not in the tree).
tcensus_out="$(python3 -I "$ROOT_DIR/tests/lib/scan_bare_tmp.py" "$ROOT_DIR" "$ROOT_DIR/tests/lib/bare_tmp_allowlist.tsv" 1500 250 300 2>&1)"; tcensus_rc=$?
if [ "$tcensus_rc" -eq 0 ]; then
    ok "temp-root census: no bare call, and every mktemp / python tempfile site in tests/ scripts/ memfn/ tools/ examples/ is rooted under scripts/tmpdir.sh (${tcensus_out##*: }; allowlist rows: $(grep -vc '^#' "$ROOT_DIR/tests/lib/bare_tmp_allowlist.tsv"))"
else
    bad "temp-root census: unrooted temp sites (rc $tcensus_rc):
$tcensus_out"
fi
tplant="$WORKDIR/tplant"; mkdir -p "$tplant/tests/x" "$tplant/scripts"
: > "$tplant/scripts/tmpdir.sh"    # the target a correct `$(dirname "$0")/../../scripts/tmpdir.sh` resolves to
tmiss=""; tfalse=""
tscan() {    # the plants spell the command @MK@, so that this file holds no bare call of its own
    find "$tplant" -type f ! -name '*forms.txt' -exec python3 -I -c 'import sys
for p in sys.argv[1:]:
    s = open(p).read()
    if "@MK@" in s: open(p, "w").write(s.replace("@MK@", "mk" "temp"))' {} +
    python3 -I "$ROOT_DIR/tests/lib/scan_bare_tmp.py" "$tplant" "${1:-/dev/null}" >/dev/null 2>&1
}
# shell forms that MUST be caught (file has no rooting line)
cat > "$tplant/shforms.txt" <<'FORMS'
d=$(@MK@ -d)
d="$(@MK@ -d "${TMPDIR:-/tmp}/x.XXXXXX")"
d=`@MK@ -d`
f=$(@MK@ "${TMPDIR:-/var/tmp}/x.XXXXXX")
if @MK@ -d >/dev/null; then :; fi
elif @MK@ -d >/dev/null; then :; fi
while @MK@ -d >/dev/null; do :; done
until @MK@ -d >/dev/null; do :; done
if true; then @MK@ -d; fi
for i in 1; do @MK@ -d; done
if false; then :; else @MK@ -d; fi
{ @MK@ -d; }
( @MK@ -d )
time @MK@ -d
exec @MK@ -d
env -i FOO=1 @MK@ -d
FOO=1 BAR=2 @MK@ -d
! @MK@ -d
true && @MK@ -d
true || @MK@ -d
echo x | @MK@ -d
true; @MK@ -d
a=$(@MK@); b=$(@MK@)
a=$(@MK@ -p "$r"); b=$(@MK@)
d=$(@MK@ -d -p "${TMPDIR:-/var/tmp}" x.XXXXXX)
d=$(@MK@ -d -p "$TMPDIR")
d=$(@MK@ -d -p /tmp)
d=$(@MK@ -d -p "${ROOT:-/tmp}")
d=$(@MK@ -d --tmpdir)
d=$(@MK@ -d --tmpdir="${TMPDIR:-/tmp}")
d=$(@MK@ -d "$TMPDIR/x.XXXXXX")
d=$(@MK@ -d "$TMPDIR/x.XXXXXX"); . "$(dirname "$0")/../../scripts/tmpdir.sh"
. ./lib.sh; d=$(@MK@ -d "$TMPDIR/x.XXXXXX")
. "$(dirname "$0")/../../tmpdir.sh"; d=$(@MK@ -d "$TMPDIR/x.XXXXXX")
. "$(dirname "${BASH_SOURCE[0]}")/../../tmpdir.sh"; d=$(@MK@ -d "$TMPDIR/x.XXXXXX")
echo "a #b"; d=$(@MK@ -d)
d=$(@MK@ "$r/x.XXXXXX" -p "$TMPDIR")
d=$(@MK@ -d >"$f"; cp -p "$r" y)
d=$(@MK@ "${TMPDIR:-/tmp}/x.XXXXXX" 2> "$e")
d=$(@MK@ -d -p "${TMPDIR%/}")
d=$(@MK@ -d "${TMPDIR%/}/x.XXXXXX")
d=$(@MK@ -d -p "${TMPDIR:=/tmp}")
d=$(@MK@ -d "${TMPDIR:=/tmp}/x.XXXXXX")
d=$(@MK@ -d -p "${R:-${TMPDIR:-/tmp}}")
d=$(@MK@ -d "${R:-${TMPDIR:-/tmp}}/x.XXXXXX")
d=$(@MK@ -d -p "${R:-${S:-/tmp/y}}")
d=$(@MK@ -d -p"$TMPDIR")
d=$(@MK@ -dp/tmp/x)
d=$(@MK@ -d -p "${R:=${TMPDIR:-/tmp}}")
FORMS
while IFS= read -r form; do
    printf '%s\n' "$form" > "$tplant/tests/x/run_x.sh"
    if tscan; then
        tmiss="$tmiss [$form]"
    fi
done < "$tplant/shforms.txt"
# shell forms that MUST pass: rooted before (every rooting position), explicit root, comments
cat > "$tplant/okforms.txt" <<'FORMS'
. "$(dirname "$0")/../../scripts/tmpdir.sh"; d=$(@MK@ -d "$TMPDIR/x.XXXXXX")
source "$(dirname "$0")/../../scripts/tmpdir.sh"; d=$(@MK@ -d "$TMPDIR/x.XXXXXX")
true; . "$(dirname "$0")/../../scripts/tmpdir.sh"; d=$(@MK@ -d "$TMPDIR/x.XXXXXX")
true && . "$(dirname "$0")/../../scripts/tmpdir.sh"; d=$(@MK@ -d "$TMPDIR/x.XXXXXX")
if true; then . "$(dirname "$0")/../../scripts/tmpdir.sh"; d=$(@MK@ -d "$TMPDIR/x.XXXXXX"); fi
for i in 1; do . "$(dirname "$0")/../../scripts/tmpdir.sh"; d=$(@MK@ -d "$TMPDIR/x.XXXXXX"); done
d=$(@MK@ -d -p "$root")
d=$(@MK@ -d --tmpdir="$root")
d=$(@MK@ -dp "$root")
d=$(@MK@ -d -p "${ROOT:-/var/x}")
d=$(@MK@ -d -p /var/tmp/foo)
d=$(@MK@ -d "$root/x.XXXXXX")
# d=$(@MK@ -d) in a comment
echo hi  # d=$(@MK@ -d) in a trailing comment
. "$(dirname "${BASH_SOURCE[0]}")/../../scripts/tmpdir.sh"; d=$(@MK@ -d "$TMPDIR/x.XXXXXX")
. "$(dirname "${BASH_SOURCE[0]:-$0}")/../../scripts/tmpdir.sh"; d=$(@MK@ -d "$TMPDIR/x.XXXXXX")
a=(@MK@ -d)
d=$(@MK@ -dp /var/tmp/foo)
d=$(mktemp_helper -d)
d=$(@MK@ -d -p"$root")
d=$(@MK@ -d -p/var/tmp/x)
d=$(@MK@ -dp"${ROOT:-/var/x}")
d=$(@MK@ -d -p "${R:-${S:-/var/x}}")
d=$(@MK@ -d -p "${R%/}")
FORMS
while IFS= read -r form; do
    printf '%s\n' "$form" > "$tplant/tests/x/run_x.sh"
    if ! tscan; then
        tfalse="$tfalse [$form]"
    fi
done < "$tplant/okforms.txt"
# order: a rooting line AFTER the first site does not root it
printf 'd=$(@MK@ -d "$TMPDIR/x.XXXXXX")\n. "$(dirname "$0")/../../scripts/tmpdir.sh"\n' > "$tplant/tests/x/run_x.sh"
tscan && tmiss="$tmiss [rooting after the site]"
printf '. "$(dirname "$0")/../../scripts/tmpdir.sh"\nd=$(@MK@ -d "$TMPDIR/x.XXXXXX")\n' > "$tplant/tests/x/run_x.sh"
tscan || tfalse="$tfalse [rooting on its own line before the site]"
# a rooting line whose target is missing roots nothing, even with no site at all
printf '. "$(dirname "$0")/../../tmpdir.sh"\n:\n' > "$tplant/tests/x/run_x.sh"
tscan && tmiss="$tmiss [rooting line sourcing a missing tmpdir.sh, no site]"
rm -f "$tplant/tests/x/run_x.sh"
# scope: the scripts/ walk, the .test suffix, an extensionless file by shebang (sh and python)
printf 'd=$(@MK@ -d)\n' > "$tplant/scripts/y.sh"; tscan && tmiss="$tmiss [scripts/*.sh]"; rm -f "$tplant/scripts/y.sh"
printf 'd=$(@MK@ -d)\n' > "$tplant/scripts/y.test"; tscan && tmiss="$tmiss [scripts/*.test]"; rm -f "$tplant/scripts/y.test"
printf 'd=$(@MK@ -d)\n' > "$tplant/tests/x/y.test"; tscan && tmiss="$tmiss [tests/*.test]"; rm -f "$tplant/tests/x/y.test"
printf '#!/bin/bash\nd=$(@MK@ -d)\n' > "$tplant/scripts/noext"; tscan && tmiss="$tmiss [extensionless sh by shebang, scripts/]"; rm -f "$tplant/scripts/noext"
printf '#!/usr/bin/env bash\nd=$(@MK@ -d)\n' > "$tplant/tests/x/noext"; tscan && tmiss="$tmiss [extensionless sh by shebang, tests/]"
printf '#!/usr/bin/env python3\nimport tempfile\nx = tempfile.mkdtemp()\n' > "$tplant/tests/x/noext"; tscan && tmiss="$tmiss [extensionless python by shebang]"
printf 'echo run under bash\nd=$(@MK@ -d)\n' > "$tplant/tests/x/noext"; tscan || tfalse="$tfalse [extensionless without a shebang is not scanned]"
rm -f "$tplant/tests/x/noext"
printf '#!/bin/bash\nd=$(@MK@ -d)\n' > "$tplant/tests/x/notes.md"; tscan || tfalse="$tfalse [a .md file is not scanned, shebang or not]"; rm -f "$tplant/tests/x/notes.md"
printf 'd=$(@MK@ -d)\n' > "$tplant/outside.sh"; ln -s ../../outside.sh "$tplant/tests/x/link.sh"; tscan || tfalse="$tfalse [a symlink is not scanned]"; rm -f "$tplant/tests/x/link.sh" "$tplant/outside.sh"
# python forms that MUST be caught / pass
for form in 'tempfile.mkdtemp()' 'tempfile.TemporaryDirectory()' 'tempfile.NamedTemporaryFile("w")' 'tempfile.mkstemp()' 'tempfile.TemporaryFile()' 'tempfile.SpooledTemporaryFile()' 'tempfile.mktemp()' 'tempfile.mkdtemp(dir=None)' 'tempfile.mkdtemp(dir=os.environ.get("TMPDIR"))' 'tempfile.mkdtemp(dir=os.getenv("TMPDIR"))' 'tempfile.mkdtemp(dir=tempfile.gettempdir())' 'tempfile.mkdtemp(dir=a or os.environ.get("TMPDIR"))' 'tempfile.mkdtemp(dir=os.environ.get("TMPDIR", "/tmp"))' 'tempfile.mkdtemp(dir=os.environ.get("TMPDIR", None))' 'tempfile.mkdtemp(dir=(None))' 'tempfile.mkdtemp(dir=os.environ["TMPDIR"])' 'tempfile.mkdtemp(prefix="x", dir=a if a else None)' 'tempfile.mkdtemp(dir=os.getenv("TMPDIR", tempfile.gettempdir()))' 'tempfile.mkdtemp(dir=os.path.join(base, os.environ["TMPDIR"]))'; do
    printf 'import os, tempfile\nx = %s\n' "$form" > "$tplant/tests/x/x.py"
    if tscan; then
        tmiss="$tmiss [py $form]"
    fi
done
for form in 'import tempfile as tf\nx = tf.mkdtemp()' 'from tempfile import mkdtemp\nx = mkdtemp()' 'import os, tempfile\n# PCREC_TMPDIR in a comment only\nx = tempfile.mkdtemp()' 'import tempfile\n# import pcrec_tmproot\nx = tempfile.mkdtemp()'; do
    printf "$form\n" > "$tplant/tests/x/x.py"
    if tscan; then
        tmiss="$tmiss [py $form]"
    fi
done
for form in 'import tempfile\nx = tempfile.mkdtemp(dir=base)' 'import tempfile\nx = tempfile.mkdtemp(dir = base)' 'import tempfile\nx = tempfile.mkdtemp(dir=base, prefix=None)' 'import tempfile\nx = tempfile.mkdtemp(dir=base) or None' 'import tempfile\nx = tempfile.mkdtemp(dir=os.path.join(base, "x"))' 'import tempfile\ntempfile.tempdir = "/v"\nx = tempfile.mkdtemp()' 'import os, tempfile\nR = os.environ["PCREC_TMPDIR"]\nx = tempfile.mkdtemp()' 'import os, sys, tempfile; sys.path.insert(0, "../lib"); import pcrec_tmproot\nx = tempfile.mkdtemp()' 'import tempfile\nfrom pcrec_tmproot import ROOT\nx = tempfile.mkdtemp()' 'import tempfile\nprint("tempfile.mkdtemp is banned")'; do
    printf "$form\n" > "$tplant/tests/x/x.py"
    if ! tscan; then
        tfalse="$tfalse [py $form]"
    fi
done
rm -f "$tplant/tests/x/x.py"
# ---- the BARE rule (K287): refused even after a rooting line, in every scanned place
rl='. "$(dirname "$0")/../../scripts/tmpdir.sh"'
for form in 'd=$(@MK@ -d)' 'f=$(@MK@)' 'd=`@MK@ -d`' 'd=$(@MK@ -q -d)' 'd=$(@MK@ -d >/dev/null)' 'd=$(@MK@ -d 2> "$e")' 'd=$(@MK@ -d -t x.XXXXXX)' 'd=$(@MK@ -t x)'; do
    printf '%s\n%s\n' "$rl" "$form" > "$tplant/tests/x/run_x.sh"
    tscan && tmiss="$tmiss [bare after rooting: $form]"
done
for form in 'd=$(@MK@ -d "$TMPDIR/tmp.XXXXXXXXXX")' 'f=$(@MK@ "$TMPDIR/tmp.XXXXXXXXXX")' 'd=$(@MK@ -u kXXXXXX)' 'd=$(@MK@ -d "$root/x.XXXXXX" 2>/dev/null)' 'd=$(@MK@ -d -p "$TMPDIR")'; do
    printf '%s\n%s\n' "$rl" "$form" > "$tplant/tests/x/run_x.sh"
    tscan || tfalse="$tfalse [templated after rooting: $form]"
done
printf '. "$root/tests/lib/keep_tmpdir.sh"\nd=$(@MK@ -d "$TMPDIR/x.XXXXXX")\n' > "$tplant/tests/x/run_x.sh"
tscan || tfalse="$tfalse [keep_tmpdir.sh roots]"
echo : > "$tplant/tests/x/run_x.sh"
mkdir -p "$tplant/memfn" "$tplant/tools" "$tplant/examples" "$tplant/.github/workflows"
for f in memfn/x.sh tools/x.sh examples/x.sh; do
    printf '#!/bin/bash\n%s\nd=$(@MK@ -d)\n' '. "$(dirname "$0")/../scripts/tmpdir.sh"' > "$tplant/$f"
    tscan && tmiss="$tmiss [bare in $f]"
    printf 'd=$(@MK@ -d "$TMPDIR/x.XXXXXX")\n' > "$tplant/$f"
    tscan && tmiss="$tmiss [unrooted template in $f]"
    echo : > "$tplant/$f"
done
printf 'import tempfile\nx = tempfile.mkdtemp()\n' > "$tplant/memfn/x.py"
tscan && tmiss="$tmiss [unrooted python in memfn/]"
echo pass > "$tplant/memfn/x.py"
for f in Makefile memfn/Makefile tests/x/a.mk; do
    printf 't:\n\t@d="$$(@MK@ -d)"; echo $$d\n' > "$tplant/$f"
    tscan && tmiss="$tmiss [bare in $f]"
    printf 't:\n\t@d="$$(@MK@ -d "$${TMPDIR}/x.XXXXXX")"; echo $$d\n' > "$tplant/$f"
    tscan || tfalse="$tfalse [templated in $f, which make roots]"
done
printf 'steps:\n  - run: |\n      d=$(@MK@ -d)\n' > "$tplant/.github/workflows/c.yml"
tscan && tmiss="$tmiss [bare in a workflow]"
echo '#' > "$tplant/.github/workflows/c.yml"
# relative templates (no -p), a --suffix argument that is not a template, a quote-holding trailing comment
cat > "$tplant/relforms.txt" <<'FORMS'
d=$(@MK@ -d tmp.XXXXXX)
d=$(@MK@ -d ./x.XXXXXX)
d=$(@MK@ -d --suffix .x)
d=$(@MK@ -d   # it's mine
d=$(@MK@ -d)   # it's mine
FORMS
while IFS= read -r form; do
    printf '%s\n%s\n' "$rl" "$form" > "$tplant/tests/x/run_x.sh"
    tscan && tmiss="$tmiss [after rooting: $form]"
done < "$tplant/relforms.txt"
cat > "$tplant/relokforms.txt" <<'FORMS'
d=$(@MK@ -d --suffix .x "$TMPDIR/x.XXXXXX")
d=$(@MK@ -d -p "$TMPDIR" x.XXXXXX)
d=$(@MK@ -d "$TMPDIR/x.XXXXXX")   # it's mine
FORMS
while IFS= read -r form; do
    printf '%s\n%s\n' "$rl" "$form" > "$tplant/tests/x/run_x.sh"
    tscan || tfalse="$tfalse [after rooting: $form]"
done < "$tplant/relokforms.txt"
# a wrong depth to keep_tmpdir.sh roots nothing
printf '. "$(dirname "$0")/../nowhere/keep_tmpdir.sh"\n:\n' > "$tplant/tests/x/run_x.sh"
tscan && tmiss="$tmiss [rooting line sourcing a missing keep_tmpdir.sh]"
echo : > "$tplant/tests/x/run_x.sh"
# C: the calls that ignore TMPDIR, in every scanned place; comments, strings and other names pass
mkdir -p "$tplant/cli" "$tplant/src" "$tplant/lib"
for f in tests/x/a.c memfn/a.c tools/a.h cli/a.c src/a.c lib/a.h; do
    for form in 'FILE *t = tmpfile();' 'FILE *t = tmpfile64();' 'char *p = tmpnam(NULL);' 'char *p = tempnam(0, "x");' 'x = 1; /* c */ t = tmpfile ();'; do
        printf '%s\n' "$form" > "$tplant/$f"
        tscan && tmiss="$tmiss [C in $f: $form]"
    done
    cat > "$tplant/$f" <<'FORMS'
/* tmpfile()
   tmpnam() */
// tempnam()
const char *s = "tmpfile()"; int c = '"'; int a = my_tmpfile(); int fd = mkstemp(p);
FORMS
    tscan || tfalse="$tfalse [C comments / strings / other names in $f]"
    echo ';' > "$tplant/$f"
done
python3 -I "$ROOT_DIR/tests/lib/scan_bare_tmp.py" "$tplant" /dev/null 1 0 99 >/dev/null 2>&1 && tmiss="$tmiss [census under its C-file floor passes]"
# allowlist + census-size controls: a row with a reason excuses its file; no reason, a stale row,
# an empty census and an under-floor census are errors (never a silent pass)
printf 'd=$(@MK@ -d)\n' > "$tplant/tests/x/run_x.sh"
printf 'tests/x/run_x.sh\tsourced library, no $0\n' > "$tplant/allow_ok.tsv"
printf 'tests/x/run_x.sh\n' > "$tplant/allow_noreason.tsv"
tscan "$tplant/allow_ok.tsv" || tfalse="$tfalse [allowlist row with a reason excuses its file]"
tscan "$tplant/allow_noreason.tsv" && tmiss="$tmiss [allowlist row without a reason]"
printf '. "$(dirname "$0")/../../scripts/tmpdir.sh"\nd=$(@MK@ -d "$TMPDIR/x.XXXXXX")\n' > "$tplant/tests/x/run_x.sh"
tscan "$tplant/allow_ok.tsv" && tmiss="$tmiss [stale allowlist row (file now clean)]"
python3 -I "$ROOT_DIR/tests/lib/scan_bare_tmp.py" "$WORKDIR/nonexistent" /dev/null >/dev/null 2>&1 && tmiss="$tmiss [census of a nonexistent root passes]"
python3 -I "$ROOT_DIR/tests/lib/scan_bare_tmp.py" "$WORKDIR/nonexistent" /dev/null 0 >/dev/null 2>&1 && tmiss="$tmiss [census of a nonexistent root passes with floor 0]"
python3 -I "$ROOT_DIR/tests/lib/scan_bare_tmp.py" "$tplant" /dev/null 99 >/dev/null 2>&1 && tmiss="$tmiss [census under its file floor passes]"
python3 -I "$ROOT_DIR/tests/lib/scan_bare_tmp.py" "$tplant" /dev/null 1 99 >/dev/null 2>&1 && tmiss="$tmiss [census under its site floor passes]"
python3 -I "$ROOT_DIR/tests/lib/scan_bare_tmp.py" "$tplant" /dev/null 1 1 >/dev/null 2>&1 || tfalse="$tfalse [census meeting its floors]"
if [ -z "$tmiss" ] && [ -z "$tfalse" ]; then
    ok "temp-root census drill: every claimed bare form (mktemp at each command position, TMPDIR-built -p / template roots, rooting after the site, wrong-depth rooting, scripts/ + .test + shebang scope, a bare call after rooting and in memfn/ tools/ examples/ Makefiles and workflows, relative templates, C tmpfile / tmpnam / tempnam, python tempfile calls incl. every dir= spelling that mentions None / TMPDIR / gettempdir, aliases; nested TMPDIR-expansion defaults; attached -pVALUE) is caught; rooted/-p/dir=/allowlist forms pass; empty, under-floor and stale censuses fail"
else
    bad "temp-root census drill: missed:$tmiss; false positives:$tfalse"
fi

# pcrec_tmproot is a FLOOR (r178b SCAN-1): a caller TMPDIR already under the root is kept; unset, outside (/tmp, a
# `..` escape) is replaced by the root
hroot="$WORKDIR/hroot"; mkdir -p "$hroot/sub" "$WORKDIR/outside"; hmiss=""
hprobe() { env "$@" PCREC_TMPDIR="$hroot" python3 -I -c 'import sys; sys.path.insert(0, sys.argv[1]); import pcrec_tmproot, os, tempfile; print(os.environ["TMPDIR"] + "|" + tempfile.gettempdir())' "$ROOT_DIR/tests/lib" 2>/dev/null; }
[ "$(hprobe TMPDIR="$hroot/sub")" = "$hroot/sub|$hroot/sub" ] || hmiss="$hmiss [caller TMPDIR under the root not kept]"
[ "$(hprobe TMPDIR="$hroot")" = "$hroot|$hroot" ] || hmiss="$hmiss [caller TMPDIR equal to the root]"
[ "$(hprobe TMPDIR=/tmp)" = "$hroot|$hroot" ] || hmiss="$hmiss [TMPDIR=/tmp not replaced by the root]"
[ "$(hprobe TMPDIR="$WORKDIR/outside")" = "$hroot|$hroot" ] || hmiss="$hmiss [TMPDIR outside the root not replaced]"
[ "$(hprobe TMPDIR="$hroot/../outside")" = "$hroot|$hroot" ] || hmiss="$hmiss [TMPDIR escaping the root by .. not replaced]"
[ "$(hprobe -u TMPDIR)" = "$hroot|$hroot" ] || hmiss="$hmiss [unset TMPDIR not set to the root]"
if [ -z "$hmiss" ]; then ok "pcrec_tmproot: a caller TMPDIR under the root is kept; unset / outside / escaping ones become the root"; else bad "pcrec_tmproot floor:$hmiss"; fi
# keep_tmpdir.sh, the shell twin of that floor, over the same cases
kprobe() { env "$@" PCREC_TMPDIR="$hroot" bash -c '. "$1"; echo "$TMPDIR"' _ "$ROOT_DIR/tests/lib/keep_tmpdir.sh" 2>/dev/null; }
kmiss=""
[ "$(kprobe TMPDIR="$hroot/sub")" = "$hroot/sub" ] || kmiss="$kmiss [caller TMPDIR under the root not kept]"
[ "$(kprobe TMPDIR="$hroot")" = "$hroot" ] || kmiss="$kmiss [caller TMPDIR equal to the root]"
[ "$(kprobe TMPDIR=/tmp)" = "$hroot" ] || kmiss="$kmiss [TMPDIR=/tmp not replaced]"
[ "$(kprobe TMPDIR="$hroot-x")" = "$hroot" ] || kmiss="$kmiss [a sibling with the root as prefix not replaced]"
[ "$(kprobe TMPDIR="$hroot/../outside")" = "$hroot" ] || kmiss="$kmiss [TMPDIR escaping by .. not replaced]"
[ "$(kprobe -u TMPDIR)" = "$hroot" ] || kmiss="$kmiss [unset TMPDIR not set to the root]"
ksaid() { env "$@" PCREC_TMPDIR="$hroot" bash -c '. "$1"' _ "$ROOT_DIR/tests/lib/keep_tmpdir.sh" 2>&1 | grep -c 'not under the temp root'; }
[ "$(ksaid TMPDIR=/tmp)" = 1 ] && [ "$(ksaid TMPDIR="$hroot/../outside")" = 1 ] || kmiss="$kmiss [a replaced TMPDIR is not said]"
[ "$(ksaid TMPDIR="$hroot/sub")" = 0 ] && [ "$(ksaid -u TMPDIR)" = 0 ] || kmiss="$kmiss [a kept or unset TMPDIR is said to be replaced]"
if [ -z "$kmiss" ]; then ok "keep_tmpdir.sh: a caller TMPDIR under the root is kept; unset / outside / escaping ones become the root"; else bad "keep_tmpdir.sh floor:$kmiss"; fi

# 9. K270: no script edits in place with a suffix-less `-i` (BSD sed takes the next argument as the
# suffix): use tests/lib/sedi.sh, or attach a suffix. Comment lines are not code; a line that only
# carries the text says `sed-i-ok`. NOT seen: `-i` after the script argument, sed reached through a
# variable or xargs, and GNU-only script dialect (`0,/re/`, `\n` in a replacement).
sed_i_hits() {   # sed_i_hits ROOT -> file:line:text of every bad site
    local d roots=()
    for d in tests scripts memfn/tests tools examples Makefile; do [ -e "$1/$d" ] && roots+=("$1/$d"); done
    grep -rnIE --exclude='*.md' --exclude='*.tsv' \
        "(^|[^A-Za-z0-9_.-])sed[[:space:]]+(-[A-Za-z]+[[:space:]]+)*(--in-place|-[A-Za-z]*i([[:space:]]|\$|''|\"\"))" \
        "${roots[@]}" 2>/dev/null | grep -vE '^[^:]+:[0-9]+:[[:space:]]*#'
}
sed_all="$(sed_i_hits "$ROOT_DIR")"
sed_bad="$(printf '%s\n' "$sed_all" | grep -v 'sed-i-ok' | grep .)"
# the walk's witness: the one marked line in scripts/hooks must be seen, or the census read nothing
if ! printf '%s\n' "$sed_all" | grep -q 'sed-i-ok'; then bad "in-place-sed census: the marked witness line was not seen (the census reads nothing)"
elif [ -n "$sed_bad" ]; then bad "in-place-sed census: in-place sed without an attached suffix (K270; use tests/lib/sedi.sh): $sed_bad"
else ok "in-place-sed census: no suffix-less in-place sed in tests/ scripts/ memfn/tests/"; fi
splant="$WORKDIR/sedplant"; mkdir -p "$splant/scripts"; S=sed; smiss=""; sfalse=""
for form in "-i s/a/b/ f" "-i 's/a/b/' f" "-E -i 's/a/b/' f" "-Ei 's/a/b/' f" "-n -i 1p f" "-i '' s/a/b/ f" "--in-place s/a/b/ f"; do
    printf '#!/bin/sh\n%s %s\n' "$S" "$form" > "$splant/scripts/noext"
    sed_i_hits "$splant" >/dev/null || smiss="$smiss [$form]"
done
for form in "-i.bak s/a/b/ f" "-n 1p f" "-e s/x-i/y/ f" "s/a -i /b/ f"; do
    printf '#!/bin/sh\n%s %s\n# %s -i s/a/b/ f\n' "$S" "$form" "$S" > "$splant/scripts/noext"
    sed_i_hits "$splant" >/dev/null && sfalse="$sfalse [$form]"
done
if [ -z "$smiss$sfalse" ]; then ok "in-place-sed census drill: every suffix-less spelling is caught; attached-suffix, no -i and comment lines pass"
else bad "in-place-sed census drill: missed:$smiss; false positives:$sfalse"; fi

echo "== Summary =="
echo "checks passed: $pass"
echo "checks failed: $fail"
if [ $((pass + fail)) -eq 0 ]; then
    echo "gen-timeout: NO CHECKS RAN" >&2; exit 1
fi
[ "$fail" -eq 0 ] && exit 0
exit 1
