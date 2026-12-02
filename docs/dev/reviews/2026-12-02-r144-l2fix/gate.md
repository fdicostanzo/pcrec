# CRITIC gate: l2fix (r144)

## Findings

### GATE-1 (nit, doc/check) S3716's SAB_REACH does not distinguish planted from unplanted
CONFIRMED. SAB_REACH of S3716 (tests/mech/sabotages/S3716_top_rg_ignores_handoff.sh) greps the `req_byte` row of `z(?=abc)` for 122 under -fno-req-handoff. Run against main, subject, plant S3716 and plant S3717 compilers it prints REACH-NRH-RG on ALL four (req_byte is 122 whether or not the plant fires; the plant moves `req_whole_run`, 7a616263 vs none). So the REACH line proves the pattern compiles, not that the sabotaged site (the rg join) is reached. S3717's REACH (`req_whole_run` = 666f6f626172) does distinguish: it prints on main/subject and is silent on plants S3716 and S3717. The detector itself is sound (see held). Severity: doc/check. Effort: one-line change of S3716's REACH to read req_whole_run. Blast radius: the matrix reach column only; no answer or emitted byte.

## PROBED-AND-HELD

R-3 gate identity (-fno-req-handoff, main vs subject):
- Emitted C, whole unique population (6,562 rows, each row's own flags/enc/engine): 6,125 SAME, 437 ERR-BOTH (corpus error tests, identical rc), 0 DIFF, 0 ERR-A/B/DIFFMSG.
- Facts listing, 551 positive-lookahead rows: 537 SAME, 14 ERR-BOTH, 0 DIFF. Emitted C with `-fno-req-handoff --engine=vm`, same 551 rows: 537 SAME, 14 ERR-BOTH, 0 DIFF.
- Crafted pool: 204 patterns (lookbehind+lookahead combos, `all` roots, 32/40/70-position runs, a lookahead root over the 64-byte scan bound, nested/alternated/repeated/conditional lookaheads, \K, caseless, utf8 literals, R-1 boundaries `(?<=f)`, `(?<=fo)`, `(?<=[ab])`), each x {default, --engine=vm} x {byte, -e utf8}, emitted C AND full facts listing, all under -fno-req-handoff: 764 SAME, 52 ERR-BOTH (same rc), 0 DIFF. Pattern length min 5, max 92 chars. (A first run showed all-DIFF purely from the output basename in the `#include "A.h"/"B.h"` line; rerun with same basename: clean.)
- Code reading: the only caller of `pcrec_req_walk` is pf_derive_req_walk (facts.c:270), which sets `.handoff = !PCREC_NO_REQ_HANDOFF`; the only reader of `.handoff` is `rb_top_rg`. Under handoff=false rb_top_rg is none, so BACK's `all && rg.n>0` clause is skipped and AHEAD's `when` is false (the row offers no candidate). main's rb_top has a different shape (one row, `displaces(lo,hi)`) but under -fno-req-handoff `fwd_reentry` is false too, so BACK's displaces is true in both; `rb_top_judged` only feeds `displaces`, so it cannot move the result. The compile-time path differs only by the extra row's `when` test and a rb_top_judged call; emitted C and the facts listing are byte-identical, so no consumer-visible difference was found. Cost identical by construction.

Plants:
- Control (unplanted review tree) run_facts_checks.sh: rc=0, 18 passed / 0 failed.
- S3716 plant: rc=1, FAIL [facts-look] on `(?<=foo)bar(?=baz)` run (666f6f62617262617a vs 666f6f626172), `z(?=abc)` run (7a616263 vs none) and why, `bar(?=baz)` run (62617262617a vs 626172): bites.
- S3717 plant: rc=1, FAIL [facts-look] on `(?<=foo)bar(?=baz)` -fno-req-handoff run cell only: bites.
- Mutant M1 (`.handoff = fwd_reentry`, false on forced VM without -fprefilter; would need a build): SUSPECTED caught. Subject `--engine=vm z(?=abc)` lists 7a616263, and run_facts_checks.sh holds `--engine=vm` cells `(?<=foo)bar(?=baz)` = 666f6f62617262617a (line 1087) and `bar(?=baz)` = 62617262617a (1108), which M1 would move.
- Mutant M2 (AHEAD's `when` reading `root->rg.n>0` directly; would need a build): SUSPECTED EQUIVALENT under -fno-req-handoff. The candidate would be `tail ++ none`, the consumed tail, a run the consumed best already weighed; it can only tie in rn_cmp, so no fact changes and no check could catch it. rb_top_ahead (line 1754) is the only join site and reads rb_top_rg.

CRITIC COMPLETE
