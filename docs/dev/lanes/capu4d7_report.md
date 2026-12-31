# capu4d7: fixed-place groups on by default, with D257's temporary row
Branch lane/capu4d4, main 190e82816 merged in (1c05dc69a). The code is 7721c7972; af51b7455 adds a check's allowlist line, the identity gate's self-pin and evidence. abi 121 unchanged (D207: a choice moves, no scaffold text).

## Summary
- The branch is merged with main and carries the temporary row. It waits for the critic round and the cloud runs, then the landing.
- A pattern with groups at fixed places searches on the DFA. Where the window search would take it and no place of the match admits
  at most two byte values, it now keeps the forward scan, still on the DFA.
- Exactly the 17 patterns of D257 move, five of them in utf8 as well. No pattern without groups moves, and nothing under `--engine=dfa`.
- The fact is computed once, in the window search's table; the landmark walk's table has a row that reads it. Both rows are marked
  TEMPORARY, and the comment at the fact names what deletes them (R-69).
- Which patterns those are is checked against libpcre2, by a program that reads nothing of pcrec.
- In the split check every group agrees with libpcre2 from every start. Five planted faults, all detected.

## Merge
- Conflicts, the two expected: `docs/summary/testing.md` (its `verified:` line) and the shard table, planned again.
- `src/core/compile.c` merged without a conflict. The branch's own fallback tests are green on the result: `run_fallback_table.sh` (351 of 351) and `run_split.sh`.
  That is the evidence that main's K283 to K286 and the branch's retry step agree; I did not read the two side by side.
- The cloud runs of capu4d6 (test, recidentity, mechrows, axes) all succeeded. capu4d4c's axes run failed; capu4d6's report traces it to stale floors, and its own axes run is green.

## The row
- **Fact**: `cc_narrow`, src/gen/known.c. The pattern has groups to fill (the split, `pcrec_fit_split`) and every place of its match admits more than two byte values.
  It is read from the byte sets the window search's decision already holds.
- **Two rows, both called `narrow-place`**: in `cover_conj[]` (C16, before the kit is asked), which computes the fact, and in `lmwalk_conj[]`, which reads it through `pcrec_wide_groups`.
- **One row in the `locate` table instead?** Considered and not taken. It would stand above both searches, but it would repeat all of
  `composite`'s record and add a value to the axis listing. In the two tables the decline is a reason a reader can see (`--emit-facts`, section `cover`).
- **Three edges I settled** (tuning.md 2.63 paragraph 2a); main may want to look at the first:
  - `--engine=dfa` with groups keeps the window search: that is its route on main today, and D257 is about the new default.
  - `--memfn=no-window-search` does not bring the landmark walk back for such a pattern.
  - Only the match's own bytes count: `\d*(?<=a)(\w)` keeps the scan, though the `a` before it is one value.
- `(\p{Lowercase}+)\p{Uppercase}` stays on the landmark walk, as D257 item 3 accepts: its match has no fixed width, so the fact is false.
- [ROWCONJ] (one type for the conjunct tables) names "the next edit of any of the four tables" as its trigger. Two were edited here and it was not acted on, because these rows are to be deleted.

## Movers
`capu4d7_evidence/movers.py`, `movers.txt`: the merged tree without the row against the tree with it, over the corpus and the 532 texts of groups.tsv (8,066 patterns with their options).

| options | move |
|---|---|
| default | 22: the 17 texts, and 5 of them again in utf8. Each goes from "cover" to "unanchored", `RX_VM_SEARCH "dfa"` before and after |
| `-fno-landmark-walk`; `--window-search-width=64` | 22 each, the same change |
| `--memfn=no-window-search` | 2, the class strings: from the landmark walk to "unanchored" |
| `--no-captures`; `--engine=dfa`; `-fno-vm-free-search` | 0 |
| `--emit-facts` | 25: the 22, and `(a*)ab$`, `(a*?)ab$`, `(ab)(?<=a)c` in the listing only. They read the window search's decision where they read `unasked`, because the landmark row now asks for it (facts_listing.md 4.5) |

Four of the 17 (`(\d{2})\g<1>` and its three spellings) are pcrec-bench's, not our corpus's; they are now rows of `split_cases.tsv`.

## Tests
- **Premise**, on the merged tree before any source edit (`capu4d7_evidence/premise.py`): of the 182 texts, the 17 search by "cover" and have no such place; the 165 found by `memchr` all have one. No exception.
- **The model**, `tests/captures/place_model.py`: finds one match by libpcre2's partial matching, then tries every character in every place. covchoice's `setfact.py` was not fit for this: it reads pcrec's own trace.
- **The gate**, `run_split.sh`: for every split pattern whose group-free twin takes the window search, the model says which scan it must have. A kept
  scan must equal the twin's with both searches denied; any other must equal the twin's own. 18 kept in the corpus (13 texts, 5 also in utf8), floor 17.
- **Its limit**: the model is asked only where the group-free twin reads "cover", and that word is pcrec's.
- **Witnesses** (17 rows of `split_cases.tsv`): two values and three; one letter and two under `-i`; the lookbehind byte outside the match; utf8, with one and with two bytes a character;
  a long class string by default and under `--memfn=no-window-search`; a narrow width limit. One more in `run_landmark_walk.sh`, four in `tests/kitproof/cases.tsv`.
- **Sabotage**, all DETECTED on the box: S6020 (the window search's row gone), S6021 (the landmark walk's row gone), S6022 and S6023 (the edge at three, at one), S6024 (asked without groups). S6025 to S6029 not used.
- **Pins**: the start-set DFA manifest gains two rows (tests/shown/words.rxt:65 and 76). The D3 floors and the rxtsource counts did not move.

## Checked
On the box, at 7721c7972 unless said.

| check | result |
|---|---|
| `make`, `make strict` | clean |
| test-codegen, test-compound, test-cpset-structure, test-partlayout, test-resource, test-startset, test-rxtsource, test-kitproof, test-memfn-deleg, test-memfn-reach, test-memfn-stamps, test-tiered-entry, test-cli | green |
| test-registry | red once: the new constant was on no allowlist (`tests/registry/limits_check.sh`). Added, run again, green |
| `run_split.sh` | 7 passed, 0 failed: 566 patterns, 40,737 matches, 0 wrong; 576 move and 374 stay as the model of the places says |
| sabotage reach over every row | 2,658 rows, 0 unreached |
| arm floors of the option sweep, whole | every floor holds (9 minutes; a first try hit my own 590 s bound) |
| test-doc-lint, test-spec-history, test-plan-lint, test-ci-shards, test-claudemd-size, sabotage anchors, reach arms, cloud population | green |

Not run on the box: the whole `make test`, the identity gate, the option sweep against another build, and the 46 other sabotage rows this branch changes. No timing was taken, as the brief says.

## For the landing
1. `make`, `make strict`, then `python3 -I scripts/regen_pins.py --base <main before the merge>`.
2. The identity gate: `FILEPIN` and `ABASEPIN` in tests/codegen/run_recursion_identity.sh name 7721c7972 for this branch. Set both to the landing merge.
3. If main has gained a sabotage row, plan the shard table again: `python3 -I tests/ci/cloud_units_plan.py mech --slots 30 --waves 4 --measured tests/ci/measured_mech.tsv --write`, then `bash tests/ci/cloud_population.sh`.
4. `bash tests/captures/run_split.sh` on the merged tree.
5. When R-69 has mended the loops: delete both `narrow-place` rows, `cc_narrow`, `lc_narrow`, `PcrecCover.wide_groups`, `pcrec_wide_groups`, `NARROW_PLACE_BYTES` and its allowlist line, S6020 to S6024,
   the `kept-scan` rows and the model, and tuning.md 2.63 paragraph 2a. Grep `narrow-place`, `kept scan` and `D257`.

## STATE AT HANDOFF
- Rulings applied: none; capu4d7_rulings.md is empty.
- OWED: none
- Cloud runs dispatched at af51b7455, each shown by `git ls-remote`, no verdict yet: `test`, `recidentity`, `axes`, and two `mechrows` (the 51 rows this branch adds or changes), all named capu4d7. After af51b7455 only this report, its evidence and its index line changed.
- docs/summary/search_kit.md drifts by main's own change to the kit's requests, not by this lane.
