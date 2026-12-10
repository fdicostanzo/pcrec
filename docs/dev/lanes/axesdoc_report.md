# axesdoc: undocumented `--engine=dfa` refusals on the K177/K179 size rows

Lane axesdoc (sonnet, 2026-12-06), branch lane/axesdoc from 0d7e79bdb.
Test-side change only: `tests/axes/run_axes.sh`. No src/cli/lib/memfn edit.

## Summary

The cloud axes run on 01d5cdaa1 (47734189827) went red on shard 2/20 because
`tests/size/size_decline_dfa.rxt` cells are REFUSED under the forced
`--engine=dfa` axis with text no `REFUSAL_PATTERN["--engine=dfa"]` substring
named. The refusal is correct by spec (limits.md §3.3.4¶3: "`--engine=dfa`
keeps the refusal"; §8.4 rung 4b; tuning.md §2.11¶1 do-or-die). Declared by
adding ONE substring, `bytes of emitted C source (limit`, to the existing
`--engine=dfa` entry of `REFUSAL_PATTERN`. `size_decline_nfa.rxt` needed
nothing: its text, `pattern too large (NFA exceeds 131072 states`, is already
named by the entry's third substring (limits.md §3.3.3¶1).

## Cause

Mechanism found: the sweep has no per-block or per-file `.rxt` directive for an
expected forced-axis refusal (rxt_format.md has none). The one mechanism is
`REFUSAL_PATTERN` (per axis, diagnostic-text substrings) with `REFUSAL_FLOOR`
(K35 floor). I used it, not a new one. Stop rule: `git log --since=14.days`
shows no row added to that entry for this cause (the entry's last growth was
the earlier 2026-09 shapes), so no scope defect.

Class: the answer-identity sweep is NOT in `make test` (opt-in `make test-axes`,
multi-hour, `battery.sh` axes stage at the manager's merge, cloud axes kind).
The lane rule (BOILERPLATE "A NEW OR CHANGED .rxt CORPUS FILE ... the axes
allowances") names the axes allowances as a pin that moves, but the only run it
prescribes is `make test`, which never reads them. So a landing that adds
corpus rows refusing under a forced engine is green on every per-landing gate
and reds only in the full suite. K177/K179 added exactly that shape (one file
each; the refusal under `--engine=dfa` is the point of the row).
Census: 22 `.rxt` files carry an `engine vm|dfa` file/block directive and 32
mention an engine force; the axes' existing refusal population is the
8000+-case floor for `--engine=dfa`. A full per-file count of files that refuse
under forced engines needs the whole-corpus axis run (multi-hour), not done.

Cheapest guard (PROPOSED, not wired): when a change adds or edits a `.rxt`
file, run `AXES="--engine=dfa" SKIP_ORACLE=1 bash tests/axes/run_axes.sh
<those files>` (10 s for two files; the harness accepts file operands) and
require 0 "UNDOCUMENTED refusal" lines (the K35 floor lines are subset
artifacts and are ignored). Home: one sentence in the BOILERPLATE
corpus-file rule, optionally a `make axes-files FILES=...` target or a
pre-commit check on staged `.rxt`.

## Changes

- `tests/axes/run_axes.sh`: fifth documented shape for `--engine=dfa` with a
  comment citing limits.md §3.3.4¶3, §8.4, §3.3.3¶1 and tuning.md §2.11¶1.
  The floor (8000) is unchanged (K35: a two-file count is not a corpus count).

## Runs

- Premise: `build/pcrec -p rx --engine=dfa --pattern '[ab]*a[ab]{13}c?d?e?f?'`
  exits 1, "pattern too large: 1071140 bytes of emitted C source (limit
  1000000 ...". Holds. The nfa pattern `a{0,65535}b` exits 1 "pattern too
  large (NFA exceeds 131072 states".
- Local subset: `SKIP_ORACLE=1 AXES="--engine=dfa"` over the two files:
  `--engine=dfa`: refused=26, refused_doc=26, refused_undoc=0, 0 mismatches.
  The only AXIS FAIL lines are the K35 floor breaches (26 < 8000; also
  `--engine=vm`'s), an artifact of a two-file subset.
- OWED: the full list of AXIS FAIL lines of cloud run 47734189827. At the time
  of the lane the run was still in progress (shards 6, 14, 15 running) and
  `gh run view --log-failed` returned nothing for shard 2. The brief's quoted
  text names size_decline_dfa.rxt:16-17 "and more"; I could not enumerate the
  rest. The cloud axes run dispatched at the end of this lane covers the fix.

## STATE AT HANDOFF

Rulings file empty; last R-n applied: none. Committed on lane/axesdoc.
