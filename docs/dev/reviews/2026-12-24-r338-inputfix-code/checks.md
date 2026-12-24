# checks

## Findings

Hand runs: `checks/drive.sh PCREC` = the shipped K246/K247 rows (13) copied verbatim, `checks/k240d.sh PCREC` = the K240 rows, against each built plant.

### Sabotage table (part a)
| row | red rows, by hand | whole-suite verdict | SAB_REACH_POP counts | arm runs the detector? | same evidence as |
|---|---|---|---|---|---|
| S5078 (re-anchored) | rxtsource: `K247 a wrong pin on the second spelling` (accepted) | see STATUS note below | the one code row it names: right (1) | yes (`code`) | none |
| S5310 | `K246 a library's lib line`, `... library's library's lib line` (both accepted). The store row stays green: the plant does not touch that clause | see note | 3 `lp_refuse "K246 a library` rows; only 2 can detect | yes | none |
| S5311 | the self-detour `lp_same` (refused, path too long) and the `n=3` row | see note | 5 `lp_same "a` rows; only 1 of them detects | yes | none |
| S5312 | only `K247 (a link in another directory): its own lib line resolves beside the link` (e_fwd) | see note | the same 5 rows; NONE of them detects (checks-1) | yes | none |
| S5313 | only `lp_same "a symbolic link in another directory"` ('dd' dup) | see note | the same 5 rows; 1 detects | yes | none |
| S5314 | file_calls_check: 1 line; analyzer suite: 13 K239 lines | filecalls rc 1, analyzer rc 1 (STATUS) | the one call line in run_core_tests.sh: right | yes, the TEXT check only; the behaviour rows have no arm (the row says so) | none |
| S5315 | both K240 rows (`no^Aq` reads `not`) | see note | 2 `(ph_says ` rows: right | yes (`cli`) | none |

STATUS note: whole-suite plant verdicts landed when this file closed: S5314-filecalls: rc 1  FAIL lines 1 2s; S5314-analyzer: rc 1 checks passed: 37  FAIL lines 13 1s. The subject's suites are all green. For every other row the hand runs above are the evidence; for S5078 the `code` witness (`l_twice.rxt`, copied to checks/tw) was tried by hand: subject exit 1 (sha256 pin mismatch), plant exit 0, so that row goes red.

### checks-1 — CONFIRMED — test — effort small — blast: 1 mech row — INTRODUCED
`tests/mech/sabotages/S5312_linked_library_loses_its_lib_lines.sh` SAB_REACH_POP. S5312's floor counts `lp_same "a` rows, but all six `lp_same` rows stay green on its plant; the only red is the e_fwd row, which the floor does not count.
Command: `bash checks/drive.sh R/plants/S5312/build/pcrec` -> 12 pass, 1 fail (e_fwd). Delete the e_fwd row and the floor still reads 5, REACHED. Expected: the floor names the detecting row. S5311 and S5313 share the floor, with 1 detecting row in 5 each (their floor of 5 does need every row present, so they hold).

### checks-2 — CONFIRMED — test — effort small — blast: K239's main case — INTRODUCED (new rows; the code itself is right)
`tests/findings/run_analyzer_tests.py` `check_failed_reads`. K239 records "a real file whose read fails HALF WAY gives a frequency table of the first half". Every witness (a directory, /proc/self/mem at offset 0) fails on its FIRST read, with 0 bytes read. No row has a read that succeeds and then fails.
A guard of `ferror(f) && n == 0` would therefore pass all 13 rows, and file_calls_check too (it sees `ferror(`): by reading, not built.
A half-way witness is cheap: `checks/half.py` maps one page, unmaps the next, and gives /proc/self/mem seeked to that page as stdin. Observed: base rc 0 with a bundle saying `bytes 4096`; subject rc 2 `-: Input/output error`; S5314 rc 0. The lever row in run_part_measures.sh (a directory only) has the same gap.

### checks-3 — CONFIRMED — test — effort small — blast: file_calls_check's read rule — INTRODUCED
`tests/core/file_calls_check.py` `ASKS_READ`. The rule is "the word `ferror(` stands after the last read". It does not ask that the answer is used, comes before `fclose`, or is about the same stream.
Plant `checks-ferrlate` (`const int why = is_stdin && ferror(f) ? errno : 0;` after the fclose): file_calls_check PASS, while `pcrec-analyze --name n --retrieved d /etc` prints a whole bundle. The K239 analyzer rows for named files would catch it (same symptom as S5314's), but no mech arm runs that script. For src/ and cli/ readers the net is the K234 rows. The docstring's "what this cannot see" sentence covers the file calls; it should say the same of reads.

### checks-4 — CONFIRMED — test — effort small — blast: 1 row — INTRODUCED
`tests/rxtsource/run_rxtsource_tests.sh` `lp_same "the absolute path"`. It cannot fail for K247: the relative line already resolves to `$LP/dd.rxt`, the same bytes as the absolute one, so both have one spelling. Green on BASE and on all of S5078, S5310 to S5313. To reach the site the entry must be given by a relative path (run from `$LP`), so that `dd.rxt` and the absolute path differ.
Likewise `lp_same "a library that names itself by a detour"` is green on base (exit 0 there); its real witness is the `n=3` row.

### checks-5 — CONFIRMED (no net seen) — test — effort small — blast: internal-error text — INTRODUCED the condition
`src/core/compile.c` `pcrec_ctx_fail`. The other half of K240's fix, an internal error is STILL rendered at the caller's prefix, has no row. Plant `checks-norender` (`if (0 && ...)`, no message ever rendered): both K240 rows and the 13 rxtsource rows green. A grep of tests/ for K79 and PCREC_PREFIX_PLACEHOLDER finds only artifact-text checks, none on a message. I did not run the whole suites on this plant. Base had no such row either.

### checks-6 — SUSPECTED — test — effort medium — blast: closure identity under a realpath that fails once
`src/parse/rxt_source.c` `closure_real`. The `real_at` memo has a stated reason (a second `reach_real` could answer otherwise) and no row I ran sees it go: plant `checks-nomemo` (always ask again) is green on all 13 rows. Would confirm: tests/core/alloc_check on that plant (a whole suite, not run). If it is green there too, the memo is an unpinned claim.

### checks-7 — CONFIRMED — maintenance — effort trivial — INTRODUCED
`tests/compound/run_part_measures.sh` last lines: the floor is now 17, the failure text still says "under the floor 16, seven per arm and two noise", and does not count the K239 row.

### checks-8 — CONFIRMED by reading — test — effort trivial — INTRODUCED
`tests/rxtsource/run_rxtsource_tests.sh`, the reach-graph row: the glob `*n=3*` also accepts n=30 to 39 and 300 to 399. The bug's own figure is 575 on base (path limit / 7), so today's bug is still caught; the row is only looser than its words. The line is tab-separated: match `n=3<TAB>`.

### My plants (part b)
| plant | clause broken | caught by |
|---|---|---|
| checks-digspell | digest looked up on the spelling, not the real path | `K247 a wrong pin on the second spelling` |
| checks-nokiddig | the first reading's edge has no digest | not by the K246/K247 rows; a wrong pin on one lib line then builds (exit 0; subject exit 1), the shape of tests/code's `a lib pin that does not match` rows (not run on the plant) |
| checks-nomemo | `real_at` memo | nothing I ran (checks-6) |
| checks-norender | internal errors rendered | nothing I ran (checks-5) |
| checks-ferrlate | ferror asked, answer lost for named files | not file_calls_check; the analyzer rows' shape (checks-3) |
| checks-noincl | MIS-BUILT: meant to drop include edges on a second reading only, it drops every library's include edges | green on the 13 rows; proves nothing about the second reading |



## PROBED-AND-HELD
- The shipped K246/K247 rows: subject 13/13 green; base 8 of the first 11 red (that first slice stopped before e_fwd and e_pin). K240 rows: subject 2/2 green, base 2/2 red.
- `lp_text` on empty output: the control row demands `t_search`, so an empty or refused build cannot equal `lp_want`; a refusal holds `$LP` and is dropped to a different text. Held.
- `lp_refuse` on a timeout or a crash: empty output misses every needle, red. Held.
- `ph_says` on an accepted build: "not refused", red. Held.
- MIN_READS 7 of 9 and MIN_CALLS 14 of 21 are slack, but losing analyze/ is red by the unused NEED_NOT row, and a call or read outside a function is red. shared/ has no call or read, so losing that directory would be silent; nothing is there to miss today.
- A linked library read twice: 4 orders of an include-pinned library and 2 of a lib-pinned one: the pin that is stale beside the link is refused, either order (6/6). Names in a library's `include`d fragment are not visible through `lib` on base or subject, so the early return in closure_enter loses none (24 builds).
- A wrong pin on a link in another directory: refused on the subject.
- `m6read_check_sab_anchors.py`: 2202 sabotages, 2289 anchor sites, all resolve; 117 runner plants apply.
- `cloud_mech_check.sh`: the 90 shards hold the 2202 ids exactly once, S5310 to S5315 included.
- Suites on the subject (STATUS): filecalls, analyzer 50, measures 17, rxtsource 324, code 131, cli 299, all rc 0.


## End
CRITIC COMPLETE

