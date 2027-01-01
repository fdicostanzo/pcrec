# vmtwin — the ordinary tests stopped seeing VM bugs (K289)

2026-12-31, opus. Branch lane/vmtwin. Tests and scripts only; no change under src/, cli/, lib/ or memfn/src/.

## Summary

- Since fixed-place groups are searched by the DFA (a338a8632), 611 corpus blocks no longer ran the VM in `make test`. 13 planted bugs in VM code went unseen by the corpus for that reason.
- `make test-corpus` now answers such a block a second time with the VM forced, and a third time where the VM has a DFA prefilter. Which blocks is read from the artifact; no list is kept.
- A floor on how many blocks the VM answers turns red if a later default takes patterns away in another way.
- All 611 answer right on the VM, and so did 5,703 blocks (87,518 checks) in one wider cloud run. No wrong answer was found.
- All 13 rows are seen again.
- Not settled: 171 rows of other suites (not the corpus) also compile moved patterns. 30 were run on the cloud and 29 are seen (S168 is run again); the other 141 wait for the next full planted-bug run.

## The cause

The premise was nearly right. The engine word did not change: `xyz(a|ab)c`, `x(abc)defg` and `(z)[,a]+(?<=a),` read `RX_ENGINE "vm"` before and after a338a8632. `RX_VM_SEARCH` moved from `"vm"` to `"dfa"`: the search and find-all run on the DFA, which also writes the groups, and the VM program is left to the match-here entries, which the corpus cases do not ask. So a rule that reads the engine word alone sees nothing; S6066 plants exactly that.

Premise test, corpus failures with the bug planted:

| row | before the landing (`-fno-vm-free-search`) | today | with `--engine=vm` |
|---|---|---|---|
| S304 | 3 | 0 | 14 |
| S5061 | 8 | 0 | 8 |

CLASS: a test that names no engine tests whichever one the default picks. Every default that moves patterns takes tests away without a red.

S1175 (ruling R-1) is a wrong narrowing, not this loss: over the 37 corpus files with `\z` it has the same 29 failures before and after, none in `tests/assertions`. With the re-run, `tests/assertions` alone sees it.

## What was lost

`vmtwin_evidence/movers.tsv`: every corpus block compiled by the compiler before a338a8632 and by today's. Of 9,634 blocks, 611 in 113 files moved; 3,182 stay on the VM; 5,169 were on the DFA already.

`vmtwin_evidence/plants.tsv`: each of the 266 rows that has the corpus arm and a moved block in its target, planted and run on the target (or on the moved blocks alone where the target is wide) as it is today and, if that is green, with the VM forced and as before the landing.

LOST, 13 rows (failures before the landing, none today on the row's own target):

| row | before | second run | with the third run |
|---|---|---|---|
| S75 | 131 | 201 | |
| S140, S742, S746 | 6 each | 0 | 6 each |
| S157 | 4 | 4 | |
| S228 | 7 | 7 | |
| S304 | 3 | 14 | |
| S680 | 10 | 11 | |
| S778 | 7 | 0 | 1 |
| S4979 | 16 | 16 | |
| S5036 | 4 | 4 | |
| S5060 | 2 | 2 | |
| S5061 | 8 | 8 | |

Nine more rows (S59, S125, S129, S130, S135, S136, S154, S264, S1845) lost the failures on their moved blocks, and other blocks of their targets still see them (run: `plants_whole.tsv`; S59 and S264 by hand on parts of the corpus).

HOW SURE. For rows with the corpus arm: run, not inferred; four rows did not build, and all four are BUILD-REFUSED by expectation. A row whose target holds no moved block cannot have lost anything by this landing. For rows WITHOUT the corpus arm: 305 plant in the VM's, possessify's or the capture passes' files. `arms.tsv` records which of their suites compile a moved pattern; 171 rows have such a suite. That is exposure, not loss: many of those suites read text or sizes. 30 of them, from the suites that read answers or the VM's form, ran in cloud run 53056752398: 29 DETECTED by their own suite, so not lost; S168 read ANOMALY because this branch's own tree was red in `test-codegen` then (mended; run again, see Tests). The other 141 are NOT settled; the next full planted-bug run settles them.

## The remedy

`RXTVM=1` in `tests/harness/run.sh`, set by `make test-corpus`:

- a VM artifact with `RX_VM_SEARCH "dfa"`, or a DFA artifact with groups: run again with `--engine=vm`;
- if the artifact is a hybrid: a third run, `--engine=vm -fprefilter`. `--engine=vm` alone drops the prefilter, and S140, S742, S746 and S778 live in what the VM does with it;
- the re-run's artifact must say that it is what was asked for;
- its failures are ordinary corpus failures, marked `[--engine=vm re-run]`; `cases passed` keeps its meaning.

`tests/size/run_size_log.sh` holds the population against its own log, and a floor of 3,850 blocks answered by the VM on a full corpus (3,890 today). The sabotage matrix's corpus arm asks for the re-run only where the ordinary run is green, so rows already red pay nothing.

WEIGHED:

- Giving the 13 rows an engine: free, and `make test` stays blind; the next default loses the next rows. Rejected.
- Running EVERY block the DFA took (the brief's likely shape): built and run on the cloud. It tests 5,000 blocks that were never VM tests, and `test-corpus` went from 683 s to 2,024 s. Rejected for cost. The price of the narrow rule: a group-less pattern that a later default moves to a whole DFA artifact is not run again. The floor is there for that, and sees it only when more than 40 blocks go.

## Planted bugs

S6060 to S6067, all through `tests/harness/vm_rerun_check.sh` (arm `vmrerun`): never called; wrong engine accepted; floor not asked; DFA artifact with groups skipped; failures dropped; Makefile without `RXTVM=1`; engine word read alone; third run missing. The check itself also plants six wrong compilers.

Cloud runs 53051823839 (adeb09db7) and 53056682439 (db6ee61be); adeb09db7 ran the wide rule, and S6062 and S6063 were other plants then, so those two count from db6ee61be.

| rows | result |
|---|---|
| S75, S140, S157, S228, S304, S680, S742, S746, S778, S4979, S5036, S5060, S5061 | DETECTED, each by the corpus arm |
| S6060, S6061 | DETECTED at adeb09db7 |
| S6062 to S6067 | DETECTED at db6ee61be |
| S153, S160, S178, S602, S3407, S-U9 (expected UNDETECTED) | still UNDETECTED under the wide rule, so no expectation moves |
| S1161, S1175 | whole-corpus targets, NOT finished on the cloud when this was written; on the moved blocks alone 6 and 14 failures with the VM forced |

## Run times

The whole corpus through `tests/size/run_size_log.sh`, dev box, `PROCS=6`, one run each, back to back under the box lock:

| | wall | CPU | blocks run again | checks passed again |
|---|---|---|---|---|
| without the re-run | 10 min 8 s | 24 min 22 s | 0 | 0 |
| with it | 11 min 57 s | 29 min 5 s | 687, 601 of them a third time | 15,714 |

That is 1 min 49 s more. On the cloud the section was 683 s before; its new time there is in the `test` run named below and was NOT read when this was written. The wide rule's cloud time was 2,024 s (run 53051751845, shard 2).

Sabotage matrix: a row already red pays nothing. A green corpus arm runs twice: seconds for a row with one target file; for a row with the whole corpus as target, once more the corpus.

## Tests

On this box, at the final text of the scripts except the floor's number (3,750 then, 3,850 now): test-rxtsource (holds `vm_rerun_check.sh`, 17 checks), test-codegen, test-registry, test-doc-lint, test-spec-history, test-plan-lint, test-claudemd-size, test-ci-shards, test-cloud-population: all exit 0. The whole corpus with the re-run: 137,421 cases and 15,714 re-run checks, 0 failures.

Cloud `test` of adeb09db7 (run 53051751845): one red shard, test-codegen ([K37] compiler calls without a bound, [TT-9] an exclusion nothing needed), both mended; every other shard green. The `test` of db6ee61be was cancelled by main (ruling R-X).

From the final commit: one `test` run and one `mechrows` run (S168, S1175 and S6060 to S6067), dispatched as the last act and not waited for; the `git ls-remote` lines are in the handback message.

## For the landing

- `tests/ci/cloud_mech_shards.tsv` is generated and will conflict with any lane that adds rows: take either side, then `make cloud-reweight KIND=mech`.
- `tests/mech/run_sabotage_matrix.sh` conflicts with lane/mechtrim in the `harness)` arm: keep this branch's loop, and put mechtrim's "no case ran: unmeasured" line after it.
- mechtrim can keep S1175 on `tests/assertions` once this has landed; before that, `tests/revend/stage2_captures.rxt`.
- K289 is in docs/dev/known_issues.md.
- When a new default moves patterns, read the line `VM re-run population:` of `make test-corpus`.

## STATE AT HANDOFF

Done. Last ruling applied: R-END. Nothing owed on the box. Open: the verdicts of the two cloud runs from the final commit, the cloud time of `test-corpus` with the narrow rule, and the 141 rows named under "What was lost". The borrowed copies are returned. A critic round follows.

OWED: none
