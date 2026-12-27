# r63fix report: the K229 repair applied and proved (R-63)

Lane r63fix (sonnet), branch lane/r63fix, cut from lane/memfn-r63 at 5a057abe7.
Build go: the owner, 2026-12-26, "fix the bug". Kit ruling: the 132 are row defects.
Evidence (committed): `docs/dev/lanes/r63fix_evidence/`.

## Fix

Commit 6ed2ae8fd: r63n2's diff (`docs/dev/lanes/r63n2_evidence/k229_repair.diff`) applied
unchanged with `patch -p1`, two files, +32/-4 (`git diff --stat 5a057abe7 HEAD`):

- `memfn/src/window_frame.c`: `e_func_holds` (form FUNC, handoff RETURN, wfloor not EXPR,
  then `e_legacy_holds`) and `e_stmt_holds` (form STMT, handoff ASSIGN|ON_MISS, then
  `e_legacy_holds`) replace the shared `e_legacy_holds` in `wf_erows[]`.
- `memfn/src/window_stop.c`: `entry_is()`, used by `a_parked_holds` (PARKED),
  `a_model_holds` (RESEED), `a_mass_holds` (NONE): Table A as one change.

`wfloor` check: the gate's class for it has only SUBJECT/EXPR/unstated (`cl_wfloor`,
memfn/src/gate.c), so "not EXPR" is exactly what the contract (W_SUBJECT) admits.

Premise test, on the unmodified tip: `bash tests/memfn/run_n2_sample.sh` ended
`== N2 DONE rc=5 would_decline=132 ...` (evidence `n2_sample_premise.log`).

K229 text for main (main owns known_issues.md; not edited here): K229 is FIXED at 6ed2ae8fd:
the window family's rows E-func, E-stmt, A-parked, A-model, A-mass now state the facts their
contracts key (their predicates held wider; N2's defect class, the gate declined each one).
The census was right and is unchanged. Corrected date: red since `c4164f15b` (R-29, the window
family's arrival; `a623ced02` is the last green), NOT 813f43ec8 (r63n2 report, Reproduction).

### Class and siblings (D203)

Class: a first-match kit row whose predicate (`holds`) is wider than the fields its contract
keys, so the gate (which reads the contract BEFORE the predicate) moves the selection.
Survey (all `gate_contract` tables of the window family; the sample reaches only wfA and wfE):

    grep -n "WF_CT_[A-Z](" memfn/src/window*.c | grep -v define   # 16 contracts: E 2, M 3, S 6, A 5
    grep -n "static const gate_contract\|^const gate_contract" memfn/src/*.c | wc -l   # 50 in the kit

- Table E: E-find (`wf_find_ct`) and E-generic (`wf_floor_ct`): E-generic is the floor (keys
  nothing); E-find's predicate is `fx->holds || fx->refused`, its contract keys STMT/ASSIGN
  (r63n2 "E-FIND" comment, window_frame.c); it is reached by the sample and census 0 holds.
  Not a defect found.
- Table M (wfM, 3 rows; window_margin.c): contracts key ONLY `alts` (ONE / MANY / MANY).
  `m_one_holds` is `na == 1` (exact); `m_margin_holds` and `m_parked_holds` hold only at
  `na == 2`, NARROWER than MANY. A narrower predicate never makes the gate decline. SIBLING
  COUNT: 0 wider (grep above: window_margin.c lines 16-19, 32-48, 58-60).
- Span table wfS (6 rows; window_span.c): `WF_CT_S` serves every field as MF_ANY (it keys
  nothing: `use_nothing`, `[FLD_entry] = MF_ANY, [FLD_core] = MF_ANY`), so no predicate can be
  wider than a contract that states no key. SIBLING COUNT: 0.
- Table A residual, NOT fixed here (named, unmeasured): `ct_a_parked/model/mass` also key
  `core` = CORED (`WF_CT_A`, window_stop.c). `a_parked_holds` reads `p->ycore` (a core
  position), but `a_model_holds` (`f0 >= 0 && any_scan`) and `a_mass_holds` (`any_stop`) do not
  read `core` directly. The census reads 0 after the repair, so no sample site is a NOCORE
  alternative reaching those rows; whether a NOCORE alternative can reach them is not measured
  here. 2 rows, candidates for a follow-up census over a wider population.

## Identity

`python3 scripts/emit_sweep.py --ref 5a057abe7 --tree-rev HEAD` (both sides built from
`git archive`, gcc-16, PCREC_BOXLOCK=0; self-check first): `emit_sweep: DONE rc=0`,
elapsed 763.6 s. Every stream `movers=0 asymmetric=0` (22 stream lines: corpus argv byte/vm/
emit-ir 8858 patterns, composition 521 files / 94 artifacts, dumps 7, facts, emit-ir-auto,
stderr; evidence `emit_sweep_summary.txt`). 0 movers: the emitted C does not move by a byte.
No abi bump, no spec hunk (nothing a caller observes moved).

## Validation

1. `bash tests/memfn/run_n2_sample.sh` on the commit: `== N2 DONE rc=0 would_decline=0
   noend=0 ==`, "PASS: N2 sample: rc 0 ... over 12 witness patterns x 3 arms"
   (`n2_sample_after.log`; the log's last lines).
2. emit_sweep: 0 movers (Identity).
3. G2, failure lists diffed against the base tree (`git archive 5a057abe7` built in scratch, same
   box, same command):
   - `make test-memfn-g2` (the Makefile's `--quick` tier, 1 min class): RED on both, lists
     IDENTICAL (`g2quick_*.fails`): 10 failed in both, 70,249,053 checks passed in both. The
     reds: SIMD family x5 (facts, answers, paths, plants-a, plants-b), window family and
     window family traced (`floor default loops report: 5 < 7`, `floor head 64 loops report:
     5 < 7`), find-any, one-member, rows `(b) rows never chosen: fn/mfind-w16 fn/mfind-w32`.
     These are the Mac box's standing reds, present at the base and untouched by the diff.
   - `make test-memfn-g2-full` (the FULL run, gcc and clang, opt-in): RED on both, lists
     IDENTICAL (`g2full_*.fails`): 9 failed in both, 445,559,280 checks passed in both.
   Reading of the brief: "FULL" named for `make test-memfn-g2`; the Makefile's `test-memfn-g2`
   is the quick tier, so BOTH tiers were run. A green G2 on the Mac is not available at the
   base either; the proof is the identical failure list and check count. No G2 failure is new.
4. `PCREC_BOXLOCK=0 bash tests/mech/run_sabotage_matrix.sh S668`: DETECTED (`n2sample:1fail/0pass`,
   three populations hit, reach ok 2/2). Same for S689: DETECTED (`n2sample:1fail/0pass`, reach
   ok 1/1). Both measured at 6ed2ae8fd (`mech run COMPLETE: 1 rows (unexpected: 0, undetected:
   0 ...)`).
5. `python3 -I scripts/m6read_check_sab_anchors.py`: "all anchors resolve" (2425 sabotages,
   2516 anchor sites); no row stale, none re-anchored.
6. `make CC=gcc-16 strict`: clean (`whole tree compiles clean with -Werror -Wshadow`).
   `make test-registry`: green (236 + 219 checks, 0 failed).
   `make test-rxtsource`: RED on this Mac, 2 failures, both outside the diff: C3 `global.rxt`
   line 964 (`\B` on the empty subject: python `re.finditer` oracle reports 0) and K255 "a
   missing file at the end of a long chain" (the refusal prints `/private/var/tmp/...`, the
   test expects `/var/tmp`: the Mac's /var/tmp symlink). Neither touches memfn; NOT diffed
   against the base (a 5-minute run each side); named so the manager can read them.
   `make test-codegen`: RED on this Mac, 4 of 23 scripts (SABCOMPILE: 3 plants that do not
   compile, incl. `src/ir/dfa.c` unused-but-set under gcc-16; K100 restarted artifact;
   `empty .text` cells, a Mach-O objdump reading), failure lists IDENTICAL to the base
   (`codegen_*.fails`, 42 lines both). No new red.

Disclosure (process): my first `test-codegen/registry/rxtsource` run went out without the
Mac suite lock (lane r61art held it); I let it finish and took the lock (`owner r63fix`) for
everything after, removing it when done. That first test-codegen run hit my 900 s timeout under
contention (rc 124) and was re-run under the lock to completion.

## Standing home

K229's class: a script that is a matrix arm and runs nowhere standing: `tests/memfn/
run_n2_sample.sh` (S668 and S689's only suite). The kit owns no make fragment: `tests/memfn/`
has none (its CLAUDE.md lists scripts and names top-level `make test-memfn-*` targets), and
`TEST_SECTIONS`, `tests/ci/cloud_test_shards.tsv`, `measured_test.tsv` are main's. So NO edit
here: the proposal for main, exact hunks:

Makefile, after `test-memfn-reach` (about line 1597), and the name in `TEST_SECTIONS` (the
line 492 block, beside `test-memfn-reach`) and the `.PHONY` list (about line 2541):

    test-memfn-n2sample: all
    	@if [ -n "$(TEST_TRAILER_DIR)" ]; then mkdir -p "$(TEST_TRAILER_DIR)" && touch "$(TEST_TRAILER_DIR)/test-memfn-n2sample.ran"; fi
    	CC="$(CC)" bash tests/memfn/run_n2_sample.sh

Then `tests/ci/cloud_test_shards.tsv` and `measured_test.tsv` rows for `test-memfn-n2sample`
(unmeasured until a CI run records it; weight below), then `bash tests/ci/cloud_population.sh`
and the TT-9 manifest check (`run_n2_sample.sh` is a `tests/**/run_*.sh`: it needs its row in
`tests/lib/san_scripts.txt` xor `san_excluded.txt` with a reason; it builds `-DMF_TRACE`, so a
san exclusion reason "builds its own traced tree" is the likely one).

Runtime: about 90 s standalone on the Mac (JOBS=8; almost all the `-DMF_TRACE` build); the
census itself measured 14 s in the matrix (`clean-tree run: arm-n2sample 14 s`). Parallelism:
the build is `make -j$JOBS` (already parallel); the census is one serial process over 12
patterns x 3 arms (each arm 0.1-0.2 s in `n2_sample_after.log`), nothing to parallelise there.
A `TRACEBIN` reuse of an existing traced binary would remove the build; not worth a mechanism
before a measured need (D77). Rejected again: folding into `test-memfn-rows` (an 8 s shard).

## Cloud runs

`scripts/cloudrun --owner kit --kind mechrows --rows S668,S689` from the worktree: `cloudrun: DONE rc=0 pushed c215849e9 -> cloud/kit/mechrows/HEAD-c215849.rows.S668_S689 owner=kit kind=mechrows` (verdict not waited for). Proof, `git ls-remote origin 'refs/heads/cloud/kit/mechrows/HEAD-c215849*'`:

    c215849e93f3181220f6cbae400826f2962ab40d	refs/heads/cloud/kit/mechrows/HEAD-c215849.rows.S668_S689

The pushed sha c215849e9 is the cloudrun's own commit; the repair is 6ed2ae8fd.

## STATE AT HANDOFF

- Branch lane/r63fix; repair commit 6ed2ae8fd; report and evidence committed after it.
- Rulings file last entry applied: none (the file was empty at launch and at each re-read:
  before the commit, before the long runs, before this report).
- Verdicts: sample rc 0 / would_decline 0; emit_sweep 0 movers; G2 quick and full failure
  lists identical to the base; S668, S689 DETECTED; anchors clean; strict clean; registry
  green; codegen red identical to base; rxtsource red, 2 Mac-environment failures, not
  base-diffed.
- Main-owned follow-ups: K229 text (Fix), the Makefile/shard/TT-9 hunks (Standing home),
  Table A `core` residual (Fix, Class and siblings).
- Scratch (not committed): /var/tmp/pcrec-claude/scratch/r63fix/ (logs, `base/` archive copy of
  5a057abe7 and its build tree).
- The Mac suite lock was removed.
OWED: none
