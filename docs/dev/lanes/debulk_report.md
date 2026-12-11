# debulk report (step 0, code directory refactor, 2026-12-11)

Docs only; one commit per directory on lane/debulk. Moved text is verbatim, appended to each NOTES.md under "Moved from CLAUDE.md (debulk, 2026-12-11)"; CLAUDE.md keeps a shortened binding rule plus "Full rule: NOTES.md".

| guide | before | after | what moved |
|---|---|---|---|
| src/gen | 12233 | 9444 | M6-READ, emit_rx_abi_types, K79, stamp-line, encoding-seam, abi-bump, spec-in-same-change, comment-bracket bullets |
| src/core | 12250 | 8907 | fit/size-cap ladder, tune.c, Ast tagged union, node kinds, ctxfn.def, X-macro sources, allocation, library/no-abort, compile.c setjmp bullets |
| src/parse | 12284 | 9340 | RS_BASE/ESC, requires-module diagnostics, option run, RF_CLASS_*, verb names, doorway contract, RF_INDEX, port family, group_answer, UNBUILT, ExtResult, p_cat, mods, nested body, p_alt_info, group case, ext_verb bullets |
| tests/memfn | 12272 | 6792 | sections C5/C10, row manifest, SIMD floor, SPAN-SEED, finder B1 (file names kept in one line each) |
| tests/lookaround | 12248 | 8802 | run_product_emit.sh, product_* entries, run_lookaround_diff.sh, lookbehind_group_alt, d27/, run_decline_pins.py entries |

Checks run in the worktree after each: check_claudemd_size --all, test-claudemd-size, test-doc-lint, test-spec-history, test-plan-lint, tests/memfn/run_arch_blind.sh (once): all green. Readers: no test or script reads a moved sentence; remaining references to these guides are comments naming a rule that still stands in the guide.
