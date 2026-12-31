# scripts/tests — notes (not auto-injected)

Per-test detail moved out of CLAUDE.md.

- **branchprune.test** — scripts/branchprune's self-test (59 checks) against a SACRIFICIAL repo plus a sacrificial bare origin under mktemp. One branch per gate (unmerged, fresh tip, worktree-attached, kit, protected main), each PAIRED with the same branch passing once its blocker is lifted; named vs bulk apply, `--archive` (dry run, merged/kit/clash refusals, tag round trip and restore), `--remote` dry run, named delete, moved-remote-tip refusal. A planted gate removal goes red.

- statusline.test — scripts/statusline.sh: exit 0, one line, full-input session snapshot, usage-latest without rate_limits, prune, speed.

- **pred_doc_lint.py.test** — pred_doc_lint.py's own selftest (plants per clause of L1-L11, exact-rule detection, controls, constants) and the committed sample `pred_doc/root/` linted through the CLI, plus the CLI failure path (rc 1 and an `Ln file:line:` line; rc 2 on a missing root). `pred_doc/mut.py` is its mutation gate (r56): ~174 one-place mutants of the lint, each must turn this test red or be named equivalent with a reason; run it after any change to the lint.
- **entry_pieces.test** — scripts/entry's `predicates` profile (form `pieces`) over the sample: tag/slug keys, levels, exit codes 0/1/2, `-g`, `--state open`.

## boxqueue.test — [runnerfix] additions (moved from CLAUDE.md)

[runnerfix] added case 24 and THREE more plants: a stale-grammar runner
  (the old parse_decl planted back) skips a job and the case demands a log
  line, a status reason and the job left pending (the silent skip planted
  back reads "not asked yet"); the script replaced on disk makes it re-exec
  with the same pid and lock and run the job only the new script accepts
  (the check removed: it never recovers); a live job in running/ blocks the
  re-exec until it is gone (the guard removed and the check hoisted above
  recover: it re-execs mid-job).

## The clean-up tools (D226, 2026-12-23, lane scratchprune)

- **scratchprune.test** — scripts/scratchprune + saferemove.py; `scratchprune_cases.py` holds the attacks (each on a marked test root, a `precious` tree compared after it) and the planted faults: each breaks one rule in a copy, and the case named beside it must be green without the fault and red with it. Not every line has a fault; a new rule brings its own. `wt_dir` and `wt_tree` are wtprune's two acts, `wt_named` and `wt_save` run wtprune itself with faults planted in it; wtprune.test has its gates. The `lane_*` cases are `--lane` (D256) on a real worktree of the test repository, with the floor lowered; `lane_done` runs scripts/lanecheck itself. `kept_while_held` asks every protection of the page's table at the deletion: a new rule gets a folder there. `no_rm` refuses every way to remove that is not on its written list `MAY`, in tmpdir.sh, wtprune, scratchprune, borrowtree and saferemove.py.
- **tmpdir.sh.test** — the root's definition, and that the prune reaches scratchprune's age rule; **wipe.py** — how these two tests drop their own directories (only names their mkdtemp makes).
- **borrowtree.test** — scripts/borrowtree (D230), in `make test-remover` like the others: `borrowtree_cases.py`, the same frame (own marked root, `precious`, planted faults); the tool runs in a child process so that it can be signalled and killed. A mount, a full disk and a foreign lane folder are played by a hook, not made. A child starts with plain signals (`plain_signals`), so the test is the same under nohup, `&` and boxqueue. `MAY_PASS` is the second, independent list of what a child may be given: a new name goes into both. What saferemove.py itself refuses is scratchprune.test's.
- Run an acting command by hand only where the real scratch root is not visible: `bwrap --ro-bind / / --dev-bind /dev /dev --bind PRIVATE_DIR /var/tmp ...`.
