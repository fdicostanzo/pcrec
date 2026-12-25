# landnb: the needed-byte test and the Unicode word search merged with main (K249, D232; 2026-12-25, opus)

## Summary

- `lane/needbyte` 764a4a337 is merged into `lane/landnb` as f047b50bf, over captures U4a and U4b and K259's fixes. abi 119 -> 120. Main was not written.
- The merge moves no byte against needbyte's code commit 49fef799a, in either encoding. So nothing else main changed since the branch's base moves an artifact, and there is no cause to name.

## Decisions

- **src/gen/emit_dfa.c, one conflict**, in `req_pick_shadow` (trace builds only): needbyte's `cand_body_next(cx)` clause and main's stated asker, `CAND_ASK_BODY`, the SEARCH, as fixcap_design.md 4.2's table says for this reader.
- **Askers in needbyte's new code.** `cand_front_first`, `cand_body_next`, `req_proving_scan`, `req_walk_set` and the changed `req_handoff_applies`, `req_scan_reentered` read the body's LOCATE row on `cand_locate_route` or `cand_route_of`; they ask no finisher, so no asker is owed. Both sides changed `req_handoff_applies`, `emit_rev_end` and `req_pick_shadow`; each was read against both parents. No unstated call is left (it would not compile).
- **Lanes index**: both sides' lines kept. **Mech shard table**: main's side taken, then `make cloud-reweight KIND=mech`.
- **abi 120**: every reader found by grep already read 120 on the branch; S693's AFTER is 119, main's number. FILEPIN is f047b50bf, the merge. No other pin moved.
- K249's title, the changelog's "provisional" and the status of [WORD-EDGE-AT-HIT] say it landed; ledger line `major` (selection and emitted code move). architecture.md part 3: no row moves.
- For main: [ENG-ABS-CARET] waits on "K249 and r336 F1 fixed". K249 stays open for the start scans, so that row's text was left alone.

## Checks run

| check | result |
|---|---|
| `emit_sweep.py --trace`, 49fef799a against f047b50bf, byte (with its self-check) and `-e utf8` | 8,364 patterns, 11 streams each (default, vm, IR, composition, dumps, facts, stderr): 0 movers; 2,770,247 selection records equal |
| `make CC=gcc`, `make strict` | rc 0 |
| test-codegen, -registry, -rxtsource, -prechecks, -cand-oracle, -memfn-reach, -startset, -findings, -memfn-deleg, -memfn-stamps, -core, -ucp; run_startbnd_diff.sh | rc 0 |
| `asan` and `ubsan` targets over landwalk.rxt and run_startbnd_diff.sh only | rc 0: 329 cases, 46 of 46 start-move patterns, 0 bad |
| recursion-identity gate at the new pin, on the box | rc 0: 4 legs, 5,431 call-free patterns identical in each |
| anchors, reach arms, start readers, cloud population, plan, doc, spec-history and CLAUDE.md-size lints, `doc_census.py --check` | rc 0 |
| `summary_lint.py --drift` | 3 summaries (checkers_lookaround, pred_mapping, search_kit), none by this landing |

- NOT finished here: test-compound, -partlayout, -findall, stopped by me when lane landu4c's suite took the box; `make test` holds them.
- NOT run: any sabotage row (all 56 are in the cloud runs below), and `make test-memfn-d3floor`, which `make test` does not hold; needbyte5
  re-pinned it on a tree with main merged in, and the sweeps show no artifact or pick moving since.
- A separate call of `needed_level.py` failed on usage (no compiler path given, my mistake); test-memfn-reach runs it properly and is green.
- Over my cap of 5 processes for about a minute at 06:00: test-codegen's [SABCOMPILE] pass starts one compiler a core and does not read `PROCS`.

## State at handoff

- OWED, to main: `make test` on this branch's tip (box queue, stage `landnb-test`, key in the handback).
- OWED, to main: three cloud runs on beb358f76, all queued behind older runs at 06:08: mechrows `landnba` (needbyte's 18 rows and the 11 it re-anchored), mechrows `landnbb` (27 rows anchored in the merged functions or re-anchored by U4a and U4b), recidentity `landnb` (green on the box already).
- Last ruling applied: none (the rulings file is empty).
