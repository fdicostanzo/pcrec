# capu4d3: [ENG-TDFA] U4d-iii, the split of search and match-here, built switched off

## Step 0: the row against today's code (5fc9d7e05)

| item of the row | today | what the lane does |
|---|---|---|
| the search's engine, `others` in `EngineFit` | `others` is a local of the selection loop | both become fields; selection records conditions 1, 2, 3 and 5 |
| the decision after T3 | T3 stands above the lowering (U4d-ii) | the next statement writes the value; the one after picks the lowering |
| `decline-split` | `fit_rungs[]` rows also state `ends_one_pass` (U-A3) | a row that says "goes on"; asked below the `FIT_L_BROKEN` block, before any figure is noted |
| condition 7 | `size_term_applies` as designed | asked of a completed split attempt, first in the `ST_DEFAULT` arm |
| condition 5 | `--engine=vm` | in selection's record |
| "public entry" reader | `dfa_writes_entries` exists (U4a) | the two tie sites read it; it stays `chosen` |
| the fill | `per-group` row exists (U4c) | no edit; `caps_verdict` is FIXED on a split already |
| the tie's scan | two call sites of match-here's entry | `dfa_dir_lmverify`'s scan, in the body |
| `pcrec_cand_finish_vm` | asks three hands | a split asks match-here's alone |
| search cells of the VM route | in `cand_path_of`, skipped by a split (U4d-ii) | nothing |
| public flag, lever | free bits exist; levers are rows of `harness_levers.def` | one bit, one lever row |
| abi | 120 | 121, once |

What came to main after the design:
- **U-A1's scan-choice table.** It chooses the scan from the tree and the NFA and never asks who finishes, so a split takes the row
  its twin takes. Its forecast is already read by `attempt-look`: a look-behind the attempt scan cannot host is a reason for the
  VM of its own, so condition 1 keeps that pattern unsplit. Nothing to add.
- **U-A3's one-pass row and its second run** (lever only). `decline-split` is asked first, inside the run: the next attempt of the same
  run is unsplit, and the rows then end the run as today. One reader must change: "the run lost its match-here machine" reads the
  anchored machine, which on a split belongs to the search. It must also ask whether match-here is the DFA's.
- **K262's `<p>__gave_up`.** It is called by the VM's search loop alone. A split writes no such loop, so it writes no helper either. An
  artifact that is not split keeps both. The search of a split cannot give up, so there is nothing to ask.

Order: values and row; asker; VM search body; tie; condition 7; flag, lever, stamp, abi; checks; sabotage; spec; then the overlap with
lane joinphase1 (`pcrec_cand_lang_exact`, the readers of `Nfa.erased`), last.
Estimate: the writing is minutes; the time is runs. A corpus compare of 16 arms took lane capu4d2 4 minutes at 4 jobs, so the OFF
identity, the ON corpus answers and 30,000 generated patterns are the bulk: today, with the long ones in the queue.
