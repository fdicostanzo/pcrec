#!/usr/bin/env bash
# S5999 -- R-67 unit U1 (docs/design/memfn/walk_loop.md rev 2 §10a; the owner's D252, R-D252b; R-10 RECHECK-5): a kit DECISION predicate tests a compiler: the loop slot's holds function (loop_walk_holds, the row ren_loop[RL_WALK]'s condition) reads `__GNUC__`, so which form a site takes would depend on the compiler that BUILT the kit. Both compilers define __GNUC__ >= 4, so answers and text are unchanged: only the check sees it. Detector: tests/memfn/compiler_agnostic_check.py clause (b) (no compiler macro outside a string literal in src/, cli/, lib/, memfn/src/, memfn/include/; allowlist empty), run by tests/memfn/run_class_population.sh (suite mfclass). THE RED LINE: `FAIL: (b) memfn/src/window_ren.c:N: the compiler macro __GNUC__ read in pcrec's own source`.
# (Lane r67u1, 2026-12-30; id from main, walk_loop.md rev 2 §9's table.)
# Lane r69z1 (2027-01-02, R-1 (i)): REACH's DEFAULT-WL probe re-aimed, the witness only, at `\b[A-Z]` (d = w = 0, a real window test; `\d{8}`, w = 7, keeps today's loop since R-69 v2 landed at class z).
SAB_ID='S5999-kit-decision-reads-a-compiler'
SAB_FILE='memfn/src/window_ren.c'
SAB_SUITES='mfclass'
SAB_DESC='the loop slot'"'"'s decision predicate tests the compiler that built the kit, which the owner'"'"'s rule D252 forbids'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5999. docs/dev/lanes/r67u1_report.md carries the lane run.'
SAB_REACH='if grep -qF "    const unsigned k = kit_set_cmps(w->set[w->stop_ix]);" "$TREE/memfn/src/window_ren.c"; then echo LOOP-HOLDS; else echo no-loop-holds; fi; if "$PCREC" --features all -p rx --no-captures -o - --pattern "\\b[A-Z]" | grep -q "_WL("; then echo DEFAULT-WL; else echo DEFAULT-NO-WL; fi'
SAB_REACH_EXPECT='LOOP-HOLDS
DEFAULT-WL'
# REACH re-aimed by lane r67loop1 (R-14 CHECK-2): it greps the BEFORE line itself, so it prints LOOP-HOLDS on the clean tree and not on the plant.
# REACH's miss line is lower case (lane r67loop1): `grep -qF` reads each expect line as a SUBSTRING, so an upper-case `NO-<expect>` miss matched the expect and the probe could never fail.
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    const unsigned k = kit_set_cmps(w->set[w->stop_ix]);'
SAB_AFTER='    const unsigned k = __GNUC__ >= 4 ? kit_set_cmps(w->set[w->stop_ix]) : 0;   /* SABOTAGE S5999 */'
