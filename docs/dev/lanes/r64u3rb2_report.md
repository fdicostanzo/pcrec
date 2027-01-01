# r64u3rb2 — R-64 U3 re-based on main a second time (R-23)

Lane r64u3rb2 (opus, 2026-12-31), branch lane/memfn-r64u3 in worktrees/r64u3. Charter: the kit manager's R-23
(docs/dev/lanes/r64u3_rulings.md); R-1..R-22 still bind. Method: the first re-base's (docs/dev/lanes/r64u3rb_report.md):
emit_sweep with PCREC_BOXLOCK=0, r64u3_evidence/deny_identity.py, and BASE built as an export (`scripts/borrowtree`
refuses on Darwin). Evidence: docs/dev/lanes/r64u3rb2_evidence/ (the two run scripts are in it).

## Summary

- **Merge:** 9c3e79ec6 merges origin/main af99e4aae (130 commits) into the U3 tip f35e0b09a. I ran `git merge`
  alone, never rewrote the branch, and resolved four conflicts (below). `make CC=gcc-16` and `make CC=gcc-16 strict`
  were clean before the merge commit.
- **BASE** = af99e4aae, exported twice under the lane scratch:
  - `refabi`: only `PCREC_ARTIFACT_ABI` set to 122 (U3's abi number), so U3's abi event is not counted as a mover.
    All byte comparisons use it.
  - `base`: pristine. The suites ran in it.
- **Identity at the default:** emit_sweep `--ref-bin refabi --bin build/pcrec`, every stream, with the three
  walk-level `--list-axes` rows declared new. **0 movers and 0 asymmetric on every stream.** The SELF-CHECK
  passed and every tag floor held (r64u3rb2_evidence/sweep/emit_sweep_default.log):
  - c-default and c-vm: 8952 compared of 9633;
  - emit-ir-vm 8976; facts 8970;
  - emit-ir-auto x4 and stderr: 9633 each;
  - composition: 40 producing of 534; dumps: 7.
- **Deny identity:** r64u3_evidence/deny_identity.py compares REF `-fmemfn-simd=T` with TIP `-fmemfn-simd=T
  --memfn=<every level T admits>`. It covers 7386 distinct patterns, byte and utf8, on the default engine and the
  VM. **PASS: 0 movers in all 12 cells** (r64u3rb2_evidence/deny/deny_identity.log).
- **The control counts, re-measured** (TIP with no deny against REF), are U3's census unchanged:

  | target | byte c-default | utf8 c-default | c-vm |
  |---|---|---|---|
  | x86-64 | 308 | 120 | 0 |
  | x86-64-v3 | 416 | 127 | 0 |
  | armv8-a | 416 | 127 | 0 |

  So tests/axes/memfn_arm.py's walk-vector-w32 floor (416/127) and walk-vector-w16 floor (308/120) hold as pinned.
- **emit_sweep `--memfn=no-walk-vector` at each SIMD target** (`--extra`, streams c-default and c-vm, one sweep per
  target): **0 movers, 0 asymmetric at armv8-a, x86-64 and x86-64-v3** (sweep/emit_sweep_deny_*.log).
- **emit_sweep with vector code on** (`--extra=-fmemfn-simd=T`, no deny, sweep/emit_sweep_von_*.log,
  movers_von_*.txt):
  - **c-vm: 0 movers at every target.**
  - **c-default:** 655 rows (416 distinct patterns) at armv8-a, 461 rows (308) at x86-64, and 655 rows (416) at
    x86-64-v3, with 0 asymmetric.
  - **These movers are the levels and nothing else.** Each target's distinct count is exactly its byte control
    count above. Deny identity shows that TIP with the levels denied is REF's bytes for every pattern. So every
    vector-on mover is a pattern whose walk renders a vector level, which is what U3 adds, and no mover comes from
    anything else. A vector-on sweep cannot read 0 against a base without U3; the brief's "0 at vector on" is
    met by the deny arms.

## The merge: shared files (both sides moved; outside memfn/)

Twelve files moved on both sides since a6502f523 (r64u3rb2_evidence/shared_files.txt). Eight merged clean, and both
sides' text is kept. Four conflicted.

| file | main moved | U3 moved | the merge kept |
|---|---|---|---|
| src/gen/emit_dfa.c | the CAND_MA mask also needs `!pcrec_fit_split` (a VM-free search) | `PCREC_ARTIFACT_ABI` 121 -> 122 | both (clean) |
| docs/spec/match_api.md | the VM-free search's text (`a(b\|c)+d`, `RX_VM_SEARCH "dfa"`) | the abi 122 readers (§6 guard, field table, abi sentence) | both (clean) |
| docs/spec/tuning.md | §2.63 on by default; §2.5¶1, §2.12¶1, §2.19¶5 | §2.43¶4 (the walk levels) | both (clean) |
| docs/spec/limits.md | §3.2¶3, §3.3.4a¶4, §5¶1, §8.4¶1e | §8.3¶1 (target-dependent text) | both (clean) |
| tests/axes/memfn_arm.py | pres-ctx witness `((?<*a)zz*)` | the walk-vector-w32/-w16/-q16 rows | both (clean) |
| tests/codegen/run_codegen_tests.sh | ceiling rows run `-fno-vm-free-search` | `ABI_EXPECT=122` | both (clean) |
| tests/mech/run_sabotage_matrix.sh | the split arm's comment | the g2wv arm | both (clean) |
| docs/dev/history/claude_md/docs__dev__lanes.md | history lines | history lines | both (clean) |
| tests/codegen/run_recursion_identity.sh | FILEPIN and ABASEPIN -> d87406dc9 | U3's FILEPIN c6bcfe2f8 | **conflict on FILEPIN:** U3's line kept, then re-pinned to the merge, with main's d87406dc9 / a338a8632 / 7e5cc4aad chained into its history. ABASEPIN is main's d87406dc9 (it merged clean). |
| docs/summary/testing.md | `verified:` dd65d07ba, a lane-housekeeping paragraph | `verified:` c6bcfe2f8 | **conflict on `verified:`:** main's text, then bumped to the merge |
| tests/ci/cloud_axes_shards.tsv | regenerated | regenerated (the three level units) | **conflict:** main's taken, then regenerated |
| tests/ci/cloud_mech_shards.tsv | regenerated | regenerated (U3's rows) | **conflict:** main's taken, then regenerated |

No file under memfn/ moved on main's side. U3's level text is therefore the text the first re-base checked.

## The pin package (found by grep; f295c19ae)

- **(B) identity FILEPIN** (tests/codegen/run_recursion_identity.sh): self-pinned to the merge 9c3e79ec6, abi 122
  unchanged. No later lane commit touches src/, cli/, lib/ or memfn/src/. The manager re-pins to the landing merge.
  ABASEPIN is main's d87406dc9, merged as main wrote it.
- **abi readers:** main is still at 121 (af99e4aae's `PCREC_ARTIFACT_ABI`), and the tip is at 122.
  - Main's 130 commits add no live reader of 121. The `121` hits main added are history: report and journal
    lines, the old FILEPIN chain, and a captured header in sumdocs_report.md.
  - U3's five match_api.md readers and `ABI_EXPECT` read 122 at the tip.
- **Cloud shard tables:** `bash tests/ci/cloud_reweight.sh axes` and `... mech` regenerated them from the committed
  measured files. `tests/ci/cloud_population.sh` then reads:
  - mech: 120 shards hold the 2695 ids exactly once;
  - axes: 24 shards run 151 jobs and 54 passes exactly once;
  - ubsan and asan: hold.
- **docs/summary/testing.md:** it drifted on tests/mech/run_sabotage_matrix.sh (U3's g2wv arm). Its claim is
  unchanged, so I bumped `verified:` to the merge; `summary_lint.py --drift` then reads drift 0.
- **Lints:**
  - `reach_shape.py --all tests/mech/sabotages`: 1163 probes, 0 refused.
  - `m6read_check_sab_anchors.py`: green.
  - `check_sab_reach_arms.py --selftest`: green.

## Suites that count, at the tip and at BASE

I ran them one after another on the Mac (gcc-16, PROCS=6, PCREC_BOXLOCK=0): at the tip in the worktree at c893be4b9's
src (9c3e79ec6), and at BASE in the pristine af99e4aae export. Per-suite FAIL-line sets, normalised for the tree path,
were compared by r64u3rb2_evidence/cmp.sh (suites/cmp_*.txt, plus each side's FAIL lines).

| suite | tip | BASE | red only at the tip |
|---|---|---|---|
| test-registry | green (133 s) | green | none |
| test-codegen | red: run_codegen_tests ([SABCOMPILE]), run_size_term (K100), run_case_spelling_identity (empty .text), run_residual_twins | red: the same, plus 3 FAIL lines (the reach_shape selftest, the Sg1/Sb1 runner) | **none** |
| test-rxtsource | red: C3 verify_rxt (the Mac's python 3.9 oracle) | red: the same, plus C1 leg A/B/C disagreements | **none** |
| test-memfn-rows | green; rows_check prints q16 OPEN at CANDIDATE (R-2) | green | none |
| test-memfn-g2 | red: run_g2_win `floor default loops report: 5 < 7` and `head 64` (each twice) | red: the same 4 lines, identical | **none** (the Mac-only floor, kit journal 2026-12-12) |
| test-memfn-arch | **red, then FIXED:** S5979 class 6 (arch-noun), 1 hit, 0 allowed | green | **S5979, fixed in c893be4b9** |
| test-startset | green (674 s) | green | none |

- **The one red at the tip only.** It is test-memfn-arch on S5979's `SAB_FAMILY=arm64` line and its comment. R-22
  added that line (f35e0b09a), after R-21's allowlist rows, and test-memfn-arch was not re-run then.
  - **Defect class:** a sabotage row edited after its C4 allowlist row was measured.
  - **Fix:** one exact-count row (file, class 6, 1 hit) in tests/memfn/c4_allowlist.tsv, in the reason form of
    S5654's class-6 SAB_FAMILY row. No class or count was widened.
  - **After the fix:** `make CC=gcc-16 test-memfn-arch` and `tests/memfn/run_arch_blind.sh` each read 32 passed,
    0 failed (r64u3rb2_evidence/arch_after_fix.log).
  - **Sibling sites:** test-memfn-arch reads every row, and S5979 was its only finding.
- **BASE's extra reds** come from the export having no `.git`: the reach selftest and the runner rows read the
  repository, and C1 reads the realpath (`/private/var`). Apart from S5979, every tip red is also red at BASE.
- **Answers, G2-WV at the tip** (`memfn/tests/run_g2_win.sh --wv`, armv8-a native, gcc-16; g2wv/g2wv.log):
  - 363 cases compared (d>0 112): 52,827,390 cells and 485,820 entry cells; bitmap writer 363.
  - **Checks: 1419 passed, 0 failed.** These are the r64u3 and r64u3rb figures exactly.
  - 277 cases are LISTED, not compared (no walk macro at OFF).
  - The x86 cells are the cloud's.

## The intersection method (intersection_in_tests.md §5): does a U3 check need it?

**No U3 check should use it today, and I built nothing for it.**
- **What §5 offers:** a proof that a place's byte set is what a row says, for example `&~(?s:.{4}a.*)` for "place 4
  is always `a`". It decides the `narrow-place` row (tuning.md §2.63¶2a).
- **Why that is not U3's fact:** U3 does not derive any set. Its levels take the walk's stop set as the site states
  it (the window search's and R-62's table), and only the set's size picks the level: w16 needs a set of at most
  three bytes or four ranges.
- **What already checks the levels:** G2-WV judges each level body against python `re`'s reading of the class, over
  a generated stop-set x offset space at both layers. That is already a control with no source shared with the code.
- **Where it would belong:** in a check that the stop set a window site states is the pattern's true place set. That
  would be the window search's own check, not U3's. Its trigger is a reported wrong stop set (D77).

## STATE AT HANDOFF

OWED: none

- **Charter:** R-23, every item done; the last ruling applied is R-23. R-1..R-22 still bind, and nothing in them is
  reopened.
- **Commits** on lane/memfn-r64u3, pushed:
  - 9c3e79ec6: the merge;
  - f295c19ae: the pin package;
  - e05de7c9e: the sweep evidence;
  - c893be4b9: S5979's allowlist row;
  - then the report.
- **Not left behind:** no queued jobs and no borrowed trees. BASE was hand-exported under the lane scratch, because
  borrowtree refuses on Darwin. The Mac lock was released at 18:51.
- **The kit sends next** (R-23): the cloud test and recidentity at the new tip. U3's walk code did not move in this
  re-base, so the mechrows of R-22 stand; only S5979's allowlist row is new.
