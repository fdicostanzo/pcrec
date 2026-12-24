# Lane stampfix: the fixes of review r322 on lane/stampabi

## Summary

r322's rulings are done on lane/stampabi, after merging main (K232's fix and lane/k50harvest). No answer and no
emitted byte moves against 112541766. The abi number stays the provisional 118. No second review was asked for:
main reads the diff.

## What was fixed

- **F1.** `docs/dev/history/abi_changelog.md` and docs/dev/known_issues.md (K209) say what moved besides the stamp:
  the size term's ladder reads the ceiling, so the large constructed pattern is now refused ("try --unroll=4") and
  its smaller sibling ships the default factor. Three `[K209]` cells in tests/codegen/run_size_term.sh.
- **F2, F3.** docs/spec/match_api.md section 6 field 11 and docs/spec/limits.md section 8a: the figure excepts
  bodies that can match empty (K236), and `1` promises nothing.
- **F4.** `[K36]` counts `call_frame = run->call_top` as a read and has a second witness, `a(?R)?b` (a region with
  no restores). Row S5281 emits the test only where there are restores.
- **F5.** The priming walk's table is named beside the retry machine's (match_api.md section 6.3.4 paragraph 8);
  `--list-axes` and its comment give the present condition of `RX_DFA_TABLE "none"`; three comments.
- **F6.** One reader of `_DFA_TABLE`: tests/codegen/table_stamp_check.py. The corpus sweep of run_dfa_stamps.sh
  hands it each artifact's stamp and declaration lines (`--decls`), so every DFA scan of the corpus is now held to
  the exact value, where it was held to "none or not". The witness and utf8 form is unchanged. Population check: the
  reader must see exactly as many artifacts as the sweep counted, with both sides present.
- **F8.** One note in the header of S146 and of S168.
- **IR listing.** `tests/codegen/manifests/ir_listing_baseline/d5c12bc9.ir`, one line, re-pinned. See below.

### The IR baseline line

Pattern `^(?:(a{2,5}(?1)?b)((?1)c)){0}(?2)`:

```
27c27
< subject-ceiling		exact: no subject ceiling
---
> subject-ceiling	1	bytes
```

K209 moves it (the floor of 1). The old line was false: the matcher does have a ceiling. With subjects
`a`x5n + `b`xn + `c` it matches at n = 500 (3,001 bytes) and gives up on frames at n = 600 (3,601 bytes) and
above. The new figure is true and weak: at 1 and 2 bytes it answers, and `1` promises nothing.

## Checks run

| check | result |
|---|---|
| run_dfa_stamps.sh | 45 passed, 0 failed; the new corpus line: 4,997 DFA scans, 848 with no numeric table, 0 disagree |
| run_size_term.sh | 121 passed, 0 failed |
| run_vm_tests.sh | 62 passed, 0 failed |
| run_ir_listing.sh | 164 passed, 0 failed |
| make test-registry, make test-codegen (23 of 23 scripts) | green |
| make strict (at the merge) | clean |
| test-doc-lint, test-plan-lint, test-spec-history, test-claudemd-size, cloud_population.sh | green |
| m6read_check_sab_anchors.py, check_sab_reach_arms.py --selftest, summary_lint.py --drift | green |
| emit_sweep.py against 112541766, `.c` at the default engine and `--engine=vm`, byte and `-e utf8`, 8,337 pattern rows | 0 movers, 0 asymmetric |
| sabotage matrix, local | S5256 DETECTED (codegen 3 fail), S5281 DETECTED (codegen 1 fail), S744 DETECTED (dfastamps 2 fail) |

## State at handoff

- Branch lane/stampabi. Rulings file stampfix_rulings.md: empty, none applied.
- For the landing: assign the abi number (118 here); re-pin FILEPIN in run_recursion_identity.sh to the merge.
  tests/ci/cloud_mech_shards.tsv is regenerated, never merged.
- tests/codegen/CLAUDE.md was 14 bytes over its limit after the merge; one line was shortened.
- Cloud runs: see below.

## Cloud dispatch

Dispatched at 4dcdbd6ff (test, asan, ubsan, recidentity, mechrows on S5256-S5260, S5281, S145, S146, S168, S693, S744);
not waited for, no verdict read. `git ls-remote` after the pushes:

```
4dcdbd6ff933af9cb993fb1f65866f9d57f94f9e	refs/heads/cloud/main/asan/stampfix
4dcdbd6ff933af9cb993fb1f65866f9d57f94f9e	refs/heads/cloud/main/mechrows/stampfix.rows.S5256_S5257_S5258_S5259_S5260_S5281_S145_S146_S168_S693_S744
4dcdbd6ff933af9cb993fb1f65866f9d57f94f9e	refs/heads/cloud/main/recidentity/stampfix
4dcdbd6ff933af9cb993fb1f65866f9d57f94f9e	refs/heads/cloud/main/test/stampfix
4dcdbd6ff933af9cb993fb1f65866f9d57f94f9e	refs/heads/cloud/main/ubsan/stampfix
```
