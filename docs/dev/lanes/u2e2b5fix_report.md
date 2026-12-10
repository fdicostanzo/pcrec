# Lane u2e2b5fix report (r174 Manager rulings 2 and 3 on step (d))

Branch `lane/u2e2b5fix` (cut from `lane/u2e2b5` head ed307c247). Tier sonnet. Sabotage ids used: S4230, S4231, S4232.
Rulings file `docs/dev/lanes/u2e2b5fix_rulings.md`: empty at every checkpoint; last R-n applied: none.

## Premise test

Both plants reproduce on the UNMODIFIED branch (plant defs from the coordinator's `plants/defs/`, built from the lane head, `run_product_emit.sh` on the plant's own harness):

- VNB (floor-0 arm drops its `break`): `checks passed: 17, failed: 0`. GREEN, as r174 CHECKS-2 said: the driver passed argv storage, which ASan does not guard.
- VIDX (edge table row spacing always `ncls`): `checks passed: 17, failed: 0`. GREEN, as r174 CHECKS-3 said (the 440 wrong cells of 4,374 on `(?<!ab)c+ -fno-premul-table` are the critic's count; here the new indexed cells below go red on the same defect, 2 of 2).

## Remodel

STRUCTURE-1 (commit e3b85f195, its own commit): ONE per-state table loop, `emit_state_table(c, d, r, type, name, cell_fn)`, read by the accept table (`state_cell_accept`), the twin table (`state_cell_twin`) and the edge table (`state_cell_edge`); `emit_acc_table` and the two hand loops are gone. Emitted C of the DEFAULT and the LEVER (`--harness=product --harness=product-emit --engine=dfa`) compiler, base (lane head) vs remodel, every row of both populations with its own flags/encoding/engine, files AND stderr AND rc compared with `diff -r`:

| population | default | lever |
|---|---|---|
| look (1,650 rows) | 1,593 compiled, 57 refused: 0 diffs | 1,021 compiled, 629 refused: 0 diffs |
| unique (6,554 rows) | 6,120 compiled, 434 refused: 0 diffs | 3,929 compiled, 2,625 refused: 0 diffs |

39 lever artifacts of each population carry the edge table (the remodel's reach). The plant anchors the remodel moved (S4172's `rep_n` line, S4192's call line) were re-pinned in the same commit; S4172 now plants the one loop, so it moves all three tables (header says so). No default byte moved.

## Fixes

- CHECKS-2: `tests/lookaround/run_product_emit.sh`'s RESOLVE/DEADSTART driver copies the subject into an exact-size `malloc` (the argv read is gone); RESOLVE gains the edge cells `(?<!ab)c+` `cc` from 0 -> `0,2`, `bcc` from 1 -> `1,3`. Row S4230 from VNB. Drilled: plant VNB red 3 cells (ASan heap-buffer-overflow); unplanted green (17/0).
- CHECKS-3: cells `-fno-premul-table` `(?<!ab)c+` `c` from 0 -> `0,1`, `cc` from 1 -> `1,2`. Row S4231 plants the EDGE table's call alone (a copied repr with `acc_wide = true`; VIDX's own anchor died with the remodel). Drilled: red 2 of 2 (`got -, libpcre2 0,1`; `got 0,2, libpcre2 1,2`).
- GENERAL-1: product_check gains `{ "(?<![\\s\\S]{2})c+", "xc", CK_PRODUCT }` (the edge-only machine); S4194's suites become `prodemit core`; `dist_witness_len` counts the edge distance. PASS pins 792 -> 805, collide 771 -> 784 (+13 each; run_core_tests.sh comments say so). Drilled: S4194 plant `FAIL ... dist_accepts 0 (nonzero adist reads 8456)`, unplanted `13 passed, 0 failed`; the whole unplanted binary 805 PASS / 80 NOTE rc 0, collide 784 / 80.
- GENERAL-2: product_check's reverse simulator no longer models the deleted floor (`rev_before` and the `before` parameter removed; the walk goes down to 0 or the twin's death); R4's agreement check kept; both comments and src/core/internal.h's rewritten. The whole case list stays green with the simulator walking to 0 (805 PASS), which is the independent control of NETS-1's argument.
- CHECKS-4: cell `(?<!ab)c*\z` on the empty subject from 0 -> `0,0`, row S4232 from VSRC. Drilled: red (`got -, libpcre2 0,0`) plus product_edge.rxt's 3 cases; unplanted green.
- CHECKS-1: S4191 and S4192 headers state the route that fires (`-Werror` of the generated code; `unused variable` / `-Werror=overflow`) and name the answer cell as the backup.
- CHECKS-5: product_edge.gen.py header says nine of ten blocks need (d) and the two match-end blocks do not; new block `(?<![a-z]{2})\B\w+` (`ab`, `a1`, `xab` from 1, libpcre2-generated through p2gen); product_edge.rxt regenerated (10 blocks, 138 cases). Drilled with plant S4190 (floor left at 1): the new block's 3 cells fail (`expected 'match 1 2' got 'nomatch'`), while the `\b` block stays green (its leg is unreachable, now named).

## Docs

- GENERAL-3: checkers.md (d)'s AS BUILT records that the edge cell rule sits OUTSIDE `acc_value_kinds[]` against r167 D8, and why (one rule `1 + edge` serves every live row once `dist_accepts` counts the edge, so a per-row column would hold two identical entries; the guard is a consistency check over-refusing at worst), plus design-summary item 5's note.
- STRUCTURE-3: stale floor prose in product_resolve.gen.py/.rxt (regenerated; the diff is the header only) and tests/lookaround/CLAUDE.md. The twin and edge tables' emitted block comments were NOT added: they would change emitted scaffolding, which is an abi event (D76/D94) and moves the stamp in every default artifact, so they cannot satisfy "no default byte moves"; recorded in checkers.md for (f)'s flip, where the abi bump is paid anyway.
- GENERAL-6: a paragraph in (d)'s AS BUILT: nothing for (e), (e2), (h), (j); (f): the guard becomes reachable by default, edge-only machines take `dist` by default (name it in the re-pin), the lever-spelling grep grows 41 -> 47 files; (g)/(i): GENERAL-4's redundancy; gate item 8 reworded to the twin's death and pointed at S4230.
- Not done by ruling: STRUCTURE-2 and GENERAL-4 (PLAN).

## Gates

Run by this lane (niced, -j2, the box was held by queue job 401):

- `make strict` rc 0 (whole tree -Werror -Wshadow).
- `python3 scripts/m6read_check_sab_anchors.py` rc 0: 1,652 sabotages (1,725 anchor sites) all resolve, 81 runner plants apply.
- run_product_emit.sh on the unplanted tree: `checks passed: 17 failed: 0` (10 blocks reach the edge table, 15 resolve cells).
- product_check whole list (805 PASS) and its collide pass (784 PASS).
- Plant drills above (S4194, S4230, S4231, S4232 red; S4190 drill for the new block).

OWED to the queue (suites too heavy for the held box): `make test-codegen`, `make test-lookaround`, `make test-core`, `make test-memfn-arch`, `make test-compound` are all inside job 410's `make test`; none was run separately.

## STATE AT HANDOFF

Everything committed on `lane/u2e2b5fix`; no default emitted byte moved (identity above). Owed queue jobs (niced, `bash -n` + `--dry-run` done; names for `scripts/verdict`/`monread`):

- `410-u2e2b5fix-test` (make test; key u2e2b5fix-test)
- `411-u2e2b5fix-mech` (rows S4230 S4231 S4232 S4172 S4190-S4194 S4130 S4170 S74 S3794 S4089, then REACH_ONLY over the rows touching the edited sites; key u2e2b5fix-mech)
- `412-u2e2b5fix-sweep` (emit_sweep.py default identity vs lane/u2e2b5's head, `--ref-bin /var/tmp/pcrec-pcrec/scratch/u2e2b5fix/basebuild/pcrec`, expected 0 movers; key u2e2b5fix-sweep). Do not delete `scratch/u2e2b5fix/basebuild` before it runs.

Rulings file: empty, last R-n applied none. PLAN items left: STRUCTURE-2 (fold the edge table where equal to the accept table: builds on `emit_state_table`), GENERAL-4. A closure check (one critic) follows per the manager's ruling 6.
