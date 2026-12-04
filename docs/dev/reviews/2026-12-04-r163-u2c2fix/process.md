# r163 u2c2fix process
- setup start 23:11; trees: subject (worktree), reviewed (0acf42a46 archive), poison (ASan + block-closing mark), trace; 12 plants; all built by ~23:20 (box loaded, niced).
- FREEZE: SUBJECT 4bf5d6080, main a82269ef7, decisions/plan last at db7610d54 on main.
- FREEZE NOTE: frame.c cites the denied lane report as the arena-top precondition proof.
- 23:20 both critics died at the weekly limit with EMPTY files (~4.5 min, ~50 tool uses each); scratch moved to <lens>/prev/; relaunched fresh 06:19 12-04
- 12-04 relaunch: memory ~9 min, 68 tool uses, file complete, lanecheck DONE; registry ~10 min, 75 tool uses, file complete, lanecheck DONE. Both reused the predecessors' prev/ scratch.
- Verification inline (coordinator): R-2 reach, R-3 catch, R-4 anchor grep; all HOLD. R-2's failure itself is gdb-injected.
- Overlap: MEMORY-1 = REGISTRY-2 (same control gap, two sides). Budget: memory lens 499 compiles vs cap 400 (disclosed; 40 a self-caused re-run).
- Draft 12-04; review worktree pruned.

**Process observations:** (1) The API limit killed both first critics at ~4.5 min with EMPTY files after ~50 tool uses each, despite "append the moment you have it": a critic's first minutes are setup, so nothing was appendable. (2) The coordinator's out-of-tree POISON tree was what made the arena-top precondition testable at all; both lenses independently said the tree should carry it (R-1). (3) The kit's unit.sh linked alloc_check without the injector header, so W8 could not run in-round: the kit must build each check the way its own runner does.
**Proposed changes:** skill §5 kit: "unit.sh builds each tests/core check with ITS runner's flags (alloc_check: -include alloc_inject.h + --wrap); sanity-run one row of each check before briefing." COMMON: "on a relaunch after an outage, the brief names the predecessor's scratch as unreviewed input" (worked here). Lens table, memory lens for a mark/release primitive: "build a POISON variant that puts every post-mark allocation in a freed block; a cut-back tail is invisible to ASan."
**Framework notes:** a 2-critic fix-up round with a prepared kit finished in ~10 min wall per critic after the relaunch; the coordinator's cost was mostly setup (trees + 12 plants, ~10 min) and survived the outage intact because everything lived in files.
