# Lane anafix — K230: the analyzer's default output is refused by the compiler, and the guide on analyses

## Summary

`pcrec-analyze` with no `--scan` now writes `freq` only, which the compiler reads. The tool has a usage text,
the compiler's refusal says "an analysis-bundle directive", the guide has a chapter (`docs/guide/analyses.md`),
and a test joins the two programs at their defaults (sabotage S5241, DETECTED from 147488a13).

## What was built

- `analyze/main.c`: `DEFAULT_SCAN "freq"`; `usage()` for `-h`/`--help` (stdout, rc 0), a bare or nameless call
  and an unrecognized `--` option (stderr, rc 2). `-h` had been read as a file name.
- `src/parse/rxt_source.c` `unknown_token`: the article follows the scope name. Siblings: the other "a %s"
  writers there use the scope NOUN (file, pattern block, config body, bundle, data block, provenance record,
  variant) or "wave-N", all consonant; only `analysis-bundle` starts with a vowel.
- Readers of the old default, by grep for `freq,bigram` and `bigram`: design.md §10.2 (updated), findings.md §2
  and rxt_format.md §1.10 (now say the analyzer writes `bigram` only when named). Every test, golden and
  `third_party/*/generate.py` names its `--scan`, so none moved.
- `tests/findings/run_findings_tests.sh` §16; the `findings` mech arm now passes `ANALYZE` from the plant tree.
- CHANGELOG, guide README and CLAUDE.md files.

The brief's example `a[\18]b` is not used in the guide: on this branch point its matcher is the same with and
without a C-source analysis (the search is the set of both middle bytes). Its change belongs to the PAIR row,
not merged here. The guide uses `NULL\)`: the searched byte goes from `)` (41) to `U` (85) on C source.

Guide commands: the default-scan, compile-with-`--analysis`, stamp-moves and `--help` path is run by §16 (on
its own small text). Run by me on 6.5 MB of this tree's C as `sample.c`: the two-command example, the compare
without `--analysis`, the `-e utf8` compile, `--analysis weblog`, the `grep` line; `--list-analyses` too.

## K230 closing text (main places it)

FIXED 2026-12-23 (lane anafix, S5241). The default scan is `freq`; `bigram` is written only when named, and the
spec and the tool's usage text say the compiler does not read it. `pcrec-analyze` prints a usage text. The
refusal reads "an analysis-bundle directive". Witness: tests/findings/run_findings_tests.sh §16 (analyzer with no
`--scan`, then `pcrec --analysis`; the searched byte moves). Guide: docs/guide/analyses.md.

## Checks run

On the box, green: `make strict`, `test-doc-lint`, `test-spec-history`, `test-claudemd-size`,
`m6read_check_sab_anchors.py`, `check_sab_reach_arms.py --selftest`; S5241 reach ok, findings 1 fail / 106 pass.

OWED, box queue job `300-anafix-checks` (logs in /var/tmp/pcrec-pcrec/scratch/anafix/, one `STEP-OK` line each):
`test-findings`, `test-cli`, `test-registry`, `test-codegen`, `test-cloud-population`, and `emit-sweep`
(`emit_sweep.py --ref 4f24fcc3d --streams c-default`, the 0-movers evidence; done line `emit_sweep: DONE rc=0`
in `emit-sweep.log`). The only `src/` changes are a diagnostic's wording and a comment.

OWED, cloud: kinds `test` and `mechrows` (S5241), name `anafix`.

## STATE AT HANDOFF

Committed on lane/anafix. No rulings file. OWED: queue key `300-anafix-checks`; cloud runs `anafix`. No new bugs.
