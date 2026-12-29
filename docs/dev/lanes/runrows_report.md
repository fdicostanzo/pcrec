# runrows: the counted-run planted mistakes become tests

Lane runrows (sonnet), 2026-12-28, branch `lane/runrows`. Test and pin files only; nothing under `src/`, `cli/`, `lib/`, `memfn/`.

## Added

20 blocks at the end of `tests/lookaround/lookbehind_run_start.gen.py` / `.rxt`: 16 byte patterns and 4 utf8 twins (the run
letter is `é`). None of the 20 pattern texts was in the suite before (`pcrec --list-source` over every `.rxt`). Expectations are
libpcre2's, through `p2gen.py`. Unplanted pcrec gives the same answer on every one.

## Plant table

Each plant alone (`runrows_evidence/plant.sh`: one scratch copy with `hunt4_evidence/mkplants.py`, the plant chosen by `PLANT`;
`proof.sh` runs the file). Unplanted: 1067 passed, 0 failed. Every plant turns the file red.

| plant | what it breaks | failing cases, earlier (K277) blocks | failing cases, new blocks | new patterns that fail |
|---|---|---|---|---|
| 1 | K277 put back | 272 | 18 | 9 |
| 2 | K277's bound one wider | 86 | 16 | 8 |
| 9 | a run's states may differ in distance | 14 | 9 | 5 |
| 10 | a twin may head a run | 0 | 4 | 4 |
| 18 | a stop inside a run records one place off | 0 | 8 | 4 |

Plants 10 and 18 were not seen by this file's earlier blocks at all. The new patterns, by the plant that fails on them:

- 1 and 2: `a(?:(?<=aaa)|)a{1,3}$`, `(?:(?<=aa))?aa{2,5}+$`, `(?:(?<=aa)|)a{2,8}?\z`, `(?:(?<=aa)|)a{1,3}\Z`,
  `(?:(?:(?<=aa)|)a{1,3}(?!aa))`
- 9 (most also 1, 2): `(?:(?<=aa)a|)a{3,9}?$`, `(?:(?<=aa)a|)a{3,8}+$`, `(?:(?<=aaa|aaaa)a|)a{2,6}\z`,
  `(?:(?:(?<=aa)a|)a{1,4}\Z)`, `a{0,4}(?<=aaaa)a{1,4}?b?\Z`
- 10: `b?(?<=abaa)a{2,5}?\n?$`, `b?(?<=aaaaa)a{1,5}$`, `a{0,4}(?<=aaaa)a{1,4}?b?\Z`, `a?(?<=aaa)aa{1,6}b?`
- 18: `(?<=aaa)a{1,6}?\Z`, `(?<=aa)a{0,6}+$`, `(?<=a{1,3})a{3,6}+\Z`, `a?(?<=aaa)aa{1,6}b?`

The patterns for plants 10 and 18 have a lookbehind that must hold, not one that may be left out: hunt4's lists gave no short
optional one worth preferring for them (10's wrong answers are mostly on a search that starts inside the lookbehind).

## utf8

No plant is seen through a utf8 pattern. All 16 byte patterns were tried as `é` twins against all five plants: 19 cases each
time, 0 failures. That matches hunt4 (a multi-byte letter does not reach the counted-run code). The four twins kept are
answer checks only, marked `# pcre2-only` because `verify_rxt.py`'s python reads them as bytes.

## Run

- `tests/harness/run.sh` on the file: cases passed 1067, failed 0.
- `verify_rxt.py` on the file: PASS=981 FAIL=0. Python also on the new `\Z` blocks, with `\Z` written `(?=\n?\z)`: 35 answers,
  0 differ; `(?<=a{1,3})` python cannot read.
- `check_admitted.py`: PASS, 7322 distinct patterns, 0 failures.
- `make test-rxtsource`: checks passed 348, failed 0.
- axes (`--engine=dfa`, the file): 0 mismatches, 0 undocumented refusals; the script ends rc=1 on its two
  `refused_documented` K35 floors, expected on a one-file subset.
- `run_match_here.sh` (EVERY=1, corpus): PASS, 0 failures; no KNOWN entry needed.
- `make strict` rc=0; `make test-plan-lint test-doc-lint` rc=0.
- Full `make test`: not run (the manager's, cloud).

## Pins

Done with `regen_pins.py` (lost=0, problems=0) and committed: rxtsource counts, `d3_census.tsv`, `d3_floor.tsv` (compiles +20,
records up, census unchanged; its old `[RE-READ]` notes stay marked) and `manifest_s2_vm_forced.tsv` (+19 rows).

## STATE AT HANDOFF

Complete. PINS OWED: none. Rulings file empty; no ruling applied. Nothing queued or dispatched. The kept scratch copy was
returned.
