# Lane k290fix: the range test at the front of both default search bodies (review r452)

## Summary

FIXED on lane/k290. K290's wider class: the FIRST READER of the caller's
position, not the loop it feeds, must come after the range test. In the two
default DFA search bodies a necessary-text pre-check ran before it, and its
`pos + K < n` wraps for a start near `SIZE_MAX` (`(?m)^foobar` on "foobar"
returned 1 from `SIZE_MAX` on 345d07208; `foo\d+` read before the buffer).
Rulings R-1 to R-4 applied.

## Fix

`emit_unanchored` and `attempt_entry` (`src/gen/emit_dfa.c`) write the
direction's `range_guard` before the clamp, the width check and the pre-check,
where the body is a caller-facing entry (`dfa_writes_entries`). The `gstart`
branch in `emit_attempt` is gone. On the scan body the seed writers then write
none (`DfaForm.front_tested`), so the line moved. abi stays 123.

Routes that do NOT carry the front test, and the caller test that stands first:

| route | caller test |
|---|---|
| captures split's static prefilter | `rx_search_run`, `src/gen/emit_vm.c:13961` |
| VM hybrid's prefilter | `rx_search_run` (`emit_vm.c:13961`), the unsplit search (`:13892`, `:14695`); `rx__find` is reached through these or through `rx__step` (`emit_iter.c:275`) |

A compound's DFA parts DO carry it (they are entry-shaped bodies), which is
redundant behind the controller (`emit_compound.c:97`, `:111`, `:148`; r452
F9, noted). Generated code read over the corpus (default, utf8, no captures):
2384 calls of a prefilter from `rx_search_run` all follow a test; the 1647 from
`rx__find` are the body without a caller prologue, reached as above.

## Movers

Base b7e963b89 with abi 123 patched in, 7479 corpus patterns x
{default, utf8, no captures, no captures + utf8, `--engine=vm`}, every artifact
compared line by line (`--features all,bool-ops`).

| kind | count | what differs |
|---|---|---|
| DFA attempt | 1334 | the line ADDED |
| DFA compound | 242 | the line ADDED (parts) |
| DFA empty (attempt route) | 94 | the line ADDED |
| DFA unanchored | 8547 | the line MOVED |
| over-cap engine_why | 8 (3 patterns) | a byte count, +48, the line itself |
| VM, cover, rev-end, char-step, other | 23853 same, less the 8 above | nothing |

- Of the 1670 added: 366 hold `\G`, 206 `&`, 182 a necessary text (80 both
  `\G` and one). Of the 8547 moved: 20, 216, 2726 (20).
- VM artifacts: no line added, removed or moved; all 4770 hybrid prefilter
  bodies are byte-identical to the base's.
- The 3 patterns: `(?:^|x)[ab]*a[ab]{12}c`, `(?:^|x)\p{Lu}{1,34}\p{N}*,`,
  `(?:^|,)(a|b)*a(?:a|b){12}`. Their DFA is 2.7 to 3.4 times over the cap
  (1.37 MB and 1.56 MB against 500,000; 3.4 MB against 1,000,000). No corpus
  pattern crosses the size cap by the line: none changed engine or refusal.
- Twice in one body: none on the default scan or attempt body. 442 bodies hold
  it twice on the base AND now (413 landmark-walk DFA bodies, 29 landmark-walk
  or rev-end prefilters): those emitters write their own test and the seed
  writer writes another. Not part of r452; no answer or memory effect.
- `scripts/emit_sweep.py` (c-default, c-vm, emit-ir, composition) exits 1
  because movers exist.

## Tests and planted bugs

- `tests/base/startpos.rxt`: the SIZE_MAX blocks (`(?m)^foobar`, `foo\d+`,
  `\w+foo\w*`, `\Gfoo|bar`, `ab|a\Gb`, `A&B`, one utf8) with rows at n and
  n+1, and `(?<!b)\G`; 131 cases pass. On 345d07208 the `(?m)^foobar` and
  `ab|a\Gb` SIZE_MAX rows were red (the `\Gfoo|bar` on "bar" row was added
  after that run). The `foo\d+`, `\w+foo\w*` and `A&B` rows show nothing
  without a sanitizer. In-range rows checked against libpcre2 10.46
  (`A&B` through its equal, `\w*foo\w*`).
- `test-codegen` [K290]: one range test, before every other reader of the
  start, on one scan and one attempt witness. It holds what no answer shows.
- S6120 (attempt test removed): DETECTED, harness 18 fail / 113 pass.
  S6121 (`>=`): DETECTED, 7 / 124. S6122 (attempt test after the pre-check)
  and S6123 (scan test after it): DETECTED by [K290], 1 / 373 each. S6122's
  first form used the corpus and was UNDETECTED: a late test still answers 0.
- `k290`-review kit `beyond.py` (ASan + UBSan, starts n+1..n+3, SIZE_MAX-1,
  SIZE_MAX): the review's 500-pattern sample x2, 914 clean, 6 not linked (kit
  gaps: callouts, variables); 13 route patterns x3 (captures split, hybrid
  prefilter, VM, cover, attempt, A&B), 34 clean, 5 refused; 34 compound
  patterns x3, 102 clean.
- Review filed: `docs/dev/reviews/2027-01-01-r452-gstart-range.md`; plan row
  [ENTRY-STEP] (F6).

## Review dispositions

F1-F4, F7 fixed; F5 changelog; F6 [ENTRY-STEP]; F8, F9 noted.

## For the landing

- abi 123 (no second bump). FILEPIN 89cb5d739: re-pin to the landing merge.
- Main has moved past b7e963b89; not merged here (R-2 named that base).
- Pins moved (`d3_census`, `d3_floor`, `rxtsource`, the startset manifest
  `s2_vm_forced`) and `cloud_mech_shards.tsv`: a sibling corpus or sabotage
  lane conflicts there (`scripts/regen_pins.py`, `make cloud-reweight KIND=mech`).
- One slip: a first `beyond.py` compile pass ran without the temp root set, so
  gcc's own temporary objects went to `/tmp` (removed by gcc itself).

## STATE AT HANDOFF

- Branch `lane/k290`, worktree `worktrees/k290`. Last ruling applied: R-4.
- Local: `test-codegen` rc=0, `strict` rc=0, `test-rxtsource` rc=0, startpos
  131/0, plan-lint and spec-history green, claudemd size green, summary drift 0,
  anchors, reach-arm selftest, cloud_population (after reweigh), check_admitted
  (105 = manifest). Axes `--engine=dfa` on startpos.rxt: 0 mismatches, 0
  undocumented refusals; exit 1 is the refused-documented floor of a one-file
  subset.
- Borrowed base tree returned.
- Cloud runs: see the handback (dispatched from this commit); verdicts not
  waited for.
