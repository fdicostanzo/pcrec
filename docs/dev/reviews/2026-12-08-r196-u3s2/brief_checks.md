# CRITIC checks (opus): u3s2 — read COMMON.md first

Your file: /var/tmp/pcrec-pcrec/scratch/crit-u3s2/checks.md (pre-created; APPEND only). Scratch: .../crit-u3s2/checks/.
Deliver: .../crit-u3s2/checks.deliver (lanecheck NAME = checks). You OWN the round's plants (no other lens uses them).

THE ONE QUESTION: per new, changed, re-aimed or retired check, what input makes it fail, does its witness reach the
site, and is anything left with no binding (learnings §3)?

(a) THE PLANTS AND THEIR KILLS. For S4423, S4424, S3898, S126, V1, V2, V3 (`plants/<ID>/tree/build/`): find the witness
each row names (S4423/S4424/S3898: tests/core/run_core_tests.sh's lever leg, the `lever-deny` and `lever-pf` blocks;
S126: its own header) and REPLICATE that witness's commands by hand against the plant binaries (the runner's `$HARN` =
the plant's `build/pcrec-harness`, `$PUB` = the plant's `build/pcrec` — note the witness's REFERENCE is the plant's own
`pcrec`, not BASE's). Record per plant: witness red or green, and which other `make test` witnesses would also see it
(e.g. S4423's header says "the plant also skips row 1's deny: the ctx-node suites' -fno-ctx-node legs see that too";
check the claim and its consequence: is S4423 then a plant of the row-2 deny at all, given V1 is the faithful narrow form?).
Run each row's SAB_REACH (with `TREE`=the tree, `PCREC`=its build/pcrec, `REACH_TMP`=a scratch dir) on BOTH the plant and
the clean SUBJECT, and flag a REACH that prints its expectation on both where that makes it unable to tell them apart.
V2 and V3 plant the DATA cells (the table) rather than the test: which witness sees each? A plant that no `make test`
witness sees is a finding (name the missing witness). Classify each plant compare SAME / SILENT-MOVE / LOUD.

(b) RETIREMENTS AND RE-AIMS. (1) S3953, the `harness-only:*` arm of axes_registry_check.sh, and
`pcrec_harness_lever_name` (internal.h) are deleted: grep the whole tree (with the COMMON excludes) for orphan readers
and stale text (`harness-only`, `S3953`, `pcrec_harness_lever_name`, `lever-off`) — docs/spec, docs/design, CLAUDE.md files,
scripts/, tests/mech shard/suite lists, `tests/core/harness_levers_check.py` (does `LEVER_PRODUCT` still have the reader
its dead-lever arm requires?), tests/compound/run_lever_fence.sh's (c) rule against the rewritten spec lines. You may run
`python3 -I scripts/m6read_check_sab_anchors.py` and `tests/core/harness_levers_check.py` directly (read-only, light) from
`( cd /home/pcrec/projects/pcrec/worktrees/crit-u3s2 && ... )`. (2) The 13 re-aimed SAB_REACH rows (S342 S3686 S3688 S370
S3718 S3719 S371 S372 S495 S504 S605 S609 S746): for each, does the deny-bearing probe still reach the site the row
claims (read the row's SAB_DESC/SAB_FILE and what its REACH greps), now and under a simulated flip (reachsim.sh's fake-tree
mechanism: a `build/pcrec` wrapper that adds `--harness=product`; run only these 13 + S4423/S4424, never all 173)? Is
reachsim.sh's row selector regex (`\(\?(<?[=!*])`) complete for lookaround probes (alpha spellings `(*plb:`, `(*pla:`,
`(*positive_lookahead:`, a probe whose pattern comes from a file or a variable)? (3) R-1 (c): `git grep -l -- 'harness=product'
-- tests scripts` at SUBJECT: classify each file as a two-arm "lever vs default" check (must now be lever vs lever + deny),
a one-arm lever check (no change needed), or other; list every two-arm check NOT re-aimed. (4) tests/ci/cloud_axes_shards.tsv's
new row: read tests/ci/cloud_axes_check.sh (or what `make cloud-check` runs; do not run make) and say whether the row is
the one the check derives from `--list-axes` (spelling, shard, weight basis).
