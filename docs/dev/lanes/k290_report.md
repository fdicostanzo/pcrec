# Lane k290: a `\G` search from beyond the end (K290)

## Summary

FIXED. `docs/spec/match_api.md` §3.1¶6 (`startpos > n` returns 0) was broken by
one row of the DFA attempt walker. One line is added to that row's artifacts;
abi 122 -> 123. The defect was wider than the ledger's first wording: besides
the empty match beyond the end and the out-of-bounds read, a start of
`SIZE_MAX` never returned, and `_match`/`_match_caps` (and `_in`) answered 0
where they owe -1.

## Cause

`emit_attempt` (`src/gen/emit_dfa.c`) loops `start <= start_max`. The bound row
is `0` (`^`), `subject_length`, or `search_from` (`gstart`: every branch needs
`\G`, or a compound part's one attempt). The first two stop a start past `n`
by the loop test; `search_from` bounds the loop by the caller's own value, and
nothing tested it against `subject_length`.

Repro `docs/dev/lanes/k290_repro.py` (37 patterns x 6 settings, n 0/5/6,
starts n+1..n+3, SIZE_MAX-1, SIZE_MAX; AddressSanitizer on an exact-size
buffer; search, search_in, next, the four match-here forms):

| build | ok | BAD | refused | artifacts with the `search_from` bound |
|---|---|---|---|---|
| base 606b8139e | 121 | 77 | 6 | 77 BAD, 5 ok |
| fixed | 198 | 0 | 6 | 82 ok |

Every BAD on the base is an artifact with that bound. Kinds on the base: wrong
match past the end (`\G`, `\Ga*`, `(?:\G|^)a*`, `\G(a)*` no-captures, `A&B`
under `\G`); heap-buffer-overflow (`\G$`, `\G(?!b)`, `(?<=b)\G`); no return
from SIZE_MAX (`\Gb`, `\G\z`, `\Ga$`, `\G\d+,?`); `\Ga|^b*` wrong at SIZE_MAX.
The brief's own 150-case form gave 27 (main's measurement, not re-run here).

## Sibling sites

Every body that starts from a caller's position, and its test (`file:line` on
the final tree):

- DFA forward search: the direction's `range_guard`, emitted by the seed
  writers (`emit_dfa.c:7559`, `:7570`, `:7819`; text `:11347`).
- DFA match-here, unwrapped: `range_guard` -1 (`emit_dfa.c:11421`).
- cover / island / rev-end / landmark walks: `emit_dfa.c:16950`, `:17229`,
  `:17381`, `:17587`.
- DFA attempt loop: THIS ONE (now `:18252`). Its `empty` body has no walk.
- VM search (`_run`, split `_run`, unsplit): `emit_vm.c:13892`, `:13961`,
  `:14695`; VM match-here: `:15248`, `:15307`.
- find-all step (`next`, `next_n`): `emit_iter.c:275` (`lo > n`).
- compound controller: `emit_compound.c:97`, `:111`, `:148`.
- DFA match-here, search-filter form: calls the search, so it had the defect
  and is fixed by it. The hybrid's prefilter is the DFA body behind the VM's
  guard.
- Pre-checks ahead of a walk (end window, min width, the kit's gate) tolerate
  a start past `n` (the repro's SIZE_MAX column is clean).

Count: 1 unguarded row. Grep: `grep -nE 'if \((search_from|ctx->pos|lo|lower) >
(subject_length|ctx->len|n)\)|range_guard\)' src/gen/*.c`.

## Fix

In `emit_attempt`, where the selected bound is `CAND_ONE_FROM`, emit
`dfa_dir_forward.range_guard`: the same text the forward search carries, no new
spelling. No other row's text changes. abi 123; readers moved by grep:
`emit_dfa.c`, `match_api.md` (§1 guard, §6 table, §6¶17),
`run_codegen_tests.sh`, S693, `abi_changelog.md`.

## Movers

`scripts/emit_sweep.py` against the base built with abi 123 patched in (so the
digits cannot hide or add a mover), 9735 corpus rows:

| stream | movers |
|---|---|
| c-default | 116 rows / 89 distinct patterns |
| c-vm | 0 |
| emit-ir (vm) | 0 |
| composition | 0 |

All 89 distinct movers differ by exactly the one line
`    if (search_from > subject_length) return 0;` and carry
`const size_t start_max = search_from` (checked per pattern). The sweep exits 1
because movers exist.

## Tests and planted bugs

- `tests/base/startpos.rxt`: 8 new blocks (`\G`, `\Ga*`, `(?:\G|^)a*`,
  `\G(a)*`, `\G(?!b)`, `(?<=b)\G`, `A&B` under `\G`, and the control `\Ga|b`),
  rows both past the end and at the end; 97 cases pass in the file.
- Why no suite saw it: the `startpos > n` rows held no `\G` pattern; S439 and
  S1321 and the startbnd drivers hold none; the match-here sweep does ask `\G`
  patterns at `n + 1`, but compares the entry with the artifact's own search
  (the same bug), and libpcre2 gives no answer past the end; `anchdiff`
  compares two builds that share it.
- A start of SIZE_MAX and the pre-`next` forms are not expressible in `.rxt`;
  they stay in the repro.
- S6120 (the test removed), S6121 (`>=`, loses the match at n), both
  `harness` on `tests/base/startpos.rxt`.
- `docs/dev/known_issues.md` K290.

## For the landing

- abi 123. `run_recursion_identity.sh` FILEPIN self-pinned to 16cf6b55c (the
  last src commit); the manager re-pins to the landing merge. ABASEPIN
  unchanged (no VM artifact moves beyond the abi digits).
- `tests/ci/cloud_mech_shards.tsv` reweighed (two rows added); a sibling lane
  that adds rows will conflict there: rerun `make cloud-reweight KIND=mech`.
- Population pins moved (`d3_census`, `d3_floor`, `rxtsource`); a sibling
  corpus lane conflicts there too: rerun `scripts/regen_pins.py`.
- Lane walkerc rewrites the same walker with its own copy of the test.

## STATE AT HANDOFF

- Branch `lane/k290`, worktree `worktrees/k290`. Code complete at a30731ac2;
  later commits are this report only. Main b7e963b89 is merged (R-2). Last
  ruling applied: R-2; the box notes up to "LIFTED (2026-12-31 23:47)".
- Local, all on this tree: `make test-codegen` rc=0 (checks failed 0);
  `make strict` clean; `make test-rxtsource` rc=0 (348 and 29 passed, 0
  failed); `tests/base/startpos.rxt` 97 passed, 0 failed; check_admitted
  PASS (105 = manifest); cloud_population PASS after the reweigh; anchors,
  reach-arm selftest and summary drift clean.
- Axes, `--engine=dfa` over startpos.rxt: 0 mismatches, 0 undocumented
  refusals; exit 1 is the refused-documented floor on a one-file subset.
- Sabotage rows at a30731ac2: S6120 DETECTED (13 fail / 84 pass), S6121
  DETECTED (7 fail / 90 pass). S693 (re-aimed digit) runs in the cloud only.
- Cloud, dispatched at a30731ac2, owner k290, verdicts not waited for:
  branches `cloud/k290/{test,recidentity,asan}/a30731ac2...-a30731a` and
  `cloud/k290/mechrows/...-a30731a.rows.S6120_S6121_S693` (all four seen with
  `git ls-remote`).
- Not run locally: a full `make test` (cloud `test`).

OWED: none
