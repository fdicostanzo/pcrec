# ci1211tri report: CI red on main 03926d9ba, shard 10/18

- Failing section: `test-memfn-arch` (`make[1]: *** [Makefile:1530: test-memfn-arch] Error 1`), run `tests/memfn/run_arch_blind.sh` (C4 arch-blindness detector).
- Case: `FAIL: NEW architecture vocabulary: code src/gen/memfn_targets.c class 1 (isa-name): 1 hit(s), 0 allowed; first new at line 225`.
- Class: REAL regression from lane/p1inc (88125ae57). Its rewritten comment on `pcrec_memfn_target_headers` named an ISA ("armv8-a") in code scope. Not a flake, not arfresh.
- Fix: comment-only reword in src/gen/memfn_targets.c (no ISA/arch name; no emitted bytes, no abi change). A first reword with "non-x86" tripped class 6 (arch-noun); the final text names none.
- Validation: `CC=gcc bash tests/memfn/run_arch_blind.sh` in this worktree under boxlock: checks passed 32, failed 0 (before: 31 / 1). Only this section re-run; full make test not run.
- Not done: no allowlist row added (a code-scope allowlist row would have been the wrong tool).
