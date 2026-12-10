# CRITIC closure (opus): u2e2b2c — closure check r171b

Read $R/COMMON.md first (R=/var/tmp/pcrec-pcrec/scratch/crit-u2e2b2c). Your file: $R/closure/findings.md (ALREADY
CREATED: append only). Deliver file: $R/closure/deliver.txt.

THE ONE QUESTION: does SUBJECT 682f975ff close each r171 FIX-NOW item AS RULED (docs/dev/reviews/2026-12-04-r171-u2e2b2.md,
"Manager rulings"), with no default byte moved? Report each id CLOSED / OPEN / REGRESSED with evidence; a NEW finding
only if it blocks closure. Work the items in this order, appending as you go:

1. ANSWERS-1 / K176, two sub-parts.
   (a) THE CLASS. By grep over src/gen/emit_dfa.c at SUBJECT: list every `DfaDir` direction, every caller of
   `emit_scan_loop` / `emit_reverse_block`, and for each walk whose entry can be dead (`dfa_entry_can_be_dead` or
   `entry_set`/`entry_dead`) the no-start statement it names. Is there any path that reaches the loop with a dead
   start and no test (a caller that sets `f->dead` to NULL after the fact, an `entry_set` form, the landmark
   direction, rev-end's seeds, a second copy of a walk)? Does the emitter REFUSE a dead-capable form with no
   statement on every direction? Use the plants: `plant:V1` (RECOVER passes NULL: expect the refusal),
   `plant:V2` (the old shape: expect run_product_emit.sh's DEADSTART cells RED), `plant:S4063` (the subject's row):
   run run_product_emit.sh on each plant tree and on the unplanted SUBJECT, and each row's SAB_REACH on both the plant
   and SUBJECT (a REACH that prints on both is a finding).
   (b) THE CONTRACT. The lane's stated contract (known_issues.md K176 "THE CONTRACT", and the `emit_reverse_block`
   comment): "a dead reverse start means no start exists for this end", taken as RECOVER's `return 0;` (the whole
   `_search` returns no match). Check it against libpcre2 on the dead-entry cells: make a MARKED copy of each
   population artifact whose dead-entry statement also prints a marker (the population's artifacts are
   `$R/pop/p26_subjectpe/c<i>/rx.c`), find the cells that take the dead entry, and compare those cells' answers to
   libpcre2 and to REVIEWED/BASE (`$R/pop/p26_reviewedpe`, `p26_basepe`; a REVIEWED crash is not an answer). Wrong
   answers on dead-entry cells are expected to be (c)'s per the lane: is each one? Is `return 0` (stop the whole
   search) ever wrong where a "skip this end, resume the forward scan" exit would be right on a cell (c) would NOT
   change — e.g. a later match in the subject, find-all after an earlier match, `_match` vs `_search`? Is any wrong
   cell NEW vs REVIEWED (REVIEWED right and not crashed, SUBJECT wrong)? The coordinator's `$R/pop/compare.txt`
   gives the per-cell table when it lands; check its claims, do not redo the population.
2. CHECKS-1 and CHECKS-2: `plant:S4064` and `plant:S4065` red on run_product_emit.sh (name the failing cells), SUBJECT
   green; each REACH prints on SUBJECT only. Does the new `(?<=aaaa)x` block really have rows outnumbering classes, and
   does the ROLES row reach `__retry`'s column specifically (not a substring shared with another role)?
3. IDENTITY-1: scripts/emit_sweep.py `dumps_declared_delta`, both the `gone` and the new-row rules: descending
   renumbering. Run `bash scripts/tests/emit_sweep.py.test` from the SUBJECT root, and craft your own dumps: two
   declared rows of one key (adjacent, interleaved, at the end), a real mover beside them, both directions. A correct
   change must be green and a real mover red.
4. STRUCTURE-1: the one table printer. Byte identity of the emitted C, REVIEWED vs SUBJECT: default `seeded` artifacts
   (build/pcrec; patterns whose forward machine has a seed table, e.g. `\bfoo`, `(?<=a)b` routes, `\Bx\w+`) and lever
   `primed` artifacts (`reviewedpe` vs `subjectpe`: `(?<=ab)c`, `(?<=aaaa)x`, `(?<=a|bc)c`, `(?<=ab)c?`, utf8
   `(?<=éé)x -e utf8`, `-i`). Expected IDENTICAL except where K176's fix adds a dead test (name every DIFF line).
5. K176's known_issues.md entry: does it carry the defect CLASS, the house rule/mechanism it breaks, and a sibling
   grep count — and do its grep commands print what it says (run them at SUBJECT)?
6. GENERAL FORM (D203, the standing bug-fix lens): is the fix the general form (a mechanism every direction shares)
   or a special case? Siblings by grep: other emitted walks entered from a table whose cell can be the dead sentinel
   (forward/anchored/verify `dead_entry`, the landmark walk, rev-end, the twin/retry machines, a seed cell used as an
   index anywhere else). A sibling still open is a finding only if it can be reached; say how.

Default identity (BASE vs SUBJECT over the populations) is the coordinator's: do not repeat it.
Budget: COMMON §3. Model of working: append each item to the file the moment you have it.
