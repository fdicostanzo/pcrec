# suitefix report: full-suite reds on b8bc11baf (S888 + recursion identity)

## Premise test
`git grep -n 8f1cdbe10 -- tests docs Makefile` hits FILEPIN (tests/codegen/run_recursion_identity.sh:1263) and ABASEPIN (:1281), plus lane reports. True.

## Unexpected rows
Cloud mech run 47401199696 (`gh run view --log-failed`, finished): exactly ONE unexpected row, S888-scanedge-truth-compare, shard 2/90, "UNDETECTED -- ZERO CHECKS FAILED". No other mech row unexpected. The second red is not a mech row: test-recursion-identity (cloud run 47401290263, rectri_report.md): (B) 44 differing + 10 refusal mismatches per axis vs FILEPIN 8f1cdbe10, (A) 0 differing.

## Re-pin
FILEPIN 8f1cdbe10 -> 354daf172 (main at lane base; src identical to the last src commit ee7cfd98f, contains stage 2 bcff1cb19, vlbfix2 ef797d927 zero-count-accept, L2 4084ac6ef lookahead bytes, and the dark U2 stack 332c71e3e). The gate's convention is a landing re-pin to the merge / last src commit with a history clause; the clause is prepended to the pin's comment. ABASEPIN stays 8f1cdbe10 ((A) 0 differing on all axes). No exception rows.

## Row fixes
S888 re-aimed (no allowlist row): SAB_BEFORE/AFTER now plant `acc_same`'s return (`pcrec_dview_accept_cmp(a, b) == 0` -> `a->accept == b->accept`), dropping the distance/EDGE arm; the old `acc_of` plant was an equivalent mutant after U2e's ACCEPT-UNIFORM (b8bedb3a8). Anchor rows `acc_of def 290` -> `acc_same def 342` in all 7 anchor tsvs (ctx_span x4, measure_sets k1-k3). Reach line unchanged. The unique single-line BEFORE (count 1) was checked by grep; `m6read_check_sab_anchors.py` rc 0.

## Class guard (D203, plan-row text, no build)
"[RECID-FRESH] landing checklist + landing-lane brief: a landing that touches src/ or memfn/src runs `make test-recursion-identity` (queue job) and re-pins FILEPIN to the merge in the SAME change; optionally a make-test-tier check that FILEPIN is an ancestor of HEAD and `git diff FILEPIN..HEAD -- src` is empty OR a ledger row for a recid run at a descendant of FILEPIN exists." Evidence: 9 of the last 10 commits to the gate script were pin moves; no recid run was recorded after 2026-11-22.

## Gates
anchors check `python3 -I scripts/m6read_check_sab_anchors.py` rc 0 (plant pass: all runner plants apply). S888 hand drill NOT completed: my local drill waited on the box lock held by queue job 260-rxtcomp2-test (~100 min), so I stopped it (safekill, my own pid) rather than idle-wait; the queued mech job is the drill. Recid gate not run locally (queued).

## STATE AT HANDOFF
Last ruling applied: none (rulings file empty). Branch lane/suitefix, commit 0acf890a1 plus the report commit. OWED, queued with `scripts/boxqueue add` (PRIO-OWNER-REST naming forced the prefix): 300-suitefix-mech (S888 S3797 S3798 S71; S888 must read DETECTED on the endmark suite), 300-suitefix-recid (make test-recursion-identity; expect (B) 0 differing, 0 refusal mismatch), 300-suitefix-test (make test). Briefed names suitefix-mech / -recid / -test. If S888 still reads UNDETECTED, endmark's rows may not exercise the distance arm: report back, do not allowlist.
