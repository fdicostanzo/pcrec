# bugset3: K257, K248, K255 (2026-12-24, lane bugset3, opus)

## Summary

All three repeated on the starting build (2e19c75de) and are fixed, one commit each. None needed a redesign.

- **K257.** One walk of the corpus, `corpus_rows` (scripts/emit_sweep.py), gives every reader its rows; a file that cannot
  be listed ends the run by name. The grep of scripts/ and tests/ found a FIFTH reader, tests/vm/trail_checkpoints.py,
  which never looked at the exit status. It is on the same walk.
  Found with it: three readers cut a row at U+0085 and U+2028 (Python's `splitlines`). Ten corpus patterns hold them:
  cls_identity did not see those ten blocks (8,331 of 8,341), emit_sweep and mover_census compiled them cut short.
- **K248.** Code past column 1,000 is not padded (`PCREC_MAX_CODE_PAD_COLUMN`, limits.def). Two smaller squares in the same
  function are gone: each block's position was counted from the pattern's start, and each block was searched for.
- **K255.** One function, `line_dir`, says which directory a `lib` or `include` line resolves in; a long path is cut in the
  middle of a message; a link from another directory takes its lines from the first read of the file.

| M instructions, one run | sizes | before | after |
|---|---|---|---|
| K248, n code blocks on one line | 250 / 500 / 1,000 / 2,000 | 325 / 938 / 3,128 / 11,393 | 169 / 299 / 559 / 1,082 |
| ... MB of C written | the same | 1.2 / 3.9 / 14.0 / 53.1 | 0.4 / 0.8 / 1.6 / 3.1 |
| K255, a chain of libraries | 400 / 800 | 55 / refused (73) | 27 / 41 |
| K255, 40 levels to a missing file | 40 | 1.7, file not named | 1.7, named |
| K255, links that name each other | 25 / 50 / 100 | 26 / 89 / 487 | 24 / 64 / 228 |

The links keep the square of their number: each of the n names all n, so there are n x n lines to follow.

## Decisions

- **For main to look at: K255 differs from the ruled shape in one point.** The ruling: a library's lines resolve beside its
  real directory. Built: they resolve beside the directory as spelled, until the path would be 256 bytes (what a message
  holds), then beside the real one. The two are the same directory, `..` included, so the answers are the same; the gain is
  that the path opened is still the path named, and no `#line`, listing or refusal under 256 bytes changes. Past it, a
  `#line` and `--list-callouts` show the shorter real path.
- **K255 covers `include` too.** A chain of fragments grew the same way.
- **K255, the second reading.** A library's `include` lines are resolved by the parse, so a link cannot take them as they
  are: they are resolved again beside the link, and their pins checked there (a test holds it).
- **K255 adds a caller of `reach_real`** (tests/core/file_call_fallbacks.tsv, 2 to 3). It asks for another name of a
  directory, never whether a file is there; without an answer the spelled name stays.
- **K248, the limit.** Past it a compiler's message has the right line and a column counted from the code. No compiler sets
  the value: gcc 15 and clang 21 both keep a column of 5,000,000. It comes from the cost: a block is about 1,500 bytes of C
  besides its padding, so at 1,000 the padding is never the larger part. The block's comment still names the true column.
- **K248, abi: main's at landing.** The bytes that move are layout in front of embedded code, past column 1,000 only. By
  match_api.md §6¶18 layout is scaffolding, so I read it as an event; no number
  is taken. Readers of 118, by grep:
  src/gen/emit_dfa.c (`PCREC_ARTIFACT_ABI`); docs/spec/match_api.md §1 (three lines), the `rx_info` table and §6¶17;
  tests/codegen/run_codegen_tests.sh (`ABI_EXPECT`), run_recursion_identity.sh (`FILEPIN`), run_cpset_structure.sh;
  tests/core/run_core_tests.sh; tests/mech/sabotages/S693; docs/dev/history/abi_changelog.md. If main reads it as program
  text (D207), nothing moves: no
  corpus pattern's text changed in the sweep below.
- **Left as they are (K257):** tests/harness/verify_rxt.py keeps a file whose includes it cannot read, so its population
  cannot shrink; run_product_emit.sh and run_trail_compact.sh name their files and fail on none. Probes under docs/ are
  records.

## Checks run

Local, on the dev box, at most 3 processes.

| check | result |
|---|---|
| the three repros on the starting build | all repeat |
| each repaired reader with an unlistable file planted in tests/ | all five end the run and name the file |
| every reader's population, before and after | startset, trail and reqcube identical; the other three differ in the ten cut patterns |
| `make strict` | clean |
| test-core, test-findings, test-rxtsource, test-registry, test-gentimeout, test-startset, test-codegen, test-resource | green (test-core and test-codegen on a second run, below) |
| tests/cli and tests/code, run as their own scripts | 299 and 138 passed, 0 failed |
| growth cases: `codepos` and the size of the C, tests/resource Section 1f | 32,262 and 44,762 steps, 0.80 and 1.57 MB at 500 and 1,000 blocks |
| scripts/emit_sweep.py against the starting build | 0 movers in every stream of 8,341 patterns and 504 files; `--list-limits` gains the new row |
| new rows S5353, S5354 (K257), S5355 (K248), S5356, S5357, S5358 (K255) | each DETECTED |
| S5078 (re-aimed), S5313, S5351 (re-anchored), S5310, S5311, S5312 | each DETECTED |
| test-cloud-population, doc-lint, plan-lint, spec, spec-history, claudemd-size, summary_lint --drift | green |

The first test-core run was red on the new `reach_real` caller (Decisions), the first test-codegen run on a `sort` without
a locale in the new self-test; both are repaired and the targets ran green again.

**The sweep's floors.** Three patterns that the old reader cut at U+2028 were refused for that reason alone and compile
when read whole, so twelve `refused` floors of scripts/emit_sweep.py fell by one or three; they are lowered with the reason.
Measured: the stderr stream in all ten variant cells, and every stream of the plain cells. Not measured: the `--emit-ir`
streams of the lowered-limit variants with the ten whole patterns.

## State at handoff

STATE: done. Branch lane/bugset3, cut from 2e19c75de (lane/readfix). Owed: the full suite, main's, in the cloud; the abi
ruling above. Rulings file: empty at the last reading. Merge note: tests/ci/cloud_mech_shards.tsv was regenerated here;
regenerate it after a merge (`make cloud-reweight KIND=mech`).
