# flipref report: [FLIP-LOSSES] units 2a (RM-5) and 2b (the entry-byte accessor)

Lane flipref (opus), 2026-12-18, branch lane/flipref cut from main 2f44004d5. Design:
docs/design/dfa_engine/flipcand_design.md rev 2.1, "Small refactors (D191 add. 2)" 2a and 2b, H7 "PCREC'S OWN
READERS". Build go: D212 add. 1 (`flip-build-go`) + the flipcen census (C-b1 PROCEED, C-E1 PROCEED).

## Summary

Two commits, each meant to be byte-identical in every emitted artifact (no abi event, D207; no flag bits, D195):

| unit | commit | what |
|---|---|---|
| 2a RM-5 | 5905ae890 | `dfa_edge_stays` (src/gen/emit_dfa.c, beside `stay_set`): ONE "is this edge a pure stay" primitive; `stay_set`, `pick_skip_states`' count and `cand_from_escapes` read it; new sabotage row S4610 `stay-primitive-neighbour` with its answer witness `.*=.*` on "x\na=b" |
| 2b accessor | 76a2771da | `req_pres_byte` (emit_dfa.c, beside `req_pres_spans`): the byte of presence entry i at offset 0, replacing the nine inline `term[0]` reads; `pcrec_memfn_pres_kind` (src/gen/memfn_sites.c): the one run-vs-member read, used by `req_pres_run` and `pres_record` |

PREMISE TEST (brief: expect 2 and 9). RM-5 joiners: **2** found (`pick_skip_states` count, `cand_from_escapes`), as
the design says. `term[0]` reads of a presence entry's byte: **9** found. That 9 is reached differently from the
design's list (finding F1 below). Gate results so far: 2a and 2b both read `movers=0 asymmetric=0` on every stream of
the arms that have finished. The arms still running are listed as OWED in "Byte identity". `make strict` is green.
S4610 and the re-anchored S459 are both DETECTED. The anchor check is green.

Findings (the brief asks for these to be reported, not absorbed):
- F1 (design count). The design lists `req_site_define` x2 ("1690, 1696: the gate byte and its need") and still says
  "nine". On main, `req_site_define` has ONE `term[0]` read (the gate byte). Its second read is
  `s->pspans[head].need`, the ENTRY's `need` field, which is not a term. So the real list is:
  req_set_rest_members 1, req_site_define 1, req_parts_in_whole 1, req_landmark_k 1, req_landmark_hit_ppm 1,
  req_pick_shadow 4. That totals 9. I left the `need` read as it is: a widened entry keeps its entry-level need.
- F2 (an anchor the design did not name). S459 (`set-rest-retests-lead`) is anchored inside `req_set_rest_members`,
  on the test that 2b rewrites. That function now reads each entry's byte once (one pass, then the marked bytes in
  ascending order), so the test lost one indent level. I re-anchored S459 with the intent unchanged and its plant
  unchanged. The matrix reads it DETECTED. The design's binding list for 2b (S1101, S1102, S3048, S3412, all in
  `req_pres_spans`) does not include S459.
- F3 (sabotage ids). The brief's range S3780-S3789 is already used on main by the vlb rows. R1 assigned S4610-S4619.
  S4610 is used.
- No site the design names is gone. Besides S459 (F2), no new reader turned up. Other `term[0]` text in emit_dfa.c is
  not an entry-byte read: `req_site_note` reads a PART (`preds[]`), not a presence entry, and `req_pres_spans` and
  `req_site_define` write terms through `pcrec_memfn_term_byte`. The kit's own `pspans[..].term[0]` reads
  (memfn/src/presence.c, S1097/S458 anchors) belong to the kit (D146/D147). They are for KR-1's grep and are
  untouched here.

## 2a RM-5

- `dfa_edge_stays(d, st, cl)`: `d->st[st].tr[cl] == st`, defined directly above `stay_set` (its home), with a forward
  declaration above `cand_from_escapes`.
- Joiners, matching the design: `pick_skip_states`' per-class count (`if (dfa_edge_stays(d, i, cl)) stay += ...`)
  and `cand_from_escapes` (`set[b] = !dfa_edge_stays(...)`, the exit set). `stay_set` reads it too, since it was
  already the home of the pure-stay test. The two inline tests are deleted.
- Not joined, matching the design: `dfa_reseed_exact`, `dfa_s0_reentered`, known.c:117, scanedge.c 311/789,
  dfa.c 1787. Each of these is an edge INTO another state. I found no new `tr[..] ==/!= state` site in src/gen,
  src/opt or src/ir.
- C17: tests/memfn/site_manifest.tsv's STAY companions `stay_set,emit_stay_table` stay defined under src/gen.
  `bash tests/memfn/run_site_manifest.sh`: 15 passed, 0 failed.
- The answer witness: a new section in tests/base/eol_scan_avoidance.rxt. It is `.*=.*` with no `$`, on "x\na=b" (2 5),
  "a=b" (0 3), "xy\nzz\nk=v\n" (6 9) and "noeq\n" (no match). Expectations come from libpcre2 10.46 via
  tests/lib/p2gen.py. The section passes on the clean tree: `bash tests/harness/run.sh
  tests/base/eol_scan_avoidance.rxt`, 169 passed, 0 failed. `AXES="--engine=dfa" SKIP_ORACLE=1 bash
  tests/axes/run_axes.sh tests/base/eol_scan_avoidance.rxt` shows 0 `UNDOCUMENTED refusal` and 0 mismatches. Its
  only reds are the K35 floor lines, which a one-file subset always shows. Pins regenerated with
  `scripts/regen_pins.py` (lost 0, problems 0). That moved rxtsource counts, d3_census/d3_floor, and
  manifest_s2_vm_forced (+1 row), all committed in 2a.

## 2b Entry-byte accessor

- `req_pres_byte(s, i)` returns entry i's byte at offset 0: the member's one set bit, or -1 for the RUN. The old reads
  also gave -1 for the run, because its term is arena-zeroed. It is defined after `req_pres_spans`, with a forward
  declaration in the presence block near the top of the file.
- Its nine readers:
  - `req_set_rest_members`
  - `req_site_define` (the gate)
  - `req_parts_in_whole`
  - `req_landmark_k`
  - `req_landmark_hit_ppm`
  - `req_pick_shadow`'s `set` and `rhead` picks, each with its plant (4 reads)
- `req_set_rest_members` used to loop 256 bytes x entries and test each entry's set bit. It now marks each qualifying
  entry's byte in one pass and emits the marked bytes in ascending order. The output is the same rest, in the same
  order, because member bytes are distinct set bits. This avoids calling the accessor 256 times per entry.
- The entry kind is `PcrecPresKind pcrec_memfn_pres_kind(const mf_pred *p)` (MEMBER / RUN), declared in
  memfn_sites.h and defined after `pcrec_memfn_part_window_stated`, the run's constructor. It lives in
  memfn_sites.c because `pres_record` (the MFPRES trace in memfn_sites.c) cannot see a static in emit_dfa.c.
  `req_pres_run` and `pres_record` both classify through it. `runlen` is still the run span's own length.
- Checks run on 76a2771da:
  - `bash tests/codegen/run_prechecks.sh`: 399 passed, 0 failed
  - `bash tests/memfn/run_deleg_sites.sh` (check 7 reads MFPRES): 14 passed, 0 failed
  - `bash tests/memfn/run_presence.sh`: 33 passed, 0 failed
- `make strict` is green.

## Byte identity

The instrument is scripts/emit_sweep.py (the worktree's copy). Each arm compares binaries built from `git archive`
into scratch: ref = main 2f44004d5, 2a = 5905ae890, 2b = 76a2771da. Every run uses `--no-self-check`. 2a is compared
against main, 2b against 2a. Logs are in `$PCREC_TMPDIR/scratch/flipref/sweep-<unit>-<arm>.log`, and each arm
appends a `<arm> rc=N` line to `sweep-<unit>.done`. The runner scripts are `sweep.sh` and `sweep2b.sh` in the same
directory.

| arm | 2a vs main | 2b vs 2a |
|---|---|---|
| base (all streams, `--features all`; corpus 8,089 argv keys) | rc 0, `emit_sweep: DONE rc=0`, every stream `movers=0 asymmetric=0` | rc 0, same |
| `--extra='-e utf8' --no-differ-floor` | rc 0, every stream `movers=0 asymmetric=0` | OWED (running) |
| `--arms start` | OWED (running) | OWED (queued in the same script) |
| `--extra=-fno-long-lookaround-dfa --no-differ-floor` (deny arm) | OWED | OWED |
| `--trace` (`--ref 5905ae890 --tree-rev 76a2771da`: the `-DPCREC_CAND_TRACE` build, so the pick shadow's records) | n/a | OWED |

OWED arms: read each one's line in `sweep-2a.done` / `sweep-2b.done` (`ALL-DONE` closes the four arms; for 2b a last
`trace rc=N` follows), then `emit_sweep: DONE rc=0` as the log's last line. Any rc other than 0 is a red to triage.
They share the box lock with the queued jobs below, so they finish after them.

## Checks and sabotage

| check | result |
|---|---|
| S4610 `stay-primitive-neighbour` (new; plant: `dfa_edge_stays` answers `tr[cl] == (st + 1) % d->n`) | `bash tests/mech/run_sabotage_matrix.sh S4610 S459` at 76a2771da: reach:ok(1/1), codegen:15fail/346pass, corpus:28fail/141pass, **DETECTED**; both of the design's directions red: (i) no `_stay` table, (ii) the answer row |
| S459 (re-anchored, F2) | same run: reach:ok(1/1), prechecks:60fail/320pass, **DETECTED** |
| `python3 scripts/m6read_check_sab_anchors.py` | rc 0, 1754 rows, 0 stale (S459 was stale before its re-anchor) |
| `bash tests/ci/cloud_population.sh`, `python3 scripts/check_sab_reach_arms.py --selftest` | PASS, green |
| `python3 tests/core/start_readers_check.py` | PASS (no start-state reader moved) |
| `bash tests/codegen/run_codegen_tests.sh` (2a; holds S01's presence fixture) | 365 passed, 0 failed |
| binding rows S01 S78 S614 S72 (2a) and S1101 S1102 S3048 S3412 (2b), plus S460 (anchored in `req_site_define`'s part loop, untouched) | anchors unchanged and green in the anchor check; their matrix verdicts are OWED, job `302-flipref-b202612181243201767871.mech` |
| `python3 -I scripts/summary_lint.py --drift` | rc 0. It drifts 2 summaries (checkers_lookaround.md, search_kit.md) on `[FLIP-LOSSES]` and memfn/docs/requests.md. Main moved those between be39d948b and 2f44004d5; this lane did not, so I left them |

## STATE AT HANDOFF

STATE: delivered with owed runs. Last ruling applied: R1 (sabotage range S4610-S4619).
- Commits: 5905ae890 (2a), 76a2771da (2b), plus this report's commit (the report and S4610's matrix figure).
- OWED queue jobs (batch b202612181243201767871, tree worktrees/flipref, each waits for the one before to go green):
  `300-flipref-b202612181243201767871.build`, `301-flipref-b202612181243201767871.test` (make test via perfrun),
  `302-flipref-b202612181243201767871.mech` (S01 S78 S614 S72 S1101 S1102 S3048 S3412 S460).
- OWED sweep arms (detached nohup, logs above): 2a start and deny; 2b utf8, start, deny and trace.
- No `src/` change since 76a2771da. Nothing was written outside the worktree and the lane scratch.
