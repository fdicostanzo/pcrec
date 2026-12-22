# earlyrefuse2: the early size refusal lost a pattern the old compiler accepted; fixed

Lane earlyrefuse2 (opus), 2026-12-21, branch lane/earlyrefuse2 from lane/earlyrefuse 63efc38ac, main e4ffb493f merged in (abb3d2653). Fixes review r274.

## Summary

- F1 is fixed: both witnesses compile again and give the base compiler's bytes. Cause: when an attempt was stopped early, the retry table was told "no handoff rows" because the emitter had not reached them yet. That retry also restarts the unroll ladder, so the unroll factor that would have fitted was never tried.
- The stop now asks the selection itself whether the artifact would carry those rows. It is the answer the emitter acts on, so the retry fires exactly where it would have fired without a stop.
- Reading every retry row found one more hole of the same kind, with no witness: under `--size-cap=refuse`, the first run could pick an unroll factor that does not fit where the base picks one that does. Closed in the same way: with no measured default, a factor that fits counts.
- The promise holds on 1,500 generated patterns against the base compiler, at the real stop and at the tightest one: 0 differences in acceptance, bytes or notes. The same generator run on a build without the F1 fix finds 26 differences in 600.
- F2 to F8 are done, F14's cheap half too; the rest is plan row [EARLY-REFUSE-CHECKS]. K194 is marked FIXED. No abi step.

## The retry rows (F1's question asked of each)

An attempt that is stopped early leaves the emitter in the middle of the VM program. The question per row: is what it reads set by then, and what does the row do besides shrink the artifact?

| row | reads | set where | by the stop? | also does | verdict |
|---|---|---|---|---|---|
| no-memory | the arrival label | the failure itself | yes | nothing | safe |
| size-term-trial | the driver's phase | the driver | yes | moves the ladder on | safe |
| decline-product | the product choice | engine selection | yes | nothing | safe |
| sel1-collapse, sel1-drop | the DFA overflow | machine build | not a VM stop | nothing | cannot follow a stop |
| drop-compound | `comp_assembled` | the refusal itself | yes | nothing | safe |
| drop-end-mark | `revend_form` | machine build | yes | nothing | safe |
| prefilter-collapse | `fit.prefilter`, collapse facts | selection, build | yes | restarts the ladder | safe |
| drop-landmark-walk | `lm_built` | build | yes | nothing | safe |
| drop-anchored, drop-premul, decline-dfa-size | DFA fields | build | DFA artifact only | nothing | cannot follow a VM stop |
| drop-handoff | `req_handoff_vm` | the text after the program | NO | restarts the ladder | THE BUG; `pcrec_size_floor` now asks `pcrec_req_handoff_in_vm` |
| drop-prefilter | selection fields | selection | yes | restarts the ladder | safe |
| drop-islands | `vm_islands` | after the program | NO | restarts the ladder | asked as "has some"; it is the last row and denies only islands, so a wrong yes costs one more ladder run and no answer |

Other fields read after an attempt: the counter-rung bit is set before the first possible stop (S4782 holds it); node count, frame capacity and subject ceiling are set at the end, and a stopped attempt is recorded as larger than any limit; the size quoted by a later artifact comes from the discarded run, never from the one that ships; three tests of "first attempt" exist, and one printed (F2).

Why not the review's shape (answer yes unless already dropped): on an artifact without handoff rows it takes the row anyway, and the denial then stays for the later attempts, where the VM-only loop could have had them. The exact answer has no such side effect, and it also removes F9's odd order.

## Findings by id

- F1 fixed. Witnesses: run_size_term.sh §3c (shipped limits, the review's `f.txt` pattern) and §10b (low limits). S4787, S4794.
- F2 fixed: the note prints on the compile's first attempt. §3c, S4789.
- F3 done: limits.md §8.1¶5 now covers its two cases only, says what is not bounded, and that the second run is not stopped early. K151's closing note corrected, points to K196 to K198.
- F4 done: the review's pattern with three matches and two non-matches in bothlinkage.rxt, from the generator and libpcre2. Under S4785's plant 5 cases go red.
- F5 done: a `-DPCREC_SIZE_FLOOR_CHECK` build never stops early and checks, on every finished attempt, that the early bound is at most the finished code and that the early handoff answer is what was written (§11, whole corpus, both encodings: 5,526 and 5,284 patterns compiled of 6,233). Text refusal at each limit and one byte over (§10c, S4791, S4792). Bytes equal to that build's for both patterns that ship after a stop.
- F6 done: 40 random words after a nested repeat reach the islands row after a stop and compile (§10b, S4788). R-4's candidate (`seq-trialref`) does fire the row after an early stop, but that compile is refused either way; it is kept as `seq-earlyref`.
- F7 done: the `\K` pattern in kreset.rxt ([3,6); the plant gives [1,6)); headers of S148, S175 and S4784 corrected; slot count pinned in run_recursion_diff.sh §6 (26; 17 under S4784); group lines added to mrl.rxt.
- F8 done, comments only, with the two stale names in emit_sweep.py and the removed cells' weights in cloud_units_plan.py.
- F9 noted: the order needed a wrong answer from the handoff row, which is gone.
- F10, F11, F12, F13: K196 to K198, not touched (R-3).
- F14: two accepted alternations now compile under a 192 MiB cap in run_compile_stack.sh (S4793 for the second); that script also tells the text refusal from the program refusal. Left for [EARLY-REFUSE-CHECKS]: the call graph's tables, an upper pin on the 3x margin, the inlining tie order.
- K194 (R-2): FIXED, but its cell is in run_compile_stack.sh, not tests/growth/cells.tsv. That table takes pairs around a named limit, and this shape meets its first one (VM nodes) near n = 800, after 2.5 GB and over a minute. What remains of the growth is K197.

## Red shards

- Shard 4 (test-core): the allowlist named the function the Job's allocation used to be in. Row re-pointed; same allocation, same reason.
- Shard 12 (test-fallback-table), three witnesses re-aimed, reach shown by the trace:
  - `nfaboth`: its 599,999 bytes were refused as text. With both size limits raised it reaches the VM's node limit again.
  - `seq-trial`: with the code limit raised nothing stops early and the original three `trial@other` rows return. The shipped-limit sequence is kept as `seq-early`.
  - `seq-trialref`: new pattern (the old one plus 20 backreferences, code limit 130,000): three `trial@other`, then `refuse`. Its largest attempt is 2.8x the limit, so it also holds the margin from below.
  - R-4's question: yes, the trace now names the run. A `rerun` record marks the second run and the sequence shows `||` there.

## Checks run

On this box, by this lane, on the final sources:

- `make strict` clean; `test-plan-lint`, `test-doc-lint`, `test-spec-history`, `test-claudemd-size` green; summary drift 0.
- run_size_term.sh 55 of 55; run_fallback_table.sh 190 of 190; run_compile_stack.sh 0 failed; run_recursion_diff.sh 11 of 11; the three changed recursion files 118 of 118; scratch_builder_check, cloud population, sabotage anchors green.
- Premise check also over the corpus with `--unroll=2` at utf8, with `-fprefilter --no-captures`, and at the default engine: 0 broken.
- Low-limit differential, base 0a1546290 against this branch (`earlyrefuse2_evidence/ladderdiff.py`, seed 274; limits 30,000 code and 60,000 total, stop at 3x and again at 1x): 1,500 patterns, 535 accepted by the base, 0 differences. An earlier run of the same seed was stopped by me after about 3,760 patterns, also with no difference printed. Patterns that ship after an early stop: 146 at 3x, 190 at 1x.

| row, taken after an early stop | 3x | 1x |
|---|---|---|
| size-term-trial | 5,026 | 6,488 |
| drop-islands | 491 | 571 |
| refuse | 465 | 533 |
| drop-handoff | 233 | 288 |
| prefilter-collapse | 48 | 70 |
| drop-prefilter | 38 | 55 |
| no-memory (the harness's 2.5 GB cap) | 6 | 6 |
| decline-product, drop-compound, drop-end-mark, drop-landmark-walk | 0 | 0 |
| sel1-collapse, sel1-drop, drop-anchored, drop-premul, decline-dfa-size | 0 | 0 |

  The last line's rows answer DFA failures. The four above it COULD follow a stop and were not reached, so for them the table's reading of the code is the only evidence.

- Pins: rxtsource and startset regenerated, no loss. The D3 census too: no loss, compile counts +2, records +1.
- Plants tried by hand, all caught: S148, S175, S4784, S4785, S4787 to S4794. The mech rows themselves were not run here.
- NOT run here: `make test` as a whole, the mech matrix, REACH_ONLY, axes, sanitizers. A partial axes run on the three changed files shows no mismatch and stops at that script's whole-corpus floors.

## Cloud runs

Both on f608e1938 (what came after it is this report, the D3 pin and the evidence script). Verdicts go to main.

- test: `cloud/main/test/earlyrefuse2`
- mechrows: `cloud/main/mechrows/earlyrefuse2.rows.S148_..._S4794`, 22 rows: S148, S175, S647, S1894, S4777 to S4794

`git ls-remote` shows both branches at f608e1938279a89894a90313ce1769d759063960.

## STATE AT HANDOFF

- Rulings applied through R-5.
- OWED: the two cloud verdicts, and box job `360-main-earlyrefuse2-ladder2`: the same differential, seed 275, 12,000 patterns. Expected `0 differences`; its log is `/var/tmp/pcrec-pcrec/scratch/earlyrefuse2/ladder.out`. That scratch directory must stay until it ends.
- For the manager: the second run costs a rescued pattern twice the compile time (the shipped F1 witness 0.9 s before, 1.6 s now). That is K196's subject.
