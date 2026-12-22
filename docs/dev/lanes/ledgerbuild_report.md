# ledgerbuild: a VM attempt's memory is bounded by the size limits (K196)

Lane ledgerbuild (opus), 2026-12-22, branch lane/attemptledger. Builds the design in `attemptledger_report.md` with the rulings of review r290 and R-1 (`ledgerbuild_rulings.md`, the last ruling applied).

## Summary

- A compile is one run. Every VM attempt stops at three times a size limit or at the VM-node limit; the second, unbounded run is gone. Both K196 witnesses compile at `K` = 1.
- The VM-node limit is now a size refusal, so the unroll ladder and the drop rows answer it.
- The slot count walks a repeated body once and multiplies. That was a second cause of the memory.
- Nothing the old compiler accepted is refused, and no artifact byte moved apart from the quoted sizes, over the corpus and the generated sets listed below.
- No abi event (R-1): the two WHY stamps keep the form `N > CAP`.

Resident memory in MB at the default limits, `--engine=vm`:

| witness | before | after | ships |
|---|---|---|---|
| six nested `{41}` (capturing) | 2,975 | 39 | K=1, was refused |
| ring of 20 calls | 597 | 15 | K=1, was refused |
| `(?:(?:(?:(?:[^x]y\|y){20}\|y){1,20}\|y){20}){0,9}needle` | 1,605 | 127 | K=1 |
| 2,740-byte sequence in four repeats | over 4,096 | 25 | K=1 |
| twelve nested `{41}` | over 120 s | 39, 0.1 s | K=1 |
| spliced wrapper of a 2,200-group callee, 32,768 sites, limits raised to 4e9 | over 4,096 | 6 | refused: slots cannot be numbered |

The "before" figures of the first five are the design report's. Under the default engine the highest of the five is 128 MB. The highest of any generated pattern at the default limits is 201 MB (6,143, the test's own ceiling, before).

**With the byte limits raised, memory rises again.** At 4e9 the node limit alone bounds an attempt: twelve nested `{41}` reach 2,374 MB, six nested reach 1,475. Review r290 says at most 102 MB there. That figure is wrong: the prototype's trace code clears its own peak counter at each attempt, so an outside reading saw only the last one. The build and the prototype have the same profile when watched live. limits.md §8.1¶5 states the 2.4 GB.

## What was built

- `src/gen/emit_vm.c`: `vm_count_copies` multiplies a repeated body's counts; `vm_plan` checks every slot family, and the splice sites, against what emission assigned. `vm_node_floor` reads from the counts how many nodes the program must have, and refuses before a byte is written when that passes the limit. `vm_build_region_saves` counts, and stops building lists once their total is past the stop. The declared capacities are published before any stop. A save-slot count that reached its ceiling is refused (r290 F6).
- `src/core/compile.c`: one label for the three size refusals (`size_refusal`); both byte limits have a running stop; a stopped default attempt always runs the ladder (F4) and is never a candidate of the size choice (F1). Deleted: the second run and its return code, the invented sizes and capacities, the text buffers' own abort (`abort_over`).
- `src/gen/vm_stmt.c`: the body keeps its last record, not all of them, and sums the source floor beside the code floor.
- Spec: limits.md §3.3.1, §3.3.3, §8.1¶5 and ¶6, §8.4¶1, ¶1c and ¶4, §8.5¶4; tuning.md §2.17; match_api.md §6.3.5¶3. §8.4¶1c says that acceptance does not promise a match within the default run-time limits.
- Tests: `run_compile_stack.sh` MEMORY arm (five witnesses under 200 MB in 10 s, the saturated count, the node floor, a chain of 3,000 calls); `run_size_term.sh` section 3c (F5's two witnesses and the ring, K and WHY asserted); `run_fallback_table.sh` sequences.
- F5's second witness (`...{12}+needle`) stays REFUSED, as before: every `K` that fits declares less capacity than the default. The review lists it as refused under the slip; it is the reverse, refused when right and accepted under the slip. The test asserts the refusal, and that `--unroll=1` compiles it.
- Sabotage rows: new S4907 to S4913. Re-aimed: S191, S192, S4777, S4780, S4786, S4787, S4789, S4790. Deleted, their subject is gone: S701 and S4781 (the abort, the second run) and S1126 (its only size decision was the abort; it was already UNREACHED).

## Movers

No artifact byte. Newly accepted patterns only:

- Corpus (6,264 patterns): none at the default limits, in three modes. One with the node limit lowered to 3,000.
- Generated: 176 of 1,800 at the default limits (170 of them from the deep-nest generator, 500 patterns in the two modes concerned); see the table in Checks run. Many random deep nests are now accepted; that is the ruled `accept-rescued`.
- Refusal text differs where the old text was "out of memory", an exact figure past the stop, or the other limit's.

## Checks run

The two rows of the whole change were read on the build before the last source change (see the growth note below); the `f-s4-*` jobs repeat them on the delivered one. Two frozen compilers over the same patterns; "bad" is newly refused, or a byte moved outside the quoted figures.

| set | patterns | newly accepted | bad |
|---|---|---|---|
| slot count alone: corpus x 4 modes | 25,056 | 0 | 0 |
| slot count alone: generated | 3,350 | 0 | 0 |
| whole change: corpus x 3 modes at the default limits | 18,792 | 0 | 0 |
| whole change: corpus x 3 modes, lowered byte or node limits | 18,792 | 1 | 0 |
| whole change: generated, lowered and raised limits, 11 modes | 2,350 | 79 | 0 |
| whole change: generated at the default limits, 9 modes | 1,800 | 176 | 0 |
| the last source change (the skipped rows): against the build above and the base | `...f-s4-*` | OWED | OWED |

- Newly accepted matchers, run: the generated sets were checked against libpcre2, or python `re` where 8-bit libpcre2 refuses the size. Python disagreed on 3 patterns. The 32-bit libpcre2 accepts those exact patterns and agrees with pcrec on all 240 subjects, so python is wrong there. It was then run on every kept matcher: 122 patterns that only python had judged, 4393 subjects equal, 0 different, 1861 where pcrec gave up by its error code, 604 where libpcre2 hit its match limit. 13 patterns are too large for every libpcre2 width and rest on python alone.
- `run_size_term.sh` 61 passed, 0 failed; `run_compile_stack.sh` 98, 0; `run_fallback_table.sh` 190, 0; `limits_check.sh` 45, 0; `make strict` clean; doc, plan, spec-history, CLAUDE.md size and cloud population checks pass.
- The seven new rows were each planted by hand in a copy and seen to fail their witness. Three (S4907, S4909, S4910) passed unseen at first; their witness or plant was changed. S4908 was seen as the internal error on one pattern, not through its suite.
- Not run by me: `make test`, the growth suite, the mutation matrix. All queued, below.

## STATE AT HANDOFF

- Code, tests, rows, spec and K196's entry are committed. Main is merged at 522dc893d; altboundfix2, subsetwide2, posmass and keepbyte had not landed, so main has to be merged again and the cloud mech shards regenerated.
- OWED, queued by owner ledgerbuild; none starts late enough to run past 20:00. The first six run on a snapshot of 2febe50cf (the delivered code; only this report and the deliver file changed after it), the rest on binaries frozen from it:
  - `300-ledgerbuild-f-suites`: the touched test sections and `make strict`.
  - `300-ledgerbuild-f-maketest`: the full `make test`.
  - `300-ledgerbuild-f-mechnew`: rows S4907 to S4913.
  - `300-ledgerbuild-f-mechold`: the re-aimed rows, S164 and S177.
  - `300-ledgerbuild-f-growth`: the growth suite.
  - `300-ledgerbuild-f-reach`: every row's reach probe.
  - `300-ledgerbuild-f-s4-corpus`: corpus, 7 modes.
  - `300-ledgerbuild-f-s4-gen`: the 9 generated modes.
  - `300-ledgerbuild-f-s4-low`: the 11 lowered and raised modes, plus the delivered build against the one before the last source change.
  - `300-ledgerbuild-f-s4-ora`: newly accepted matchers against the oracles.
- Growth suite: two of its cells one past the VM-node limit, run through its driver (17,773 alternatives, 65,536 groups), are still refused "VM exceeds". They first took 7.1 and 10.8 s of CPU against the base's 0.8 and 1.4: after a stop at the node limit the driver retried without the handoff and without the prefilter, neither of which changes the node count. Those rows are now skipped after that stop on a program with no counted repeat (limits.md §8.4¶1c), and the times are 1.3 and 1.3 s.
- The size-term row of the fallback table has no witness left for its label `other`: every limit a smaller `K` can pass on a VM attempt is a size limit now. The test says so.
- The queue's age-based cleaner prints thousands of "Permission denied" lines into each job's lock log for read-only critic trees under the scratch root. Not this lane's; I touched nothing there.
