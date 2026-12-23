# Lane keepbyte3: the landing fixes of KEEP (R-58), review r293

## Summary

**All of the review's findings given to this lane are fixed, and no emitted byte moved.** Branch `lane/keepbyte3`, code commit 4c134fe91.

- Compile cost: no everyday pattern is dearer than on main's a10e87d3b, within 0.1%. Several are cheaper, the best at half.
- Identity: 0 of 6,265 corpus patterns moved against lane/keepbyte2's code in eight builds of options.
- The 29 byte and 51 utf8 patterns KEEP moves are the design's, compared by name.
- One finding of the review is itself wrong in part (C2, below). The texts say the measured version.

Four queue jobs and two cloud runs are still open. See STATE AT HANDOFF.

## Finding by finding

**C1, compile cost. Fixed.** Two answers are now kept for the length of one table walk: the kit's presence reply, and the admission that the FIRST slot's rows each worked out again. The second was "the rest" on `<[^>]+>` and `foo\d*,`: with only the kit's reply shared they stood at x1.087 and x1.121.

The record (`CandWalk`, `src/gen/emit_dfa.c`) lives on the stack of one `cand_select` call. It stays right without a key, because the site, the deny switches and the machine do not change inside one walk. A second walk, a nested walk, a retry and another thread each start with an empty record.

Millions of instructions per compile; the ratios are against a10e87d3b:

| pattern | base, byte | keepbyte2, ratio | now, byte | now, ratio | now, ratio in utf8 |
|---|---:|---:|---:|---:|---:|
| `foo` | 24.4 | x1.000 | 24.4 | x1.000 | x1.000 |
| `foo\d*,` | 65.7 | x1.279 | 62.5 | x0.952 | x0.871 |
| `\d+` | 31.8 | x1.000 | 31.9 | x1.000 | x1.000 |
| `(\d+)-(\d+)` | 100.2 | x1.173 | 51.0 | x0.508 | x0.512 |
| `[\w.]+@[\w.]+\.com` | 58.3 | x1.044 | 47.8 | x0.820 | x0.822 |
| `user=[a-z]+;host=[a-z]+` | 87.2 | x1.133 | 59.2 | x0.679 | x0.682 |
| `(?:GET\|POST) /[^ ]* HTTP` | 128.9 | x1.183 | 67.3 | x0.522 | x0.848 |
| `hello world foo bar` | 310.3 | x1.000 | 310.3 | x1.000 | x1.000 |
| `(a)\1b` | 7.6 | x1.083 | 7.3 | x0.949 | x0.953 |
| `<[^>]+>` | 44.9 | x1.352 | 36.0 | x0.801 | x0.799 |
| `(?m)^a` | 5.4 | x1.468 | 5.4 | x0.999 | x0.995 |

The check is `[cand-oracle-asks]` in `tests/codegen/run_cand_oracle.sh`. It counts asks, not time: at most two kit asks in a PRESENCE walk, at most one admission in a FIRST walk, and four witnesses with counts written by hand. S4938, S4939 and S4940 each turn it red.

The same shape in the neighbouring tables, listed and not fixed (survey over the oracle's 85 witnesses):

| who asks | what is asked again | most times in one walk |
|---|---|---:|
| RECOVER's rows | LOCATE | 3 |
| RECOVER's rows | FINISH | 3 |
| FIRST's rows, through `cand_path_members` | LOCATE, FINISH | 4 each |
| FIRST's VM rows | BOUND | 3 |
| FIRST's VM rows (`req_run_tested_cx`, `req_parts_in_whole`, `req_landmark_k`) | the kit's presence question | 4 |
| whole PRESENCE walks | | 6 to 13 in one compile |

**C2, the reason in the four texts. Fixed, and the review's version of it is also wrong.** The review says the "searched twice" reason holds where a run is stated. It does not: a stated run is proven by the start search, so the landmark is the tested byte there too. With S4863's plant, `a{2,2}b{0,4}c` stamps a start distance of 6 and `(?:alpha|alps|alp)x` 5. Of the 29 byte movers, 26 have a bounded distance: 21 without a run and 5 with one. The texts now say that no start is handed over by choice, still to be measured. No handoff was built.

**C3, C4, C5, C6, C12. Fixed as ruled.** The spec hunks are in `docs/spec/tuning.md` (§2.29, §2.40, §2.41, §2.59), `docs/spec/match_api.md` (§6.3.7), `docs/spec/findings.md` (§4) and `docs/spec/registry.md` (§6). The examples I name were run: `z\d*e`, `foo\d*,`, `(?m)^a`, `(?:alpha|alps|alp)x`, `(?i:select)\d+x`.

**C7. Fixed.** One row in the design's table, one clause in `docs/spec/tuning.md` §2.59.

**C8. Fixed.** S4863's reach probe now uses `(?<=ab|b)a`.

**C9. Branch dropped.** No corpus artifact moved without it, in both encodings, with and without SIMD. The comment in `memfn/src/finder.c` says what covers the case.

**C10. Fixed.** P3's line in `tests/memfn/rows.tsv` denies the new row, so it shows P3 choosing the byte again.

**The sweep's witness. Changed** to `(?:alpha|alps|alp)x`, a corpus pattern in both lists of moved patterns. The sweep itself is queued.

**PL's PLACEHOLDER floor.** The full N2 census fills it, with 0.9 of the count of times the row is chosen. The same run re-reads P3 and P4 (C11). I priced it from a 600-pattern sample at about 3.5 hours with 8 workers, and queued it for 01:00. That file's header reserves its pins for the manager, so I changed no floor.

The census script ends rc 5 today: its "would decline" count is not 0. The three-pattern smoke gives 24 on a10e87d3b and 24 here, all in the word tables `wfE` and `wfA`, so KEEP did not cause it. The job therefore judges itself by "all 160 arms ran and PL has a count".

## Checks run

| check | result |
|---|---|
| identity against the code of 6743d1bb3: default, `-fmemfn-simd`, `--engine=vm`, `--memfn=no-lone-byte`, each byte and utf8 | 0 moved of 6,265, eight times |
| a10e87d3b against this branch with `--memfn=no-lone-byte`, byte | 0 moved |
| a10e87d3b against this branch, by name | 29 byte and 51 utf8, equal to the design's lists; utf8 list saved as `docs/dev/lanes/keepbyte_evidence/movers_utf8.txt` |
| `tests/codegen/run_cand_oracle.sh` | 173 passed, 0 failed |
| the same on planted copies of S4938, S4939, S4940 | red, 5 of its checks each. A sixth red in each is my copy having no default build |
| `tests/memfn/run_rows.sh` | 280 passed, 0 failed |
| `tests/memfn/run_finder.sh` | 28,981 passed, 0 failed |
| `tests/codegen/run_prechecks.sh` | 404 passed, 0 failed |
| `tests/memfn/run_handoff_reach.sh` | 22 passed, 0 failed |
| `run_cand_rows.sh`, `run_form_checks.sh`, `run_link_checks.sh`, `run_pres_picks.sh` | green |
| `make strict`, `make test-registry`, sabotage anchors, cloud populations | green |
| spec history, doc lint, plan lint, CLAUDE.md size | green |
| `tests/codegen/run_encoding_checks.sh` | 14 passed, 0 failed |
| `memfn/tests/run_g2_pres.sh` | not finished: stopped at my 110 s limit with no FAIL line. Queued |

## STATE AT HANDOFF

Complete: every item of the brief is committed. The cloud mech shard table is regenerated (S4938-S4940).

OWED, box queue:

- keepbyte3-b202612221258322710436.sweep: the `--memfn=no-lone-byte` sweep, byte and utf8, with the new witness.
- keepbyte3-b202612221258322711009.g2: the kit's G2 presence and context families. The dropped branch could move a site hash here; the corpus says nothing about generated sites.
- keepbyte3-b202612221258332711588.mech: S4938, S4939, S4940, S4863 through the real runner. S4863 has not been run planted since its witness changed.
- keepbyte3-n2census: from 01:00 on 2026-12-23. It reads this worktree, so the worktree must stay until it ends. Its proposal lands in `/var/tmp/pcrec-pcrec/scratch/keepbyte3/n2full/propose.tsv`.

OWED, cloud, both on 4c134fe91: `cloud/main/test/keepbyte3` and `cloud/main/axes/keepbyte3`.

For the manager:

- `docs/summary/search_kit.md` and `docs/summary/checkers_lookaround.md` read as drifted. This branch's edits to `look_locate.md` are part of the cause. The KEEP line there is a status line, so I left it.
- The re-asked questions in RECOVER and FIRST (table above) want a row if compile time matters again.
- The worktrees keepbyte and keepbyte2 were not touched.
