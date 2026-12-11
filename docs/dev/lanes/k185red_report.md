# k185red report (lane k185red, 2026-12-11)

Subject: RED make test of lane/k185 (tip d43e635b4), job 200-main-k185tri-test.

## Failing check
test-codegen (Makefile:748), run_group 22/23 scripts passed. The failing check is NOT a
run_opt_werror.sh check (that one passed 4/4: 3 witnesses x 4 arms clean at -O2/-O3 -Werror).
It is `[SABANCHOR]` (scripts/m6read_check_sab_anchors.py MECH half), job.log.make line 3045:

    STALE ANCHORS: 1
      S4002_decline_column_unread.sh   src/gen/emit_dfa.c   ANCHOR NOT FOUND

## Classification: REAL (stale pin), not load
perfrun's LOAD-SUSPECT label was a false lead: no timeout or cap message appears for this check.
Cause: lane u3bbcol (0d34c1f38, on k185's base, not yet on main) moved the single `.decline`
column read from cand_select into cand_row_declined (src/gen/emit_dfa.c ~12159) and re-pinned
start_readers_check.py, but did not re-anchor sabotage row S4002, whose SAB_BEFORE still named the
old `if (dm && pcrec_dfa_site_declines(...)) continue;` text. Defect class: a source move that
changes a sabotage anchor without re-anchoring its row (SABANCHOR exists to catch exactly this).
It will bite main when u3bbcol lands, with or without k185.

## Fix
Commit 0377f0d38 on lane/k185: S4002 SAB_BEFORE/AFTER/DESC re-aimed at
`return dm && pcrec_dfa_site_declines(dm, r->decline.site);` (count 1) with AFTER
`return (void)dm, false;`. Verified: m6read_check_sab_anchors.py now prints "all anchors resolve".
NOT run: the S4002 mech row itself (does it still turn start_readers_check red with
`column reads 0`). Recommend `bash tests/mech/run_sabotage_matrix.sh S4002` queued before landing.

## Queued
Job 205-main-k185red-codegen: solo `make test-codegen` on worktrees/k185 (est 600 s, cap 1800 s,
hours guard 01:00-18:40, expect 23 run_group lines). Verdict: make's `*** [..test-codegen] Error`
lines in the job log.
