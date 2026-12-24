# r340 smallchecks-code (code), lane/smallchecks b92b93633, base 908e8a612 line (7b28bd5c0)
One critic (coordinator, no sub-launches). Work in scratch only; no repo or installed hook touched.

## Verdict
ACCEPT. No FIX-NOW. No way found for an ordinary commit to skip a present, regular check file.
Manager action at landing: the INSTALLED .git/hooks/pre-commit is still the old one (3 `-x` tests); run `make hooks HOOKS=pre-commit`.

## Findings (all LOW)
F1 new refusal: a CONFLICTED merge of main into a branch older than a top-level doc on main re-judges main's doc as added.
  Repro: probe.sh case "conflict-resolved merge" -> rc=1 "refused: ... docs/design/solo.md". The 3 missed docs are exposed (many old local
  branches lack them; active lanes not counted). Escape PCREC_FAMILY_OF_ONE; the script header documents it only for landing a lane.
  PROPOSED PLAN: in check_docs_subdir.sh skip a path that exists in MERGE_HEAD.
F2 pre_commit_gates.test is run only by mech (arm `precommit`, S5330-S5332); no `make test`/CI section names it (nor check_docs_subdir.sh.test).
  PROPOSED PLAN: add both to a doc-lint tier.
F3 hook's python gates keep "not a regular file = missing": spec_history.py / doc_census.py / anchors / summary_lint as a DIRECTORY or DANGLING
  LINK -> skipped, rc=0 (`-f`); docs_subdir.sh as a dangling link -> skipped, rc=0 (`-e`). Contradicts the header "skipped ONLY when its file
  does not exist" only in contrived trees. PROPOSED NOTED (or `-e || -L` in one line each).
F4 plants in the anchor, census and summary gates stay GREEN in all hook tests (P4, P5, P7). Pre-existing coverage gap (spec gate is covered by
  run_hook_selftest.sh). K241's "one test commits through the real hook" is met for the 3 shell gates only. PROPOSED PLAN.
F5 sibling sites of the dropped-file class remain: `rc != 0 -> continue` on `--list-source` in scripts/cls_identity.py:141,
  tests/startset/startset_lib.py:76, tests/endmark/mover_census.py (corpus()), tests/codegen/reqcube_check.py:524 (4 sites, grep).
  PROPOSED PLAN (D203: share list_source_patterns).
F6 `--data limits --ref <REV>` builds the OLD binary from REV and lists the WORKING-TREE corpus with it (emit_sweep.py:3955, :3995): a REV older
  than a corpus directive, or uncommitted newer corpus, now stops where it silently shrank. Stop is correct; `--no-corpus` is the way out
  (the documented fixture already uses it). PROPOSED NOTED.
F7 pre-existing, now live: a non-ASCII top-level name (docs/design/cafe-acute.md) passes D205 (git quotes the path, the regex misses); probe "non-ascii".
  PROPOSED NOTED (`-c core.quotePath=false` in hook and script).

## Probed and held
- Signal-killed check refuses; directory as a shell check refuses (rc 126); missing python refuses (nonzero, by reading); missing bash stops the hook (by reading).
- A check truncated to empty passes: by design, not a skip.
- Old worktree with old check script under the new hook: refuses only a top-level doc add (arch note included) until main is merged in. Acceptable.
- Stale allowlist entry refuses (exit 2) only commits adding a top-level doc; family-dir adds pass. Allowlist has no stale entry at b92b93633 (self-test).
- Rename of a note to top level and rename within top level pass as specified.
- Q2: main sweep lists with the TREE binary over its own tree (--tree-rev: built and listed from the same rev); --ref/--ref-bin older binaries never
  enumerate. Other callers (memfn censuses, memfn_arm, arm floors, d3floor) pass the current build over the current tree. Axis wrappers list fine.
  At b92b93633 exactly the 3 NOT_PATTERN_FILES of 375 `.rxt` fail to list. A stale build/pcrec now stops by name (intended).
- Tests: pre_commit_gates 11/0, check_docs_subdir 34/0 (needs a git tree; fails in a bare export, not this lane), emit_sweep.py.test 42/0.
- Plants RED: docs gate -x, claudemd -x, plan -x, arch form admits docs/dev, design without note, signal-killed listing dropped, skip by
  directory, enumerate swallows the stop, spec gate result ignored (run_hook_selftest). GREEN: P4/P5/P7 (F4); P8 is an equivalent mutant (ACR already
  covers renames).
Scripts: probe.sh, plant.py in this directory.

## Rulings (main, 2026-12-24)

F1 FIX-NOW, done: a path the merged-in side holds is not judged again; two cases in pre_commit_gates.test (red without the fix). Main merges into older branches at every landing, so this would have been met at once.
F2 NOTED: D48 keeps the scripts' self-tests out of `make test`; `make -C scripts test` runs both. F3, F6, F7 NOTED (F7: no document here has such a name).
F4 NOTED: those gates are python run by name and have their own tests; one more hook case each when one of them is next changed.
F5 BUG K257.
