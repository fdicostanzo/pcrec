# Lane walkerc: unit C of the one writer, the `^`/`\G` walker

Brief: [walkerc_brief.md](walkerc_brief.md). Design: [one_writer_design.md](../../design/dfa_engine/one_writer_design.md), revision 3, sections 2 to 9. Runs and their outputs: `walkerc_evidence/`.

## Summary
The `^`/`\G` walker (the search that tries one start at a time, stamp `RX_DFA_SCAN "attempt"`) is now written by the one writer, `src/gen/state_code.c`: a label a state, a test or a `switch` on the byte, a loop where a byte leads back. Its own printer, its four tables, their columns, `uncopyable` and the layout row P2 are gone. abi 124 in the tree, 125 at the landing (R-9).

- **Answers:** no difference between the old and the new text, nor between the new text and itself without loops.
- **A bug in today's text was found on the way, K290:** `\G` searched from beyond the text's end. It is fixed on main by its own lane (k290).
- **Speed is NOT measured.** Everything for the run is ready ("What the timing needs"). The unit should not land before that verdict.
- **Range:** as D255 accepted it; no corpus pattern moves to the VM, two patterns of this lane's move from the VM to the DFA.

## What changed
- `src/gen/emit_dfa.c`: `emit_attempt` keeps its entry, its start loop and the prefilter; the walk is made of records by `walk_end`, `walk_to`, `walk_stays`, `walk_state`, `walk_start`, `walk_gseed`, `walk_write`. Register `last`; list 0 writes nothing, list 1+k writes `last = at - k`.
- `src/gen/state_code.c`: section 3's spelling for both customers (the walker and the group step): forms from three first-match tables (`stay_forms`, `end_forms`, `way_forms`), a run of plain steps on few lines, a byte set that two places test written once.
- **One start is no loop.** With one start the text is an `if` and not a `for`: gcc unrolled a loop of one round, and `^(?:[a-f]\d){500}$` took it over a minute instead of half a second. Check 1a' and S6100 hold it.
- **Deviation from the design:** the lever `walker-loops` is an axis key (`--harness=no-walker-loops`, `src/core/axes.def`) and not a row of `harness_levers.def`: that file's levers pass a word to a check; this one takes a form away, which is what the axis table is for, and `make test-axes` sweeps it from there.
- Readers: every one of section 9, and those the runs found (the report's list is the diff of `tests/`). Three are worth a look:
  - `tests/captures/span_store_check.py` does not ask the store's join on `^|$`'s `rx_match_caps` where the scan is `compound`: gcc 15 now copies the `^` part's short search into it, and joins two registers of that part, not of the span store. The control that the joined store is seen still has to be positive.
  - `tests/codegen/run_wordctx_identity.sh` has a bucket "always holds" for `^f\Bo` and `^x\Bfoo`: the new text prints no test that cannot fail, so removing the assertion changes nothing. Each member is proven by a changed pattern that does differ.
  - `tests/captures/split_cases.tsv`: `^(\p{L}{3})$` fits the DFA now (row `split`); the declined row stands at ten letters.
- Spec: `match_api.md`, `tuning.md`, `limits.md`, `registry.md`; the abi's log entry; design section 3 corrected (K290).

## Movers and answers
Base: main b7e963b89 with the first form of K290's fix (lane/k290 94ef3b632). New: this branch. Outputs: `movers*.txt`, `arms*.txt`, `hard.txt`, `limits.txt`.

| run | asked | result |
|---|---|---|
| movers, default | 18,781 patterns, 15,720 accepted by both | 3,428 move: each holds the walker or a group step, but for 5 whose stamps move (below) |
| movers, `--engine=dfa`, `--tune=-2` | the same | every mover holds the walker or a group step, 0 bad |
| object code of a group step with no walker beside it, default and `--engine=dfa` | 2,129 and 2,459 artifacts | all equal |
| warnings, `-Wall -Wextra -Werror` at -O1 and -O2 | every mover | none |
| answers, default and `--tune=-2` | 681 walker artifacts, 14.4 million short calls an arm and 2.3 million long ones, all groups | old, new, new without loops: 0 differences |
| the same against libpcre2 | 10.8 million and 1.8 million calls | 0 differences |
| starts n+1, n+2, n+3 | every pattern and text, AddressSanitizer, no byte behind the text | 0, nothing written |
| `hard.py`'s patterns | 116 runs, every text over the letters up to a length | 0 differences |

**The five whose stamps move** were over a size limit. `(*UCP)^\p{L}{2,5}$` and `(*UCP)^\w{1,8}$` (utf8) fit now and go from the VM to the DFA. Three others stay on the VM, and their `ENGINE_WHY` quotes a new size. Under `--engine=dfa` two patterns that were refused are accepted.

**One mistake of mine, and what showed it.** Until 00:38 every pattern with `&` in these runs was asked with `--features all`, where `&` is a plain character. The comparison with libpcre2 showed it. They are asked with `bool-ops` now, and the count by kind has a column that says how many read `&` as an operator.

## Population
`kinds.txt`, counted before the run; patterns with the walker in the base, by kind: `A&B` 12, `A&~B` 12, `\G` with `&` 12, `\G` with `&~` 12, groups at fixed places 10, moving groups 10 (9 with a group step) and 10 by default, no groups 10, starts beyond the end 7, `\b` 10, counted repeats 10, utf8 10, `(*UCP)` 10, the design's 46, `hard.py`'s groups 1 (8 with a group step), tests/mixed 20, corpus 542 of 8,005. The timing holds 681 patterns, 2,333 cells.

New in the suite: `tests/assertions/walker_ends.rxt` (61 patterns, 3,311 cases, libpcre2's answers; also run under `--tune=-2` and `--engine=dfa`), and two rows in `tests/mixed/` for an `&` whose first side may hold the last newline.

## Checks and planted bugs
- The records are checked as the harness compiler builds them: default run, over 1,400 walker machines and over 2,200 group machines, 0 refused. `tests/core/state_code_check` counts both customers over the suite's patterns (floors 45 and 8) and breaks 38 records.
- The lever takes the loops out of over 430 texts; the suite asks that at least 20 move.
- New planted bugs S6090 to S6105, all detected: 13 in the cloud run `wip1`, and S6090, S6091, S6095 on this box after I changed them (two did not compile, one never reached its place). S4090 and S4120 were re-aimed the same way and are detected.
- S6106 is free: K290's own rows S6120 to S6122 hold the range test.

## Limits
`limits.txt` has all 21 families. Largest counts on the DFA, today and new: 14 gain, 6 lose, 1 is never on this walker. Gains (for example `^(?:[a-f]\d){N}$` 1,471 to 2,071; `^(?:N words)$` 794 to 2,207; `^\w{1,N}$` 765 to 2,358). The lost ones are those D255 accepted (N different sets 1,854 to 979, `^(?:\d*[a-z]){N}` 2,946 to 2,659). gcc needs less time at all but two of the compared counts (`^[ab]*a[ab]{9}$`, 3.5 s to 6.5 s; 1,503 different loops, 3.7 s to 6.8 s; single runs on a shared box).
**G3: no pattern of the corpus moves to the VM** (the movers run lists every engine move; there are the two above, the other way).

## What the timing needs
Nothing was timed and no cycle was read for a verdict. The rule with D255's exception is `walkerc_evidence/VERDICT_RULE.md`, committed in c0baaee61 before any run; since then one more kind was named in it, and two pairs of `A&B` and two mixed rows changed in the population. The programs have to be built again from the merged compilers. With E = `docs/dev/lanes/walkerc_evidence`, BASE and NEW the directories that hold each side's `pcrec` and `pcrec-harness`, OUT fresh:

1. Build, 6 cores, about 5 minutes, any time: `python3 E/arms.py BASE NEW OUT`
2. The leg, one core, **about 11 minutes** by the dry run (ten placements): `python3 E/time.py OUT CORE`. In two halves: `python3 E/time.py OUT CORE 0 5`, then `5 10`.
3. The verdict: `python3 E/ana.py cells OUT`, then `python3 E/ana.py gate CELLS`, and `--selftest`. Its head says the arguments.
4. Cells that are worse: `python3 E/time.py OUT CORE again B n:kind ..`.

`time.py OUT CORE dry` runs one placement and prints only the estimate. Mine ran on a loaded box (load 13), to see that it works; its table is not evidence. I saw one line of it, a cell of today's text alone, while checking its columns.

## For the landing
- 124 has to become 125 in the sabotage row S693, in `ABI_EXPECT`, in the abi log and in the spec of the match interface.
- `docs/summary/dfa_code.md` has the new text; its `verified:` line is the landing's.
- **Worth a look by the critics:** the three reader changes named above, and the exemption of `emit_attempt`'s one start from the loop.

## STATE AT HANDOFF
OWED: none

Last entry applied: **R-10**. What follows is the next lane's by R-10. The code is complete for the design's unit C; nothing in it is half done.

1. **One merge of main when K290 AND the rotated loop (R-72, abi 124) are in.** Drop my range test in `emit_attempt` (the five comment lines, the `if` and `range_guard` above `size_t start`): K290's stands at the front of `attempt_entry` (R-8). Then correct the sentence in design section 3 that says where the test stands.
2. **abi 125** (R-9), at every reader, found by grep; the log's entry says `123 -> 124` today.
3. **Identity pins** in `tests/codegen/run_recursion_identity.sh`: at the merge I took main's line. My own text for it is in c0baaee61 (WALKER SELF-PIN); pin the last commit that moves `src/`.
4. **Count pins, all red today for one reason (the new test file and rows):** `python3 -I scripts/regen_pins.py`; the literals of `tests/lookaround/run_lookaround_diff.sh` section 1; `tests/codegen/manifests/m5_stage1_stamps.tsv`, row `^foo$ EMITTED_BYTES`, 27501 to 24886 (read it again after the merge); `make cloud-reweight KIND=mech` and `KIND=axes`.
5. **The gate again on the merged tree:** `movers.py` (default, `--engine=dfa`, `--tune=-2`), `arms.py --check` (default, `--tune=-2`), `hard_new.py`, `limits.py`; about 25 minutes on 6 cores.
6. **Cloud from the final commit,** owner walkerc: test, recidentity, axes, asan, ubsan, mechrows (S6090 to S6105, S693, S82, S1114, S1120, S4090, S4120, S5904, S5909, S6039, S6082). At 4ad6afb4d recidentity was green; test was red on the sections whose causes are fixed since or listed in point 4.
7. **Timing** on a later night, as above. Review r453 reads 3ecc9a16a; the source has not changed since, only S6090, S6095, evidence and this report.

Green on this box at or after the merge of b7e963b89: codegen, partlayout, resource, compound, prefilter, mixed, strict, and walker_ends at default, `--tune=-2` and `--engine=dfa`. Before that merge: core, bool-ops, utfcheck, assertions, anchored-match (one row was changed after it, and its script run alone). Not run as sections on this tree: registry, startset, rxtsource (point 4 moves the last two).
