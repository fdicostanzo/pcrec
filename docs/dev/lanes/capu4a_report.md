# Lane capu4a: captures from the DFA's span, unit U4a (groundwork)

## Summary

The three parts of `docs/design/dfa_engine/fixcap_design.md` section 9's U4a row are built, one commit each, on main 45c847305. No
emitted byte moved in what was run here; the corpus sweep and `make test` are OWED (State at handoff). No abi step.

1. Register row 54 is closed. Each row of `analyses[]` returns one `RowAnswer` (mask, why, position, value). A row whose answer is read
   beyond its mask names its record in the new `rec` column and the loop stores it. The two row-pointer tests, `IslandVerdict` and
   `Ctx.caps_verdict` are gone.
2. `cand_finish_of` takes its asker. An unstated asker is an internal error. The reader table is below.
3. The one-writer census, `tests/codegen/success_writer_scan.py`, runs in `run_stmt_writer.sh` (`make test-codegen`, mech arm `stmtwriter`).

THE READERS (`src/gen/emit_dfa.c`; SEARCH is written `CAND_ASK_BODY`, the asker the FINISH rows already use for the search body)

| asker | reader: line |
|---|---|
| CALLER | `emit_info_def` 3862; `dfa_match_of` 12924; `cand_path_of` 14219 (match-here root, VM-program bit) |
| BOTH, the union | `pcrec_cand_finish_needs` 13898, 13899 |
| the one it is given | `cand_finish_ask_as` 12896 |
| NEITHER: `dfa_writes_entries`, new | `emit_search_head` 2359; `emit_orientation_block` 18153 |
| SEARCH | `site_kind_of` 1563; `emit_dead_group_fill` 2173; `pf_emit_handoff` 9258; `pf_handoff_applies` 10786; `req_reentered` 10813; `pcrec_req_site_in_prefilter` 10823; `pcrec_req_handoff_in_vm` 10832; `req_pick_shadow` 13188; `pcrec_cand_lang_exact` 13937; `pcrec_cand_finisher_dfa` 14030 (hence `cc_finisher`, `lc_finisher`); `cand_recover_asker` 14087, 14091; `cand_path_of` 14218 (search root); `dfa_form_derive` 15009; `empty_finish_ask` 15760; `unanch_scan` 15799; `emit_unanchored` 15992, 15999, 16014; `dfa_search_calls_match` 16250, 16252; `cand_project` 16301; `emit_rev_end_tagged` 16452; `emit_rev_end` 16875, 16973; `attempt_entry` 17417, 17419, 17432; `emit_attempt` 18055 |
| SEARCH, read `chosen` before, now ask | `req_route_one_attempt` 10058; `req_handoff_applies` 10425 |
| read `chosen`, left | `emit_iter.c` 36, 41 (CALLER: `chosen` is its answer by definition); the memo keys `lm_key_holds`, `cover_key_holds` (F-3); the ARTIFACT readers of the design's table |

All 35 old calls in 28 functions are placed, each as the design's table says.

FINDINGS

- F-1 (for U4d, an answer risk). On a `rev-end` tie the DFA search body calls `<p>_match` by name (emit_dfa.c 16457, 16978) and
  returns its negative result. On a split artifact that entry is the VM's, so a search could give up, against the design's section 4.5
  ("Search cannot give up"). The asker (SEARCH) is right; the called entry is not. Read from the code, not run on a split. One of the
  671 end-pinned corpus patterns with a group has the shape with a fixed group: `(\s$){1,3}` (`capu4a_evidence/tie.py`).
- F-2 (for U4d). Readers the design's table lacks. `pcrec_cand_finish_vm` (16276, called from `emit_vm.c` 14948) asks FINISH for the
  search's hands on the VM's route on every VM artifact; on a split the path derivation says the DFA's, so the trace build's comparison
  of the two would disagree. Not changed. These read `chosen` for the ARTIFACT and look right as they are: `run_possessify`, `run_revdet`,
  `size_raise_note`, the driver's `own` test, its `&` test, its size-warning text, `pcrec_job_has_forward_scan`.
- F-3 (for U4d). The two memo keys are not changed: the value they must add does not exist yet.
- F-4 (not this lane's). S3685 names the suite word `ucp`, which has no arm: the matrix prints `UNKNOWN-SUITE:ucp` and scores the
  row on `reject` alone.

## Decisions

1. `Ctx.look_decline_why` stays. `compile_driver` seeds it before selection, so it is the `look-declined` row's input, as `dfa_overflow_why`
   is the overflow row's. Row 54 says so.
2. The loop's `continue` for the island row went with its pointer test. Its `why` can now be taken only where the row excludes the DFA,
   and there `island_refuse` always refuses first, with the row's own text.
3. The "public entry" reader is built here, though section 9 lists it under U4d: those two readers have to name something in U4a, and
   either asker would be a guess. It reads `chosen`, as they did. For the round to confirm.
4. The census reads every string literal under `src/`, not a list of DFA files, and each function that writes a span array is listed with
   its count and reason (8 rows, 21 writes). `emit_compound.c`'s part-group fill (r233 F10) is a listed row, not folded. It cannot see
   a write put together from several calls or arguments, nor the kit's text.

## Checks run

| check | result |
|---|---|
| base against lane, 1,720 cells (520 patterns; default, dfa, vm, no-captures, utf8, `--emit-ir`, `--emit-facts`), stdout, stderr, exit code | 0 differ (384 refusals, equal) |
| the same cells, both sides built with the selection trace | 0 differ |
| `emit_sweep.py` on 4 patterns, plain and `-fcomments` (a trial of the queued commands) | 0 movers |
| `make strict`; `run_cand_rows.sh`; `run_stmt_writer.sh`; `start_readers_check.py` | clean |
| `m6read_check_sab_anchors.py`; `cloud_population.sh`; `check_sab_reach_arms.py --selftest` | clean |
| new rows, one at a time: S5412 core 73 fail, S5413 reject 15 fail, S5414 anchoredmatch 44 fail | DETECTED |
| THE RED: S5415, S1135's shape planted in the `cover` report: stmtwriter 1 fail (clean tree: 2 pass) | DETECTED |

14 existing rows were re-anchored on the new spellings, no plant's intent changed: S4022, S4428 (part 1); S269, S276, S476, S566, S742,
S769, S778, S886, S902, S1707, S1712, S1820 (part 2). S739's anchor line is unchanged. S5416, S5417 are unused.

## State at handoff

STATE: built, committed, not landed. Rulings file: empty at the last read. OWED, none has a verdict yet:

| run | what | where |
|---|---|---|
| `300-capu4a-sweep` | corpus byte identity, six streams with listings and facts, against 45c847305 | box queue, not before 01:05 |
| `301-capu4a-sweepcmt` | the same with comments on | box queue, not before 01:05 |
| `cloud/capu4a/test/u4a` | the full `make test` | cloud |
| `cloud/capu4a/mechrows/u4a...` | 30 rows: the brief's, the re-anchored, the new | cloud |

A mover or a surviving row is a finding, not a re-pin. Until the two sweeps are read, "no mover" rests on the sample above.
Next: the code round, whose first item is the reader table.
