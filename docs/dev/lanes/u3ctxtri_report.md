# u3ctxtri: triage of the RED box job 100-main-u3flip-ctxnode

## Red line

Job dir `worktrees/.boxqueue/failed/20261213T152305.206926663-100-main-u3flip-ctxnode`, 23 s,
`bash tests/ucp/run_ctxnode_tests.sh` on worktrees/u3flip. §1 and §2 (corpus, default and
`-fno-ctx-node`, 232 cases each) PASS. §3 (route manifest `tests/ucp/ctxnode_route.tsv`) failed 190 of 499
rows, every one the same shape: `default dfa (want vm), -fno-ctx-node vm (want vm)`. Final: passed 312,
failed 190.

## Cause

A STALE EXPECTATION the flip owes, not a regression and not a job-file error. The job file is right (right
tree, command and rc). The manifest's `default` column was written under U2, when the product row was lever-
gated and the only default movers were one-character bodies. Step 4a made row 2 (checker product,
tuning.md §2.32 table row 2) take every capture-free, assertion-free, cut-free, reference-free, bounded
lookaround body by default (`t3_product_applies` = `pcrec_look_product_body_ok` alone). So a lookaround that
row 1 does not take (body wider than one character, or a non-ASCII set under `-e utf8`) and that has no other
DFA-excluding construct now selects the DFA by default.

Why each moved, read against the rule (tuning.md §2.32¶1 row 2, checkers.md "U3: the default flip"), not
copied from output: all 190 are rows with default `vm` -> `dfa`, denied `vm` -> `vm` (unchanged: the check's
denied arm passes `-fno-ctx-node -fno-long-lookaround-dfa`, the step 2 deny). I listed the moved patterns:
every one is a lookaround whose body is capture-free, assertion-free and bounded (`(?<=abc)z`,
`(?!a|bc)*z`, `(?<=a{3})x`, `item(?! done)`, `(?*item)item`, `(?<!.)x`, `(?<=é)x`, empty bodies
`(?<=)`), and none has a start anchor beside a lookbehind (the row's attempt-form exclusion). The 160 rows that
stay on the VM are explained by the same rule: a capture in the pattern or body (40 of the 160 refuse
`--engine=dfa` with "requires captures"; the rest are `((?=abc)z)`, `(?<=(a))z` and similar), an assertion in
the body (`(?<=a(?!b))z`, `a(?=\n?\z)`), or an unbounded body (`(?=a+b)aab`). Both populations match the rule.
`synthetic/utf8-nonascii-set` `(?<=[^a])a` is the §2.32¶2 case ("such a set takes row 2").

## Defect class

Expectation table keyed on the routing lever, not moved when the lever's default moved (a stale pin the flip
owes). House rule: the owning directory's "a route change is reviewed, not bumped" header in
tests/ucp/ctxnode_route.tsv; the flip's own checklist names this table (checkers.md units table U3 row:
"`tests/ucp/run_ctxnode_tests.sh` §3 with `ctxnode_route.tsv`"), so the step knew it owed it and the queued
check was the first run. Mechanism broken: none; the check did its job (K35-clean: floor 100 rows, both columns
read).

Sibling sites (grep: `git grep -lE '^[^#]*\b(vm|dfa)\b.*\b(vm|dfa)\b' -- 'tests/*.tsv' 'tests/**/*.tsv'`):
3 other engine-column tables, `tests/lookaround/d27_l2/l2_promise.tsv`, `tests/lookaround/d27_l3/l3d27_listing.tsv`,
`tests/memfn/rows.tsv`. NOT inspected or run here (outside the brief); they ride `main-u3flip-test`. Allowlist
rows: none added; `git log --since=14.days -- tests/ucp/ctxnode_route.tsv` is empty, so the two-rows stop
rule did not fire. The earlier dated edit (5c00ee4c9, nmfix) was a different cause.

Class-level fix shape: after a default flip, regenerate the manifest's default column FROM the compiler and
review the diff against the rule (done here with a scripted pass that asserted every changed cell was
vm -> dfa and every `denied` cell unchanged), rather than hand-editing rows.

## Fix

`tests/ucp/ctxnode_route.tsv`: 190 `default` cells vm -> dfa (the scripted pass asserted no other cell
changed), and the header comment says why (replacing the stale "every other row stays VM — a capture, a body
wider than one character" sentence). No src/ edits.

## Re-validation

`bash tests/ucp/run_ctxnode_tests.sh` on this worktree (built at lane/u3flip's tip e4117230d, `make -j8`):
`PASS: route manifest: 499 rows read`, `checks passed: 502`, `checks failed: 0`, rc=0.
The job `100-main-u3flip-ctxnode` should be re-queued against the tree that carries this commit (or after the
manager merges this branch into lane/u3flip); the failed job is not re-run by me.

## STATE AT HANDOFF

Branch lane/u3ctxtri, one commit on e4117230d (the manifest + this report). Rulings file empty at start and
at the end (no R-n applied). Nothing running. Scratch: $PCREC_TMPDIR/scratch/u3ctxtri/ (new.tsv is the
compiler-derived route table). Did not read u3s0a.

OWED: none
