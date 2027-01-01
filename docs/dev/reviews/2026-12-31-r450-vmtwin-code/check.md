# Findings: check

## Findings

Evidence used below: `out.4d67180b/sweep.tsv`, one row per compiled block, made by the subject's own run.sh (a borrowed copy that prints
each artifact's stamps and returns before gcc): 8,979 blocks, the same as the harness. Mutants: `check/w/mut.py`, results `out.*/mut.txt`.
The floor's arithmetic: `check/w/floor.sh`, which runs the subject's own lines 77-92 on given counts.

### CHECK-1 The floor has 40 blocks of slack today and gains about 0.43 for each new corpus block. CONFIRMED. Promise 3. Severity: check. Effort: small.
tests/size/run_size_log.sh:79. What can still leave the VM silently is a block WITHOUT groups on auto engine choice: it becomes `("dfa")` +
NCAPS 1 = "plain", which vm_rerun does not run. The sweep has 583 such blocks (by pattern text, roughly: 224 atomic/possessive, 165 lookaround,
72 `\K`, 43 `${var}`, 28 callout/code, 21 recursion, 5 `\G`, 25 other).
- Today: 40 of them leave (687 / 3163 / 5129): green. 41: red. So a default that takes, for example, every groupless callout/code block,
  or every groupless recursion block, to the DFA is under the slack.
- Growth: `^pattern` lines in tests/*.rxt went 7,599 to 9,633 between 2026-12-01 and today. At today's mix, +2,034 blocks make the slack about 920, more
  than all 583: with counts 843 / 3213 / 6957 (all groupless auto blocks, old and new, gone to the DFA) the real code prints green.
  The slack passes 583 after about 1,250 new blocks. Nothing asks for the floor to be raised; line 76 speaks of lowering only.
  vm_rerun_check.sh:59 accepts any four-digit literal (by reading: `[1-9][0-9][0-9][0-9]`), so 1000 would pass too.
Smallest stronger form: make it a band. Red also when `vm_ran + vm_on` is more than N (say 60) ABOVE the floor, with the words "raise vm_floor to <count>".
One number, no pattern list; cost: one edit per about 140 new blocks. Without it the floor is a K289 alarm for some weeks only.

### CHECK-2 The floor and the equation cannot see a block that changes from "VM alone" to "VM behind a DFA prefilter". CONFIRMED (mechanism and count); that a future default does it is a projection. Promise 3, and the words of promise 1. Severity: check. Effort: small (count) or medium (re-run).
run.sh:1457 counts `RX_VM_SEARCH "vm"` as "on the VM already" whatever RX_VM_PREFILTER says. Of the 3,203 such blocks 1,260 are hybrids today (809 with
groups, 451 without). Where the prefilter dismisses the subject the VM is never entered. Shown on `(?:a|(b))+c` (default: vm / hybrid / vm), subject `cabxab`, with a
print before the emitted search's call of rx_match_anchored: default artifact `nomatch`, VM entered 0 times; `--engine=vm` artifact `nomatch`, VM entered 3 times.
So a VM that matches too much is invisible there. These 1,260 blocks carry 6,711 no-match cases, out of 18,132 in the on-VM blocks (an upper bound: an
over-approximating prefilter lets some through). That was so before a338a8632 too, so it is not a loss of this branch. But:
- 1,356 auto blocks are VM with no prefilter today (1,224 with groups). A default that gives them one takes their no-match cases from the VM, which is K289's own mechanism,
  and all three counts stay the same: no red anywhere.
- The branch itself holds that the two forms are different code (a default `vm dfa` hybrid is run both ways); a default `vm vm` hybrid is run only as a hybrid.
Smallest fix: count the on-VM hybrids apart in the `vm re-run:` line and put the floor on "VM without a prefilter" too (687 + 1,943 = 2,630 today). The full fix, `--engine=vm`
for the 1,260, is about as many compiles as the whole re-run has now (687 + 601 = 1,288, 109 s on the dev box at PROCS=6): a cost to rule on.

### CHECK-3 The floor is blind to a misreading in vm_rerun, and to the third run. CONFIRMED. Promise 3. Severity: check. Effort: small.
The floor adds "run again" and "on the VM already", and the equation adds all three, so moving a block between the first two changes neither. Counts 0 / 3890 / 5089 (no block re-run at all,
all 687 called "on the VM") are green; so is hybrid=0 (601 third runs gone), because neither line reads `hybrid`. On the corpus nothing but the three-line `split.rxt` witness
and the three small files of vm_rerun_check.sh stand against this; they catch a total loss (S6066, S6067), not a partial one.
Smallest fix: the floor asks the two numbers it already has apart: `vm_ran` (687) and `hybrid` (601) each with its own floor, in the same band form as CHECK-1.

### CHECK-4 No check shows that the population equation can fail. CONFIRMED (mutants E2 and X1). Promises 2 and 3. Severity: check. Effort: small.
tests/size/run_size_log.sh:83. With `-ne` changed to `-gt` (E2: a block that vanishes from the re-run's counts is no longer red) vm_rerun_check.sh stays green. So it does with the whole
condition replaced by `false` AND run.sh's `(*)` arm silent (X1): then an artifact with a new engine or search word is neither run on the VM, nor counted, nor
reported; only the floor is left, with CHECK-1's slack. S6062 plants the floor only; no row plants the equation or the `(*)` arm.
Either clause alone covers the other on a full corpus (M2, `(*)` silent, survives the check; the equation would see it), so this is missing proof, not a hole open today.
Smallest fix: one more wrong compiler in the check, one that rewrites `RX_VM_SEARCH "dfa"` to an unknown word in the DEFAULT artifact (expect red and the words "read '"), and one row for the equation.
On its source: the two sides are counted by different code, but both inside the same flush_block walk, so a block the walk never reaches is absent from both (that loss is older and not this check's).
The size log's own engine column, which the comment at line 71 leans on, is not read: only the number of rows is.

### CHECK-5 A `-fprefilter` refusal has no plant. CONFIRMED as a surviving mutant (M5); needs a second fault to matter. Promise 3. Severity: check, low. Effort: trivial.
run.sh:1478-1481. If the refusal is recorded for the first re-run only, the check is green: its `refuses` compiler refuses every `--engine=vm` call, so the first run's failures hide the third's.
Nothing on the corpus would see it either, since `hybrid=` is not read (CHECK-3). Fix: a seventh wrong compiler that refuses only when `-fprefilter` is in the call; or CHECK-3's floor on `hybrid`.

## PROBED-AND-HELD
Mutants: 24, and the unmutated control (green), each against the whole of vm_rerun_check.sh, stopping at its first FAIL.
- 11 KILLED: refusal silent, words mismatch silent, gcc failure silent, groups counted from two up only, pass count not restored, cases run on the default's binary, cases not run,
  captures not compared, parent's hybrid sum lost, worker not told RXTVM, vm_rc dropped.
- 13 SURVIVED. Four are findings (E2, X1, M5; M2 within CHECK-4). The other nine lose nothing today:
  - M1 batched call site (run.sh:1965) deleted: `make test-corpus` does not set HARNESS_BATCH (only battery.sh's axes run does, with RXTVM unset); the equation would see it (no block counted).
  - M3, M4 counted although failed: the failure is recorded already. M7 refusal not tested: the words compare reds it instead.
  - M10 blocks with variables skipped but counted, M11 manifest dropped: 0 of the 687 re-run blocks has a `${`, 0 is under tests/code or tests/callouts. M12 NCAPS of 10 or more read as plain: 0 DFA blocks today.
  - M14 pending count not restored: a printed count only. M19 the parent's "no line" branch: a worker that prints nothing is already "lost"; the equation sees a missing line.
  M10 shows one limit: "blocks=" counts a block as answered although no case ran; only `cases passed`, which no full-corpus check reads, would move.
- Not run (time cap): the equation removed alone (implied by X1), the floor's literal set to 1000, the floor counting plain blocks too. By reading, the last two pass the check as well.
Zero-case blocks among the 687: 0, so each block counted as re-run answers something. Corpus population: 8,979 by my sweep, and 687 / 601 / 3,203 / 5,089, equal to docs/testing.md.
Where the floor IS asked: `make test-corpus`, and so `make test` and the cloud shard that holds that section (sections are not split; cloud_test_shards.tsv, one test-corpus row).
Where it is NOT: any run with file arguments (floor 0, equation still asked), RXTVM unset (neither asked: bare run_size_log.sh, sanitizer runs, test-axes), and the matrix's `harness` arm, which calls
run.sh directly (neither asked; there only the `(*)` arm speaks). RXTVM_FLOOR in the caller's environment overrides the floor on a full run as well. DFA blocks without groups are in no floor (ruled).

## End
CRITIC COMPLETE
